"""The hourly email's live sources: one reader per section (hourly-email-live-sources). A reader returns its rows and an error that is
None, or the line naming the source it could not read; email_model.py prints that line in place of the rows. No reader keeps an
earlier read, reads the check-in text or opens a flow file itself (machines.shared reads the machine_sync switch).
- NEEDS YOU: the owner's open items, the file the machine-local LOOP_OWNER_ITEMS names; only items whose {repo} is this repo's folder.
- TASKS and WHAT BLOCKS WHAT: the task table (.loop/tasks with .loop/plan.md, read by plan_view) and its links.
- GOALS: this machine's run records and the other machines' snapshots (the local refs/loop/snapshot/* refs, never fetched here; only with
  machine_sync on), each judged live against one `gh pr list --state all` answer. MERGED TODAY: the same answer."""
import calendar
import datetime
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import auto  # noqa: E402
import board_status as bs  # noqa: E402
import graph  # noqa: E402
import live_board as lb  # noqa: E402
import machines  # noqa: E402
import pause_view  # noqa: E402
import plan_view  # noqa: E402

SOURCES = {"NEEDS YOU": "the owner's open items", "TASKS": "the task table", "GOALS": "the live run records of every machine",
           "MERGED TODAY": "merged pull requests", "WHAT BLOCKS WHAT": "the task table's links"}
OWNER = "the owner's open-items file is not readable here"
TASKS = "the task table is not readable here"
RUNS = "this machine's run records are not readable here"
SYNC = "other machines' records not readable here (sync off or no answer)"
GH, LIMIT, FRESH, FLOW = 10, 300, 6, bs.FLOW  # gh seconds, pull requests read, a snapshot's age limit in silent limits (3h at 30m)
NEW = ("worker", "eta", "hold_at", "held_at", "last", "spent")  # the snapshot fields a machine on older code does not write


def config(root):
    return bs.read_json(os.path.join(root, ".loop", "config.json")) or {}


def stale_after(cfg):
    """The repo setting email_stale_after: a goal whose active minutes pass this multiple of its ETA is not running (default 2)."""
    try:
        found = float(cfg.get("email_stale_after") or 2)
    except (TypeError, ValueError):
        return 2.0
    return found if found > 0 else 2.0


def owner_items(root):
    """(this repo's open items, error) from the file LOOP_OWNER_ITEMS names: `N. {repo} {release} · {task} · {goal}: … Type in {session}: …`
    per item, each returned without its number and repo. An empty file is no item; an unset or unreadable one is the named line."""
    try:
        with open(os.environ.get("LOOP_OWNER_ITEMS") or "", encoding="utf-8") as handle:
            text = handle.read(262144)
    except (OSError, ValueError):
        return [], OWNER
    repo = os.path.basename(os.path.abspath(root))
    found = [" ".join(x.split()) for x in re.split(r"\n(?=\d+\. )", text) if x.strip()]
    return [re.sub(r"^\d+\.\s+\S+\s*", "", x) for x in found if (x.split() + ["", ""])[1] == repo], None


def tasks(root, runs):
    """(the plan view of the task table, error)."""
    try:
        folder = os.path.join(root, ".loop", "tasks")
        os.path.lexists(folder) and os.listdir(folder)
        return plan_view.view(root, runs), None
    except Exception:  # noqa: BLE001 - any failure of the table is named, never replaced by an older read
        return dict(items=[], unknown=[], task_of={}, plan=False, critical=[TASKS], tree=[TASKS]), TASKS


def pulls(root, test=None):
    """Every pull request of one `gh pr list --state all` answer (number, branch, state, merged time), or None when gh did not answer."""
    cmd = (os.environ.get("LOOP_HOURLY_GH") if test else None) or "gh"
    try:
        done = subprocess.run([cmd, "pr", "list", "--state", "all", "--limit", str(LIMIT), "--json", "number,headRefName,state,mergedAt"],
                              cwd=root, capture_output=True, text=True, timeout=GH)
        data = json.loads(done.stdout) if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError):
        data = None
    return [p for p in data if isinstance(p, dict)] if isinstance(data, list) else None


def merged(prs, now, since=0):
    """[(at, number, goal slug)] of the pull requests merged today (local day) or since the last email, newest first; None with no answer."""
    if prs is None:
        return None
    day, got = time.strftime("%Y-%m-%d", time.localtime(now)), []
    for pr in prs:
        try:
            at = calendar.timegm(time.strptime(pr["mergedAt"], "%Y-%m-%dT%H:%M:%SZ"))
            if time.strftime("%Y-%m-%d", time.localtime(at)) == day or since and at > since:
                got.append((at, int(pr["number"]), re.sub(r"[^\w./-]", "", str(pr["headRefName"])).rpartition("/")[2][:40]))
        except (KeyError, ValueError, TypeError):
            pass
    return sorted(got, reverse=True)


def local(root):
    """(this machine's run records, error): retired ones and records stamped with another machine are left out."""
    folder = os.path.join(lb.loop_dir(root), "runs")
    try:
        os.path.lexists(folder) and os.listdir(folder)
    except OSError:
        return [], RUNS
    here = graph.machine_name()
    return [r for r in lb.load(root) if str(r.get("machine") or here) == here], None


def peers(root, now, cfg):
    """([(machine, snapshot time, goal)], [errors], note): the other machines' snapshots this repo holds as local refs."""
    if not machines.shared(root):
        return [], [], SYNC
    rows, errs, limit = [], [], FRESH * graph.silent_limit(cfg)
    refs = [r for r in (machines.sh("for-each-ref", "--format=%(refname)", machines.SNAP, cwd=root) or "").split() if r[len(machines.SNAP):] != machines.me()]
    for ref in sorted(refs):
        name = ref[len(machines.SNAP):]
        try:
            snap = json.loads(machines.sh("cat-file", "blob", ref, cwd=root) or "")
            at, goals = float(snap["at"]), [g for g in snap["goals"] if isinstance(g, dict)]
        except (ValueError, KeyError, TypeError):
            errs.append("%s's records are not readable here (no answer)" % name)
            continue
        if now - at > limit:
            errs.append("%s's records are not readable here (snapshot older than %gh)" % (name, limit / 3600))
        elif any(k not in g for g in goals for k in NEW):
            errs.append("%s's records are not readable here (old snapshot)" % name)
        else:
            rows += [(name, at, g) for g in goals]
    return rows, errs, "" if refs else SYNC


def state(g, limit):
    """'running', 'past ETA', the real state of a goal that is not running, or '' for one left out (merged, moved, retired)."""
    st = g["status"]
    if g["pr"] == "MERGED" or g["merged"] or st in ("retired", "moved"):
        return ""
    if g["pr"] == "CLOSED":
        return "closed"
    if g["paused"]:
        return "paused"
    if st != "running":
        return "awaiting merge" if st == "done" else st if st in ("waiting", "failed", "stopped", "queued") else ""
    if g["eta"] and g["spent"] > limit * g["eta"]:
        return "over %g x ETA" % limit
    if g["quiet"]:
        return "silent"
    return "past ETA" if g["eta"] and g["spent"] > g["eta"] else "running"


def goals(root, now, prs, cfg, found):
    """([running goal rows], ['slug (state)' of the others], [errors], note) from this machine's records `found` (local's answer)
    and the other machines' snapshots. Live: status running, machines.live, not paused, its pull request (if any) open, within
    email_stale_after x its ETA in active minutes; a goal with no ETA is judged by silence alone."""
    at = datetime.datetime.fromtimestamp(now, datetime.timezone.utc)
    pr = {str(p.get("headRefName")): str(p.get("state")) for p in prs or []}
    limit, quiet, here = stale_after(cfg), graph.silent_limit(cfg), graph.machine_name()
    runs, err = found
    seen, folder = [], os.path.join(lb.loop_dir(root), "runs")
    for run in runs:
        eta_of = auto.eta_seen(root, run) if os.path.exists(os.path.join(folder, "%s.extra.json" % run["slug"])) else run  # the sidecar's eta_extend, when there is one
        eta = auto.eta_minutes(eta_of)
        seen.append(dict(slug=run["slug"], goal="%s (%s)" % (plan_view.clean(str(run.get("goal") or run["slug"])), run["slug"]), status=run.get("status"),
                         machine=os.path.basename(str(run.get("machine") or here).rstrip("/")), worker=lb.worker_of(run), step=run.get("step"),
                         paused=pause_view.paused(run), quiet=not machines.live(run, None, at, cfg), eta=eta, merged=graph.merged(run),
                         spent=bs.active_minutes(eta_of, at, cfg) if eta else 0, pr=pr.get("loop/" + run["slug"])))
    rows, errs, note = peers(root, now, cfg)
    for name, then, g in rows:
        last, slug = graph.parse_at(g.get("last")), re.sub(r"[^\w.-]", "", str(g.get("slug")))[:60]
        seen.append(dict(slug=slug, goal=slug, status=g.get("status"), machine=name, worker=plan_view.clean(str(g.get("worker")))[:60], step=g.get("step"),
                         paused=pause_view.paused(g), quiet=not last or then - last.timestamp() > quiet, eta=int(g.get("eta") or 0), merged=False,
                         spent=int(g.get("spent") or 0), pr=pr.get("loop/" + slug)))
    live, idle = [], []
    for g in sorted(seen, key=lambda g: (g["slug"], g["machine"])):
        g["state"] = state(g, limit)
        if g["state"] in ("running", "past ETA"):
            live.append(g)
        elif g["state"]:
            idle.append("%s (%s)" % (g["slug"], g["state"]))
    return live, idle, [err] * bool(err) + errs, note
