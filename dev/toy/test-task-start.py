#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/task_record.py skills/workflow-delivery/scripts/task_start.py skills/workflow-regression/scripts/levels_gate.py
"""DLF-1.3 at a task's start: a task file's pages and the ledger rows that approve them open a goal's start only when every
check holds. Throwaway git repo, a fixture ledger of made-up rows, its own home; the real ledger is never read. No network."""
import hashlib
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
import task_record as tr  # noqa: E402
import task_start as ts  # noqa: E402

home = tempfile.mkdtemp()
os.environ.update(HOME=home, USERPROFILE=home, GIT_CONFIG_NOSYSTEM="1")
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    ok or failed.append(text)


def make(name):
    top = os.path.join(home, name)
    os.makedirs(os.path.join(top, ".loop", "tasks", "pages"))
    subprocess.run(["git", "init", "-q", top], check=True)
    return top


def ledger(top, rows):
    with open(os.path.join(top, ".git", "loop", "owner-words.tsv") if os.path.isdir(os.path.join(top, ".git", "loop")) else mk(top), "w") as out:
        for rid, ids in rows:
            out.write("\t".join([rid, "2026-11-27T00:00:00Z", "operation", '"fixture words"', ids]) + "\n")


def mk(top):
    os.makedirs(os.path.join(top, ".git", "loop"), exist_ok=True)
    return os.path.join(top, ".git", "loop", "owner-words.tsv")


PAGE = ("# a made-up task page\n\n- Safety item: money:src/pay/\n\n**1. First goal** (`zz-first`)\n\n1. Given a, then b.\n2. Given c, then d.\n\n"
        "**2. Second goal** (`zz-second`)\n\n1. Given e, then f.\n\n")
AMEND = "# a made-up amendment\n\n**Goal `zz-added`, done lines:**\n1. Given g, then h.\n\n**Goal `zz-first`, done lines:**\n1. Given changed.\n\n"


def outside(top, name):
    return os.path.join(home, "outside-" + os.path.basename(top), name + ".md")


def task(top, name="task-7", page=PAGE, amend=AMEND, rows=None, goals="zz-first, zz-second, zz-added", sha=None, asha=None):
    import json
    os.makedirs(os.path.dirname(outside(top, name)), exist_ok=True)
    open(outside(top, name), "wb").write(page.encode())
    open(outside(top, name + "-amend"), "wb").write(amend.encode())
    psha_, asha_ = hashlib.sha256(page.encode()).hexdigest(), hashlib.sha256(amend.encode()).hexdigest()
    psha, ashaa = sha or psha_, asha or asha_
    try:
        base_lines = tr.sections(page)
    except tr.Refused:  # a page with a repeated heading: the fixture's committed lines are the first section's
        base_lines = {"zz-first": ["1. Given a, then b.", "2. Given c, then d."], "zz-second": ["1. Given e, then f."]}
    lines = "".join("- Lines %s: %s\n" % (g, json.dumps(v)) for g, v in base_lines.items())
    lines += "".join("- Lines %s: %s\n" % (g, json.dumps(v)) for g, v in tr.sections(amend).items() if g == "zz-added")
    open(os.path.join(top, ".loop", "tasks", name + ".md"), "w").write(
        "# made-up task\n\n- Release: v0\n- Goals: %s\n- Page: %s page | %s | o1\n- Page: %s amendment | %s | o2 | adds: zz-added\n%s"
        % (goals, name, psha, name, ashaa, lines))
    ledger(top, rows if rows is not None else [("o1", "%s,sha256:%s" % (name, psha_[:12])), ("o2", "sha256:%s,zz-added,o9" % asha_[:12])])
    mk(top)
    open(os.path.join(top, ".git", "loop", "config.local.json"), "w").write(json.dumps({"task_page_copies": {psha_: outside(top, name), asha_: outside(top, name + "-amend")}}))


def why(top, slug, frozen):
    return tr.covers(top, slug, frozen)


# 1. done lines 1 and 6: a valid task opens, and only a goal its page lists
top = make("a")
task(top)
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "covered" and got[1] == "o1", "a goal the approved page lists, with its frozen lines equal, is covered by the page's record")
got = why(top, "zz-added", ["1. Given g, then h."])
check(got[0] == "covered" and got[1] == "o2", "a goal only the amendment adds is covered by the amendment's record")
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[1] == "o1", "an amendment never changes another goal's lines: zz-first keeps the base page's lines")
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then D."])
check(got[0] == "differs" and got[2] == ["1. Given a, then b.", "2. Given c, then d."], "frozen lines that differ by one letter are 'differs' with the page's lines (one question)")
check(why(top, "zz-first", ["1. Given a, then b. ", "2. Given c, then d."])[0] == "differs", "frozen lines are compared as goal.py keeps them (already stripped); a trailing space on the frozen side is a difference")
got = why(top, "zz-none", ["1. x"])
check(got[0] == "none" and "no task file lists" in got[1], "a goal on no task file is not covered: the typed start stays (done line 5)")
# two task files
open(os.path.join(top, ".loop", "tasks", "task-8.md"), "w").write("- Goals: zz-first\n")
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a goal on two task files is not covered")
os.remove(os.path.join(top, ".loop", "tasks", "task-8.md"))
check(why(top, "zz-pages", ["1. x"])[0] == "none", "a goal named only on a page is never read as a task file")

# 2. done line 6: tamper, name-only, slug-only, wrong-sha rows
top = make("b")
task(top)
p = outside(top, "task-7")
open(p, "wb").write(PAGE.encode().replace(b"\n", b"\r\n"))
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "none" and "does not match its recorded sha256" in got[1], "a CRLF copy of the page mismatches and opens nothing (never normalised)")
open(p, "wb").write(PAGE.replace("then b", "then B").encode())
check(why(top, "zz-first", ["1. Given a, then B.", "2. Given c, then d."])[0] == "none", "one changed byte in the page opens nothing")
top = make("c")
task(top, rows=[("o1", "task-7"), ("o2", "sha256:%s,zz-added" % hashlib.sha256(AMEND.encode()).hexdigest()[:12])])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a row that only names the task (no sha token) covers nothing")
top = make("d")
task(top, rows=[("o1", "zz-first,zz-second,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]), ("o2", "x")])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a row with the slugs and the sha but not the task token covers nothing")
top = make("e")
task(top, rows=[("o1", "task-7,sha256:%s" % ("0" * 12)), ("o2", "x")])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a row with the task token and another page's sha covers nothing")
top = make("f")
task(top, rows=[("o1", "task-77,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]), ("o2", "x")])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "task-77 never matches task-7 (exact tokens, no prefix)")
top = make("g")
task(top, rows=[("o9", "task-7,sha256:" + hashlib.sha256(PAGE.encode()).hexdigest()[:12])])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a record that isn't in the ledger opens nothing")

# isolation: one bad page removes only its own goals
top = make("j")
task(top, rows=[("o1", "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]), ("o2", "nothing")])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "covered" and why(top, "zz-added", ["1. Given g, then h."])[0] == "none",
      "a bad amendment row removes only the goal it adds; the base page's goals stay covered")
top = make("k")
task(top, rows=[("o1", "nothing"), ("o2", "sha256:%s,zz-added" % hashlib.sha256(AMEND.encode()).hexdigest()[:12])])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none" and why(top, "zz-added", ["1. Given g, then h."])[0] == "none",
      "a bad base row removes the base page's goals, and an amendment alone opens nothing (it counts only beside a matched base page)")

# the three amendment cases of TD2579
top = make("n")
task(top, rows=[("o1", "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]), ("o2", "sha256:%s,other-slug" % hashlib.sha256(AMEND.encode()).hexdigest()[:12])])
check(why(top, "zz-added", ["1. Given g, then h."])[0] == "none" and why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "covered",
      "an amendment row whose ids do not name the goal it adds refuses it")
top = make("o")
task(top, rows=[("o1", "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]), ("o2", "sha256:%s,zz-added" % ("1" * 12))])
check(why(top, "zz-added", ["1. Given g, then h."])[0] == "none", "an amendment row with the wrong sha refuses")

# route (b): the page copy is kept outside the repo and the committed lines must equal it
import json  # noqa: E402
top = make("q")
task(top)
os.remove(os.path.join(top, ".git", "loop", "config.local.json"))
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "none" and "keeps no copy" in got[1], "a checkout with no page copy outside the repo opens nothing: the typed start")
top = make("r")
task(top)
text = open(os.path.join(top, ".loop", "tasks", "task-7.md")).read().replace("Given c, then d.", "Given c, then D.")
open(os.path.join(top, ".loop", "tasks", "task-7.md"), "w").write(text)
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then D."])
check(got[0] == "none" and "are not the page copy" in got[1], "approved lines edited in the committed task file no longer equal the page copy: nothing opens")
text = open(os.path.join(top, ".loop", "tasks", "task-7.md")).read()
check("Given a, then b" in text and "# a made-up task page" not in text and "First goal" not in text, "the committed task file holds the approved lines and no page text")

# 3. None versus {} (the real reader, a copy of the real file shape)
top = make("h")
task(top)
os.remove(mk(top))
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "none" and "keeps no ledger" in got[1], "no ledger file: refused with its own reason (None)")
open(mk(top), "wb").write(b"\xff\xfe not text\n")
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "none" and "can't be read" in got[1], "an unreadable ledger: refused with its own reason ({}), not the same as absent")
# 4. the limits (P3)
top = make("i")
task(top, page=PAGE + "x" * (tr.LIMIT_BYTES + 10))
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "none" and "limit" in got[1], "a page over the byte limit opens nothing, enforced in code")

# 5. P6: the question is scanned before it is stored or mailed; a refused send leaves no mark
marks = {}
sent = []
check(ts.ask_once(marks, "k1", "text", lambda t: "match", lambda t: sent.append(t) or True) == "refused: the private-name scan said match" and not marks and not sent,
      "a question the private-name scan refuses is neither mailed nor marked asked")
check(ts.ask_once(marks, "k1", "text", lambda t: "clean", lambda t: False) == "failed" and not marks,
      "a send that fails leaves no asked mark, so the question is sent again")
def boom(t):
    raise OSError("mail down")
check(ts.ask_once(marks, "k1", "text", lambda t: "clean", boom) == "failed" and not marks, "a send that raises leaves no asked mark")
check(ts.ask_once(marks, "k1", "text", lambda t: "clean", lambda t: sent.append(t) or True) == "sent" and "k1" in marks and len(sent) == 1, "a clean question is mailed once and marked asked")
check(ts.ask_once(marks, "k1", "text", lambda t: "clean", lambda t: sent.append(t) or True) == "already" and len(sent) == 1, "a rerun asks nothing and sends no second mail")
clock = iter([0, 100, 100])
check(ts.ask_once({}, "k2", "text", lambda t: "clean", lambda t: True, now=lambda: next(clock)) == "failed", "a send slower than its limit counts as failed and is not marked")
check(ts.key_of("task-7", "zz-first", "money", ["a"]) != ts.key_of("task-7", "zz-first", "money", ["b"]), "the key names the files: the same class on other files asks its own question")
check(ts.key_of("task-7", "zz-first", "money", ["b", "a"]) == ts.key_of("task-7", "zz-first", "money", ["a", "b"]), "the same files in any order are one key")

# 6. P6: a worker opens only its own goal; the operation may open any; an uncovered goal opens nothing
top = make("l")
task(top)
lines = ["1. Given a, then b.", "2. Given c, then d."]
ok, got = ts.open_by_task(top, "zz-first", lines, "worker", "loop/zz-second")
check(not ok and "worker opens only its own goal" in got, "a worker is refused for another goal")
ok, got = ts.open_by_task(top, "zz-first", lines, "worker", "loop/zz-first")
check(ok and got["task_record"] == "o1" and got["verdict"] == "approve" and "record" not in got, "a worker opens its own covered goal; the answer names the task's record and has no owner record field")
ok, got = ts.open_by_task(top, "zz-first", lines, "operation", "main")
check(ok and got["items"] and got["items"][0]["class"] == "money" and got["items"][0]["approved"], "the operation opens a covered goal; the page's listed item is approved with its class and files")
ok, got = ts.open_by_task(top, "zz-first", ["1. changed"], "operation", "main")
check(not ok and "differ" in got, "a goal whose lines differ opens nothing")
ok, got = ts.open_by_task(top, "zz-none", lines, "operation", "main")
check(not ok, "a goal no task lists opens nothing and writes nothing")

# 7. B8: the exact answer form for a later class, matched to its key, with a way out of a wrong match
key = ts.key_of("task-7", "zz-first", "money", ["src/pay/"])
check(ts.answered("approve later zz-first money %s" % key, "zz-first", "money", key) == "approve", "the exact approve form matches its key")
check(ts.answered("refuse later zz-first money %s" % key, "zz-first", "money", key) == "refuse", "the exact refuse form matches its key")
check(ts.answered("approve later zz-first money 000000", "zz-first", "money", key) is None, "a form with another key changes nothing")
check(ts.answered("yes please", "zz-first", "money", key) is None, "free words change nothing")
q = ts.later_question("zz-first", "money", ["src/pay/"], key, False)
check("goal.py answer zz-first" in q and "Recommended: refuse" in q and "unlisted class asks once" in q, "the question shows its path, a recommendation, the forms and the way out of a wrong match")
check("takes the safe option and no question" in ts.later_question("zz-first", "money", [], key, True), "a listed class shows the safe-option path")

# 8. every gate asks again: a start a task record opened is rechecked (P1 note, break 7 of the red team)
top = make("m")
task(top)
os.makedirs(os.path.join(top, ".loop", "goals"), exist_ok=True)
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\nFrozen.\n\n1. Given a, then b.\n2. Given c, then d.\n\n## Notes\n")
state = {"slug": "zz-first", "start_answer": {"task_record": "o1", "verdict": "approve"}}
check(ts.recheck(top, state) == "", "a start the task record opened is still covered at the next gate")
rows_path = mk(top)
open(rows_path, "w").write("")
got = ts.recheck(top, state)
check(got != "" and "no longer covers" in got and "o1" in got, "a revoked ledger row refuses the next gate with the reason and a Fix, never keeps the old answer")
task(top)
open(outside(top, "task-7"), "ab").write(b" ")
check("no longer covers" in ts.recheck(top, state), "one byte added to the page after the start refuses the next gate")
task(top)
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then b.\n2. Given c, then D.\n\n## Notes\n")
check("differ" in ts.recheck(top, state), "done lines changed after the start refuse the next gate")

# 9. goal.py task-start (the scheduler's call): a covered goal starts, an uncovered one does not
import decisions  # noqa: E402


class G:
    def __init__(self, top, slug, state):
        self.top, self.state = top, state
        self.guards = type("Gd", (), {"operation_only": staticmethod(lambda g, name, s: None)})
        self.slug = slug
        self.saved = []
        self.scan_state = "clean"
        self.private = type("P", (), {"scan": staticmethod(lambda top, base, texts=None: {"state": self.scan_state})})

    def held(self, slug):
        return self.state

    def done_lines(self, slug):
        return ts.frozen_lines(self.top, slug)

    def root(self):
        return self.top

    def git(self, *a):
        return "main"

    def state_dir(self):
        return os.path.join(self.top, "runs")

    def save(self, state, note):
        self.saved.append(note)

    def no(self, why):
        raise SystemExit(why)


top = make("p")
task(top)
os.makedirs(os.path.join(top, "runs"))
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w") if os.path.isdir(os.path.join(top, ".loop", "goals")) else os.makedirs(os.path.join(top, ".loop", "goals"))
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then b.\n2. Given c, then d.\n")
open(os.path.join(top, ".loop", "goals", "zz-second.md"), "w").write("# g\n\n## Done lines\n\n1. Given e, then CHANGED.\n")
import argparse  # noqa: E402
os.environ["LOOP_ROLE"] = "operation"
g = G(top, "zz-first", {"slug": "zz-first"})
ts.cmd_task_start(g, argparse.Namespace(slug="zz-first"))
check(g.state.get("start_answer", {}).get("task_record") == "o1" and g.saved and "record" not in g.state["start_answer"], "a covered goal's start opens on its task record and writes no owner record")
g2 = G(top, "zz-second", {"slug": "zz-second"})
ts.cmd_task_start(g2, argparse.Namespace(slug="zz-second"))
check("start_answer" not in g2.state, "a goal whose lines differ from the page's gets no start answer: the typed start stays")
g3 = G(top, "zz-none", {"slug": "zz-none"})
ts.cmd_task_start(g3, argparse.Namespace(slug="zz-none"))
check("start_answer" not in g3.state and not g3.saved, "a goal on no task file writes nothing")
g4 = G(top, "zz-first", {"slug": "zz-first", "start_answer": {"record": "o9"}})
try:
    ts.cmd_task_start(g4, argparse.Namespace(slug="zz-first"))
    check(False, "a goal that already has its start answer is refused")
except SystemExit as stop:
    check("already has its start answer" in str(stop), "a goal that already has its start answer is refused")

# 10. done lines 2 and 3: one question for the difference; only the unlisted items are asked, under their own numbers
g5 = G(top, "zz-second", {"slug": "zz-second"})
ts.cmd_task_start(g5, argparse.Namespace(slug="zz-second"))
check("start_difference" in g5.state and "'1. Given e, then f.'" in g5.state["start_difference"] and "CHANGED" in g5.state["start_difference"] and "Recommended: reject" in g5.state["start_difference"],
      "differing done lines make one question that shows both sides with visible escapes, a recommendation and a default")
g6 = G(top, "zz-second", {"slug": "zz-second"})
g6.scan_state = "match"
ts.cmd_task_start(g6, argparse.Namespace(slug="zz-second"))
check("start_difference" not in g6.state and not g6.saved, "a difference question the private-name scan refuses is not stored")
# finding 35 (C551): with no private-name list on the machine (scan state "none") or a broken scan, the question fails closed
import contextlib  # noqa: E402
import io  # noqa: E402
for bad in ("none", "broken"):
    g7 = G(top, "zz-second", {"slug": "zz-second"})
    g7.scan_state = bad
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        ts.cmd_task_start(g7, argparse.Namespace(slug="zz-second"))
    check("start_difference" not in g7.state and not g7.saved, "scan state %s: the difference question is not stored" % bad)
    check("not stored" in said.getvalue() and "private-name scan" in said.getvalue(), "scan state %s: it prints why the question was not stored" % bad)
    sent = []
    got = ts.ask_once({}, "k35", "text", lambda t, s=bad: s, lambda t: sent.append(t) or True)
    check(got.startswith("refused") and not sent, "scan state %s: ask_once refuses and mails nothing" % bad)
g8 = G(top, "zz-second", {"slug": "zz-second"})
g8.scan_state = "off"
ts.cmd_task_start(g8, argparse.Namespace(slug="zz-second"))
check("start_difference" in g8.state, "control: scan switched off by config still stores the question")
items = [{"class": "money", "files": ["src/pay/a.py"], "n": 1}, {"class": "money", "files": ["src/other/x.py"], "n": 2},
         {"class": "private data", "files": ["docs/y.md"], "n": 3}, {"class": "money", "files": [], "n": 4}]
left = ts.unlisted(top, "zz-first", items)
check([i["files"] for i in left] == [["src/other/x.py"], ["docs/y.md"], []] and [i["n"] for i in left] == [1, 2, 3],
      "a listed class inside its files needs no answer; the others are asked, renumbered under their own code")
check(ts.unlisted(top, "zz-none", items) == items, "a goal outside any task asks every item, as today")


# 11. done line 4: a later class the page did not list records one scanned question, once
os.makedirs(os.path.join(top, "runs2"), exist_ok=True)
runs2 = os.path.join(top, "runs2")
st = {"slug": "zz-first"}
decisions.create(runs2, "zz-first", by="toy")
ts.later_record(top, runs2, st, ["money"], ["src/pay/a.py"], lambda t, x: x)
ts.later_record(top, runs2, st, ["money"], ["src/pay/a.py"], lambda t, x: x)
qs = [e for e in decisions.entries(runs2, "zz-first") if e["kind"] == "later-question"]
check(len(qs) == 1 and "approve later zz-first money" in qs[0]["text"], "a later unlisted class records one question, and a second pass records no second one")
ts.later_record(top, runs2, st, ["money"], ["src/other/b.py"], lambda t, x: x)
check(len([e for e in decisions.entries(runs2, "zz-first") if e["kind"] == "later-question"]) == 2, "the same class on other files asks its own question")
ts.later_record(top, runs2, st, ["private data"], [], lambda t, x: "changed")
check(len([e for e in decisions.entries(runs2, "zz-first") if e["kind"] == "later-question"]) == 2, "a question the private-name scan changes is not stored")

# 12. the sender: a stored later-class question becomes one mail event; nothing else reaches it
sys.path.insert(0, os.path.join(root, "skills", "workflow-monitoring", "scripts"))
import review_view  # noqa: E402
run = {"slug": "zz-first", "start_answer": {"task_record": "o1"}, "status": "running"}
events = review_view.later_events(runs2, [run])
check(len(events) == 2 and all(e[1] == "later class" and e[0].startswith("later:zz-first:") and "approve later zz-first money" in e[3] and "QUESTION" not in e[3] for e in events)
      and len({e[0] for e in events}) == 2 and all("+" not in e[0] for e in events),
      "each stored later-class question is its own mail event, keyed by the goal and its item (done line 4, TD2975)")
decisions.add(runs2, "zz-first", "later-question", key="k9", cls="security", text="LATER CLASS zz-first: a security item")
more = review_view.later_events(runs2, [run])
check(len(more) == 3 and {e[0] for e in events} <= {e[0] for e in more} and "later:zz-first:k9" in {e[0] for e in more},
      "a new unlisted item adds exactly one event and every earlier event keeps its key, so none is mailed again")
check(review_view.later_events(runs2, [dict(run, start_answer={"record": "o9"})]) == [], "a goal whose start was typed has no later-class mail event")
check(review_view.later_events(runs2, [dict(run, status="stopped")]) == [], "a stopped goal's question is not mailed")
check(review_view.later_events(os.path.join(top, "no-such"), [run]) == [], "no decisions file means no event, and no error")

# 12b. done line 4: the key is the goal plus the item (its class and its own files), not the set of classes
check(ts.key_of("task-7", "zz-first", "money", ["a"]) == ts.key_of("task-8", "zz-first", "money", ["a"]), "the key names the goal and the item, not the task")
runs3 = os.path.join(top, "runs3")
os.makedirs(runs3, exist_ok=True)
decisions.create(runs3, "zz-first", by="toy")
ts.later_record(top, runs3, st, ["money"], {"money": ["src/pay/a.py"]}, lambda t, x: x)
first = {e["key"] for e in decisions.entries(runs3, "zz-first") if e["kind"] == "later-question"}
ts.later_record(top, runs3, st, ["money", "security"], {"money": ["src/pay/a.py"], "security": ["src/auth/b.py"]}, lambda t, x: x)
both = [e for e in decisions.entries(runs3, "zz-first") if e["kind"] == "later-question"]
check(len(both) == 2 and first <= {e["key"] for e in both},
      "a second class found later is asked once under its own key, and the first class's key does not change with the set of classes")
ts.later_record(top, runs3, st, ["security", "money"], {"money": ["src/pay/a.py"], "security": ["src/auth/b.py"]}, lambda t, x: x)
check(len([e for e in decisions.entries(runs3, "zz-first") if e["kind"] == "later-question"]) == 2, "a third pass in any order asks nothing again")

# 12c. done line 7: a console record opens no start, by writer, by id form or by a cited C-number (TD2975); a plain record still opens
PSHA = hashlib.sha256(PAGE.encode()).hexdigest()[:12]
LINES = ["1. Given a, then b.", "2. Given c, then d."]
top = make("cw")
task(top, rows=[("o1", "task-7,sha256:" + PSHA), ("o2", "x")])
check(why(top, "zz-first", LINES)[0] == "covered", "control: a record of the plain writer still covers the goal")
for writer in ("console", "owner-console"):
    top = make("cw-" + writer)
    task(top, rows=[("o1", "task-7,sha256:" + PSHA), ("o2", "x")])
    path = mk(top)
    held = open(path).read()
    open(path, "w").write(held.replace("\toperation\t", "\t%s\t" % writer))
    got = why(top, "zz-first", LINES)
    check(got[0] == "none" and "console record" in got[1] and "writer" in got[1], "a record whose writer is %s opens no start" % writer)
top = make("ci")
task(top, rows=[("C12", "task-7,sha256:" + PSHA), ("o2", "x")])
tpath = os.path.join(top, ".loop", "tasks", "task-7.md")
held = open(tpath).read()
open(tpath, "w").write(held.replace(" | o1\n", " | C12\n"))
got = why(top, "zz-first", LINES)
check(got[0] == "none" and "console record" in got[1] and "form" in got[1], "a record with a console-form id (C and digits) opens no start")
top = make("cc")
task(top, rows=[("o1", "task-7,sha256:%s,C5" % PSHA), ("o2", "x")])
got = why(top, "zz-first", LINES)
check(got[0] == "none" and "console record" in got[1] and "C-number" in got[1], "a record that cites a C-number among its ids opens no start")

# 13. the answer to a later question is recorded only for an exact form; and the real gates ask again (unanswered, gate)
import json as _json  # noqa: E402
import start_review  # noqa: E402
g7 = G(top, "zz-first", {"slug": "zz-first", "start_answer": {"task_record": "o1"}})
g7.state_dir = lambda: runs2
qkey = [e for e in decisions.entries(runs2, "zz-first") if e["kind"] == "later-question"][0]
row = lambda rid, words: open(os.path.join(os.path.dirname(runs2), "owner-words.tsv"), "a").write("\t".join([rid, "2026-11-27T00:00:00Z", "operation", _json.dumps(words), "x"]) + "\n")
row("o50", "approve later zz-first money %s" % qkey["key"])
row("o51", "approve later zz-first money 000000")
ts.cmd_later_answer(g7, argparse.Namespace(slug="zz-first", owner_record="o50"))
check([e for e in decisions.entries(runs2, "zz-first") if e["kind"] == "later-answer"][0]["verdict"] == "approve", "the exact form for a stored question is recorded as its answer")
try:
    ts.cmd_later_answer(g7, argparse.Namespace(slug="zz-first", owner_record="o51"))
    check(False, "words with another key change nothing")
except SystemExit as stop:
    check("matches no open later question" in str(stop) and len([e for e in decisions.entries(runs2, "zz-first") if e["kind"] == "later-answer"]) == 1, "words with another key change nothing and say the way out")
top = make("s")
task(top)
os.makedirs(os.path.join(top, ".loop", "goals"), exist_ok=True)
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then b.\n2. Given c, then d.\n")
st = {"slug": "zz-first", "one_review": {"at": "x"}, "start_answer": {"task_record": "o1", "verdict": "approve"}}
check(start_review.unanswered(st, top) == "", "unanswered: a start the task record still covers is answered")
open(mk(top), "w").write("")
check("no longer covers" in start_review.unanswered(st, top), "unanswered, which pr, ship and merge call with the repo, refuses a start whose record was revoked")
try:
    start_review.gate(st, top, "pr")
    check(False, "gate refuses pr after the record was revoked")
except SystemExit as stop:
    check("no longer covers" in str(stop), "gate refuses pr after the record was revoked")

# 14. done line 5: deliver-first off keeps the typed start, even for a covered goal
top = make("t")
task(top)
os.makedirs(os.path.join(top, ".loop"), exist_ok=True)
open(os.path.join(top, ".loop", "config.json"), "w").write(_json.dumps({"deliver_first": {"task": {"task-7": False}}}))
ok, got = ts.open_by_task(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."], "operation", "main")
check(not ok and "deliver-first is off" in got, "deliver-first off for the task keeps the typed start for a covered goal")
open(os.path.join(top, ".loop", "config.json"), "w").write(_json.dumps({"deliver_first": {"task": {"task-7": True}}}))
ok, got = ts.open_by_task(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."], "operation", "main")
check(ok, "deliver-first on for the task opens a covered goal")

# 15. the review's two must-fixes: an amendment may not overwrite a base goal; items come only from the hashed page copy
AMEND2 = AMEND + "**Goal `zz-second`, done lines:**\n1. Given e, then f.\n\n"
top = make("u")
task(top, amend=AMEND2)
os.makedirs(os.path.join(top, ".loop", "tasks"), exist_ok=True)
text = open(os.path.join(top, ".loop", "tasks", "task-7.md")).read().replace("adds: zz-added", "adds: zz-added, zz-second")
open(os.path.join(top, ".loop", "tasks", "task-7.md"), "w").write(text)
ledger(top, [("o1", "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]), ("o2", "sha256:%s,zz-added,zz-second" % hashlib.sha256(AMEND2.encode()).hexdigest()[:12])])
got = why(top, "zz-second", ["1. Given e, then f."])
check(got[0] == "covered" and got[1] == "o1", "an amendment that names a base goal does not overwrite it: the base page's lines and record stay")
check(why(top, "zz-added", ["1. Given g, then h."])[0] == "none", "the amendment that clashed with the base is refused whole")
top = make("v")
task(top)
text = open(os.path.join(top, ".loop", "tasks", "task-7.md")).read() + "- Safety items: private data, security\n"
open(os.path.join(top, ".loop", "tasks", "task-7.md"), "w").write(text)
ok, got = ts.open_by_task(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."], "operation", "main")
check(ok and [i["class"] for i in got["items"]] == ["money"], "safety items added by hand to the task file are ignored: only the page copy's items are approved")
top = make("w")
task(top, rows=[("o1", "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:7]), ("o2", "x")])
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a sha token shorter than 8 hex characters covers nothing")

# 16. item 23: a ledger file in the real shape: the real reader drops a start answer's row, so it covers nothing
top = make("x")
task(top)
open(mk(top), "a").write("\t".join(["o60", "2026-11-27T00:00:00Z", "operation", _json.dumps("approve start zz-first abc123"), "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]]) + "\n")
rows_now = tr.ledger(top)
check("o60" not in rows_now and "o1" in rows_now, "the real ledger reader drops a typed start answer's row and keeps the approval rows (a file in the real five-column shape)")
top = make("y")
task(top, rows=[])
open(mk(top), "w").write("\t".join(["o60", "2026-11-27T00:00:00Z", "operation", _json.dumps("approve start zz-first abc123"), "task-7,sha256:%s" % hashlib.sha256(PAGE.encode()).hexdigest()[:12]]) + "\n")
open(os.path.join(top, ".loop", "tasks", "task-7.md"), "a").write("")
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a start answer's own row never approves a task page")

# 17. item 34: an installed package: the two skills copied to another folder load each other by path and still cover
import shutil  # noqa: E402
pkg = os.path.join(home, "pkg", "skills")
os.makedirs(pkg)
for name in ("workflow-delivery", "workflow-regression"):
    shutil.copytree(os.path.join(root, "skills", name), os.path.join(pkg, name), ignore=shutil.ignore_patterns("__pycache__"))
out = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0, sys.argv[1]);import task_record as t;print(t.covers(sys.argv[2], 'zz-first', ['1. Given a, then b.', '2. Given c, then d.'])[:2])",
                      os.path.join(pkg, "workflow-delivery", "scripts"), os.path.join(home, "a")], capture_output=True, text=True)
check("covered" in out.stdout and "o1" in out.stdout, "from an installed copy of the two skills, in another folder, the check still loads the ledger reader by path and covers")

# 18. item 38: a covered start is listed under "Decided for you"
subprocess.run(["git", "init", "-q", os.path.join(home, "z")], check=True)
os.makedirs(os.path.join(home, "z", ".git", "loop", "runs"))
open(os.path.join(home, "z", ".git", "loop", "runs", "zz-first.json"), "w").write(_json.dumps({"slug": "zz-first", "status": "running", "start_answer": {"task_record": "o1"}}))
lines = review_view.decided([os.path.join(home, "z")])
check(any("zz-first: its start opened on task record o1" in l for l in lines) and "Decided for you" in lines, "a goal whose start a task record opened is listed under Decided for you")
open(os.path.join(home, "z", ".git", "loop", "runs", "zz-first.json"), "w").write(_json.dumps({"slug": "zz-first", "status": "retired", "start_answer": {"task_record": "o1"}}))
check(review_view.decided([os.path.join(home, "z")]) == [], "a retired goal's line is gone")

# 19. the fix reader's three lesser findings: a comma list on the page, no base page, an unreadable page
top = make("aa")
task(top, page=PAGE.replace("- Safety item: money:src/pay/", "- Safety items: money:src/pay/, private data"))
ok, got = ts.open_by_task(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."], "operation", "main")
check(ok and [(i["class"], i["files"]) for i in got["items"]] == [("money", ["src/pay/"]), ("private data", [])], "a page's comma list of safety items is read item by item")
top = make("ab")
task(top, rows=[("o1", "nothing"), ("o2", "sha256:%s,zz-added" % hashlib.sha256(AMEND.encode()).hexdigest()[:12])])
check(tr.read(top, "task-7")["items"] == {} and tr.read(top, "task-7")["goals"] == {}, "an amendment with no matched base page leaves no goals and no items")

# 20. the adversarial reader's must-fixes: items relieve only a goal the record covers, and only for the goal they are listed for
top = make("ac")
task(top, page=PAGE.replace("**2. Second goal** (`zz-second`)\n\n", "**2. Second goal** (`zz-second`)\n\n- Safety item: private data\n"))
os.makedirs(os.path.join(top, ".loop", "goals"), exist_ok=True)
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then b.\n2. Given c, then d.\n")
open(os.path.join(top, ".loop", "goals", "zz-second.md"), "w").write("# g\n\n## Done lines\n\n1. Given e, then f.\n")
many = [{"class": "money", "files": ["src/pay/a.py"], "n": 1}, {"class": "private data", "files": [], "n": 2}]
check([i["class"] for i in ts.unlisted(top, "zz-first", many)] == ["private data"], "page-wide item (money) and the goal's own listing: zz-first is asked only the unlisted class")
check([i["class"] for i in ts.unlisted(top, "zz-second", many)] == [], "zz-second's own section lists private data and the page-wide item lists money: nothing is asked")
top = make("ad")
task(top, page=PAGE.replace("- Safety item: money:src/pay/\n\n", "").replace("**2. Second goal** (`zz-second`)\n\n", "**2. Second goal** (`zz-second`)\n\n- Safety item: money\n"))
os.makedirs(os.path.join(top, ".loop", "goals"), exist_ok=True)
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then b.\n2. Given c, then d.\n")
check([i["class"] for i in ts.unlisted(top, "zz-first", [{"class": "money", "files": [], "n": 1}])] == ["money"], "an item listed inside one goal's section does not relieve another goal")
open(os.path.join(top, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then CHANGED.\n")
top2 = make("ae")
task(top2)
open(os.path.join(top2, ".loop", "goals"), "w") if False else os.makedirs(os.path.join(top2, ".loop", "goals"), exist_ok=True)
open(os.path.join(top2, ".loop", "goals", "zz-first.md"), "w").write("# g\n\n## Done lines\n\n1. Given a, then CHANGED.\n")
check([i["class"] for i in ts.unlisted(top2, "zz-first", [{"class": "money", "files": ["src/pay/a.py"], "n": 1}])] == ["money"], "a goal whose lines differ from the page's is asked every item, even a listed class")
check(tr.covers(top2, "zz-first", [])[0] != "covered", "a goal with no done lines is never covered")

# 21. hardening from the fresh adversarial read: no repo means not answered; a repeated heading refuses; a reason with "differ" in it
st2 = {"slug": "zz-first", "one_review": {"at": "x"}, "start_answer": {"task_record": "o1", "verdict": "approve"}}
check("without the repo" in start_review.unanswered(st2, None), "unanswered with no repo does not call a task-record start answered")
top = make("af")
task(top, page=PAGE + "**1. First goal again** (`zz-first`)\n\n1. Given other.\n\n")
check(why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])[0] == "none", "a goal heading twice on one page refuses its lines")
g8 = G(top, "zz-first", {"slug": "zz-first"})
ts.cmd_task_start(g8, argparse.Namespace(slug="zz-first"))
check("start_answer" not in g8.state, "a task whose page repeats a heading never opens (and a reason containing 'differ' does not crash task-start)")
# 22. finding 20 (TD3056): the real ledger reader on a file of the real file's shape, not the toy's own plain rows. The real file has five
# tab-separated fields per row, a JSON-quoted words field with commas, escaped quotes, escapes and non-ASCII text, two writers, a
# start-answer row the reader leaves out, and a trailing newline. The ids field is the only thing read, split on commas.
top = make("ag")
task(top)
fixture = {r.split("\t")[0]: r.split("\t")[4] for r in open(mk(top), encoding="utf-8").read().splitlines() if r}
words = ['"yes, start these, then merge; \\"quoted\\" and tab\\there \u2014 caf\u00e9"', '"approve, with a comma, the page"', '"ok"']
real = [("o1", "operation", words[0], fixture["o1"]), ("o2", "operation-top", words[1], fixture["o2"]),
        ("o3", "operation", '"approve start zz-first x1"', "zz-first,task-7"), ("o4", "operation", words[2], "a,b,,c")]
with open(mk(top), "w", encoding="utf-8") as out:
    for rid, who, text, ids in real:
        out.write("\t".join([rid, "2026-11-27T01:02:03Z", who, text, ids]) + "\n")
got = tr.ledger(top)
check(isinstance(got, dict) and set(got) == {"o1", "o2", "o4"}, "the real reader reads a file of the real shape as a dict and leaves the start-answer row out (never None, never {})")
check(got["o1"] == fixture["o1"].split(",") and got["o2"] == fixture["o2"].split(","), "commas, quotes and non-ASCII text in the words field never leak into the ids field")
check(got["o4"] == ["a", "b", "", "c"], "the ids field is split on commas as it is, empty tokens included")
got = why(top, "zz-first", ["1. Given a, then b.", "2. Given c, then d."])
check(got[0] == "covered" and got[1] == "o1", "a goal is covered through a ledger file of the real shape, record and all")
open(mk(top), "w", encoding="utf-8").write("")
check(tr.ledger(top) == {}, "an empty ledger file reads as {} (can't cover anything), not None (no ledger)")
os.remove(mk(top))
check(tr.ledger(top) is None, "no ledger file reads as None, not {}")

sys.exit(1 if failed else 0)
