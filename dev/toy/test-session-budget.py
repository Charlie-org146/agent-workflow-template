#!/usr/bin/env python3
"""Toy for task 24 goal 2: session context lines, hourly flags, the weekly pace and the spec texts (BDGT-1, -3, -6, -7, COST-4).
Own HOME in a temp folder, no network, no model call."""
import datetime
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "skills", "workflow-monitoring", "scripts"))
outer = tempfile.mkdtemp()
home = os.path.join(outer, "home")
os.makedirs(home)
os.environ["HOME"] = home
os.environ["USERPROFILE"] = home
os.environ["LOOP_HOME"] = home
import session_budget as sb  # noqa: E402

UTC = datetime.timezone.utc
NOW = datetime.datetime(2026, 11, 29, 12, 0, 0, tzinfo=UTC)
bad = []


def check(ok, what):
    print(("PASS: " if ok else "FAIL: ") + what)
    ok or bad.append(what)


def at(minutes):
    return (NOW - datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


def report(session, role, minutes, context, tokens):
    return {"session": session, "role": role, "at": at(minutes), "model": "m", "model_source": "report", "effort": None, "effort_source": "none",
            "context": context, "context_source": "report", "tokens": tokens, "tokens_source": "report"}


def estimate(session, role, minutes):
    return {"session": session, "role": role, "at": at(minutes), "model": None, "model_source": "none", "effort": None, "effort_source": "none",
            "context": None, "context_source": "estimate", "tokens": None, "tokens_source": "estimate", "turns": 4, "weekly_pct": 40.0}


def write(rows):
    with open(os.path.join(home, "session-readings.jsonl"), "w") as handle:
        handle.write("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


# (a) a governor past 500k, a worker at 590k and 610k
write([report("gov-aaaaaaaa", "governor", 30, 400000, 1000), report("gov-aaaaaaaa", "governor", 15, 510000, 1000),
       report("wrk-bbbbbbbb", "worker", 30, 500000, 1000), report("wrk-bbbbbbbb", "worker", 15, 590000, 1000)])
out = sb.lines(at=NOW, home=home)
check(any("gov-aaaa" in l and "snapshot and compact" in l for l in out), "a governor at 510k of context is told to snapshot and compact")
check(not any("wrk-bbbb" in l for l in out), "a worker at 590k is not")
check(os.path.exists(os.path.join(home, "session-snapshots", "gov-aaaaaaaa.json")), "the snapshot of the governor is written by the tool")
check(not os.path.exists(os.path.join(home, "session-snapshots", "wrk-bbbbbbbb.json")), "no snapshot for the worker at 590k")
check(any("gov-aaaa" in l and "snapshot and compact" in l for l in sb.board_view(NOW, home)), "the board view says it too")
import checkin  # noqa: E402
check(any("snapshot and compact" in l for l in checkin.import_sessions(NOW)), "the check-in says it too")
write([report("wrk-bbbbbbbb", "worker", 15, 610000, 1000)])
check(any("snapshot and compact" in l for l in sb.lines(at=NOW, home=home, snapshot=False)), "a worker at 610k is told too")

# (b) 2x usual per hour: flagged with both figures, nothing stops it; a first reading is never flagged
write([report("gov-aaaaaaaa", "governor", 40, 1000, 900000), report("gov-aaaaaaaa", "governor", 20, 1000, 500000), report("gov-aaaaaaaa", "governor", 5, 1000, 500000)])
flags = sb.hourly_flags(sb.readings(home), NOW, {"governor": 400000})
check(len(flags) == 1 and "1000k/h" in flags[0] and "800k/h" in flags[0] and "usual 400k/h" in flags[0] and "goes on" in flags[0], "past 2x usual is flagged with both figures and goes on: %s" % flags)
write([report("gov-aaaaaaaa", "governor", 5, 1000, 9000000)])
check(sb.hourly_flags(sb.readings(home), NOW, {"governor": 400000}) == [], "a first reading is never flagged")
write([report("gov-aaaaaaaa", "governor", 20, 1000, 1), report("gov-aaaaaaaa", "governor", 5, 1000, 100000)])
check(sb.hourly_flags(sb.readings(home), NOW, {"governor": 400000}) == [], "under 2x usual is not flagged")
check(sb.hourly_flags(sb.readings(home), NOW, {}) == [] and sb.usual(sb.readings(home), "governor") is None, "too few readings and no ceiling: no usual, no flag")

# (c) the weekly pace: ahead names the top 3 with the source, not ahead says nothing; an estimate shows ~x% of weekly, its share of the account's weekly % delta, and names its weight (turns x context from a report row, else turns); no figure only with no turns
rows = [report("s%d-xxxxxx" % i, "worker", 90 - i, 1000, 0) for i in range(4)] + [report("s%d-xxxxxx" % i, "worker", 30, 1000, (i + 1) * 100000) for i in range(4)] + [estimate("est-yyyyyy", "governor", 10)]
reset = NOW + datetime.timedelta(days=3)
ahead = sb.weekly_pace(70.0, reset, rows, NOW)
check(len(ahead) == 4 and "top 3" in ahead[0] and "(report)" in ahead[1] and "s3-xxxxx" in ahead[1], "ahead of pace: the top 3 by spend with their source: %s" % ahead)
check(sb.weekly_pace(30.0, reset, rows, NOW) == [], "not ahead of pace: no line")
def has(lines, who, text):
    return any(who in l and text in l for l in lines)


X, T = "(estimate, by turns \u00d7 context)", "(estimate, by turns)"
est = sb.weekly_pace(70.0, reset, [estimate("est-yyyyyy", "governor", 10)], NOW)
check(has(est, "est-yyy", "~40%% of weekly %s" % T), "a lone estimate with turns shows the whole delta, named by turns: %s" % est)
ea = [report("est-aaaaaa", "governor", 30, 100000, 0), dict(estimate("est-aaaaaa", "governor", 10), turns=2)]
eb = [report("est-bbbbbb", "governor", 30, 300000, 0), dict(estimate("est-bbbbbb", "governor", 10), turns=2)]
est = sb.weekly_pace(70.0, reset, ea + eb, NOW)
check(has(est, "est-aaa", "~10%% of weekly %s" % X) and has(est, "est-bbb", "~30%% of weekly %s" % X), "context from a report row: the 40%% delta splits 1:3 by turns x context: %s" % est)
ec, ed = dict(estimate("est-cccccc", "worker", 10), turns=1), dict(estimate("est-dddddd", "worker", 10), turns=3)
est = sb.weekly_pace(70.0, reset, [ec, ed], NOW)
check(has(est, "est-ccc", "~10%% of weekly %s" % T) and has(est, "est-ddd", "~30%% of weekly %s" % T), "no report context: the delta splits 1:3 by turns: %s" % est)
est = sb.weekly_pace(70.0, reset, ea + [ec], NOW)
check(has(est, "est-aaa", "~27%% of weekly %s" % T) and has(est, "est-ccc", "~13%% of weekly %s" % T), "mixed: any session without context puts all by turns (2 and 1 turns split the 40%% delta 27 and 13): %s" % est)
est = sb.weekly_pace(70.0, reset, [dict(estimate("est-nnnnnn", "worker", 10), turns=None)], NOW)
check(has(est, "est-nnn", "estimate, no figure") and not any("%" in l and "of weekly" in l for l in est[1:]), "no turns: estimate, no figure")
write(ea + eb)
check(has(sb.board_view(NOW, home), "est-aaa", "~10%% of weekly %s" % X), "the board shows the estimate with its weight named")
write([dict(estimate("est-nnnnnn", "worker", 10), turns=None)])
check(has(sb.board_view(NOW, home), "est-nnn", "estimate, no figure"), "the board marks a session with no turns: no figure")

# weekly source: weekly_pct and weekly_reset on an estimate row; no reset says so
row = estimate("est-yyyyyy", "governor", 10)
write([dict(row, weekly_pct=80.0, weekly_reset=(NOW + datetime.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ"))])
check(any("ahead of the" in l for l in sb.lines(at=NOW, home=home, snapshot=False)), "the weekly pace is read from the reading's weekly_pct and weekly_reset")
write([dict(row, weekly_pct=80.0, weekly_reset=None)])
check(any("pace unknown: no reset given" in l for l in sb.lines(at=NOW, home=home, snapshot=False)), "no reset given: pace unknown, no reset given")
write([report("gov-aaaaaaaa", "governor", 20, 1000, 9000000), dict(report("gov-aaaaaaaa", "governor", 5, 1000, 9000000), first=True)])
check(sb.hourly_flags(sb.readings(home), NOW, {"governor": 400000}) == [], "a reading marked first is never flagged")

# hostile readings: never fail, never write outside the snapshot folder, never flag a gone session
write([report("../../evil", "governor", 5, 900000, 1), dict(report("x", "governor", 5, 1, 1), session=["l"]), report("ok-session", "governor", 5, 900000, 1),
       dict(estimate("e-1", "governor", 5), weekly_pct=float("nan")), dict(estimate("e-2", "governor", 5), weekly_pct=90.0, weekly_reset="2026-12-01T00:00:00"),
       report("old-session", "governor", 600, 900000, 1)])
out = sb.lines(at=NOW, home=home)
check(any("ok-sess" in l for l in out) and not any("evil" in l or "old-ses" in l for l in out), "a bad session name and a gone session are never flagged")
check(not os.path.exists(os.path.join(outer, "evil.json")), "a session name cannot write outside the snapshot folder")
check(any("ahead of the" in l or "pace unknown" in l for l in out), "a naive reset time is read as UTC and nothing raises")

# a subagent's tokens count once, under its parent; it is never a session of its own
sub = dict(report("sub-zzzzzzzz", "worker", 20, 1000, 500000), kind="subagent", parent="gov-aaaaaaaa", first=False)
write([dict(report("gov-aaaaaaaa", "governor", 40, 1000, 1), first=True), report("gov-aaaaaaaa", "governor", 20, 1000, 300000), sub, dict(sub, first=True, tokens=9000000)])
rate = sb.hourly(sb.readings(home), NOW)
check(list(rate) == ["gov-aaaaaaaa"] and rate["gov-aaaaaaaa"][1] == 800000, "a subagent's tokens add to its parent once and its first reading is left out: %s" % rate)
check(not any("sub-zzzz" in l for l in sb.board_view(NOW, home) + sb.weekly_pace(99.0, NOW + datetime.timedelta(days=1), sb.readings(home), NOW)), "a subagent is never listed as a session of its own")

# (c2) the reader's three findings (TD3270): a subagent row last, a report session with no tokens this week, rounding
par = dict(estimate("est-pppppp", "governor", 10), turns=2)
sub = dict(report("sub-xxxxxx", "worker", 5, None, 500), kind="subagent", parent="est-pppppp", first=False)
write([par, sub])
check(has(sb.board_view(NOW, home), "est-ppp", "~40% of weekly (estimate, by turns)"), "a session whose last row is a subagent's keeps its figure on the board")
quiet = sb.weekly_pace(70.0, reset, [report("rep-qqqqqq", "worker", 30, 1000, 0)], NOW)
check(has(quiet, "rep-qqq", "(report)") and not any("rep-qqq" in l and "estimate" in l for l in quiet), "a session whose newest row is a report is never labelled an estimate")
half = [dict(estimate("est-rrrrrr", "worker", 10), turns=1, weekly_pct=3.0), dict(estimate("est-ssssss", "worker", 10), turns=1, weekly_pct=3.0)]
shown = [int(m.group(1)) for l in sb.weekly_pace(70.0, reset, half, NOW) for m in [re.search(r"~(\d+)% of weekly", l)] if m]
check(len(shown) == 2 and sum(shown) <= 3 and sorted(shown) == [1, 2], "shares never add to more than the delta (largest remainder): %s" % shown)

only = dict(estimate("sub-only-p", "worker", 10), sub=True)
try:
    sb.weekly_pace(99.0, reset, [only], NOW)
    ok = True
except Exception as error:  # noqa: BLE001
    ok = False
check(ok, "a session with only subagent rows doesn't stop weekly_pace")

# (d) the spec pages carry the page's text, plain
page = open(os.path.join(ROOT, ".loop", "task-pages", "task-24.md")).read()
want = {k: re.search(r'^- %s \(.*?\): "(.*)"$' % k, page, re.M).group(1).replace("**", "") for k in ("BDGT-1", "BDGT-3", "BDGT-6", "BDGT-7", "COST-4")}
for k, text in want.items():
    spec = open(os.path.join(ROOT, "docs", "wiki", "spec-%s.md" % k.split("-")[0])).read()
    check(("**%s**" % k) in spec and re.search(r"^- \*\*%s\*\* \([^)]*\) %s$" % (k, re.escape(text)), spec, re.M) is not None, "%s on its spec page equals the page's text" % k)

# (e) a script: no model client and no network in the module
src = open(os.path.join(ROOT, "skills", "workflow-monitoring", "scripts", "session_budget.py")).read()
check(not re.search(r"anthropic|openai|urllib|requests|socket|subprocess", src), "session_budget.py starts no model call and uses no network")
sys.exit(1 if bad else 0)
