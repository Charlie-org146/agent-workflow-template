#!/usr/bin/env python3
"""Session token budgets (task 24, BDGT-1, -3, -6, -7, COST-4): context lines, hourly flags and the weekly pace, read from goal 1's
readings. A script only; it starts no model call (BDGT-4).

usage: session_budget.py [--home DIR]     print the check-in lines

Input: <home>/session-readings.jsonl (default ~/.workflow-loop), one JSON line per session per reading. A report row has numbers
(context, tokens); an estimate row has none: it shows its ~share of the weekly %, or no figure with no turns. A session's first reading counts its whole history: never flagged."""
import argparse
import datetime
import json
import math
import os
import re
import statistics
import sys

CONTEXT = {"governor": 500000, "worker": 600000}  # BDGT-6: past it, snapshot and compact
FACTOR = 2  # BDGT-1: twice the role's usual
MIN_RUNS = 5  # fewer hourly figures than this and the usual is the ceiling
WEEK = 7 * 86400
FRESH = 2 * 3600  # a session whose last reading is older is gone: never flagged
NAME = re.compile(r"[\w.-]{1,80}")


def home_of(home=None):
    return home or os.environ.get("LOOP_HOME") or os.path.expanduser("~/.workflow-loop")


def stamp(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def readings(home=None):
    rows = []
    try:
        for line in open(os.path.join(home_of(home), "session-readings.jsonl"), encoding="utf-8"):
            try:
                row = json.loads(line)
                stamp(row["at"])
                if not isinstance(row["session"], str) or not NAME.fullmatch(row["session"]) or row["session"].startswith("."):
                    continue
                pct = row.get("weekly_pct")
                if pct is not None and not (isinstance(pct, (int, float)) and math.isfinite(pct)):
                    row.pop("weekly_pct")
                rows.append(row)
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    except OSError:
        pass
    return fold(sorted(rows, key=lambda r: r["at"]))


def fold(rows):
    """A subagent reading is its own row (kind, parent). Its tokens count once, under its parent: it is never a session of its own
    (no context line, no top-3 entry), and its first reading (its whole history) is left out."""
    out = []
    for row in rows:
        if row.get("kind") == "subagent":
            if row.get("first") or not isinstance(row.get("parent"), str) or not NAME.fullmatch(row["parent"]):
                continue
            row = dict(row, session=row["parent"], sub=True, context=None, context_source="none", kind="session")
        out.append(row)
    return out


def by_session(rows):
    found = {}
    for row in rows:
        found.setdefault(row["session"], []).append(row)
    return found


def later(mine):
    """A session's readings after its first: the first counts the whole history (the `first` field, else its position)."""
    return [r for i, r in enumerate(mine) if r.get("sub") or (i and not r.get("first"))]


def k(n):
    return "%dk" % round(n / 1000)


def short(session):
    return str(session)[:8]


def context_line(row):
    """The line for a session past its context line, else None."""
    cap = CONTEXT.get(row.get("role"), CONTEXT["worker"])
    if row.get("context_source") != "report" or not isinstance(row.get("context"), int) or row["context"] <= cap:
        return None
    return "%s (%s) at %s context, past %s: snapshot and compact" % (short(row["session"]), row.get("role"), k(row["context"]), k(cap))


def write_snapshot(home, row):
    """The tool writes the session's snapshot: its last reading, in <home>/session-snapshots/."""
    folder = os.path.join(home_of(home), "session-snapshots")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "%s.json" % row["session"])
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(row, handle, sort_keys=True, indent=1)
    return path


def hourly(rows, at):
    """Tokens per hour for each session over its last hour of report rows, its first reading left out."""
    out = {}
    for session, mine in by_session(rows).items():
        got = [r for r in later(mine) if r.get("tokens_source") == "report" and isinstance(r.get("tokens"), int)
               and 0 <= (at - stamp(r["at"])).total_seconds() < 3600]
        if got:
            out[session] = (mine[0].get("role"), sum(r["tokens"] for r in got))
    return out


def usual(rows, role, ceiling=None):
    """The role's measured usual tokens per hour: the median of whole-hour totals; too few runs and it is the ceiling (or None)."""
    figures = []
    for session, mine in by_session(rows).items():
        if mine[0].get("role") != role:
            continue
        buckets = {}
        for r in later(mine):
            if r.get("tokens_source") == "report" and isinstance(r.get("tokens"), int):
                buckets[r["at"][:13]] = buckets.get(r["at"][:13], 0) + r["tokens"]
        figures += list(buckets.values())
    return statistics.median(figures) if len(figures) >= MIN_RUNS else ceiling


def hourly_flags(rows, at, ceilings=None):
    out = []
    for session, (role, rate) in sorted(hourly(rows, at).items()):
        base = usual(rows, role, (ceilings or {}).get(role))
        if base and rate > FACTOR * base:
            out.append("%s (%s) %s/h, limit %s/h (2x usual %s/h): flagged, goes on" % (short(session), role, k(rate), k(FACTOR * base), k(base)))
    return out


def estimate_shares(rows):
    """{session: (percent, weight name) or None} for sessions whose newest reading is an estimate (task 24 page: "the account's weekly %
    delta, split by each session's turn count times its context size and marked as an estimate"). The delta is the newest non-report
    row's weekly_pct (the account's rise since the last reading, one value, never summed). Context comes from the session's last report
    row. Weight is turns x context when every session with turns has a context, else turns alone for all of them. No turns: None."""
    own = {s: [r for r in m if not r.get("sub")] for s, m in by_session(rows).items()}
    mine = {s: m for s, m in own.items() if m and m[-1].get("tokens_source") != "report"}
    ctx = {s: next((r["context"] for r in reversed(m) if r.get("context_source") == "report" and isinstance(r.get("context"), int) and r["context"] > 0), None) for s, m in mine.items()}
    turns = {s: m[-1].get("turns") for s, m in mine.items() if isinstance(m[-1].get("turns"), int) and m[-1]["turns"] > 0}
    both = bool(turns) and all(ctx[s] for s in turns)
    weight = {s: n * ctx[s] if both else n for s, n in turns.items()}
    pct = next((r["weekly_pct"] for r in reversed(rows) if isinstance(r.get("weekly_pct"), (int, float)) and r.get("tokens_source") != "report"), None)
    out = {s: None for s in mine}
    if pct is not None and weight:
        raw = {s: pct * w / sum(weight.values()) for s, w in weight.items()}
        part = {s: int(v) for s, v in raw.items()}  # whole percents that never add to more than the delta: largest remainder
        for s in sorted(raw, key=lambda s: (part[s] - raw[s], s))[:max(0, int(pct) - sum(part.values()))]:
            part[s] += 1
        out.update({s: (part[s], "by turns \u00d7 context" if both else "by turns") for s in raw})
    return out


def figure(found):
    return "estimate, no figure" if found is None else "~%d%% of weekly (estimate, %s)" % (found[0], found[1])


def weekly_pace(pct, reset, rows, at):
    """Lines when the weekly % is ahead of the pace that reaches 100% at the reset, else []. pct and reset come from the caller (stub until wired)."""
    if pct is None:
        return []
    if reset is False:
        return ["weekly use %d%%: pace unknown: no reset given" % round(pct)]
    if reset is None:
        return []
    left = (reset - at).total_seconds()
    pace = 100.0 * (1 - left / WEEK)
    if left <= 0 or pct <= pace:
        return []
    spend, share = {}, estimate_shares(rows)
    for session, mine in by_session(rows).items():
        own = [r for r in mine if not r.get("sub")]
        if not own:  # only subagent rows: no session of its own, no line (as in _board_view)
            continue
        got = [r["tokens"] for r in later(mine) if r.get("tokens_source") == "report" and isinstance(r.get("tokens"), int)
               and (at - stamp(r["at"])).total_seconds() < WEEK]
        spend[session] = (sum(got), "report") if got or own[-1].get("tokens_source") == "report" else (0, "estimate")
    top = sorted(spend.items(), key=lambda kv: (-kv[1][0], kv[0]))[:3]
    return ["weekly use %d%% is ahead of the %d%% pace for reset %s; top 3 by spend:" % (round(pct), round(pace), reset.strftime("%m-%d %H:%M"))] + [
        "  %s %s" % (short(s), figure(share.get(s)) if src == "estimate" else "%s (report)" % k(n)) for s, (n, src) in top]


def latest_weekly(rows):
    """(pct, reset) from the newest reading that carries weekly_pct and weekly_reset (an ISO time), else (None, None); a pct with no reset is (pct, False)."""
    for row in reversed(rows):
        if isinstance(row.get("weekly_pct"), (int, float)):
            try:
                reset = datetime.datetime.fromisoformat(str(row["weekly_reset"]).replace("Z", "+00:00"))
                return row["weekly_pct"], reset if reset.tzinfo else reset.replace(tzinfo=datetime.timezone.utc)
            except (KeyError, ValueError):
                return row["weekly_pct"], False
    return None, None


def lines(*args, **kwargs):
    """The Sessions block of the check-in; a bad reading or an unwritable folder gives [] and never fails a check-in."""
    try:
        return _lines(*args, **kwargs)
    except Exception:  # noqa: BLE001
        return []


def _lines(root=None, at=None, home=None, weekly=None, ceilings=None, snapshot=True):
    """The Sessions block of the check-in (and the board): [] when there are no readings."""
    at = at or datetime.datetime.now(datetime.timezone.utc)
    rows = readings(home)
    if not rows:
        return []
    out, last = [], {s: [r for r in m if not r.get("sub")][-1] for s, m in by_session(rows).items() if any(not r.get("sub") for r in m)}
    for session, row in sorted(last.items()):
        if (at - stamp(row["at"])).total_seconds() > FRESH:
            continue
        line = context_line(row)
        if line:
            out.append(line)
            if snapshot:
                try:
                    write_snapshot(home, row)
                except OSError:
                    pass
    out += hourly_flags(rows, at, ceilings)
    out += weekly_pace(*(weekly or latest_weekly(rows)), rows, at)
    return ["", "Sessions"] + out if out else []


def board_view(at=None, home=None, ceilings=None):
    try:
        return _board_view(at, home, ceilings)
    except Exception:  # noqa: BLE001
        return []


def _board_view(at=None, home=None, ceilings=None):
    """The board's Sessions view (COST-4): each session's context and tokens per hour against its budget; estimate rows show ~x% of weekly, or no figure."""
    at = at or datetime.datetime.now(datetime.timezone.utc)
    rows = readings(home)
    if not rows:
        return []
    rate, out, share = hourly(rows, at), ["Sessions"], estimate_shares(rows)
    for session, mine in sorted(by_session(rows).items()):
        if all(r.get("sub") for r in mine):
            continue
        row, role = [r for r in mine if not r.get("sub")][-1], mine[0].get("role")
        if row.get("tokens_source") != "report" and row.get("context_source") != "report":
            out.append("  %s (%s): %s" % (short(session), role, figure(share.get(session))))
            continue
        base = usual(rows, role, (ceilings or {}).get(role))
        spent = "%s/h" % k(rate[session][1]) if session in rate else "no hourly figure yet"
        budget = " of %s/h" % k(FACTOR * base) if base and session in rate else ""
        flag = context_line(row) or ""
        out.append("  %s (%s): context %s, %s%s%s" % (short(session), role, k(row["context"]) if isinstance(row.get("context"), int) else "none", spent, budget, "; " + flag.split(": ", 1)[1] if flag else ""))
    out += ["  " + line for line in hourly_flags(rows, at, ceilings)]
    return out + [""]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--home", default=None)
    print("\n".join(lines(home=parser.parse_args().home)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
