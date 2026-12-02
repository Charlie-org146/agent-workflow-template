#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/goal_steps.py skills/workflow-delivery/scripts/flow_steps.py skills/workflow-delivery/scripts/dlf.py
# reads: skills/workflow-delivery/scripts/outcomes.py skills/workflow-delivery/scripts/decisions.py skills/workflow-delivery/references/commands.md
"""The review step's scope question (FIT-3) and the record of an extra idea.

Checks (a), (b), (c) and (a2) prove WORDING only: the built-in review routine and the shared tail carry the scope question, where each
source is read, the never-fix rule and the IDEA format. No toy that runs no agent can show a reviewer failing a diff, and this one runs
none. Check (c3) is a static look at cmd_record's wiring. Checks (d) to (d6) run record_ideas for real, in a throwaway repo with its own
home: the decision entries, the bounds, the hygiene and safety skips, the failure paths, and (d6) that the IDEA path writes locally and
makes no gh call and files no dlf line. A stand-in for dlf.file_line and for gh fails loudly if it is reached; no network, no agent. Every check prints PASS: or FAIL:, and an error inside one is a FAIL, never a crash."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, "..", ".."))
SC = os.path.join(root, "skills", "workflow-delivery", "scripts")
CMD = os.path.join(root, "skills", "workflow-delivery", "references", "commands.md")
failed = []
real_runs = os.path.join(os.path.abspath(subprocess.run(["git", "-C", root, "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip() or os.path.join(root, ".git")), "loop", "runs")
if not os.path.isabs(real_runs):
    real_runs = os.path.join(root, real_runs)


def check(label, fn):
    try:
        ok = bool(fn())
    except (Exception, SystemExit):
        ok = False
    print(("PASS: " if ok else "FAIL: ") + label)
    ok or failed.append(label)


def has(text, marker):
    return any(line.startswith(marker) for line in text.split("\n"))


def scope_tail(src):
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SCOPE_TAIL" for t in node.targets) \
                and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return node.value.value
    return ""


def load():
    text = open(CMD, encoding="utf-8").read()  # universal newlines
    found = re.search(r"^## review\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    flow_src = open(os.path.join(SC, "flow_steps.py"), encoding="utf-8").read()
    try:
        tail = scope_tail(flow_src)
    except SyntaxError:
        tail = ""
    return {"routine": found.group(1) if found else "", "tail": tail, "flow": flow_src, "goal": open(os.path.join(SC, "goal_steps.py"), encoding="utf-8").read()}


def a_ok(b):
    return all(has(b[k], "SCOPE-OPENER:") and "as first committed" in b[k] and "### Non-goals" in b[k] and "from the base" in b[k] for k in ("routine", "tail"))


def b_ok(b):
    return all(has(b[k], "SCOPE-Q1:") and has(b[k], "SCOPE-Q2:") for k in ("routine", "tail"))


def c_ok(b):
    return all(has(b[k], "SCOPE-Q3:") for k in ("routine", "tail"))


def c3_ok(b):
    try:
        tree = ast.parse(b["goal"])
    except SyntaxError:
        return False
    fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "cmd_record"), None)
    if not fn:
        return False
    for i, st in enumerate(fn.body):
        if isinstance(st, ast.Expr) and ast.unparse(st.value) == "os.remove(ran)":
            nxt = fn.body[i + 1] if i + 1 < len(fn.body) else None
            if not isinstance(nxt, ast.If) or ast.unparse(nxt.test) != "step == 'review'" or nxt.orelse or len(nxt.body) != 1:
                return False
            return isinstance(nxt.body[0], ast.Expr) and ast.unparse(nxt.body[0].value) == "record_ideas(state, slug, text)"
    return False


def strip(text, markers):
    return "\n".join(line for line in text.split("\n") if not line.startswith(markers))


def broken(b, name):
    b = dict(b)
    marks = {"strip-opener": ("SCOPE-OPENER:",), "strip-q12": ("SCOPE-Q1:", "SCOPE-Q2:"), "strip-q3": ("SCOPE-Q3:",)}
    if name in marks:
        for k in ("routine", "tail"):
            b[k] = strip(b[k], marks[name])
    if name == "strip-call":
        b["goal"] = re.sub(r"^([ \t]+)record_ideas\(state, slug, text\)[ \t]*$", r"\1pass", b["goal"], flags=re.M)
    return b


B = load()
check("(a) wording: the review routine and the tail carry the opener and say where each source is read", lambda: a_ok(B))
check("(b) wording: the review routine and the tail carry SCOPE-Q1 and SCOPE-Q2", lambda: b_ok(B))
check("(c) wording: the review routine and the tail carry SCOPE-Q3", lambda: c_ok(B))


def a2():
    scoped = [line for k in ("routine", "tail") for line in B[k].split("\n") if line.startswith("SCOPE-")]
    flat = " ".join(B["routine"].split())
    return (all(has(B[k], "SCOPE-PRECEDENCE:") and "STEP: failed" in B[k] and "IDEA: <text>" in B[k] and "finding alone does not fail" in B[k] for k in ("routine", "tail"))
            and not any(re.search(r"\b(should|may|might|consider|could)\b", line) for line in scoped) and "READ:" not in B["tail"]
            and 0 <= flat.find("Fix what is clearly wrong and commit") < flat.find("SCOPE-PRECEDENCE:")
            and all(x in B["routine"] for x in ("Read `git diff <base>...HEAD`", "keeps every script under 20 KB", "list the rest as findings", "When sizing is on")))


check("(a2) wording: the precedence line, STEP: failed, the IDEA format, the missing-page rule, no optional words, the old review lines kept", a2)


def c2():
    fn = next(n for n in ast.parse(B["flow"]).body if isinstance(n, ast.FunctionDef) and n.name == "step_prompt")
    ifs = [n for n in fn.body if isinstance(n, ast.If)]
    own = [n for n in ifs if ast.unparse(n.test) == "args.step == 'review'" and "SCOPE_TAIL" in ast.unparse(n)]
    shared = [n for n in ifs if "SCOPE_TAIL" in ast.unparse(n) and "'plan'" in ast.unparse(n.test)]
    return bool(own) and not shared


check("(c2) the tail is appended in the review branch of step_prompt only, never for plan", c2)
check("(c3) wiring: cmd_record calls record_ideas right after os.remove(ran), outside the ok-or-auto block", lambda: c3_ok(B))

# the control: five rows by four columns; no break moves anything but its own column
COLS = {"a": a_ok, "b": b_ok, "c": c_ok, "c3": c3_ok}
WANT = {"unbroken": set(), "strip-opener": {"a"}, "strip-q12": {"b"}, "strip-q3": {"c"}, "strip-call": {"c3"}}


def matrix():
    for name, want in WANT.items():
        copy = broken(B, name) if name != "unbroken" else B
        if {col for col, fn in COLS.items() if not fn(copy)} != want:
            return False
    return True


check("(e) control: each break turns red exactly its own assertion and no other", matrix)

# the record path, for real, in a throwaway repo
home = tempfile.mkdtemp()
open(os.path.join(home, "names"), "w").write("zz-dummy-private-name\n")
keep = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
os.environ.clear()  # the toy runs on an explicit minimal environment: nothing of the caller's is carried in
os.environ.update(keep, HOME=home, USERPROFILE=home, GIT_CONFIG_NOSYSTEM="1", LOOP_PRIVATE_NAMES=os.path.join(home, "names"),
                  GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
tmp = os.path.join(home, "repo")
subprocess.run(["git", "init", "-q", "-b", "main", tmp], check=True)
runs = os.path.join(tmp, ".git", "loop", "runs")
os.makedirs(runs)
os.chdir(tmp)


def sh(*args):
    return subprocess.run(["git", "-C", tmp] + list(args), capture_output=True, text=True, check=True).stdout.strip()


def commit(rel, text):
    os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
    open(os.path.join(tmp, rel), "w").write(text)
    sh("add", rel)
    sh("commit", "-qm", "c")


commit(".loop/config.json", json.dumps({"base": "main", "one_review": True}))
sh("update-ref", "refs/remotes/origin/main", "HEAD")
sh("switch", "-q", "-c", "loop/g")
sys.path.insert(0, SC)
ready = True
try:
    import decisions
    import dlf
    import goal_steps
    import safety_scan
    import private
    posts = []  # anything that would post, or ask gh: each is recorded and then fails loudly

    def boom(*args, **kwargs):
        posts.append(args[:4])
        raise AssertionError("the IDEA path must not post")

    dlf.file_line, dlf.retry, dlf.post, private.gh = boom, boom, boom, boom
    fakebin = os.path.join(home, "bin")
    os.makedirs(fakebin)
    open(os.path.join(fakebin, "gh"), "w").write("#!/bin/sh\ntouch %s\nexit 1\n" % os.path.join(home, "gh-was-called"))
    os.chmod(os.path.join(fakebin, "gh"), 0o755)
    os.environ["PATH"] = fakebin + os.pathsep + os.environ.get("PATH", "")
except Exception as error:  # a main without record_ideas still reaches here with the modules; anything else prints FAIL lines below
    print("note: setup stopped: %s: %s" % (type(error).__name__, error))
    ready = False


def fresh(slug, one_review=True, ledger=True):
    state = {"slug": slug, "goal": slug, "status": "running", "step": "review", "branch": "loop/" + slug, "flow": {}, "log": [], "worktree": tmp, "touches": ["docs/wiki"]}
    if one_review:
        state.update(one_review={"at": "t"}, start_answer={"record": "o1", "verdict": "approve", "items": []})
    json.dump(state, open(os.path.join(runs, slug + ".json"), "w"))
    one_review and ledger and decisions.create(runs, slug, by="t")
    return state


def entries(slug):
    return [e for e in decisions.entries(runs, slug) if e["kind"] == "decision" and str(e.get("key", "")).startswith("choice:idea-")]


def run(state, text):
    goal_steps.record_ideas(state, state["slug"], text)
    return state


def d():
    ideas = ["add a short note to the wiki index later", "tidy the toy names in a later goal"]
    if any(safety_scan.item_classes(i) for i in ideas):
        return False
    state = fresh("rscope-d")
    reply = "Findings: none.\nIDEA: %s\nIDEA:   %s\nIDEA: %s\nSTEP: failed a scope break\n" % (ideas[0], ideas[0], ideas[1])
    before = (sh("rev-parse", "HEAD"), sh("status", "--porcelain"))
    run(state, reply)
    run(state, reply)
    got = entries("rscope-d")
    return (len(got) == 2 and all(e["safety"] == [] and e["taken"] == "not done in this goal; kept for a later one" for e in got)
            and not [e for e in decisions.entries(runs, "rscope-d") if e["kind"] == "finding"] and (sh("rev-parse", "HEAD"), sh("status", "--porcelain")) == before)


check("(d) record path: one decision entry per distinct idea, none twice, no finding, the tree unchanged", lambda: ready and d())


def d2():
    ok = True
    state = run(fresh("rscope-b1"), "".join("IDEA: idea number %d for later\n" % n for n in range(5)) + "STEP: done\n")
    ok = ok and len(entries("rscope-b1")) == 3 and sum("more than 3" in l for l in state["log"]) == 2
    state = run(fresh("rscope-b2"), "IDEA: %s\nIDEA: %s\nSTEP: done\n" % ("x" * 300 + "one", "x" * 300 + "two"))
    ok = ok and len(entries("rscope-b2")) == 1
    seed = fresh("rscope-b3")
    import hashlib
    old = "an idea already filed earlier"
    decisions.add(runs, "rscope-b3", "decision", key="choice:idea-" + hashlib.sha256(old.encode()).hexdigest()[:16], stop="choice", question=old, taken="x", safety=[], inside=[], files=[])
    for n in range(11):
        decisions.add(runs, "rscope-b3", "decision", key="choice:idea-seed%d" % n, stop="choice", question="s", taken="x", safety=[], inside=[], files=[])
    state = run(seed, "IDEA: %s\nIDEA: a brand new idea for later\nSTEP: done\n" % old)
    ok = ok and len(entries("rscope-b3")) == 12 and sum("already has 12" in l for l in state["log"]) == 1
    text = "```\nIDEA: inside a fence\n```\n> IDEA: quoted\n IDEA: indented\nIDEA: <text>\nIDEA:\n~~~~\nIDEA: inside a tilde fence\n~~~~\nIDEA: outside after the fences\nSTEP: done\nIDEA: after the step line\n"
    state = run(fresh("rscope-b4"), text)
    ok = ok and [e["question"] for e in entries("rscope-b4")] == ["outside after the fences"]
    state = run(fresh("rscope-b5"), "```\nIDEA: swallowed by an unclosed fence\n")
    ok = ok and not entries("rscope-b5")
    state = run(fresh("rscope-b6"), "IDEA: no step line in this reply\n")
    ok = ok and len(entries("rscope-b6")) == 1
    state = run(fresh("rscope-b7"), "IDEA: mention zz-dummy-private-name in the index later\nSTEP: done\n")
    ok = ok and len(entries("rscope-b7")) <= 1 and "zz-dummy-private-name" not in json.dumps(decisions.entries(runs, "rscope-b7")) and "zz-dummy-private-name" not in " ".join(state["log"])
    return ok


check("(d2) bounds: three per reply, the 300-character cut, the cap of 12, fences, quotes, placeholders, the STEP cutoff, a private name withheld", lambda: ready and d2())


def d3():
    state = run(fresh("rscope-s1"), "IDEA: delete the old release for good\nIDEA: ping @someone about it\nIDEA: see https://example.invalid/x\nSTEP: done\n")
    run(state, "IDEA: follow up on #12\nIDEA: a [link](x) idea\nSTEP: done\n")
    skipped = [l for l in state["log"] if l.startswith("idea not filed")]
    safe_ok = (len(skipped) == 5 and not entries("rscope-s1") and not [e for e in decisions.entries(runs, "rscope-s1") if e["kind"] == "finding"]
               and not any(w in " ".join(state["log"]) for w in ("someone", "example.invalid", "#12", "old release", "](x)")))
    state = run(fresh("rscope-s2", ledger=False), "IDEA: an idea for a goal with no ledger\nSTEP: done\n")
    return safe_ok and any("count unreadable" in l for l in state["log"]) and not os.path.exists(decisions.ledger(runs, "rscope-s2"))


check("(d3) safety and count: a safety-class idea, a mention, a link, an issue reference are skipped by hash; an unreadable ledger files nothing", lambda: ready and d3())


def d4():
    real, ok = dlf.settle, True
    dlf.settle = boom  # a deliver-first setting or the line filing is not on this path at all
    try:
        state = run(fresh("rscope-w"), "IDEA: an idea while deliver-first would wait\nSTEP: done\n")
    finally:
        dlf.settle = real
    ok = ok and len(entries("rscope-w")) == 1 and not any(l.startswith("idea not filed") for l in state["log"])
    state = run(fresh("rscope-n", one_review=False), "IDEA: an idea on a goal that is not one-review\nSTEP: done\n")
    return ok and not os.path.exists(decisions.ledger(runs, "rscope-n")) and any("no decision ledger" in l for l in state["log"]) and "an idea on a goal" not in " ".join(state["log"])


check("(d4) failure paths: a deliver-first wait cannot hold the local record; a goal that is not one-review keeps no idea and says so", lambda: ready and d4())
check("(d5) the run folder of the checkout is untouched by the toy", lambda: not [f for f in os.listdir(real_runs) if f.startswith("rscope-")] if os.path.isdir(real_runs) else True)
check("(d6) nothing posted: the IDEA path made no gh call, no dlf filing and no post, and wrote its decisions locally", lambda: ready and not posts and not os.path.exists(os.path.join(home, "gh-was-called")) and bool(entries("rscope-d")))
print("ALL PASS" if not failed else "FAILED: %d check(s)" % len(failed))
sys.exit(1 if failed else 0)
