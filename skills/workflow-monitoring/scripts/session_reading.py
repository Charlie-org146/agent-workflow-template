#!/usr/bin/env python3
# windows: ok
"""session_reading.py: the 15-minute per-session token reading (task 24, BDGT-3, BDGT-4). A plain script: it starts no model call
and uses no network. It reads only numbers and names from each session's own transcript (usage fields, model, effort); no
transcript text is kept or printed. Per session it appends one JSON line: model, effort, context size, tokens since the last
reading, role, and a source for each figure ("report" from the transcript's usage lines, "estimate" otherwise).
  session_reading.py [--projects DIR] [--home DIR] [--hours N] [--weekly-pct X] [--weekly-reset ISO] [--dry-run]"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import stat
import sys
import time

try:
    import fcntl
except ImportError:  # windows: no lock, one reader at a time
    fcntl = None

MAX_BYTES = 256 * 1024 * 1024
ESTIMATE = "estimate"
REPORT = "report"


def name_of(value, old):
    """A model or effort name only: a short word, never other text."""
    return value if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9._:<>\-]{1,64}", value) else old


def reset_of(text):
    """The caller's reset time as ISO UTC, or None when it does not parse."""
    try:
        when = datetime.datetime.fromisoformat((text or "").replace("Z", "+00:00"))
    except ValueError:
        return None
    try:
        return (when if when.tzinfo else when.replace(tzinfo=datetime.timezone.utc)).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (OverflowError, ValueError):
        return None


def complete_lines(path):
    """The complete lines of a file, one at a time; a half-written last line is left for the next reading."""
    with open(path, "rb") as handle:
        for raw in handle:
            if raw.endswith(b"\n"):
                yield raw


def count(value):
    """A usage figure: a whole number of zero or more, else zero (never a boolean or a negative)."""
    return value if type(value) is int and value >= 0 else 0


def scan(path):
    """(cumulative usage tokens, last model, last effort, last context size, turns, saw_usage) over complete lines only."""
    seen, total, model, effort, context, turns, usage_lines, have_context = set(), 0, "", "", 0, 0, 0, False
    for raw in complete_lines(path):
        try:
            line = json.loads(raw)
        except (ValueError, RecursionError):  # a corrupt line is skipped, never fatal and never printed
            continue
        message = line.get("message") if isinstance(line, dict) else None
        if not isinstance(message, dict) or line.get("type") != "assistant":
            continue
        turns += 1
        usage = message.get("usage")
        if not isinstance(usage, dict):
            continue
        key = line.get("requestId") or message.get("id") or line.get("uuid")
        key = key if isinstance(key, str) else None
        if key and key in seen:  # one response written as several lines counts once; a line with no key is always counted
            continue
        seen.add(key)
        side = line.get("isSidechain") is True
        figures = [usage.get(name) for name in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")]
        figures = [count(value) for value in figures]
        usage_lines += 1
        total += sum(figures)
        if side or message.get("model") == "<synthetic>":  # a synthetic error line has no real context or model; # a subagent's spend counts, but it is not this session's context, model or effort
            continue
        context = sum(figures[:3])
        have_context = True
        model = name_of(message.get("model"), model)
        effort = name_of(line.get("effort"), effort)
    return total, model, effort, context if have_context else None, turns, usage_lines > 0


def role_of(path):
    """worker when the session ran inside a loop worktree, else governor. Reads only the cwd field, and keeps none of it."""
    with open(path, "rb") as handle:
        for _ in range(200):
            raw = handle.readline(1 << 20)
            if not raw:
                break
            try:
                cwd = json.loads(raw).get("cwd")
            except (ValueError, AttributeError, RecursionError, MemoryError):
                continue
            if isinstance(cwd, str):
                return "worker" if "/.git/loop/worktrees/" in cwd.replace("\\", "/") else "governor"
    return "unknown"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--projects", default=os.path.join(os.path.expanduser("~"), ".claude", "projects"))
    parser.add_argument("--home", default=os.path.join(os.path.expanduser("~"), ".workflow-loop"))
    parser.add_argument("--hours", type=float, default=24.0)
    parser.add_argument("--weekly-pct", type=float, default=None, help="the account's weekly % rise since the last reading, for estimates")
    parser.add_argument("--weekly-reset", default=None, help="when the account's week resets (ISO time), for estimates")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.weekly_pct is not None and not math.isfinite(args.weekly_pct):
        args.weekly_pct = None
    state_path = os.path.join(args.home, "session-readings.state.json")
    out_path = os.path.join(args.home, "session-readings.jsonl")
    os.makedirs(args.home, exist_ok=True) if not args.dry_run else None
    lock = None
    if fcntl and not args.dry_run:
        lock = open(os.path.join(args.home, "session-readings.lock"), "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("another reading is running; this one is skipped")
            return 0
    try:
        with open(state_path) as handle:
            state = json.load(handle)
    except (OSError, ValueError):
        state = {}
    if not isinstance(state, dict):
        state = {}
    now, cutoff, rows = datetime.datetime.now(datetime.timezone.utc), time.time() - args.hours * 3600, []
    for folder, _, names in os.walk(args.projects):
        for name in sorted(names):
            path = os.path.join(folder, name)
            if not name.endswith(".jsonl"):
                continue
            session = name[:-6]
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", session):  # a stray file name is never saved as it is
                session = "name-" + hashlib.sha1(session.encode("utf-8", "replace")).hexdigest()[:12]
            try:
                info = os.lstat(path)  # a regular file only: no FIFO, device or symlink, and nothing huge
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES or info.st_mtime < cutoff:
                    continue
                total, model, effort, context, turns, has_usage = scan(path)
                role = role_of(path)
            except OSError:
                continue
            before = state.get(session) if isinstance(state.get(session), dict) else {}
            if has_usage:
                last = before.get("total", 0) if isinstance(before.get("total"), int) else 0
                spent = total - last if total >= last else total  # a rewritten transcript starts again
                row = {"tokens": spent, "tokens_source": REPORT, "context": context, "context_source": REPORT if context is not None else "none",
                       "model": model or None, "model_source": REPORT if model else "none", "effort": effort or None,
                       "effort_source": REPORT if effort else "none"}
            else:
                row = {"tokens": None, "tokens_source": ESTIMATE, "context": None, "context_source": ESTIMATE,
                       "model": None, "model_source": "none", "effort": None, "effort_source": "none",
                       "turns": turns, "weekly_pct": args.weekly_pct, "weekly_reset": reset_of(args.weekly_reset)}
            row.update(first=not before, session=session, role=role, at=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
            rows.append(row)
            state[session] = {"total": total}
    for row in rows:
        print(json.dumps(row, sort_keys=True))
    if not args.dry_run and rows:
        os.makedirs(args.home, exist_ok=True)
        with open(state_path + ".tmp", "w") as handle:  # state first: a crash loses one reading, and never counts tokens twice
            json.dump(state, handle)
        os.replace(state_path + ".tmp", state_path)
        with open(out_path, "a") as handle:
            handle.writelines(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
