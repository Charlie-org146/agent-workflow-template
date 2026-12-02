"""The hourly email's data, assembled from each section's one live source (email_sources.py), and its phone-width text. The check-in
text gives the header line only. A source that does not read prints its named line, never an older copy. Every value derived from the
clock stays out of `view()`, the data the hash covers."""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import email_sources as es  # noqa: E402
import mail_template  # noqa: E402
import plan_view  # noqa: E402

ROWS, MERGED_MAX, DASH = 40, 30, "—"
DEFER = "not yet from a live source (later goal)"  # Releases, Missed and slipped, Coming up: a later goal gives them a source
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


def goal_task(root):
    import board_tasks
    return {g: r["name"] for r in board_tasks.task_rows(root) for g in r["goals"]}


def status_mark(status, eta):
    return "🔴" if "ETA passed" in eta else STATUS.get(status, "⏳")


def goals_of(found, runs, root, items, branches, repo):
    """([goal rows], marks, goals with no task, clashes): each live goal's status, name with its ≈ or ❓, repo, machine and worker, step and bar, ETA."""
    by, out, marks, untasked, clashes = {x["slug"]: x for x in runs}, [], {"≈": [], "❓": []}, [], []
    for g in found:
        run = by.get(g["slug"])
        mk = plan_view.mark(run, branches)
        mk and marks[mk].append(g["slug"])
        got, clash = plan_view.goal_task(root, g["slug"], run, items)
        got is None and untasked.append(g["slug"])
        clash and clashes.append(clash)
        n = es.FLOW.index(g["step"]) + 1 if g["step"] in es.FLOW else 0
        eta = ("%dm, ETA passed" if g["state"] == "past ETA" else "ETA %dm") % g["eta"] if g["eta"] else DASH
        out.append(dict(st=status_mark("running", eta), goal=g["goal"] + (" " + mk if mk else ""), slug=g["slug"], repo=repo, mw="%s · %s" % (g["machine"], g["worker"]),
                        step=g["step"] or DASH, bar=bar(n, len(es.FLOW)) if n else DASH, eta=eta, by=DASH, status="running"))
    return out, marks, untasked, clashes


def needs_rows(need, goals, pv, ahead, late_tasks, repo):
    """Needs-you rows ranked by what each holds up: the chain behind the task of the goal it names (its `· goal:` field, else its first
    word), then a late item behind it, then the order they came in."""
    rows = []
    for k, n in enumerate(need):
        text = re.sub(r"^\d+\.\s*", "", n)[:200]
        task = pv["task_of"].get((re.search(r"· ([\w.-]+): ", text) or re.match(r"(\S*)", text)).group(1))
        tasks, left = ahead.get(task, (set(), 0))
        rows.append((-len(tasks) - left, -bool(tasks & late_tasks), k, text, "%d" % (len(tasks) + left) if task in ahead else DASH))
    rows.sort()
    return [dict(rank="🔥%d" % (i + 1), decision=t, repo=repo, blocks=b, waited=DASH) for i, (_, _, _, t, b) in enumerate(rows)]


def view(model):
    """The hash input: the data fields only, canonical JSON, with every clock-derived value (time left, waiting, ages, countdowns, sums) left out."""
    row = lambda t: [t["name"], t["goals"], t["by"], t["blocks"], t["status"], t["rank"]]
    keep = dict(needs=[n["decision"] for n in model["needs"]], need_all=model.get("all_need", []), tasks=[row(t) for rel in model["releases"] for t in rel.get("all", rel["rows"])],
                done=[rel["done"] for rel in model["releases"]], goals=[[g["slug"] or g["goal"], g["status"], g["step"], g["bar"], g["eta"], g["repo"], g["mw"]] for g in model.get("all_goals", model["goals"])],
                idle=model.get("idle", []), note=model.get("note", ""), errs=model.get("errs", {}), merged=[m["pr"] for m in model["merged"]], merged_all=model.get("all_merged", []),
                unknown=model["unknown"], head=model["head"], asked=model["ask_ids"], later=[row(t) for t in model.get("all_later", model["later"])], later_more=model.get("later_more", 0), untasked=model["untasked"])
    return json.dumps(keep, sort_keys=True, ensure_ascii=False)


def build(text, now, root, test=None, since=0):
    """The model dict of one hourly email from the readers of email_sources.py; the check-in text gives the header line only."""
    repo = os.path.basename(os.path.abspath(root))
    head = re.split(r"; pool:", " ".join(text.split("\nMachine:")[0].split()))[0]
    pool = re.search(r"pool: ([^\n]*)", text.split("\nMachine:")[0])
    ram = re.search(r"Machine: ([^\n]*)", text)
    cfg = es.config(root)
    need, need_err = es.owner_items(root)
    need = [re.split(r";?\s*options?:", x, maxsplit=1, flags=re.I)[0] for x in need]
    prs = es.pulls(root, test)
    pulls = es.merged(prs, now, since)
    local = es.local(root)
    pv, task_err = es.tasks(root, local[0])
    found, idle, goal_errs, note = es.goals(root, now, prs, cfg, local)
    goals, marks, untasked, clashes = goals_of(found, local[0], root, pv["task_of"], None if prs is None else {str(p.get("headRefName")) for p in prs if p.get("state") == "MERGED"}, repo)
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
    later = [r for rel in releases if rel["rel"] == "v1.2.0" for r in rel["rows"]]
    later_more = sum(rel.get("more") for rel in releases if rel["rel"] == "v1.2.0")
    later_all = [r for rel in releases if rel["rel"] == "v1.2.0" for r in rel.get("all", [])]
    releases = [rel for rel in releases if rel["rel"] != "v1.2.0"]
    asks = plan_view.asks(root, now)
    two = lambda m, k: [m + ", ".join(marks[k][:8]) + (" … %d more" % (len(marks[k]) - 8) if len(marks[k]) > 8 else "")] * bool(marks[k])
    unknown = list(pv["unknown"]) + clashes + two("≈ matched to a merged pull request by text search only: ", "≈") + two("❓ no pull request found for: ", "❓") + ["gh did not answer, so no goal could be matched to a pull request"] * (prs is None)
    errs = {k: v for k, v in (("NEEDS YOU", [need_err] * bool(need_err)), ("TASKS", [task_err] * bool(task_err)), ("GOALS", goal_errs), ("MERGED TODAY", ["(not read: gh did not answer)"] * (prs is None))) if v}
    return dict(repo=repo, head=head, mach=" · ".join(x for x in (("pool " + pool.group(1)) if pool else "", ram.group(1) if ram else "") if x) or DASH, critical=capped(pv["critical"]), tree=capped(pv["tree"]),
                needs=needs_rows(need[:12], goals, pv, ahead, late_tasks, repo), needs_more=max(0, len(need) - 12), all_need=need, all_goals=goals, all_merged=[n for _, n, _ in (pulls or [])], n_need=len(need), releases=releases, goals=goals[:ROWS],
                n_more=max(0, len(goals) - ROWS), idle=idle, note=note, errs=errs, merged=[dict(pr="#%d" % n, goal="%s — %s" % (g, names.get(g, DASH)), repo=repo) for _, n, g in (pulls or [])[:MERGED_MAX]], merged_ok=pulls is not None,
                merged_more=max(0, len(pulls or []) - MERGED_MAX), n_merged=len(pulls or []), moving=sum(g["st"] == "🟢" for g in goals), unknown=capped(unknown) or ["(none)"], later=later, later_more=later_more, all_later=later_all, untasked=capped(untasked),
                asked=["Today: unknown here (the owner records sit on the operation machine)"] if asks is None else ["%s: %s" % a for a in asks[:15]] + ["... %d more" % (len(asks) - 15)] * (len(asks) > 15) or ["(none today)"], ask_ids=[a[0] for a in asks or []],
                slipped=[DEFER], rel_lines=[DEFER], coming=[], missed=0, hour=time.strftime("%H:00", time.localtime(now)), next=time.strftime("%H:00", time.localtime(now + 3600)))


def lines(model):
    """The phone-width body sections as slots for templates/hourly.txt: every table row is one entry of at most 3 lines of 60 columns; a
    section whose source did not read holds its named line."""
    f = lambda *a, **k: "\n".join(fit(*a, **k))
    two = lambda a, b: "\n".join(fit(a, 2) + ["   " + x for x in fit(b, 2, 57, "")])  # a row: its first line, then its figures indented
    errs = model.get("errs") or {}
    needs = [two("%s %s" % (n["rank"], n["decision"]), "%s · blocks %s · ⏱️ %s" % (n["repo"], n["blocks"], n["waited"])) for n in model["needs"]]
    needs += ["... %d more in the owner items" % (model.get("needs_more") or 0)] * bool(model.get("needs_more"))
    tasks = []
    for rel in model["releases"]:
        tasks.append("%s · %s" % (rel["rel"], rel["bar"]))
        for t in rel["rows"]:
            tasks.append(two("%s %s — %s" % (t["rank"], t["name"], t["what"]), "%s · %s %s · by %s · blocks %s · %s" % (t["repo"], t["goals"], t["bar"], t["by"], t["blocks"], t["status"])))
        tasks += ["... %d more" % (rel.get("more") or 0)] * bool(rel.get("more"))
        tasks += [f("  ✅ %d done: %s" % (len(rel["done"]), ", ".join(rel["done"][:8]) + (", … %d more" % (len(rel["done"]) - 8) if len(rel["done"]) > 8 else "")), 2)] * bool(rel["done"])
    goals = [f(e, 2) for e in errs.get("GOALS", [])]
    for g in model["goals"]:
        goals.append(two("%s %s" % (g["st"], g["goal"]), "%s · %s · %s %s · %s" % (g["repo"], g["mw"], g["step"], g["bar"], g["eta"])))
    goals += ["... %d more" % model["n_more"]] * bool(model["n_more"])
    idle = model.get("idle") or []
    goals += [f("not running: " + ", ".join(idle[:12]) + (", … %d more" % (len(idle) - 12) if len(idle) > 12 else ""), 3)] * bool(idle) + [f(model.get("note") or "", 2)] * bool(model.get("note"))
    merged = [f("%s %s · %s" % (m["pr"], m["goal"], m["repo"]), 2) for m in model["merged"]] or ["(none)" if model["merged_ok"] else "(not read: gh did not answer)"]
    merged += ["... %d more" % model["merged_more"]] * bool(model["merged_more"])
    later = [two("%s %s — %s" % (t["rank"], t["name"], t["what"]), "%s · %s %s · by %s · blocks %s · %s" % (t["repo"], t["goals"], t["bar"], t["by"], t["blocks"], t["status"])) for t in model["later"]]
    later += ["... %d more" % (model.get("later_more") or 0)] * bool(model.get("later_more"))
    slipped = (["No email went for %d hour(s)." % model["missed"]] if model["missed"] else []) + [f(x, 3) for x in model["slipped"]]
    return dict(headline=f(model["head"], 3), machine="\n".join("   " + x for x in fit("Mac: " + model["mach"], 3, 57, "")), critical="\n".join(model["critical"]), needs="\n".join(errs.get("NEEDS YOU") or needs) or "(none)", tree="\n".join(model["tree"]),
                tasks="\n".join(errs.get("TASKS") or tasks) or "(plan missing)", goals="\n".join(goals) or "(none)", merged="\n".join(errs.get("MERGED TODAY") or merged), unknown="\n".join(l for u in model["unknown"] for l in fit("- " + u, 3)),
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
