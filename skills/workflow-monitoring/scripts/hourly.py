"""The hourly email: the whole picture of releases, tasks and goals, once per hour, to the owner's one address (page.py's address, scan and send)."""
import calendar
import json
import os
import re
import subprocess
import sys
import time
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_board as lb  # noqa: E402
import mail_template  # noqa: E402
import mailbox  # noqa: E402
import notify  # noqa: E402
import notify_gate as gate  # noqa: E402
import plan_view  # noqa: E402
import page  # noqa: E402  BR-DEPEND: the address, env, hash, update and send are page.py's
from page_text import leak, stage_dir, wrap  # noqa: E402

HEADS = ("All sessions", "Tasks", "Goal sizes", "Dependencies", "Needs you", "Coming up")
KILL, GH, KEEP, MERGED_MAX, ROWS = 25, 10, 48, 30, 40
HELD = "Hourly summary held: read the check-in in the operation session."
BRANCHES = None  # every merged pull request branch of the last merged() read (None: gh did not answer); reset on every read


def section(text, name):
    rows, on, out = text.split("\n"), False, []
    for row in rows:
        if row in HEADS:
            if on:
                break
            on = row == name
        elif on:
            out.append(row)
    return out


def table(text):
    """BR-SOURCE: the check-in's own All sessions rows, a wrapped row joined back up: (goal, status, progress, left)."""
    rows = []
    for line in section(text, "All sessions"):
        if line.startswith("| ") and not line.startswith("|---") and not line.startswith("| session"):
            rows.append(line)
        elif rows and line.startswith("  "):
            rows[-1] += " " + line.strip()
    out = []
    for row in rows:
        cells = [c.strip() for c in row.strip("| ").split(" | ")]
        if len(cells) >= 6:
            out.append((cells[2], cells[3], cells[4], re.sub(r"^[<\dhm]+, ?", "", cells[5]), cells[1]))  # the time-left countdown shrinks every hour: only the ETA stays
    return list({r[:4]: r for r in out}.values())  # the check-in repeats a goal seen from more than one session: one line each


def releases_of(root):
    """BR-RELEASES: (task name -> its '- Release:' line, goal slug -> task name). The name is the check-in's own (board_tasks); none or missing is No release, never invented."""
    import board_tasks
    rel, goal = {}, {}
    for row in board_tasks.task_rows(root):
        try:
            text = open(os.path.join(root, ".loop", "tasks", row["slug"] + ".md"), encoding="utf-8").read()
        except OSError:
            text = ""
        found = re.search(r"^- +Release *: *(.*)$", text, re.M | re.I)
        value = found.group(1).strip() if found else ""
        rel[row["name"]] = "No release" if not value or value.lower().startswith("none") else value
        goal.update({g: row["name"] for g in row["goals"]})
    return rel, goal


def merged(root, since, now, test=None, goals=None):
    """BR-MERGED-GH: PR number, branch and merge time only; today (local day) and since the last email; 10 s, cut at 30 lines."""
    global BRANCHES
    BRANCHES, cmd = None, (os.environ.get("LOOP_HOURLY_GH") if test else None) or "gh"
    try:
        done = subprocess.run([cmd, "pr", "list", "--state", "merged", "--limit", "100", "--json", "number,headRefName,mergedAt"], cwd=root, capture_output=True, text=True, timeout=GH)
        data = json.loads(done.stdout) if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError):
        data = None
    if not isinstance(data, list):
        return None
    BRANCHES = {str(pr.get("headRefName")) for pr in data if isinstance(pr, dict)}
    day, got = time.strftime("%Y-%m-%d", time.localtime(now)), []
    for pr in data:
        try:
            at = calendar.timegm(time.strptime(pr["mergedAt"], "%Y-%m-%dT%H:%M:%SZ"))
            if time.strftime("%Y-%m-%d", time.localtime(at)) == day or since and at > since:  # no earlier email: today only
                branch = re.sub(r"[^\w./-]", "", str(pr["headRefName"]))[:40]
                task = (goals or {}).get(branch.rpartition("/")[2])
                got.append((at, "#%d %s%s" % (int(pr["number"]), branch, " (task: %s)" % task[:40] if task else "")))
        except (KeyError, ValueError, TypeError):
            pass
    got.sort(reverse=True)
    rows = [g[1] for g in got]
    return rows[:MERGED_MAX] + (["... %d more" % (len(rows) - MERGED_MAX)] if len(rows) > MERGED_MAX else [])


def goal_rows(rows, runs, root, view):
    """BR-GOAL-ROWS: each Goals row with its mark (≈ text-matched, ❓ not found) and, when its run record is known, one detail line; plus the marks, the goals with no task and the task conflicts."""
    by, lines, marks, untasked, clash = {x["slug"]: x for x in runs}, [], {"≈": [], "❓": []}, [], []
    for i, r in enumerate(rows):
        found = re.search(r"\(([a-z0-9][\w-]*)(?:, #\d+)?\)\s*$", r[0])
        slug, run = found and found.group(1), found and by.get(found.group(1))
        task, why = plan_view.goal_task(root, slug, run, view["task_of"]) if slug else (None, "")
        mk = plan_view.mark(run, BRANCHES)
        mk and marks[mk].append(slug)
        why and clash.append(why)
        slug and task is None and untasked.append(slug)
        if i < ROWS:
            lines += wrap("-", "%s: %s%s, %s, %s" % (r[0][:44], r[1], " " + mk if mk else "", r[2], r[3]), 3)
            base = lambda v: os.path.basename(str(v).rstrip("/")) or "(\u2014)"
            lines += ["  " + x for x in wrap("", "task %s, repo %s, machine %s, worker %s" % (task or "(\u2014)", base(run.get("repo") or r[4]), base(run.get("machine") or ""), lb.worker_of(run)), 2, 58)] if run else []
    return lines + (["... %d more" % (len(rows) - ROWS)] if len(rows) > ROWS else []), marks, untasked, clash


def unknown_of(view, marks, clash):
    out = list(view["unknown"]) + clash
    out += ["\u2248 matched to a merged pull request by text search only: " + ", ".join(marks["\u2248"][:8])] * bool(marks["\u2248"])
    out += ["\u2753 no pull request found for: " + ", ".join(marks["\u2753"][:8])] * bool(marks["\u2753"])
    out += ["gh did not answer, so no goal could be matched to a pull request"] * (BRANCHES is None and bool(marks["\u2753"]))
    return [x for u in out[:40] for x in wrap("-", u, 2)] + (["... %d more" % (len(out) - 40)] if len(out) > 40 else []) or ["(none)"]


def asked_of(root, now):
    got = plan_view.asks(root, now)
    if got is None:
        return 0, wrap("", "Today: unknown here (the owner records sit on the operation machine)")
    return len(got), [x for n, t in got[:15] for x in wrap("-", "%s: %s" % (n, t), 3)] + (["... %d more" % (len(got) - 15)] if len(got) > 15 else []) or ["(none today)"]


def summary(text, since, now, root=".", test=None, missed=0, units=None):
    """The email body from the template, in the board's order. No clock time here: the hash is over this. `units`, when given, is filled with each section's body (the scan reads them)."""
    head = re.split(r"; pool:", " ".join(text.split("\nMachine:")[0].split()))[0]
    rows, tasks = table(text), []
    for line in section(text, "Tasks"):
        m = re.match(r"- (.*): (\w[\w ]*), (\d+) of (\d+) goals finished, ETA (.*)", line)
        if m:
            eta = "counting down" if re.fullmatch(r"[<\dhm]+", m.group(5).strip()) else m.group(5)  # a running task's time left shrinks every hour: out of the hash
            tasks.append([m.group(1), "%s: %s/%s, %s, ETA %s" % (m.group(1), m.group(3), m.group(4), m.group(2), eta), []])
        elif line.startswith("- "):
            tasks.append([line[2:], line[2:], []])  # a task line in a wording we do not know is kept as it is, so a change in it shows
        elif line.strip() and tasks:
            tasks[-1][2].append(line.strip())  # a goal of the task above
    need = [re.split(r";?\s*options?:", " ".join(x.split()), maxsplit=1, flags=re.I)[0] for x in re.split(r"\n(?=\d+\. )", "\n".join(section(text, "Needs you")).strip()) if x.strip()]
    slipped = ["%s (%s)" % (r[0][:40], r[3]) for r in rows if "ETA passed" in r[3]] + [t[1] for t in tasks if "ETA passed" in t[1]]
    coming = [" ".join(x.split()) for x in re.split(r"\n(?=- )", "\n".join(section(text, "Coming up"))) if x.strip()]
    coming = [re.sub(r"^- ", "", c) for c in coming]
    byrel, (known, goals) = {}, releases_of(root)
    for t in tasks:
        byrel.setdefault(known.get(t[0], "No release"), []).append(t)
    order = sorted(byrel, key=lambda r: (r == "No release", r))
    pulls = merged(root, since, now, test, goals)  # first: it sets BRANCHES for the marks
    try:
        runs = lb.load(root)
        view = plan_view.view(root, runs)
    except Exception as err:  # noqa: BLE001 - the plan view never stops the email; it names what failed
        runs, view = [], dict(tasks=["(not read: %s)" % type(err).__name__], later=["(none)"], n_tasks=0, n_later=0, critical=["(not read)"], tree=["(not read)"], unknown=[], task_of={}, plan=False)
    glines, marks, untasked, clash = goal_rows(rows, runs, root, view)
    owner = int((re.search(r"(\d+) waiting on you", head) or [0, len(need)])[1])
    n_asked, asked = asked_of(root, now)
    rel = []
    for r in order[:12]:
        rel += wrap("", r + ":", 2) + [x for t in byrel[r][:ROWS] for x in wrap("-", t[1], 3) + [y for g in t[2][:6] for y in wrap("   *", g, 2)]]
    slots = dict(headline="\n".join(wrap("", head)), missed=("\nNo email went for %d hour(s)." % missed) if missed else "",
                 n_slipped=len(slipped), slipped="\n".join(x for s in slipped[:ROWS] for x in wrap("-", s, 3)),
                 n_owner=owner, waiting="\n".join([x for n in need[:12] for x in wrap("-", re.sub(r"^\d+\. ", "", n)[:200], 4)] + (["... %d more in the check-in" % (len(need) - 12)] if len(need) > 12 else [])),
                 n_asked=n_asked, asked="\n".join(asked), n_tasks=view["n_tasks"], tasks="\n".join(view["tasks"]), n_later=view["n_later"], tasks_later="\n".join(view["later"]),
                 critical="\n".join(view["critical"]), blocks_tree="\n".join(view["tree"]), n_goals=len(rows), goals="\n".join(glines),
                 n_untasked=len(untasked), untasked="\n".join([x for s in untasked[:ROWS] for x in wrap("-", s, 1)] + (["... %d more" % (len(untasked) - ROWS)] if len(untasked) > ROWS else []) or ["(none)"]),
                 n_unknown=len(view["unknown"]) + len(clash) + sum(map(bool, marks.values())), unknown="\n".join(unknown_of(view, marks, clash)),
                 n_releases=len(byrel), releases="\n".join(rel), n_coming=len(coming), coming="\n".join(x for c in coming[:15] for x in wrap("-", c, 3)),
                 merged="\n".join([x for p in pulls for x in wrap("-", p, 2)] if pulls else ["(none)"] if pulls is not None else ["(not read: gh did not answer)"]))
    units is not None and units.update({k: v for k, v in slots.items() if not k.startswith("n_")})
    return "Hourly: %d goals, %d need you" % (len(rows), owner), mail_template.render("hourly", slots, test)


def tick(root, text, test=None, now=None):
    """Called by the slow pass (detached, never in the page tick's time): at most one email per UTC hour bucket."""
    now = now or time.time()
    if not notify.enabled() or "Coming up" not in (text or ""):
        return 0
    page.clean_env(test)
    folder = lb.loop_dir(root)
    path = os.path.join(folder, "hourly.json")
    secrets, why = notify.load_env()
    to = (secrets or {}).get("DIGEST_TO", "")
    secret = (secrets or {}).get("CLOUDFLARE_EMAIL_TOKEN") or (secrets or {}).get("DIGEST_SMTP_PASSWORD") or ""
    if secrets is None or not page.ADDR.fullmatch(to) or not secret:
        notify.say("hourly email not sent: no usable mail.env here")
        return 0
    bucket = int(now // 3600)
    lk = "hr@" + page.hkey(secret, "hourly:%d" % bucket)  # BR-PRUNE: the domain prefix keeps it apart from page keys
    try:
        held, ledger, before = mailbox.ledger(folder, root)[0], os.path.join(folder, "mail-ledger.json"), notify.read_json(path).get("sent_bucket")
        sent = held.get("sent", {})
        shared = mailbox.machines.shared(root)
        if not isinstance(sent, dict) or not held and (shared and before or not shared and os.path.exists(ledger) and os.path.getsize(ledger) > 2):
            raise ValueError  # the local file does not read, or the shared ledger answers empty after we sent before
    except Exception:  # noqa: BLE001 - BR-LEDGER-FAIL: an unreadable ledger holds the email (fail closed)
        notify.say("hourly email held: the shared ledger is not readable")
        return 0
    state = notify.read_json(path)
    if state.get("sent_bucket") == bucket:  # the tick's own guard: this hour went out, whatever the ledger says (a wiped ledger file cannot make a second email)
        return 0
    if lk in sent or (state.get("failed") or {}).get("bucket") == bucket and state["failed"].get("tries", 0) >= 2:
        return 0
    last = int(state.get("sent_bucket", bucket))
    missed = max(0, min(bucket - last - 1, 24)) if state.get("sent_bucket") else 0
    since = state.get("sent_at", 0)
    units = {}
    try:
        subject, body = summary(text, since, now, root, test, 0, units)
        digest, full = page.sha(subject + body), True  # the missed-hours line is not part of what changed
    except mail_template.Refused as err:  # a template and the code disagree: the bare held line, no hash stored
        notify.say("hourly email held: %s" % err)
        subject, body, units, digest, full = "Hourly summary held", HELD + "\n", {}, "", False
    if full and state.get("hash") == digest and not missed:
        stamp = time.strftime("%H:%M", time.localtime(since))
        subject, body, full = "Hourly: nothing changed", "Nothing changed since %s.\n" % stamp, False
    if full and missed:
        head, _, rest = body.partition("\n\n")
        body = "%s\n\nNo email went for %d hour(s).\n\n%s" % (head, missed, rest)
    mail = notify.mailer()
    values = list(secrets.values()) + [to.partition("@")[0]]
    html = mail.rounds.to_html(body)
    places = gate.outgoing_refusal(dict(units, subject=subject, body=body, page=html))  # one unit per section: the refusal names the place, never the word
    if places or leak(subject + body, values, root):
        notify.say("hourly email held: the private scan refused %s" % (places or "a path, token or secret value"))
        subject, body, full = "Hourly summary held", HELD + "\n", False
        html = mail.rounds.to_html(body)
        if gate.outgoing_refusal({"subject": subject, "body": body, "page": html}):
            notify.say("hourly email held: the private scan refused it and the bare line (nothing was sent)")
            return 0
    stage = stage_dir(folder)
    if stage is None:
        notify.say("hourly email held: the page folder is not a private directory of ours")
        return 0
    data = json.dumps({"subject": subject, "text": body, "html": html}).encode()
    name = os.path.join(stage, "hourly-%d.json" % int(time.time() * 1000))
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        cmd = [sys.executable, os.path.join(HERE, "page.py"), "one", "--root", root, "--file", name, "--sha", page.sha(data), "--to-sha", page.sha(to), "--lkey", lk, "--ans", "ans:hourly-never"]
        test and cmd.extend(["--test-mail-env", test])
        try:
            done = subprocess.run(cmd, capture_output=True, text=True, timeout=float(os.environ.get("LOOP_HOURLY_KILL") or KILL))
            result = (done.stdout.strip().splitlines() or ["RESULT stop"])[-1].replace("RESULT ", "")
        except subprocess.TimeoutExpired:  # a killed send that took its claim may have sent: unknown, not failed
            result = "unknown" if lk in mailbox.ledger(folder, root)[0].get("sent", {}) else "timeout"
    finally:
        os.path.exists(name) and os.remove(name)
    ok = result in ("ok", "unknown")

    def settle(s):
        if ok:
            s.update(sent_at=now, sent_bucket=bucket, **({"hash": digest} if full else {}))
            s.pop("failed", None)
        elif result != "sent":
            fail = s.get("failed") if (s.get("failed") or {}).get("bucket") == bucket else {}
            s["failed"] = {"bucket": bucket, "tries": fail.get("tries", 0) + 1, "reason": re.sub(r"\W", "", result)[:12]}  # BR-MISSED: retried once, then left
    page.update(path, settle)
    for key, value in list(sent.items()):  # BR-PRUNE: past 48 hours
        stamp = str(value).rstrip("!").rpartition("@")[2]
        if key.startswith("hr@") and stamp.isdigit() and now - int(stamp) > KEEP * 3600:
            try:
                mailbox.claim(folder, key, notify.flow_path(), root, release=True)
            except Exception:  # noqa: BLE001 - a prune that fails waits for the next hour
                break
    notify.say("hourly email %s" % ("sent" if ok else "already sent elsewhere" if result == "sent" else "not sent (%s)" % result))
    return 0


if __name__ == "__main__":
    import argparse
    top = argparse.ArgumentParser()
    top.add_argument("cmd", choices=["tick"])
    top.add_argument("--root", default=".")
    top.add_argument("--now", type=float)
    top.add_argument("--test-mail-env")
    args = top.parse_args()
    sys.exit(tick(os.path.abspath(args.root), sys.stdin.read(), args.test_mail_env, args.now))
