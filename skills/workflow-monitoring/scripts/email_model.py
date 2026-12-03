"""The hourly email's data, built once from what the check-in already says (rows, tasks, plan, merged pull requests) and its phone-width text.
No new source: a cell with none prints a dash. Every value derived from the clock stays out of `view()`, the data the hash covers."""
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
import plan_view  # noqa: E402

HEADS = ("All sessions", "Tasks", "Goal sizes", "Dependencies", "Needs you", "Coming up")
ROWS, GH, MERGED_MAX, DASH = 40, 10, 30, "—"
BRANCHES = None  # every merged pull request branch of the last read (None: gh did not answer); reset on every read
WIDE = set("⚠⏱⏸⏳✅❓⭐")
STATUS = {"running": "🟢", "waiting": "🟡", "holding": "⏸️", "queued": "⏸️", "silent": "⏸️", "stuck": "🔴", "awaiting merge": "✅"}
TASK = {"done": "✅", "running": "🟢", "waiting": "🟡", "queued": "⏸️", "not started": "⏳", "replaced": "🅿️"}


def cols(text):
    """Display columns: an emoji counts 2, a variation selector 0."""
    return sum(0 if c in "️‍" else 2 if ord(c) >= 0x1F000 or c in WIDE else 1 for c in text)


def fit(text, lines=3, width=60, indent="  "):
    """Greedy wrap of one table row to at most `lines` lines of `width` display columns; the last line ends in an ellipsis when cut."""
    out, cur = [], ""
    for word in " ".join(str(text).split()).split(" "):
        word = word[:width]  # no display column is narrower than one character: a long unbroken word is cut before it is measured
        while cols(word) > width - len(indent):
            word = word[:-1]
        if cur and cols(cur) + 1 + cols(word) > width:
            out.append(cur)
            cur = indent + word
        else:
            cur = (cur + " " + word) if cur else word
    out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        while cols(out[-1]) > width - 1:
            out[-1] = out[-1][:-1]
        out[-1] += "…"
    return out


def bar(done, total):
    """10 blocks and a percentage, or a dash when there is nothing to count."""
    if not total:
        return DASH
    n = max(0, min(10, round(10 * done / total)))
    return "▓" * n + "░" * (10 - n) + " %d%%" % round(100 * done / total)


def capped(items, n=ROWS):
    """At most n entries, then a `... N more` entry."""
    items = list(items)
    return items[:n] + ["... %d more" % (len(items) - n)] * (len(items) > n)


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
    """The check-in's own All sessions rows, a wrapped row joined back up: (goal, status, progress, eta, repo, worker)."""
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
            out.append((cells[2], cells[3], cells[4], re.sub(r"^(?:[<~≈]?[ ]?\d+[ ]?[dhms][ ]?)+,\s*|^\?,\s*", "", cells[5]), cells[1], cells[0]))  # the time left is relative: only the ETA stays
    return list({r[:4]: r for r in out}.values())


def goal_task(root):
    import board_tasks
    return {g: r["name"] for r in board_tasks.task_rows(root) for g in r["goals"]}


def merged(root, now, test=None, since=0):
    """[(at, number, goal slug)] of the pull requests merged today (local day) and since the last email; None when gh did not answer. Sets BRANCHES from the unfiltered list."""
    global BRANCHES
    BRANCHES, cmd = None, (os.environ.get("LOOP_HOURLY_GH") if test else None) or "gh"
    try:
        done = subprocess.run([cmd, "pr", "list", "--state", "merged", "--limit", "100", "--json", "number,headRefName,mergedAt"], cwd=root, capture_output=True, text=True, timeout=GH, stdin=subprocess.DEVNULL)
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
            if time.strftime("%Y-%m-%d", time.localtime(at)) == day or since and at > since:
                got.append((at, int(pr["number"]), re.sub(r"[^\w./-]", "", str(pr["headRefName"])).rpartition("/")[2][:40]))
        except (KeyError, ValueError, TypeError):
            pass
    return sorted(got, reverse=True)


def check_tasks(text):
    """[(task name, 'name: d/t, state', its ETA text)] of the check-in's Tasks section."""
    out = []
    for line in section(text, "Tasks"):
        m = re.match(r"- (.*?): (\w[\w ]*?)(?: \([^)]*\))?, (\d+) of (\d+) goals finished, ETA (.*)", line)
        if m:
            eta = m.group(5).strip()
            eta = "counting down" if re.match(r"[<~≈]?\s*\d+\s*[dhms]", eta) else eta
            out.append((m.group(1), "%s: %s/%s, %s" % (m.group(1), m.group(3), m.group(4), m.group(2)) + (", ETA " + eta if eta not in ("", "-", "?") else ""), m.group(5)))
        elif line.startswith("- "):
            out.append((line[2:], line[2:], ""))
        elif line.strip() and out:
            out[-1] = (out[-1][0], out[-1][1] + "\n  * " + " ".join(line.split())[:60], out[-1][2])  # a goal of the task above, as main printed it
    return out


def release_lines(root, tasks, cap=True):
    """The check-in's tasks grouped under the Release line of their brief (none is No release), one line per task, no clock value."""
    import board_tasks
    rel = {}
    for row in board_tasks.task_rows(root):
        try:
            with open(os.path.join(root, ".loop", "tasks", row["slug"] + ".md"), encoding="utf-8") as handle:
                found = re.search(r"^- +Release *: *(.*)$", handle.read(), re.M | re.I)
        except OSError:
            found = None
        value = found.group(1).strip() if found else ""
        rel[row["name"]] = "No release" if not value or value.lower().startswith("none") else value
    by = {}
    for name, line, _ in tasks:
        by.setdefault(rel.get(name, "No release"), []).append(line)
    names = sorted(by, key=lambda r: (r == "No release", r))
    return [x for r in names[:12] for x in [r + ":"] + [y for l in by[r][:ROWS] for y in ["- " + l.split("\n")[0]] + (l.split("\n")[1:7] + ["... %d more" % (len(l.split("\n")) - 7)] * (len(l.split("\n")) > 7) if cap else l.split("\n")[1:])] + ["... %d more" % (len(by[r]) - ROWS)] * (len(by[r]) > ROWS)] + ["... %d more releases" % (len(names) - 12)] * (len(names) > 12)


def status_mark(status, eta):
    return "🔴" if "ETA passed" in eta else STATUS.get(status, "⏳")


def goals_of(rows, runs, root, items):
    """([goal rows], marks, goals with no task): each row's status, name with its ≈ or ❓, repo, machine and worker, step and bar, ETA."""
    by, out, marks, untasked, clashes = {x["slug"]: x for x in runs}, [], {"≈": [], "❓": []}, [], []
    for r in rows:
        found = re.search(r"\(([a-z0-9][\w-]*)(?:, #\d+)?\)\s*$", r[0])
        slug, run = found and found.group(1), found and by.get(found.group(1))
        mk = plan_view.mark(run, BRANCHES)
        mk and marks[mk].append(slug)
        got, clash = plan_view.goal_task(root, slug, run, items) if slug else (0, "")
        slug and got is None and untasked.append(slug)
        clash and clashes.append(clash)
        step = re.match(r"(\w+) (\d+)/(\d+)", r[2])
        machine = os.path.basename(str((run or {}).get("machine") or "").rstrip("/")) or DASH
        worker = lb.worker_of(run) if run else r[5]
        out.append(dict(st=status_mark(r[1], r[3]), goal=r[0] + (" " + mk if mk else ""), slug=slug or "", repo=r[4] or DASH, mw="%s · %s" % (machine, worker),
                        step=step.group(1) if step else DASH, bar=bar(int(step.group(2)), int(step.group(3))) if step else DASH, eta=r[3] or DASH, by=DASH, status=r[1]))
    return out, marks, untasked, clashes


def needs_rows(need, goals, pv, ahead, late_tasks, repo):
    """Needs-you rows ranked by what each holds up: the chain behind the task of the goal it names, then a late item behind it, then the order they came in."""
    rows = []
    for k, n in enumerate(need):
        text = re.sub(r"^\d+\.\s*", "", n)[:200]
        slug = next((g["slug"] for g in goals if g["slug"] and text.split(" ", 1)[0] == g["slug"]), "")
        task = pv["task_of"].get(slug)
        tasks, left = ahead.get(task, (set(), 0))
        rows.append((-len(tasks) - left, -bool(tasks & late_tasks), k, text, "%d" % (len(tasks) + left) if task in ahead else DASH))
    rows.sort()
    return [dict(rank="🔥%d" % (i + 1), decision=t, repo=repo, blocks=b, waited=DASH) for i, (_, _, _, t, b) in enumerate(rows)]


def view(model):
    """The hash input: the data fields only, canonical JSON, with every clock-derived value (time left, waiting, ages, countdowns, sums) left out."""
    keep = dict(needs=[n["decision"] for n in model["needs"]], need_all=model.get("all_need", []), tasks=[[t["name"], t["goals"], t["by"], t["blocks"], t["status"], t["rank"]] for rel in model["releases"] for t in rel.get("all", rel["rows"])],
                done=[rel["done"] for rel in model["releases"]], goals=[[g["slug"] or g["goal"], g["status"], g["step"], g["bar"], g["eta"], g["repo"]] for g in model.get("all_goals", model["goals"])],
                merged=[m["pr"] for m in model["merged"]], merged_all=model.get("all_merged", []), unknown=model["unknown"], head=model["head"], asked=model["ask_ids"],
                slipped=model["slipped"], later=[[t["name"], t["goals"], t["by"], t["blocks"], t["status"], t["rank"]] for t in model.get("all_later", model["later"])], later_more=model.get("later_more", 0), untasked=model["untasked"], rel_lines=model["rel_lines"], rel_all=model.get("rel_all", []), coming=model["coming"])
    return json.dumps(keep, sort_keys=True, ensure_ascii=False)


def build(text, now, root, test=None, since=0):
    """The model dict of one hourly email, from the check-in text."""
    repo = os.path.basename(os.path.abspath(root))
    head = re.split(r"; pool:", " ".join(text.split("\nMachine:")[0].split()))[0]
    pool = re.search(r"pool: ([^\n]*)", text.split("\nMachine:")[0])
    ram = re.search(r"Machine: ([^\n]*)", text)
    need = [re.split(r";?\s*options?:", " ".join(x.split()), maxsplit=1, flags=re.I)[0] for x in re.split(r"\n(?=\d+\. )", "\n".join(section(text, "Needs you")).strip()) if x.strip()]
    pulls = merged(root, now, test, since)
    try:
        runs = lb.load(root)
        pv = plan_view.view(root, runs)
    except Exception as err:  # noqa: BLE001 - the plan view never stops the email; it names what failed
        runs, pv = [], dict(items=[], unknown=["plan view not read (%s)" % type(err).__name__], task_of={}, plan=False, critical=["(not read)"], tree=["(not read)"])
    goals, marks, untasked, clashes = goals_of(table(text), runs, root, pv["task_of"])
    names = goal_task(root)
    ahead = plan_view.behind(pv["items"]) if pv["items"] else {}
    late_tasks = {pv["task_of"][g["slug"]] for g in goals if "ETA passed" in g["eta"] and g["slug"] in pv["task_of"]}
    order = sorted((i for i in pv["items"] if i["n"] and i["open"]), key=lambda i: (i["prio"] is None, i["prio"] or 0, -len(ahead[i["n"]][0]) - ahead[i["n"]][1], -bool(ahead[i["n"]][0] & late_tasks), pv["items"].index(i)))
    rank = {i["n"]: "🔥%d" % (k + 1) for k, i in enumerate(order)}  # the chain behind it, then a late item behind it; a task's own Priority overrides; no wait time in a task
    releases = []
    for rel in dict.fromkeys(i["rel"] for i in pv["items"]):
        its = [i for i in pv["items"] if i["rel"] == rel and i["n"]]
        rows = [dict(rank=rank.get(i["n"], DASH), name="%d. %s%s" % (i["n"], i["name"], " (cycle)" if i.get("cycle") else ""), what=i["what"], repo=repo, goals="%d/%d" % (i["done"], i["planned"]),
                     bar=bar(i["done"], i["planned"]), by=", ".join(str(b) for b in i["by"]) or DASH, blocks=", ".join(str(b) for b in i["blocks"][:6]) + (" … %d more" % (len(i["blocks"]) - 6) if len(i["blocks"]) > 6 else "") or DASH,
                     status=TASK.get(i["state"], "⏳")) for i in its if i["open"]]
        releases.append(dict(rel=rel, bar=bar(sum(not i["open"] for i in its), len(its)), rows=rows[:ROWS], more=max(0, len(rows) - ROWS), all=rows, done=[i["name"] for i in its if not i["open"]]))
    ctasks = check_tasks(text)
    later = [r for rel in releases if rel["rel"] == "v1.2.0" for r in rel["rows"]]
    later_more = sum(rel.get("more") for rel in releases if rel["rel"] == "v1.2.0")
    later_all = [r for rel in releases if rel["rel"] == "v1.2.0" for r in rel.get("all", [])]
    releases = [rel for rel in releases if rel["rel"] != "v1.2.0"]
    asks = plan_view.asks(root, now)
    unknown = list(pv["unknown"]) + clashes + ["≈ matched to a merged pull request by text search only: " + ", ".join(marks["≈"][:8]) + (" … %d more" % (len(marks["≈"]) - 8) if len(marks["≈"]) > 8 else "")] * bool(marks["≈"]) \
        + ["❓ no pull request found for: " + ", ".join(marks["❓"][:8]) + (" … %d more" % (len(marks["❓"]) - 8) if len(marks["❓"]) > 8 else "")] * bool(marks["❓"]) + ["gh did not answer, so no goal could be matched to a pull request"] * (pulls is None) 

    owner = int((re.search(r"(\d+) waiting on you", head) or [0, len(need)])[1])
    return dict(repo=repo, head=head, mach=" · ".join(x for x in (("pool " + pool.group(1)) if pool else "", ram.group(1) if ram else "") if x) or DASH, critical=capped(pv["critical"]), tree=capped(pv["tree"]),
                needs=needs_rows(need[:12], goals, pv, ahead, late_tasks, repo), needs_more=max(0, len(need) - 12), all_need=need, all_goals=goals, all_merged=[n for _, n, _ in (pulls or [])], n_need=owner, releases=releases, goals=goals[:ROWS],
                n_more=max(0, len(goals) - ROWS), merged=[dict(pr="#%d" % n, goal="%s — %s" % (g, names.get(g, DASH)), repo=repo) for _, n, g in (pulls or [])[:MERGED_MAX]], merged_ok=pulls is not None, merged_more=max(0, len(pulls or []) - MERGED_MAX),
                n_merged=len(pulls or []), moving=sum(g["status"] == "running" for g in goals), unknown=capped(unknown) or ["(none)"], later=later, later_more=later_more, all_later=later_all, untasked=capped(untasked),
                asked=["Today: unknown here (the owner records sit on the operation machine)"] if asks is None else ["%s: %s" % a for a in asks[:15]] + ["... %d more" % (len(asks) - 15)] * (len(asks) > 15) or ["(none today)"], ask_ids=[a[0] for a in asks or []],
                slipped=["%s (ETA passed)" % g["goal"][:60] for g in goals if "ETA passed" in g["eta"]] + ["%s (ETA passed)" % n[:60] for n, _, e in ctasks if "ETA passed" in e] or ["(none)"],
                rel_lines=release_lines(root, ctasks) or ["(none)"], rel_all=release_lines(root, ctasks, False), coming=capped([re.sub(r"^- ", "", " ".join(c.split())) for c in re.split(r"\n(?=- )", "\n".join(section(text, "Coming up"))) if c.strip()], 15), missed=0, hour=time.strftime("%H:00", time.localtime(now)), next=time.strftime("%H:00", time.localtime(now + 3600)))


def lines(model):
    """The phone-width body sections as slots for templates/hourly.txt: every table row is one entry of at most 3 lines of 60 columns."""
    f = lambda *a, **k: "\n".join(fit(*a, **k))
    two = lambda a, b: "\n".join(fit(a, 2) + ["   " + x for x in fit(b, 2, 57, "")])  # a row: its first line, then its figures indented
    needs = [two("%s %s" % (n["rank"], n["decision"]), "%s · blocks %s · ⏱️ %s" % (n["repo"], n["blocks"], n["waited"])) for n in model["needs"]]
    tasks = []
    for rel in model["releases"]:
        tasks.append("%s · %s" % (rel["rel"], rel["bar"]))
        for t in rel["rows"]:
            tasks.append(two("%s %s — %s" % (t["rank"], t["name"], t["what"]), "%s · %s %s · by %s · blocks %s · %s" % (t["repo"], t["goals"], t["bar"], t["by"], t["blocks"], t["status"])))
        tasks += ["... %d more" % (rel.get("more") or 0)] * bool(rel.get("more"))
        tasks += [f("  ✅ %d done: %s" % (len(rel["done"]), ", ".join(rel["done"][:8]) + (", … %d more" % (len(rel["done"]) - 8) if len(rel["done"]) > 8 else "")), 2)] * bool(rel["done"])
    needs += ["... %d more in the check-in" % (model.get("needs_more") or 0)] * bool(model.get("needs_more"))
    goals = []
    for g in model["goals"]:
        goals.append(two("%s %s" % (g["st"], g["goal"]), "%s · %s · %s %s · %s" % (g["repo"], g["mw"], g["step"], g["bar"], g["eta"])))
    goals += ["... %d more" % model["n_more"]] * bool(model["n_more"])
    merged = [f("%s %s · %s" % (m["pr"], m["goal"], m["repo"]), 2) for m in model["merged"]] or ["(none)" if model["merged_ok"] else "(not read: gh did not answer)"]
    merged += ["... %d more" % model["merged_more"]] * bool(model["merged_more"])
    later = [two("%s %s — %s" % (t["rank"], t["name"], t["what"]), "%s · %s %s · by %s · blocks %s · %s" % (t["repo"], t["goals"], t["bar"], t["by"], t["blocks"], t["status"])) for t in model["later"]]
    later += ["... %d more" % (model.get("later_more") or 0)] * bool(model.get("later_more"))
    slipped = (["No email went for %d hour(s)." % model["missed"]] if model["missed"] else []) + [f("- " + x, 3) for x in model["slipped"]]
    return dict(headline=f(model["head"], 3), machine="\n".join("   " + x for x in fit("Mac: " + model["mach"], 3, 57, "")), critical="\n".join(model["critical"]), needs="\n".join(needs) or "(none)", tree="\n".join(model["tree"]),
                tasks="\n".join(tasks) or "(plan missing)", goals="\n".join(goals) or "(none)", merged="\n".join(merged), unknown="\n".join(l for u in model["unknown"] for l in fit("- " + u, 3)),
                asked="\n".join(f("- " + a, 3) for a in model["asked"]), slipped="\n".join(slipped), later="\n".join(later) or "(none)", untasked="\n".join("- " + u for u in model["untasked"]) or "(none)",
                releases="\n".join([f(r, 2) for r in model["rel_lines"]] + [f("coming up: " + c, 3) for c in model["coming"]]), repo=model["repo"], next=model["next"])


def hourly(text, now, root=".", test=None, units=None, missed=0, since=0):
    """(subject, body, html, hash view) of the hourly email; `units` is filled with each section's text for the private-name scan."""
    import mail_html
    model = build(text, now, root, test, since)
    model["missed"] = missed
    slots = lines(model)
    body = mail_template.render("hourly", slots, test)
    units is not None and units.update({k: v for k, v in slots.items() if k not in ("repo", "next")})
    subject = "📊 [%s] %s · %d need you · %d moving · %d merged today" % (model["repo"], model["hour"], model["n_need"], model["moving"], model["n_merged"])
    return subject, body, mail_html.render("hourly", model), view(model)
