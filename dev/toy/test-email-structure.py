#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/email_sources.py skills/workflow-monitoring/scripts/email_model.py skills/workflow-monitoring/scripts/mail_html.py skills/workflow-monitoring/scripts/page_send.py skills/workflow-monitoring/scripts/page_text.py skills/workflow-monitoring/scripts/hourly.py skills/workflow-monitoring/scripts/page.py skills/workflow-monitoring/templates/structure.txt skills/workflow-monitoring/templates/hourly.txt skills/workflow-monitoring/templates/page.txt skills/workflow-health/scripts/mail.py
"""hourly-email-match-example: both emails in the approved structure. A fixture check-in is rendered into the plain-text body and the attached HTML page and every
heading, column and mark is checked against templates/structure.txt, in order, with a distinct sentinel in each column; the attachment rides the SMTP message and the
Cloudflare JSON and nothing changes for a caller that sends none; a name only in the attachment holds the mail; the hash holds an hour, a day and 30 days later and moves with
every real change. Fixtures, a local stub for the sender and a temp HOME only: no real mail, no private example."""
import base64
import email as emaillib
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
MON = os.path.join(top, "skills", "workflow-monitoring", "scripts")
HEALTH = os.path.join(top, "skills", "workflow-health", "scripts")
failed, posts, stub = [], [], {"status": 200, "codes": []}
ADDR, FAKE, H = "owner.fixture@example.test", "zebrafoo", 3600


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        posts.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}"))
        code = stub["codes"].pop(0) if stub["codes"] else stub["status"]
        body = (b'{"success": true, "result": {}}' if code == 200 else json.dumps({"success": False, "errors": [{"code": 1, "message": "echo " + FAKE + json.dumps(posts[-1])[:40]}]}).encode())
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()
CHECKIN = ("2 running, 1 waiting on you, 3 queued; pool: 45 free, 29 busy\nMachine: RAM 4.7 GB\n  goals\n\nAll sessions\n| session | repo | for | status | progress | left | latest |\n|---|---|---|---|---|---|---|\n"
           "%s"  # hourly-email-live-sources: no goal row; the goals (fix-flag, late-one) exist only as run records, so only the live source can name them
           "\nTasks\n\nNeeds you\n1. fix-flag asks: keep the old flag?; options: \"keep\" / \"drop\"; recommended: keep [blocks nothing]\n\nComing up\n- Release v1.2: finish pr, then release\n")

with tempfile.TemporaryDirectory() as tmp:
    tmp = os.path.realpath(tmp)
    repo, names, env_file, gh = (os.path.join(tmp, n) for n in ("repo", "names.txt", "mail.env", "gh"))
    subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
    os.makedirs(os.path.join(repo, ".loop", "tasks"))
    os.makedirs(os.path.join(repo, ".git", "loop", "runs"))
    open(os.path.join(repo, ".loop", "plan.md"), "w").write("## Group: G\n1. Task One | Gives one | v1.1.0\n2. Task Two | Gives two | v1.1.0\n3. Task Three | Gives three | v1.2.0\nOrder: 1, 2, 3\n")
    open(os.path.join(repo, ".loop", "tasks", "task-1.md"), "w").write("# Task One\n\n- Goals: fix-flag\n- Priority: 1\n")
    open(os.path.join(repo, ".loop", "tasks", "task-2.md"), "w").write("# Task Two\n\n- Depends on: 1\n")
    open(names, "w").write("# none\n")
    open(env_file, "w").write("DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % ADDR)
    os.chmod(env_file, 0o600)
    open(os.path.join(tmp, "flow.json"), "w").write(json.dumps({"notify_email": True}))
    open(gh, "w").write("#!/bin/sh\necho '[]'\n")
    os.chmod(gh, 0o755)
    items = os.path.join(tmp, "owner-items.txt")
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=os.path.join(tmp, "flow.json"), LOOP_PRIVATE_NAMES=names, LOOP_HOURLY_GH=gh, DIGEST_MAIL_RETRY_SECONDS="0", DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1],
               LOOP_OWNER_ITEMS=items, LOOP_MACHINE_NAME="mac")
    for key in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "LOOP_ROLE", "LOOP_MAIL_ENV", "GIT_DIR", "LOOP_POD_ID", "LOOP_SESSION_QUIET", "CLAUDE_SESSION_ID"):
        env.pop(key, None)
    os.environ.update(env)
    sys.path.insert(0, MON)
    sys.path.insert(0, HEALTH)
    import email_model as em  # noqa: E402
    import mail_html as mh  # noqa: E402
    import mail as mailmod  # noqa: E402
    T0 = 1_800_000_000 // H * H + 120

    # The live sources (hourly-email-live-sources): goals are run records stamped relative to each call's `now`, needs the file
    # LOOP_OWNER_ITEMS names; the check-in text gives the header line only.
    iso = lambda at: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))
    LIVE = {"fix-flag": dict(goal="Fix the flag", step="build", eta=100, spent=30), "late-one": dict(goal="A late goal", step="plan", eta=60, spent=90)}
    NEED = '1. repo fix-flag asks: keep the old flag?; options: "keep" / "drop"; recommended: keep [blocks nothing]\n'
    made = set()

    def sources(now, goals, need):
        runs = os.path.join(repo, ".git", "loop", "runs")
        for slug in made - set(goals):
            os.path.exists(os.path.join(runs, slug + ".json")) and os.remove(os.path.join(runs, slug + ".json"))
        made.clear()
        for slug, g in goals.items():
            rec = dict(slug=slug, goal=g["goal"], status="running", step=g["step"], worker="session", session={"name": "w-" + slug}, updated=iso(now - 60),
                       log=[iso(now - g.get("spent", 10) * 60) + " start " + g["step"]], **g.get("more", {}))
            g.get("eta") and rec.update(eta={"minutes": g["eta"]})
            open(os.path.join(runs, slug + ".json"), "w").write(json.dumps(rec))
            made.add(slug)
        open(items, "w").write(need)

    def body_and_html(text=None, now=T0, root=repo, goals=None, need=None):
        root == repo and sources(now, LIVE if goals is None else goals, NEED if need is None else need)
        subject, body, html, view = em.hourly(text or CHECKIN % "", now, root, True)
        return subject, body, html, view

    st = mh.structure()
    heads = [h for h, _ in st["hourly"]["parts"]]
    subject, body, html, view = body_and_html()
    # --- structure: headings, columns, marks, in order
    pos = [body.find(h) for h in heads]
    check(all(i >= 0 for i in pos) and pos == sorted(pos) and body.startswith(st["hourly"]["head"] + " ") and heads[-5:] == st["hourly"]["extras"], "the hourly body holds every heading of structure.txt, in its order, under the head mark, the five ruled extra sections after the example's")
    hp = [html.find("<h2>%s</h2>" % h) for h in heads]
    check(all(i >= 0 for i in hp) and hp == sorted(hp), "the attached HTML holds every heading of structure.txt, in its order")
    for heading, cols in st["hourly"]["parts"]:
        if cols:
            ths = re.findall(r"<th>([^<]*)</th>", html[html.find("<h2>%s</h2>" % heading):])[:len(cols)]
            check([t.replace("&#x27;", "'") for t in ths] == cols, "the HTML table under %s has its columns in order" % heading.split(" ", 1)[1])
    check(subject.startswith(st["hourly"]["subject"] + " [") and "<table>" in html and "<script" not in html and "http" not in html.replace("http://www", ""), "the subject starts with its mark; the HTML has real tables, no script and no link")
    # --- sentinels: a distinct value in each column lands in that column in the body and the HTML
    sent = {"head": "HEADSENT", "mach": "MACHSENT", "critical": ["CRITSENT"], "tree": ["TREESENT"], "repo": "REPOSENT", "next": "NEXTSENT",
            "needs": [dict(rank="R1", decision="DECSENT", repo="NREPO", blocks="NBLK", waited="NWAIT")],
            "releases": [dict(rel="RELSENT", bar="RBAR", done=["DONESENT"], rows=[dict(rank="TRANK", name="TNAME", what="TWHAT", repo="TREPO", goals="TGOALS", bar="TBAR", by="TBY", blocks="TBLOCKS", status="TSTAT")])],
            "goals": [dict(st="GST", goal="GGOAL", repo="GREPO", mw="GMW", step="GSTEP", bar="GBAR", eta="GETA", by="GBY", status="running", slug="s")], "n_more": 0,
            "merged": [dict(pr="MPR", goal="MGOAL", repo="MREPO")], "merged_ok": True, "merged_more": 0, "unknown": ["UNKSENT"], "missed": 3, "asked": ["ASKSENT"], "slipped": ["SLIPSENT"], "later": [dict(rank="LRANK", name="LNAME", what="LWHAT", repo="LREPO", goals="LGOALS", bar="LBAR", by="LBY", blocks="LBLOCKS", status="LSTAT")], "untasked": ["UNTASKSENT"], "rel_lines": ["RELLINE"], "coming": ["COMINGSENT"]}
    hh = mh.render("hourly", sent)
    cells = lambda sec, n: re.findall(r"<td>([^<]*)</td>", hh[hh.find("<h2>%s</h2>" % sec):])[:n]
    check(cells(heads[1], 5) == ["R1", "DECSENT", "NREPO", "NBLK", "⏱️ NWAIT"] and cells(heads[3], 9) == ["TRANK", "TNAME", "TWHAT", "TREPO", "TGOALS", "TBAR", "TBY", "TBLOCKS", "TSTAT"]
          and cells(heads[4], 8) == ["GST", "GGOAL", "GREPO", "GMW", "GSTEP", "GBAR", "GETA", "GBY"] and cells(heads[5], 3) == ["MPR", "MGOAL", "MREPO"] and cells(heads[8], 9) == ["LRANK", "LNAME", "LWHAT", "LREPO", "LGOALS", "LBAR", "LBY", "LBLOCKS", "LSTAT"] and all(x in hh for x in ("ASKSENT", "SLIPSENT", "UNTASKSENT", "RELLINE", "COMINGSENT")), "a distinct sentinel in each column of each table, and in each of the five ruled extra sections, lands in its place in the HTML")
    txt = em.lines(sent)
    check("DECSENT" in txt["needs"] and "TNAME" in txt["tasks"] and "TWHAT" in txt["tasks"] and "GGOAL" in txt["goals"] and "GMW" in txt["goals"] and "GETA" in txt["goals"] and "MGOAL" in txt["merged"] and "UNKSENT" in txt["unknown"] and "ASKSENT" in txt["asked"] and "SLIPSENT" in txt["slipped"] and "3 hour(s)" in txt["slipped"] and "LNAME" in txt["later"] and "LWHAT" in txt["later"] and "UNTASKSENT" in txt["untasked"] and "RELLINE" in txt["releases"] and "COMINGSENT" in txt["releases"],
          "the same sentinels land in the matching sections of the plain-text body")
    # --- the 🔥 rank: the chain behind an item, then a late item behind it, a Priority line overrides; needs rows follow the task of the goal they name
    import plan_view  # noqa: E402
    chain = [{"n": 1, "blocks": [3], "planned": 1, "done": 0}, {"n": 2, "blocks": [3, 4], "planned": 0, "done": 0}, {"n": 3, "blocks": [4], "planned": 2, "done": 0}, {"n": 4, "blocks": [], "planned": 1, "done": 0}]
    ah = plan_view.behind(chain)
    check(ah[2][0] == {3, 4} and ah[2][1] == 3 and ah[1][0] == {3, 4} and ah[4] == (set(), 0), "the chain behind a task counts every task that waits on it through the whole chain, and the goals still to finish behind it")
    goals_ = [{"slug": "g-a"}, {"slug": "g-b"}]
    pv_ = {"task_of": {"g-a": 1, "g-b": 2}}
    rows_ = em.needs_rows(["1. g-a asks: x?", "2. g-b asks: y?"], goals_, pv_, {1: (set(), 0), 2: ({3, 4}, 2)}, set(), "r")
    check([r["decision"][:3] for r in rows_] == ["g-b", "g-a"] and rows_[0]["rank"] == "🔥1" and rows_[0]["blocks"] == "4" and rows_[1]["blocks"] == "0", "needs-you rows are ranked by what each holds up, the one with the longer chain first")
    rows_ = em.needs_rows(["1. g-a asks: x?", "2. g-b asks: y?"], goals_, pv_, {1: ({3}, 0), 2: ({4}, 0)}, {4}, "r")
    check(rows_[0]["decision"].startswith("g-b"), "with equal chains the one with a late item behind it comes first")
    rows_ = em.needs_rows(["1. other asks: x?", "2. g-b asks: y?"], goals_, pv_, {2: ({3}, 0)}, set(), "r")
    check(rows_[0]["decision"].startswith("g-b") and rows_[1]["blocks"] == "—", "a need that names no goal of the plan ranks last and shows a dash for blocks")
    rrepo = os.path.join(tmp, "rrepo")
    subprocess.run(["git", "init", "-q", "-b", "main", rrepo], check=True)
    os.makedirs(os.path.join(rrepo, ".loop", "tasks"))
    os.makedirs(os.path.join(rrepo, ".git", "loop", "runs"))
    open(os.path.join(rrepo, ".loop", "plan.md"), "w").write("1. Alpha | a | v1.1.0\n2. Beta | b | v1.1.0\n3. Gamma | c | v1.1.0\n4. Delta | d | v1.1.0\n")
    for n, dep in ((2, ""), (3, "- Depends on: 2\n"), (4, "- Depends on: 3\n- Priority: 1\n")):
        open(os.path.join(rrepo, ".loop", "tasks", "task-%d.md" % n), "w").write("# T%d\n\n%s" % (n, dep))
    _, rb, _, _ = em.hourly(CHECKIN % "", T0, rrepo, True)
    flat_r = " ".join(rb.split())
    check(flat_r.find("🔥1 4. Delta") >= 0 and flat_r.find("🔥2 2. Beta") > 0 and flat_r.find("🔥3 3. Gamma") > 0, "a task with a Priority line ranks first, then the one with the longer chain behind it, then the next")
    # --- the page's waiting and blocks
    open(os.path.join(rrepo, ".loop", "tasks", "task-2.md"), "w").write("# T2\n\n- Goals: pg-goal\n")
    page_text_m = __import__("page_text")
    pmod = page_text_m.model(rrepo, "pg-goal", "pg-goal asks: ok?; options: \"a\" / \"b\"; recommended: a", "q-5", "r", 0, T0 - 7300, T0)
    check(pmod["fields"][3] == "⏱️ 2h" and pmod["fields"][4] == "2" and page_text_m.model(rrepo, "pg-goal", "pg-goal asks: ok?", "q-5", "r", 0)["fields"][3] == "⏱️ new" and page_text_m.model(rrepo, "none-goal", "x asks: ok?", "q", "r", 0, T0 - 90, T0)["fields"][3:5] == ["⏱️ 1m", "—"],
          "the page's Waiting is the time since the item was first paged, and Blocks the chain behind its task, each a dash or 'new' when there is no source")
    # --- marks, bars, widths
    check(em.bar(3, 10).startswith("▓▓▓░░░░░░░ 30%") and em.bar(0, 0) == "—" and len(em.bar(1, 3).split(" ")[0]) == 10, "a progress bar is 10 blocks of ▓ and ░ with its percentage, a dash with nothing to count")
    check(all(m in st["marks"]["status"] for m in ("🟢", "🔴", "🟡")) and "🔴" in body and "🟢" in body and st["marks"]["rank"] in body, "the status marks and the rank mark of structure.txt are the ones the body uses")
    check(max(em.cols(x) for x in body.splitlines()) <= 60 and em.cols("🔥") == 2 and em.cols("⚠️") == 2 and em.cols("⏸️") == 2, "every body line is at most 60 display columns (an emoji counts 2, a variation selector 0)")
    hostile = dict(LIVE, **{"hos-1": dict(goal="Pi|pe 🔥🔥 " + "N" * 90 + ' <script>alert(1)</script> "', step="build")})
    s2, b2, h2, v2 = body_and_html(goals=hostile)
    check(max(em.cols(x) for x in b2.splitlines()) <= 60 and "<script>alert" not in h2 and "&lt;script&gt;" in h2 and "&quot;" in h2, "a hostile goal name stays within 60 columns, and its tag and quote are escaped in the HTML")
    many = dict(LIVE, **{"g-%d" % i: dict(goal="Goal %d" % i, step="build") for i in range(300)})
    s3, b3, h3, v3 = body_and_html(goals=many)
    check(b3.count("\n") < 400 and "... 262 more" in b3 and len(h3) < 262144, "a long list is cut to 40 rows with a '... N more' row, and the HTML stays under 256 KB")
    check("<p>... 262 more</p>" in h3 and h3.count("(g-") == 39, "the attached HTML writes the same '... N more' row as the body under a cut goals list")
    m5 = em.build(CHECKIN % "", T0, repo, True)
    m5["merged"], m5["merged_more"], m5["later_more"] = m5["merged"][:1] or [dict(pr="#1", goal="g — t", repo="r")], 7, 3
    h5 = mh.render("hourly", m5)
    check("<p>... 7 more</p>" in h5 and "<p>... 3 more</p>" in h5, "the attached HTML writes a '... N more' row under a cut merged list and a cut later list")
    plan_file = os.path.join(repo, ".loop", "plan.md")
    keep_plan = open(plan_file).read()
    open(plan_file, "w").write("".join("%d. Task %d | Gives %d | v1.1.0\n" % (i, i, i) for i in range(1, 61)))
    s6, b6, h6, v6 = body_and_html()
    open(plan_file, "w").write(keep_plan)
    check("... 20 more" in b6 and "<p>... 20 more</p>" in h6 and b6.count("🔥") <= 45, "a release with 60 open tasks lists 40 and says '... 20 more' in the body and the attachment")
    capl = em.capped(["x%d" % i for i in range(100)])
    check(len(capl) == 41 and capl[-1] == "... 60 more" and em.capped(["a", "b"]) == ["a", "b"], "a long critical path, tree, unknown or no-task list is cut at 40 with '... N more'")
    big = dict(m5, goals=[dict(m5["goals"][0] if m5["goals"] else dict(st="🟢", goal="g", repo="r", mw="m", step="s", bar="b", eta="e", by="—"), goal="G" * 400)] * 3000)
    hb = mh.render("hourly", big)
    check(len(hb.encode("utf-8")) <= 262144 and hb.endswith("</html>") and "cut at 256 KB" in hb, "an attachment over 256 KB is cut at a row boundary, says so, and is still a closed HTML page")
    import html.parser as hp
    stk, bad = [], []

    class Bal(hp.HTMLParser):
        def handle_starttag(self, tag, attrs):
            tag in ("meta", "br") or stk.append(tag)

        def handle_endtag(self, tag):
            stk and stk[-1] == tag and stk.pop() or bad.append(tag)
    Bal().feed(hb)
    check(not stk and not bad, "a cut attachment ends in balanced tags: every opened element is closed in order")
    needs15 = NEED.replace("1. repo fix-flag asks:", "".join("%d. repo need-%d asks: pick %d?; options: \"a\" / \"b\"; recommended: a [blocks nothing]\n" % (i, i, i) for i in range(1, 15)) + "15. repo fix-flag asks:")
    s7, b7, h7, v7 = body_and_html(need=needs15)
    need_sec = b7.split("⚠️ NEEDS YOU")[1].split("🔗 WHAT")[0]
    check("... 3 more in the owner items" in need_sec and need_sec.count("asks:") == 12 and "<p>... 3 more in the owner items</p>" in h7, "a check-in with 15 owner items shows 12 and says '... 3 more in the check-in' in the body and the attachment")
    check(body_and_html(need=needs15.replace("need-14 asks: pick 14?", "need-14 asks: pick 99?"))[3] != v7, "a change in an owner item past the cut changes the hash input, so it is mailed")
    g_a = body_and_html(goals=many)[3]
    g_b = body_and_html(goals=dict(many, **{"g-250": dict(many["g-250"], more={"hold_at": iso(T0 - 600)})}))[3]
    check(g_a != g_b and g_a == body_and_html(goals=many)[3], "a goal past the 40-row cut that changes state changes the hash input, and the same check-in hashes the same")
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'a check-in with 18 coming-up lines shows 15 and says '... 3 more' in the body and the attachment' (Coming up prints the deferred line)
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'a release with 45 checked-in tasks lists 40 and says '... 5 more' in the body and the attachment' (Releases prints the deferred line)
    real_asks = em.plan_view.asks
    em.plan_view.asks = lambda root, now: [("o%d" % i, "ask %d" % i) for i in range(20)]
    s10, b10, h10, v10 = body_and_html()
    em.plan_view.asks = real_asks
    check("... 5 more" in b10.split("🗣️ TODAY YOU ASKED FOR")[1].split("⏰")[0] and "<li>... 5 more</li>" in h10, "twenty asks of the day show 15 and say '... 5 more' in the body and the attachment")
    s11, b11, h11, v11 = body_and_html(goals=dict(LIVE, **{"fix-flag": dict(LIVE["fix-flag"], more={"task": 3})}))
    check("goal fix-flag records task 3, but task 1 lists it" in " ".join(b11.split("❓ UNKNOWN RIGHT NOW")[1].split("🗣️")[0].split()), "a goal whose run record names another task than the task file that lists it is named under Unknown right now")
    keep_plan2 = open(plan_file).read()
    open(plan_file, "w").write("".join("%d. Task %d | Gives %d | v1.2.0\n" % (i, i, i) for i in range(1, 46)))
    v_a = body_and_html()[3]
    open(plan_file, "w").write("".join("%d. Task %d%s | Gives %d | v1.2.0\n" % (i, i, " renamed" if i == 44 else "", i) for i in range(1, 46)))
    v_b = body_and_html()[3]
    open(plan_file, "w").write(keep_plan2)
    check(v_a != v_b, "a change in a Later task past the 40-row cut changes the hash input, so it is mailed")
    import signal

    def too_slow(*_):
        raise TimeoutError("fit took over 2 seconds")
    signal.signal(signal.SIGALRM, too_slow)
    signal.alarm(2)
    try:
        fitted = em.fit("x" * 200000 + " y", 3)
    except TimeoutError:
        fitted = ["x" * 999]
    finally:
        signal.alarm(0)
    check(max(em.cols(x) for x in fitted) <= 60, "a 200000-character word with no spaces is cut at once, not trimmed one character at a time")
    m_miss = dict(m5, missed=3)
    check("No email went for 3 hour(s)." in mh.render("hourly", m_miss), "the attachment names a missed hour count like the body does")
    m12 = em.build(CHECKIN % "", T0, repo, True)
    m12["releases"] = [dict(m12["releases"][0] if m12["releases"] else dict(rel="v1.1.0", bar="░░░░░░░░░░ 0%", rows=[], more=0), done=["Done %d" % i for i in range(12)])]
    b12 = em.lines(m12)["tasks"]
    check("… 4 more" in b12 and "Done 7" in b12 and "Done 8" not in b12 and all("Done %d" % i in mh.render("hourly", m12) for i in range(12)), "twelve done tasks show eight names and '… 4 more' in the body, and all twelve in the attachment")
    tasks_dir = os.path.join(repo, ".loop", "tasks")
    saved = {n: open(os.path.join(tasks_dir, n)).read() for n in os.listdir(tasks_dir)}
    keep_plan3 = open(plan_file).read()
    open(plan_file, "w").write("".join("%d. Task %d | Gives %d | v1.1.0\n" % (i, i, i) for i in range(1, 10)))
    for n in range(2, 10):
        open(os.path.join(tasks_dir, "task-%d.md" % n), "w").write("# Task %d\n\n- Depends on: 1\n" % n)
    s13, b13, h13, v13 = body_and_html()
    open(plan_file, "w").write(keep_plan3)
    for n in os.listdir(tasks_dir):
        os.remove(os.path.join(tasks_dir, n))
    for n, txt in saved.items():
        open(os.path.join(tasks_dir, n), "w").write(txt)
    check("blocks 2, 3, 4, 5, 6, 7 … 2 more" in " ".join(b13.split()) and "2, 3, 4, 5, 6, 7 … 2 more" in h13, "a task that holds up eight others shows six and '… 2 more' in its Blocks cell, in the body and the attachment")
    s14, b14, h14, v14 = body_and_html(goals=dict(LIVE, **{"m%d" % i: dict(goal="Mark goal %d" % i, step="pr") for i in range(10)}))
    check("no pull request found for: m0, m1, m2, m3, m4, m5, m6, m7 … 2 more" in " ".join(b14.split()), "ten goals with no pull request show eight names and '… 2 more' under Unknown right now")
    kept = hb.count("</tr>") + hb.count("</li>")
    cut_n = re.search(r"\.\.\. (\d+) more rows are cut at 256 KB", hb)
    old_max = mh.MAX_BYTES
    mh.MAX_BYTES = 10 ** 9
    whole = mh.render("hourly", big)
    mh.MAX_BYTES = old_max
    check(bool(cut_n) and int(cut_n.group(1)) > 0 and int(cut_n.group(1)) + kept == whole.count("</tr>") + whole.count("</li>"), "the 256 KB cut notice counts exactly the rows it dropped")
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'a task with 30 goal lines shows six and '... 24 more' in the body and the attachment, and a change in the 30th changes the hash input' (the check-in's Tasks lines feed the deferred Releases)
    machine_text = "pool " + "45 free of 64 slots " * 6 + "disk 80 percent used"
    m_mach = em.lines(dict(m5, mach=machine_text))["machine"]
    check(max(em.cols(x) for x in m_mach.split("\n")) <= 60 and len(m_mach.split("\n")) <= 3 and m_mach.startswith("   Mac: pool"), "a long machine line is wrapped to at most three lines of 60 columns")
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'a left-time cell of many spaced durations is read in under two seconds' (the check-in's goals table is read by no code now: email_model.table is gone)
    import page_text as pt_mod
    try:
        mdl = pt_mod.model(repo, "fix-flag", "keep it? options: \"a\" / \"b\"; recommended: a", "q1", "toyrepo", 0, "not-a-number", T0)
    except TypeError:
        mdl = None
    check(bool(mdl) and mdl["fields"][3] == "⏱️ new", "a non-numeric first stamp in notified.json counts as new, so the page is still sent")
    try:
        got_att = mailmod.attached({"name": "page-email.html", "type": "text/html", "text": "a\udc80b"})
    except UnicodeEncodeError:
        got_att = ("", "", b"")
    check(got_att[2] == b"a?b", "a lone surrogate in the attachment text is replaced, so the mail is still sent as on main")
    import page_send as ps_mod
    ACTION = "keep it? options: \"a\" / \"b\"; recommended: a"
    old_struct = mh.STRUCTURE
    mh.STRUCTURE = os.path.join(tmp, "no-such-structure.txt")
    sent_missing = ps_mod.compose(repo, "fix-flag", ACTION, "q1", "toyrepo", 0, mailmod, [], None, T0)
    mh.STRUCTURE = old_struct
    check(bool(sent_missing) and sent_missing[3] == "" and "An item waits on you" in sent_missing[1], "a missing structure.txt sends the bare page with no attachment, as main sent a page")
    real_model = pt_mod.model
    pt_mod.model = lambda *a, **k: (_ for _ in ()).throw(ValueError("odd action"))
    sent_odd = ps_mod.compose(repo, "fix-flag", ACTION, "q1", "toyrepo", 0, mailmod, [], None, T0)
    pt_mod.model = real_model
    check(bool(sent_odd) and sent_odd[3] == "" and "An item waits on you" in sent_odd[1], "an error building the full page sends the bare page with no attachment")
    real_build = pt_mod.build
    pt_mod.build = lambda *a, **k: (_ for _ in ()).throw(ValueError("bare also fails"))
    held_both = ps_mod.compose(repo, "fix-flag", ACTION, "q1", "toyrepo", 0, mailmod, [], None, T0)
    pt_mod.build = real_build
    check(held_both is None, "when the bare page also fails to compose, the page is held and nothing is sent")
    # --- the hash
    views = [body_and_html(now=T0 + d)[3] for d in (0, H, 24 * H, 30 * 24 * H)]
    check(len(set(views)) == 1, "the hash input holds an hour, a day and 30 days later on the same check-in")
    check(len({body_and_html(now=T0 + d)[3] for d in (0, H, 2 * H)}) == 1, "the hash input holds an hour and two hours later on an unchanged board")
    base_v = body_and_html()[3]
    flag = lambda **k: dict(LIVE, **{"fix-flag": dict(LIVE["fix-flag"], **k)})
    changed = {"an absolute ETA edit": dict(goals=flag(eta=130)), "a step count": dict(goals=flag(step="review")), "a goal appearing": dict(goals=dict(LIVE, **{"new-1": dict(goal="New", step="build", eta=160)})),
               "a new need": dict(need=NEED + '2. repo x asks: ok?; options: "go"\n')}
    for what, kw in changed.items():
        check(body_and_html(**kw)[3] != base_v, "the hash input changes with %s" % what)
    # each board's check-in row says what its run record says: the time left and the absolute ETA it gives at T0 (a row no section reads)
    left = lambda cell: CHECKIN % ("| background | tpl | Fix the flag (fix-flag) | running | build 3/8 | %s | step build |\n" % cell)
    base_t = body_and_html(left("1h10m, ETA 14:30"))[3]
    check(base_t == base_v and body_and_html(left("0h10m, ETA 13:30"), goals=flag(spent=90))[3] == base_t and body_and_html(left("1h30m, ETA 14:50"), goals=flag(spent=10))[3] == base_t,
          "a time left that shrinks or grows (0h10m, 3d 2h) leaves the hash input alone")
    # --- mail.py: the attachment
    att = {"name": "hourly-email.html", "type": "text/html", "text": "<p>ATTBODY é</p>"}
    keys = {"DIGEST_TO": ADDR, "DIGEST_FROM": "loop@mail.example.test", "CLOUDFLARE_ACCOUNT_ID": "acct-fixture", "CLOUDFLARE_EMAIL_TOKEN": "tok", "DIGEST_SMTP_USER": "u", "DIGEST_SMTP_PASSWORD": "p"}
    opts = ("localhost", 465, 0, "http://127.0.0.1:%d" % server.server_address[1])
    posts.clear()
    mailmod.deliver("cloudflare", keys, "S", "T", "<p>H</p>", opts)
    plain_post = dict(posts[-1])
    mailmod.deliver("cloudflare", keys, "S", "T", "<p>H</p>", opts, att)
    withp = posts[-1]
    got = withp.get("attachments", [{}])[0]
    check("attachments" not in plain_post and {k: v for k, v in withp.items() if k != "attachments"} == plain_post and got.get("filename") == "hourly-email.html"
          and base64.b64decode(got.get("content", "")).decode() == att["text"] and got.get("type") == "text/html", "a Cloudflare send without an attachment is unchanged; with one it carries filename, type and base64 content (shape unverified against the real API)")
    sent_msgs = []

    class FakeSMTP:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def login(self, *a):
            pass

        def starttls(self, **k):
            pass

        def send_message(self, m):
            sent_msgs.append(m)
    real_ssl, mailmod.smtplib.SMTP_SSL = mailmod.smtplib.SMTP_SSL, lambda *a, **k: FakeSMTP()
    mailmod.deliver("smtp", keys, "S", "T", "<p>H</p>", opts)
    mailmod.deliver("smtp", keys, "S", "T", "<p>H</p>", opts, att)
    mailmod.smtplib.SMTP_SSL = real_ssl
    m0, m1 = sent_msgs
    check(m0.get_content_type() == "multipart/alternative" and not list(m0.iter_attachments()) and m1.get_content_type() == "multipart/mixed" and [a.get_filename() for a in m1.iter_attachments()] == ["hourly-email.html"]
          and m1.get_body(("html",)).get_content().strip() == "<p>H</p>" and "ATTBODY" in list(m1.iter_attachments())[0].get_content(), "an SMTP send without an attachment is unchanged; with one it is multipart/mixed: the text, the HTML part and the attached file")
    orig = mailmod.attached
    mailmod.attached = lambda a: 1 / 0
    r1, r2 = mailmod.send_cloudflare(keys, "S", "T", "H", opts[3], att), mailmod.send_smtp(keys, "S", "T", "H", "h", 465, att)
    mailmod.attached = orig
    check(r1[0] == "refused" and r2[0] == "refused" and "attachment" in r1[1], "an error while building the attachment returns refused (never unknown), on both routes")
    posts.clear()
    stub["codes"] = [422]
    res = mailmod.deliver("cloudflare", keys, "S", "T", "<p>H</p>", opts, att)
    check(res[0] == "refused" and len(posts) == 1 and posts[0].get("attachments"), "a 422 on the attachments field posts exactly once, with the attachment, and is refused (no body-only retry)")
    posts.clear()
    stub["codes"] = [429, 200]
    res = mailmod.deliver("cloudflare", keys, "S", "T", "<p>H</p>", opts, att)
    check(res[0] == "ok" and len(posts) == 2 and all(p.get("attachments") for p in posts), "deliver's one retry on a 429 carries the attachment again, never drops it")
    posts.clear()
    # --- the hold: a name only in the attachment
    def tick(text, patch="", now=T0 + 40 * H):
        code = ("import sys,time; sys.path.insert(0, %r); import mail_html, hourly\n%s\nhourly.tick(%r, sys.stdin.read(), %r, %d)" % (MON, patch, repo, env_file, now))
        done = subprocess.run([sys.executable, "-c", code], input=text, cwd=repo, env=env, capture_output=True, text=True)
        for f in ("hourly.json", "mail-ledger.json"):
            pass
        return done.stdout + done.stderr

    held_only = lambda: bool(posts) and all(p["text"].startswith("Hourly summary held") and not p.get("attachments") for p in posts) and FAKE not in json.dumps(posts)

    def reset():
        for f in ("hourly.json", "mail-ledger.json"):
            os.path.exists(os.path.join(repo, ".git", "loop", f)) and os.remove(os.path.join(repo, ".git", "loop", f))
        posts.clear()
    reset()
    open(names, "w").write(FAKE + "\n")
    out = tick(CHECKIN % "", "_o = mail_html.render\nmail_html.render = lambda *a, **k: _o(*a, **k) + '<p>%s</p>'" % FAKE)
    check(held_only() and "hourly email held" in out and FAKE not in out and "attachment" in out, "a fake name only in the attachment holds the mail: only the bare held line is posted, no attachment, and the notice names the place, not the word")
    reset()
    open(names, "w").write("O'Brien\n")
    out = tick(CHECKIN % "", "_o = mail_html.render\nmail_html.render = lambda *a, **k: _o(*a, **k) + '<p>Sir O\\'Brien</p>'")
    check(held_only() and "hourly email held" in out and "Brien" not in out, "a name with an apostrophe, escaped as an entity in the attachment, is still held")
    reset()
    open(names, "w").write("# none\n")
    out = tick(CHECKIN % "", "_o = mail_html.render\nmail_html.render = lambda *a, **k: _o(*a, **k) + '<p>see /Us' + 'ers/x/y</p>'")
    check(held_only() and "hourly email held" in out, "a home path only in the attachment holds the mail (leak() covers the attachment)")
    reset()
    out = tick(CHECKIN % "", "import email_model\nemail_model.build = lambda *a, **k: 1 / 0")
    check(held_only() and "hourly email held" in out and "ZeroDivisionError" in out and "hash" not in (json.load(open(os.path.join(repo, ".git", "loop", "hourly.json"))) if os.path.exists(os.path.join(repo, ".git", "loop", "hourly.json")) else {}), "an error while composing holds the mail, prints only the class name and stores no hash")
    reset()
    out = tick(CHECKIN % "")
    check(len(posts) == 1 and posts[0].get("to") == ADDR and posts[0].get("attachments") and posts[0]["attachments"][0]["filename"] == "hourly-email.html" and posts[0]["subject"].startswith("📊 ["),
          "a clean hourly mail goes once, to mail.env's address, with the HTML attached")
    reset()
    stub["codes"] = [422, 422, 422]
    out = tick(CHECKIN % "")
    state = json.load(open(os.path.join(repo, ".git", "loop", "hourly.json"))) if os.path.exists(os.path.join(repo, ".git", "loop", "hourly.json")) else {}
    check(len(posts) == 1 and "hash" not in state and state.get("failed", {}).get("tries") == 1 and FAKE not in out and FAKE not in json.dumps(state), "a refused attachment send is one post, recorded as failed with no hash, and the echo in the reply reaches no printed line or record")
    stub["codes"] = []
    reset()
    # --- the page email
    pm = {"fields": ["GOALF", "TASKF", "REPOF", "⏱️ WAITF", "BLOCKF", "1 of 3"], "background": "BACKSENT", "question": "QUESTSENT", "type": "TYPESENT", "options": [(1, "OPTSENT", "⭐ recommended")], "repo": "REPOF", "qid": "q-1"}
    ph = mh.render("page", pm)
    cells = re.findall(r"<td>([^<]*)</td>", ph)
    check(re.findall(r"<th>([^<]*)</th>", ph)[2:5] == ["#", "Option", ""], "the page HTML's options table has the structure's columns")
    check(cells[:12:2] == st["page"]["fields"] and cells[1:12:2] == pm["fields"], "the page HTML's field table has the structure's six fields in order with their values")
    import page_text  # noqa: E402
    _, pb = page_text.build(repo, "ask-goal", 'ask-goal asks: keep the old flag?. Background words; options: "keep" / "drop"; recommended: keep', "q-9", "repo", 1)
    check(all(pb.find(x) >= 0 for x in ("🔔", "Goal      ", "Reminder  2 of 3", "📝", "❓", "# Option", "1 keep ⭐ recommended", "👉")) and max(em.cols(x) for x in pb.splitlines()) <= 60, "the page body has the structure's marks, its field rows, the recommended mark and 60-column lines")
server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
