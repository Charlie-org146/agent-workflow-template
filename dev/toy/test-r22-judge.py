#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-delivery/scripts/start_answer.py skills/workflow-delivery/scripts/r22.py skills/workflow-delivery/scripts/start_rows.py
"""r22-start-answer (judge): while R22 is on a console record citing R22 answers a start review that has safety items, and only
then; with R22 off, or for any record that is not exactly the delegated R22 form, every refusal is today's text. R22 is on only
while the owner's own typed switch row is the last one (a start needs the exact who and words; any later row that mentions
overnight mode, or any torn line, ends it). The toy calls start_answer.judge directly with a stand-in goal object and its own temp
owner-words.tsv; it never touches a real owner-words.tsv, a flow file or the network."""
import json
import os
import sys
import tempfile

for name in ("GIT_DIR", "GIT_COMMON_DIR", "LOOP_OPERATION_SESSION", "LOOP_ROLE"):
    os.environ.pop(name, None)
here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, os.path.join(top, "skills", "workflow-delivery", "scripts"))
import start_answer  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


SLUG, REVIEW_AT, SWITCH_AT, RECORD_AT = "g1", "2099-01-01T00:00:01Z", "2099-01-01T00:00:10Z", "2099-01-01T00:00:20Z"
DELEGATED = "operation-top:delegated:TD5:DOC-2:r9"
ITEM = {"n": 1, "class": "security and sandbox settings", "action": "edit the loop config", "files": [".loop/config.json"],
        "recommend": "approve", "approvable": True, "by": "operation"}
SWITCH = "start overnight mode"


class Goal:
    """The three things judge asks of the goal object: the runs folder, another goal's state, and nothing else."""
    def __init__(self, folder, held=None):
        self.folder, self.held = folder, held or {}

    def state_dir(self):
        return os.path.join(self.folder, "loop", "runs")

    def load(self, slug):
        return self.held.get(slug, {})


def state(items=(ITEM,), at=REVIEW_AT):
    one = {"slug": SLUG, "done_sha": "abc", "goal": "x"}
    rows = [dict(i) for i in items]
    one["start_review"] = {"items": rows, "code": start_answer.code_of(one, rows), "at": at}
    return one


def today(code, why, rid):
    forms = " | ".join(start_answer.forms(SLUG, code, [ITEM]))
    return "REFUSED: %s: %s. The record was not used. The current code is %s; answer with one of: %s (ONE_REVIEW_ANSWER)" % (rid, why, code, forms)


FORM, DELEGATED_NO, RELAYED_NO = ("its words are not one of the answer forms", "a delegated record never answers a start review",
                                  "with safety items the answer is the owner's own words, not a relayed record")


def run(rows, record, items=(ITEM,), held=None, raw=None):
    """rows: [(who, words, time)] appended to a fresh owner-words.tsv in order; the LAST one is the record to judge (or `record`)."""
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "loop", "runs"))
        for other in (held or {}):
            open(os.path.join(tmp, "loop", "runs", other + ".json"), "w").write("{}")
        with open(os.path.join(tmp, "loop", "owner-words.tsv"), "w", encoding="utf-8") as handle:
            for n, (who, words, at) in enumerate(rows, 1):
                handle.write("o%d\t%s\t%s\t%s\task\n" % (n, at, who, json.dumps(words, ensure_ascii=False)))
            raw and handle.write(raw)
        if raw == "DIR":
            os.remove(os.path.join(tmp, "loop", "owner-words.tsv"))
            os.mkdir(os.path.join(tmp, "loop", "owner-words.tsv"))
        one = state(items)
        try:
            got = start_answer.judge(Goal(tmp, held), one, record)
            return "ok", got, one["start_review"]["code"]
        except SystemExit as stop:
            return "no", str(stop), one["start_review"]["code"]


def marked(code, tail="", verdict="approve"):
    return "%s start %s %s%s via R22" % (verdict, SLUG, code, tail)


def code0():
    return state()["start_review"]["code"]


C = code0()
START = ("operation", SWITCH, SWITCH_AT)
REC = lambda words=None, who=DELEGATED, at=RECORD_AT: (who, words if words is not None else marked(C), at)  # noqa: E731


def answers(rows, **kw):
    out = run(rows, "o%d" % len(rows), **kw)
    return out[0] == "ok" and out[1][0] == "approve", out


def refused_as_today(rows, why, text, **kw):
    out = run(rows, "o%d" % len(rows), **kw)
    return out[0] == "no" and out[1] == today(C, why, "o%d" % len(rows)), out[1][:140]


# --- R22 off: every refusal is today's, byte for byte
for label, rows in (("no switch row at all", [REC()]),
                    ("a switch row typed to the console (who operation-top)", [("operation-top", SWITCH, SWITCH_AT), REC()]),
                    ("a start switch from another session name", [("operation-other", SWITCH, SWITCH_AT), REC()]),
                    ("a start switch with a non-breaking space", [("operation", "start overnight mode", SWITCH_AT), REC()]),
                    ("a start switch with a trailing newline", [("operation", SWITCH + "\n", SWITCH_AT), REC()]),
                    ("a start switch that is a delegated row", [(DELEGATED, SWITCH, SWITCH_AT), REC()]),
                    ("an end switch typed after the start", [START, ("operation", "end overnight mode", "2099-01-01T00:00:12Z"), REC()]),
                    ("a relayed end typed after the start", [START, ("operation-top", "end overnight mode", "2099-01-01T00:00:12Z"), REC()]),
                    ("a delegated end typed after the start", [START, (DELEGATED, "please end overnight mode", "2099-01-01T00:00:12Z"), REC()]),
                    ("an owner row that only mentions overnight mode after the start", [START, ("operation", "is overnight mode on?", "2099-01-01T00:00:12Z"), REC()])):
    ok, said = refused_as_today(rows, FORM, "", )
    check(ok, "R22 off (%s): the marked record is refused as today, as not an answer form (%s)" % (label, said[:60]))
ok, said = refused_as_today([("operation", "end overnight mode", SWITCH_AT), REC()], FORM, "")
check(ok, "R22 off (an end row and no start): refused as today (%s)" % said[:60])
out = run([START, ("operation", "start overnight mode", "2099-01-01T00:00:11Z"), REC()], "o3")
check(out[0] == "ok", "a second start row keeps R22 on (the last switch is a start)")
out = run([START, REC()], "o2", raw="o9\tbroken line about overnight mode\n")
check(out[0] == "no", "a torn line that mentions overnight mode, after the start, ends R22 (fail closed)")
out = run([START], "o2", raw="DIR")
check(out[0] == "no", "an unreadable owner-words file is off and refuses")
ok, said = refused_as_today([START, REC(words="approve start %s %s" % (SLUG, C))], DELEGATED_NO, "")
check(ok, "R22 on: a delegated record WITHOUT the marker is refused as today (%s)" % said[:60])
ok, said = refused_as_today([START, ("operation-top", "approve start %s %s" % (SLUG, C), RECORD_AT)], RELAYED_NO, "")
check(ok, "R22 on: a relayed --from top record with safety items is refused as today (%s)" % said[:60])
out = run([START, ("operation-top", marked(C), RECORD_AT)], "o2")
check(out[0] == "no", "R22 on: a relayed record carrying the marker never answers")

# --- R22 on: the delegated marked record answers
yes, out = answers([START, REC()])
check(yes, "R22 on (the owner's own start switch): a delegated record 'approve start SLUG CODE via R22' answers (%s)" % (str(out[1])[:80] if out[0] == "no" else "ok"))
yes, out = answers([START, REC(words=marked(C, " except 1"))])
check(yes and out[1][1] == [1], "R22 on: the 'except N' tail of an approve works as today (%s)" % (str(out[1])[:60],))
check(answers([("operation", " start overnight mode.", SWITCH_AT), REC()])[0], "R22 on: spaces and one trailing full stop around the start words are fine")
check(answers([START, ("operation", "Anything else the owner typed", "2099-01-01T00:00:12Z"), REC()])[0], "R22 on: other owner rows between the start and the record do not end it")
yes, out = answers([START, REC()])
original = out[1][2] if out[0] == "ok" else ""
check("via R22" in str(original), "the answer keeps the original words with the marker (%s)" % str(original)[:60])

# --- R22 on but the record is not exactly right: refused, naming R22
for label, rows, kw in (
        ("earlier than the start switch", [START, REC(at="2099-01-01T00:00:05Z")], {}),
        ("in the same second as the start switch", [START, REC(at=SWITCH_AT)], {}),
        ("earlier than the review message", [("operation", SWITCH, "2098-12-31T00:00:00Z"), REC(at="2098-12-31T00:00:01Z")], {}),
        ("a review with no safety items", [START, REC()], {"items": ()}),
        ("a reject", [START, REC(words=marked(C, "", "reject"))], {}),
        ("a reject with an except list", [START, REC(words=marked(C, " except 1", "reject"))], {}),
        ("the marker twice", [START, REC(words=marked(C) + " via R22")], {}),
        ("the marker in another case", [START, REC(words="approve start %s %s VIA r22" % (SLUG, C))], {}),
        ("two spaces before the marker", [START, REC(words="approve start %s %s  via R22" % (SLUG, C))], {}),
        ("a form feed before the words", [START, REC(words="\f" + marked(C))], {}),
        ("a leading space", [START, REC(words=" " + marked(C))], {}),
        ("a delegated who with a non-ASCII digit", [START, REC(who="operation-top:delegated:TD٥:DOC-2:r9")], {}),
        ("a who that only looks delegated", [START, REC(who="operation-top:delegated:TD5:DOC-2:r9:x")], {}),
        ("the wrong code", [START, REC(words=marked("000000"))], {}),
        ("another goal's name", [START, REC(words="approve start other %s via R22" % C)], {}),
        ("a record another goal already used", [START, REC()], {"held": {"other": {"start_answer": {"record": "o2"}}}})):
    out = run(rows, "o%d" % len(rows), **kw)
    check(out[0] == "no", "R22 on, but %s: refused (%s)" % (label, out[1][:80] if out[0] == "no" else "ACCEPTED"))
out = run([REC(), START], "o1")
check(out[0] == "no", "R22 on, but the record's row comes before the start row though its time is later: refused")
for label, words in (("a vertical tab", marked(C) + ""), ):
    pass
out = run([START, ("operation", "x", "2099-01-01T00:00:12Z")], "o2", raw='o3\t%s\t%s\t"approve\\u0020start %s %s via R22"\task\n' % (RECORD_AT, DELEGATED, SLUG, C))
check(out[0] == "no", "R22 on, but the raw row is not in the canonical JSON form (a \\u escape inside the words): refused")
for label, words in (("a vertical tab", marked(C).replace("approve", "approve\x0b", 1)), ("U+0085", marked(C) + "\u0085")):
    check(run([START, REC(words=words)], "o2")[0] == "no", "R22 on, but %s in the words: refused" % label)
for label, end in (("end overnightmode", "end overnightmode"), ("end overnight-mode", "end overnight-mode"), ("a zero-width space", "end over\u200bnight mode")):
    check(run([START, ("operation", end, "2099-01-01T00:00:12Z"), REC()], "o3")[0] == "no", "an end typed as '%s' ends R22" % label)
out = run([START, REC(at="2099-01-01T00:00:05Z")], "o2")
check(out[0] == "no" and "R22 is on but" in out[1] and "(ONE_REVIEW_ANSWER)" in out[1], "an R22 refusal says 'R22 is on but ...' and keeps today's ending (%s)" % out[1][:110])

# --- the start_answer module still has what its callers use
check(callable(getattr(start_answer, "owner_row", None)), "start_answer.owner_row is still there for task_start.py")
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
