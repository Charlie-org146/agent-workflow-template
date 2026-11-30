#!/usr/bin/env python3
# windows: ok
"""session_reading.py: the 15-minute per-session token reading (task 24, BDGT-3, BDGT-4). A plain script: it starts no model call
and uses no network. It reads only numbers and names from each session's own transcript (usage fields, model, effort); no
transcript text is kept or printed. Per session it appends one JSON line: model, effort, context size, tokens since the last
reading, role, and a source for each figure ("report" from the transcript's usage lines, "estimate" otherwise).
  A subagent's own transcript is a row of kind "subagent" naming its parent; sum it apart from the parent's row.
  session_reading.py [--projects DIR] [--home DIR] [--hours N] [--weekly-pct X] [--weekly-reset ISO] [--dry-run]"""
import argparse
import datetime
import hashlib
import json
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


def private(path, flags):
    """Open a file for writing with mode 0600, also when it already existed with a looser one."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | flags, 0o600)
    if hasattr(os, "fchmod"):  # not on Windows before Python 3.13
        os.fchmod(fd, 0o600)
    return fd


def safe_name(text):
    """A file or folder name is saved only as a short plain word, else as a hash of it."""
    return text if re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", text) else "name-" + hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:12]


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
    """A usage figure: a whole number from zero to 10^15, else zero (never a boolean, a negative or an absurd number)."""
    return value if type(value) is int and 0 <= value <= 10 ** 15 else 0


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
        # a subagent line or a synthetic error line adds to the tokens, but is not this session's context, model or effort
        if side or message.get("model") == "<synthetic>":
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
    if args.weekly_pct is not None and not 0 <= args.weekly_pct <= 100:  # also false for nan
        args.weekly_pct = None
    if not 0 < args.hours < 1e6:  # also false for nan
        args.hours = 24.0
    state_path = os.path.join(args.home, "session-readings.state.json")
    out_path = os.path.join(args.home, "session-readings.jsonl")
    if not args.dry_run:
        os.makedirs(args.home, mode=0o700, exist_ok=True)
        if os.name == "posix":
            os.chmod(args.home, 0o700)
    lock = None
    if fcntl and not args.dry_run:
        lock = open(private(os.path.join(args.home, "session-readings.lock"), 0), "w")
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
            rel = os.path.relpath(folder, args.projects).split(os.sep)
            kind, parent = ("subagent", rel[-2]) if len(rel) >= 3 and rel[-1] == "subagents" else ("session", None)
            session = safe_name(session)  # before the state key: no raw file name reaches the state file
            slot = hashlib.sha1(folder.encode("utf-8", "replace")).hexdigest()[:8] + ":" + session  # one state entry per file
            try:
                info = os.lstat(path)  # a regular file only: no FIFO, device or symlink, and nothing huge
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES or info.st_mtime < cutoff:
                    continue
                total, model, effort, context, turns, has_usage = scan(path)
                role = role_of(path)
            except OSError:
                continue
            before = state.get(slot) if isinstance(state.get(slot), dict) else {}
            if has_usage:
                last = before.get("total", 0) if isinstance(before.get("total"), int) else 0
                spent = total - last if total >= last else total  # a rewritten transcript starts again
                row = {"tokens": spent, "tokens_source": REPORT, "context": context, "context_source": REPORT if context is not None else "none",
                       "model": model or None, "model_source": REPORT if model else "none", "effort": effort or None,
                       "effort_source": REPORT if effort else "none"}
            else:
                row = {"tokens": None, "tokens_source": ESTIMATE, "context": None, "context_source": ESTIMATE,
                       "model": None, "model_source": "none", "effort": None, "effort_source": "none",
                       "turns": turns, "weekly_pct": args.weekly_pct, "weekly_reset": reset_of(args.weekly_reset),
                       "weekly_source": "caller", "weekly_scope": "account"}  # the account's figure, typed in by the caller: never sum it across rows
            row.update(first=not before, kind=kind, parent=parent and safe_name(parent), session=session, role=role, at=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
            rows.append(row)
            state[slot] = {"total": total}
    for row in rows:
        print(json.dumps(row, sort_keys=True))
    if not args.dry_run and rows:
        with open(private(state_path + ".tmp", os.O_TRUNC), "w") as handle:  # state first: a crash loses one reading, and never counts tokens twice
            json.dump(state, handle)
        os.replace(state_path + ".tmp", state_path)
        with open(private(out_path, os.O_APPEND), "a") as handle:
            handle.writelines(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
