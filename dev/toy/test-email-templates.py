#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/hourly.py skills/workflow-monitoring/scripts/plan_view.py skills/workflow-monitoring/scripts/mail_template.py skills/workflow-monitoring/templates/hourly.txt skills/workflow-monitoring/templates/page.txt skills/workflow-monitoring/scripts/page_text.py skills/workflow-delivery/scripts/goal.py .loop/plan.md
"""email-templates: each email's layout lives in one template file (templates/hourly.txt, page.txt); the hourly email lists every planned task of
.loop/plan.md in plan order with its goals and status, what blocks what, each goal's task, repo, machine and worker, the marks for a pull request
found only by text (≈) or not found (❓), and the owner's asks of the day; it passes the private-name scan before it is sent. A copy of the
skills in a temp folder runs against a temp repo and a local stub; nothing here sends mail, reads the owner's files or writes the real .git/loop."""
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
failed, posts, stub = [], [], {"status": 200}
ADDR = "owner.fixture@example.test"


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        posts.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}"))
        body = b'{"success": true, "result": {}}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()
real_words = os.path.join(top, ".git", "loop", "owner-words.tsv") if os.path.isdir(os.path.join(top, ".git")) else ""
before = (os.path.getsize(real_words), os.path.getmtime(real_words)) if real_words and os.path.exists(real_words) else None

with tempfile.TemporaryDirectory() as tmp:
    tmp = os.path.realpath(tmp)
    copy = os.path.join(tmp, "copy")
    shutil.copytree(os.path.join(top, "skills"), os.path.join(copy, "skills"), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    MON = os.path.join(copy, "skills", "workflow-monitoring", "scripts")
    TPL = os.path.join(copy, "skills", "workflow-monitoring", "templates")
    GOAL = os.path.join(copy, "skills", "workflow-delivery", "scripts", "goal.py")
    repo = os.path.join(tmp, "repo")
    flow, env_file, names, gh = (os.path.join(tmp, n) for n in ("flow.json", "mail.env", "names.txt", "gh-stub"))
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow, LOOP_PRIVATE_NAMES=names, LOOP_HOURLY_GH=gh, DIGEST_MAIL_RETRY_SECONDS="0",
               DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1], LOOP_MACHINE_NAME="mac")
    for name in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "LOOP_ROLE", "LOOP_MAIL_ENV", "CLAUDE_CODE_HOST_SESSION_ID", "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE"):
        env.pop(name, None)

    def write(path, text, mode=None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        mode and os.chmod(path, mode)

    def git(*a, cwd=repo):
        return subprocess.run(["git", *a], cwd=cwd, env=env, capture_output=True, text=True, check=True)

    git("init", "-q", "-b", "main", repo, cwd=tmp)
    git("config", "user.email", "t@example.test")
    git("config", "user.name", "t")
    write(os.path.join(repo, ".loop", "config.json"), '{"base": "main"}')
    git("add", "-A")
    git("commit", "-qm", "first")
    runs_dir = os.path.join(repo, ".git", "loop", "runs")
    write(names, "# none\n")
    write(flow, json.dumps({"notify_email": True, "suite": {k: "echo x" for k in ("idea", "plan", "review", "qa", "ship")}}))
    write(env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % ADDR, 0o600)

    def prs(items):
        write(gh, "#!/bin/sh\ncat <<'EOF'\n%s\nEOF\n" % json.dumps(items), 0o755)

    def gh_fails():
        write(gh, "#!/bin/sh\nexit 1\n", 0o755)

    def run_record(slug, **extra):
        rec = {"slug": slug, "goal": "Goal " + slug, "status": "running", "step": "build", "worker": "session", "pid": os.getpid(), "updated": "2026-12-01T00:00:00Z"}
        rec.update(extra)
        write(os.path.join(runs_dir, slug + ".json"), json.dumps(rec))

    def clear_runs():
        shutil.rmtree(runs_dir, ignore_errors=True)

    def checkin(goals=()):
        rows = "".join("| background | tpl | %s (%s) | running | build 3/8 | 1h, ETA 15:00 | s |\n" % g for g in goals)
        return ("%d running, 0 waiting on you, 0 queued; pool: 45 free, 29 busy\nMachine: RAM 4.7 GB\n\nAll sessions\n"
                "| session | repo | for | status | progress | left | latest |\n|---|---|---|---|---|---|---|\n%s\nTasks\n\nNeeds you\n\nComing up\n- Release v1.2: finish pr, then release\n" % (len(goals), rows))

    def summ(text, scripts=MON, cwd=repo):
        code = "import sys,time; sys.path.insert(0, %r); import hourly; print(hourly.summary(sys.stdin.read(), 0, int(time.time()), %r, True)[1])" % (scripts, repo)
        done = subprocess.run([sys.executable, "-c", code], input=text, cwd=cwd, env=env, capture_output=True, text=True)
        return done.stdout + (done.stderr if done.returncode else "")

    def tick(text):
        done = subprocess.run([sys.executable, os.path.join(MON, "hourly.py"), "tick", "--root", repo, "--now", str(int(time.time())), "--test-mail-env", env_file],
                              input=text, cwd=repo, env=env, capture_output=True, text=True)
        return done.stdout + done.stderr

    def part(body, head, nxt):
        return body.split(head)[1].split(nxt)[0] if head in body and nxt in body else ""

    prs([])
    # --- done line 1: the layout lives in the template
    base = summ(checkin([("A goal {{goals}} here", "g-one")]))
    check("Merged (today and since the last email):" in base and "{{goals}}" in base and base.count("{{goals}}") == 1, "a body that holds {{goals}} is printed as it is, never expanded")
    path = os.path.join(TPL, "hourly.txt")
    text = open(path, encoding="utf-8").read()
    open(path, "w", encoding="utf-8").write(text.replace("Merged (today and since the last email):", "Landed (today and since the last email):").replace("Coming up (", "Next up ("))
    edited = summ(checkin())
    check("Landed (today and since the last email):" in edited and "Next up (" in edited and "Merged (today" not in edited, "DONE1 editing a section heading in templates/hourly.txt shows in the next email with no code change")
    open(path, "w", encoding="utf-8").write(text)
    ptext = open(os.path.join(TPL, "page.txt"), encoding="utf-8").read()
    pcode = "import sys; sys.path.insert(0, %r); import page_text; print(page_text.build(%r, 'g-one', 'Keep it? options: \"keep\" / \"drop\"; recommended: keep', 'q1', 'toyrepo', 0)[1])" % (MON, repo)
    page1 = subprocess.run([sys.executable, "-c", pcode], cwd=repo, env=env, capture_output=True, text=True).stdout
    write(os.path.join(TPL, "page.txt"), ptext.replace("Question:", "Ask:").replace("Repo:", "Where:"))
    page2 = subprocess.run([sys.executable, "-c", pcode], cwd=repo, env=env, capture_output=True, text=True).stdout
    write(os.path.join(TPL, "page.txt"), ptext)
    check("Question: " in page1 and "Ask: " in page2 and "Where: toyrepo" in page2 and "Question:" not in page2, "DONE1 editing the labels and footer in templates/page.txt shows in the page with no code change")
    for broken in (ptext + "{{nope}}\n", ptext.replace("{{type}}", "")):
        write(os.path.join(TPL, "page.txt"), broken)
        page3 = subprocess.run([sys.executable, "-c", pcode], cwd=repo, env=env, capture_output=True, text=True).stdout
        check(page3 == page1, "DONE1 a broken page.txt (an unknown slot, an omitted section) still sends today's page text unchanged")
    os.remove(os.path.join(TPL, "page.txt"))
    page4 = subprocess.run([sys.executable, "-c", pcode], cwd=repo, env=env, capture_output=True, text=True).stdout
    write(os.path.join(TPL, "page.txt"), ptext)
    check(page4 == page1, "DONE1 a missing page.txt still sends today's page text unchanged")
    heads = ("Today you asked for", "Tasks in plan order", "Later, v1.2.0", "Critical path:", "What blocks what:", "No task number yet", "Unknown right now")
    open(path, "w", encoding="utf-8").write("".join(text.replace(h, h + " ZZ", 1) for h in heads[:1]) if False else __import__("functools").reduce(lambda t, h: t.replace(h, h + " ZZ", 1), heads, text))
    edited_all = summ(checkin())
    open(path, "w", encoding="utf-8").write(text)
    check(all((h + " ZZ") in edited_all for h in heads), "DONE1 editing each new section's heading in the template shows in the email with no code change")
    elsewhere = os.path.join(tmp, "elsewhere")
    shutil.copytree(os.path.join(copy, "skills", "workflow-monitoring"), elsewhere)
    check("Merged (today" in summ(checkin(), scripts=os.path.join(elsewhere, "scripts"), cwd=tmp), "the template folder is found from the script's own location, with no env and another working directory")
    for what, change in (("an unknown slot", text.replace("{{merged}}", "{{merged}}\n{{nope}}")), ("an omitted section", text.replace("\n{{merged}}", ""))):
        open(path, "w", encoding="utf-8").write(change)
        posts.clear()
        out = tick(checkin())
        check("hourly email held" in out and (not posts or posts[-1]["text"].startswith("Hourly summary held")) and not os.path.exists(os.path.join(repo, ".git", "loop", "hourly.json")) or "hash" not in json.load(open(os.path.join(repo, ".git", "loop", "hourly.json"))),
              "%s in the template holds the email as the bare line and stores no hash" % what)
        shutil.rmtree(os.path.join(repo, ".git", "loop", "hourly.json"), ignore_errors=True) if os.path.isdir(os.path.join(repo, ".git", "loop", "hourly.json")) else None
        for f in ("hourly.json", "mail-ledger.json"):
            os.path.exists(os.path.join(repo, ".git", "loop", f)) and os.remove(os.path.join(repo, ".git", "loop", f))
    open(path, "w", encoding="utf-8").write(text)
    os.rename(path, path + ".gone")
    gone = tick(checkin())
    os.rename(path + ".gone", path)
    check("hourly email held" in gone and "missing" in gone, "a missing template file holds the email and says why")
    for f in ("hourly.json", "mail-ledger.json"):
        os.path.exists(os.path.join(repo, ".git", "loop", f)) and os.remove(os.path.join(repo, ".git", "loop", f))

    # --- done lines 2, 3, 8: the plan and its tasks
    plan = "".join("## Group: G\n" + "\n".join("%d. Task %s | Gives %s | %s" % (n, nm, nm.lower(), rel) for n, nm, rel in
                    ((1, "One", "v1.1.0"), (2, "Two", "v1.1.0"), (3, "Three", "v1.1.0"), (4, "Four", "v1.1.0"), (5, "Five", "v1.1.0"), (9, "Nine", "v1.2.0"))) + "\n")
    write(os.path.join(repo, ".loop", "plan.md"), plan + "Order: 3, 1, 2\n")
    write(os.path.join(repo, ".loop", "tasks", "task-1.md"), "# Task One\n\n- Feature: F\n- Release: v1.1.0\n- Goals: g-one, g-two\n- Priority: 1\n")
    write(os.path.join(repo, ".loop", "tasks", "task-3.md"), "# Task Three\n\n- Feature: F\n- Release: v1.1.0\n- Goals: g-three\n")
    run_record("g-one", status="done", step="done", release="merged")
    run_record("g-two")
    body = summ(checkin([("Goal two", "g-two")]))
    sect = part(body, "Tasks in plan order", "Later, v1.2.0")
    order = [sect.find(x) for x in ("3. Task Three", "1. Task One", "2. Task Two", "4. Task Four", "5. Task Five")]
    check(all(i >= 0 for i in order) and order == sorted(order), "DONE2 five plan tasks are listed in plan order (the Order line first, then the file order)")
    check(sect.count("not started") >= 3 and "not tracked" not in body and "1 of 2 goals done" in sect and "0 of 0 goals done, not started" in sect,
          "DONE2 a task with no goals shows not started (never not tracked); a task with goals shows goals done of planned")
    check("9. Task Nine" in part(body, "Later, v1.2.0", "Critical path") and "9. Task Nine" not in sect, "a v1.2.0 task is listed under its own heading")
    write(os.path.join(repo, ".loop", "tasks", "task-1.md"), "# Task One\n\n- Release: v1.1.0\n- Goals: g-one, g-two\n- Priority: 1\n")
    write(os.path.join(repo, ".loop", "tasks", "task-2.md"), "# Task Two\n\n- Depends on: 1\n")
    write(os.path.join(repo, ".loop", "tasks", "task-3.md"), "# Task Three\n\n- Goals: g-three\n- Depends on: task-2\n")
    write(os.path.join(repo, ".loop", "tasks", "task-4.md"), "# Task Four\n\n- Needs: 3\n- Depends on: 1\n")
    write(os.path.join(repo, ".loop", "tasks", "task-5.md"), "# Task Five\n\n- Needs: 2\n- Priority: 2\n")
    body = summ(checkin([("Goal two", "g-two")]))
    sect, crit, tree = part(body, "Tasks in plan order", "Later, v1.2.0"), part(body, "Critical path:", "What blocks what:"), part(body, "What blocks what:", "Goals (")
    check("1 Task One" in crit and crit.find("1 Task One") < crit.find("2 Task Two") < crit.find("3 Task Three"), "DONE3 the critical-path line is the longest chain of unfinished tasks, from Depends on")
    check("- 1 Task One" in tree and "  blocks 2 Task Two" in tree and "    blocks 3 Task Three" in tree, "DONE3 the what-blocks-what tree shows both levels of a two-deep chain")
    check("blocked by 2 Task Two" in " ".join(sect.split()) and "blocks 2 Task Two" in " ".join(sect.split()) and "\U0001f525" in sect and "rank 1" in sect and "blocked by 1 Task One" in " ".join(sect.split()),
          "DONE3 Blocked by, Blocks, the fire rank and Depends on over Needs (task 4 waits on 1, not 3) come from the task files")
    check("rank 2" in sect and "blocked by 2 Task Two" in " ".join(sect.split()), "a task with only Needs falls back to it, and Priority sets the rank order")
    write(os.path.join(repo, ".loop", "tasks", "task-3.md"), "# Task Three\n\n- Depends on: task-4\n- Goals: g-three\n")
    write(os.path.join(repo, ".loop", "tasks", "task-4.md"), "# Task Four\n\n- Depends on: 3, v110-fast\n")
    cyc = summ(checkin())
    check("(cycle)" in cyc and "A cycle in Depends on" in cyc and "v110-fast, which names no plan task" in " ".join(cyc.split()), "a cycle is named and never looped on, and a dependency naming no plan task is named in Unknown right now")
    write(os.path.join(repo, ".loop", "tasks", "task-3.md"), "# Task Three\n\n- Goals: g-three\n")
    write(os.path.join(repo, ".loop", "tasks", "task-4.md"), "# Task Four\n\n" + "- Depends on: 1\n" * 3 + ("x" * 5000 + "\n"))
    big = summ(checkin())
    check(len(part(big, "Tasks in plan order", "Later, v1.2.0").splitlines()) <= 100 and "{{" not in big and max(len(x) for x in big.splitlines()) <= 60, "the Tasks section stays within 100 lines and 60 columns with a hostile task file")
    write(os.path.join(tmp, "leak.md"), "# Leaked task\n\n- Depends on: 1\n")
    os.symlink(os.path.join(tmp, "leak.md"), os.path.join(repo, ".loop", "tasks", "task-6.md"))
    write(os.path.join(repo, ".loop", "tasks", "task-2.md"), "# Task Two\n\n- Depends on: 1, 99\n")
    long_plan = plan + "8. " + "Name " * 8 + "| " + "word " * 30 + "| v1.1.0\n9. Tail | x | v1.2.0\nOrder: 3, 1, 2\n"
    write(os.path.join(repo, ".loop", "plan.md"), long_plan)
    wide = summ(checkin())
    check("Leaked" not in wide and "depends on 99, which is not in the plan" in " ".join(wide.split()) and max(len(x) for x in wide.splitlines()) <= 60,
          "DONE8 a task file symlinked out of the repo is not read; a numeric dependency naming no plan task is named; indented lines stay within 60 columns")
    os.remove(os.path.join(repo, ".loop", "tasks", "task-6.md"))
    write(os.path.join(repo, ".loop", "plan.md"), plan + "Order: 3, 1, 2\n")
    outside = os.path.join(tmp, "outside-plan.md")
    write(outside, plan)
    os.remove(os.path.join(repo, ".loop", "plan.md"))
    gone_body = summ(checkin())
    check("plan missing" in " ".join(gone_body.split()) and "Task One" not in gone_body, "DONE8 a plan only outside the repo shows its tasks as missing, never read")
    os.symlink(outside, os.path.join(repo, ".loop", "plan.md"))
    link_body = summ(checkin())
    check("plan missing" in " ".join(link_body.split()) and "Task One" not in link_body, "DONE8 a .loop/plan.md symlinked to a file outside the repo is not read")
    os.remove(os.path.join(repo, ".loop", "plan.md"))
    real_plan = open(os.path.join(top, ".loop", "plan.md"), encoding="utf-8").read()
    order = real_plan.split("## Order", 1)[-1].split("\n## ", 1)[0]
    check(__import__("hashlib").sha256(open(os.path.join(top, ".loop", "plan.md"), "rb").read()).hexdigest() == "6167e6c121394256cfae7f5c6400213bcdc864f593db77222caa3c234d1fe501"
          and all(g in real_plan for g in ("- Group 1, See it:", "- Group 2, Steer it:", "- Group 3, Fast and cheap:", "- Group 4, Less friction:", "## Group 5 (new)"))
          and "## Order" in real_plan and "docs-viewer" in order and "cut-v110" in order,
          "DONE8 the repo's own .loop/plan.md holds the approved v1.1.0 plan: its groups, order line, tasks and planned goals")
    srcs = [open(os.path.join(MON, n), encoding="utf-8").read() for n in ("plan_view.py", "hourly.py")]
    check(not re.search(r"Documents|\.claude|expanduser|\bHOME\b", srcs[0]) and "owner_rows" in srcs[0], "DONE8 plan_view reads only the repo (no home or Documents path) and its owner records through auto.owner_rows")
    clear_runs()
    for f in os.listdir(os.path.join(repo, ".loop", "tasks")):
        os.remove(os.path.join(repo, ".loop", "tasks", f))
    write(os.path.join(repo, ".loop", "plan.md"), plan + "Order: 1\n")

    # --- done line 4: goal.py new --task and the Goals table
    git("add", "-A")
    git("commit", "-qm", "plan")
    tree_dir = os.path.join(repo, ".git", "loop", "worktrees", "demo")
    git("worktree", "add", "-q", "-b", "loop/demo", tree_dir)
    done = subprocess.run([sys.executable, GOAL, "new", "demo", "--here", "--goal", "Demo goal", "--done", "Given a, when b, then c.", "--touches", "skills", "--task", "2"],
                          cwd=tree_dir, env=dict(env, LOOP_ROLE="worker"), capture_output=True, text=True)
    goal_text = open(os.path.join(tree_dir, ".loop", "goals", "demo.md"), encoding="utf-8").read() if os.path.exists(os.path.join(tree_dir, ".loop", "goals", "demo.md")) else ""
    state = json.load(open(os.path.join(runs_dir, "demo.json"))) if os.path.exists(os.path.join(runs_dir, "demo.json")) else {}
    bad = subprocess.run([sys.executable, GOAL, "new", "demo2", "--here", "--goal", "x", "--done", "Given a, when b, then c.", "--task", "two"], cwd=tree_dir, env=dict(env, LOOP_ROLE="worker"), capture_output=True, text=True)
    zero = subprocess.run([sys.executable, GOAL, "new", "demo3", "--here", "--goal", "x", "--done", "Given a, when b, then c.", "--task", "0"], cwd=tree_dir, env=dict(env, LOOP_ROLE="worker"), capture_output=True, text=True)
    check("FROZEN demo" in done.stdout and "\n- Task: 2\n" in goal_text and goal_text.index("- Slug: demo") < goal_text.index("- Task: 2") and state.get("task") == 2 and bad.returncode != 0 and zero.returncode != 0,
          "DONE4 goal.py new --task 2 records the task in the goal file and the run state, and a task that is not a number is refused")
    sys.path.insert(0, os.path.join(top, "skills", "workflow-delivery", "scripts"))
    import proctree  # noqa: E402
    try:
        formatted = proctree.TEMPLATE.format(goal="g", slug="x", touches="t", eta="60 active minutes", done="1. one")
    except KeyError as err:
        formatted = "KeyError %s" % err
    check("- Slug: x\n- Touches: t" in formatted and "Task" not in formatted, "DONE4 the goal-file TEMPLATE still formats with the five fields it always had (no required task key)")
    run_record("lone", step="build")
    body = summ(checkin([("Demo goal", "demo"), ("Lone goal", "lone")]))
    goals = part(body, "Goals (", "No task number yet")
    check("task 2, repo" in " ".join(goals.split()) and "task (—)" in goals, "DONE4 the Goals table shows each goal's task; a goal with none shows the dash")
    check("No task number yet (1):" in body and "- lone" in part(body, "No task number yet", "Unknown right now") and "- demo" not in part(body, "No task number yet", "Unknown right now"), "DONE4 a goal with no task is listed under no task number yet")
    check(max(len(x) for x in body.splitlines()) <= 60 and "machine" in goals and "worker" in goals, "each goal row's detail line names task, repo, machine and worker within 60 columns")
    git("worktree", "remove", "--force", tree_dir)
    clear_runs()

    # --- done line 5: marks
    run_record("with-link", step="pr", pr="https://example.test/pull/7")
    run_record("by-text", step="pr")
    run_record("nowhere", step="pr")
    run_record("early", step="build")
    run_record("merged-run", step="done", status="done", release="merged")
    prs([{"number": 8, "headRefName": "loop/by-text", "mergedAt": "2020-01-01T00:00:00Z"}])
    gl = [("With link", "with-link"), ("By text", "by-text"), ("Nowhere", "nowhere"), ("Early", "early"), ("Merged run", "merged-run")]
    body = summ(checkin(gl))
    flat = " ".join(part(body, "Goals (", "No task number yet").split())
    unk = " ".join(part(body, "Unknown right now", "Releases (").split())
    check(re.search(r"By text \(by-text\): running ≈", flat) and re.search(r"Nowhere \(nowhere\): running ❓", flat), "DONE5 a goal matched to a pull request only by text search is marked ≈; one not found is marked ❓")
    check(re.search(r"With link \(with-link\): running,", flat) and re.search(r"Early \(early\): running,", flat) and re.search(r"Merged run \(merged-run\): running,", flat),
          "DONE5 a goal with a linked pull request shows no mark, and neither does a goal not yet at its pr step")
    check("≈ matched" in unk and "by-text" in unk and "❓ no pull request found" in unk and "nowhere" in unk and "with-link" not in unk, "DONE5 each kind is named in Unknown right now with its goals")
    gh_fails()
    body = summ(checkin(gl))
    check("gh did not answer" in " ".join(part(body, "Unknown right now", "Releases (").split()) and "≈" not in part(body, "Goals (", "No task number yet"), "DONE5 when gh does not answer, no text match is made and the unknown says so")
    prs([])
    clear_runs()

    # --- done line 6: today you asked for
    def ask(text, via="", delegated=None, stamp_back=0):
        code = ("import sys,types,time; sys.path.insert(0, %r); import auto; auto.stamp=lambda: time.strftime('%%Y-%%m-%%dT%%H:%%M:%%SZ', time.gmtime(time.time()-%d)); "
                "auto.add_owner_words(types.SimpleNamespace(delegated=%r, via=%r, doc2=%r, text=%r), [])" % (MON, stamp_back, delegated, via, "r1" if delegated else None, text))
        subprocess.run([sys.executable, "-c", code], cwd=repo, env=env, check=True, capture_output=True, text=True)

    body = summ(checkin())
    check("unknown here" in " ".join(part(body, "Today you asked for", "Tasks in plan").split()), "DONE6 with no owner records on this machine the section says unknown here, never an empty list")
    ask("build the email templates first")
    ask("relayed by the console", via="top")
    ask("a delegated ruling", via="top", delegated="TD1")
    ask("merge 6011")
    ask("Merge strategy for the plan file?")
    ask("an ask from two days ago", stamp_back=2 * 86400 + 3600)
    body = summ(checkin())
    asked = " ".join(part(body, "Today you asked for", "Tasks in plan").split())
    check("(2)" in body.split("Today you asked for")[1][:6] and "o1: build the email templates first" in asked and "Merge strategy" in asked and "relayed" not in asked and "delegated" not in asked and "merge 6011" not in asked and "two days" not in asked,
          "DONE6 today's own ask is listed; a relayed row, a delegated row, an approval and an older day's ask are not")
    nothing = os.path.join(repo, ".git", "loop", "owner-words.tsv")
    os.remove(nothing)
    ask("an older ask", stamp_back=3 * 86400)
    check("none today" in " ".join(part(summ(checkin()), "Today you asked for", "Tasks in plan").split()), "DONE6 owner records with no ask today say none today")
    os.remove(nothing)
    ask("a secret ask about zebrafoo here")

    # --- done line 7: the private-name scan
    write(names, "zebrafoo\n")
    for f in ("hourly.json", "mail-ledger.json"):
        os.path.exists(os.path.join(repo, ".git", "loop", f)) and os.remove(os.path.join(repo, ".git", "loop", f))
    posts.clear()
    out = tick(checkin())
    stored = "".join(open(os.path.join(repo, ".git", "loop", f), encoding="utf-8").read() for f in ("hourly.json", "mail-ledger.json") if os.path.exists(os.path.join(repo, ".git", "loop", f)))
    check("zebrafoo" not in out and "zebrafoo" not in stored and "zebrafoo" not in json.dumps(posts) and all(p["text"].startswith("Hourly summary held") for p in posts)
          and "hourly email held" in out and "asked" in out and "hash" not in stored, "DONE7 a refused word in Today you asked for sends nothing but the bare line, names the place not the word, and stores no hash")
    write(names, "# none\n")
    os.remove(nothing)

    # --- the package, sizes, the real owner file
    check(all(os.path.getsize(os.path.join(top, "skills", "workflow-monitoring", "scripts", n)) <= 20480 for n in ("hourly.py", "plan_view.py", "mail_template.py", "page_text.py", "page.py"))
          and os.path.getsize(os.path.join(top, "skills", "workflow-delivery", "scripts", "goal.py")) <= 20480, "the scripts stay within their size cap")
    check(os.path.isfile(os.path.join(top, "skills", "workflow-monitoring", "templates", "hourly.txt")) and os.path.isfile(os.path.join(top, "skills", "workflow-monitoring", "templates", "page.txt")), "DONE1 both templates sit in the skill's templates folder")
    after = (os.path.getsize(real_words), os.path.getmtime(real_words)) if real_words and os.path.exists(real_words) else None
    check(before == after, "no real owner record was written (size and mtime unchanged)")
server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
