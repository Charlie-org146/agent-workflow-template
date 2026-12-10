"""the regen, pull request and owed text of a goal"""
import json
import os
import re
import sys
import time


def regen(g, slug):
    # #5317
    if g.git("ls-files", ".loop/START.md"):
        g.run([sys.executable, _s.tool("workflow-docs", "scripts", "entry.py"), "write"])
        files = g.git("diff", "--name-only", "--", "CLAUDE.md", "AGENTS.md", ".loop/START.md").split()
        files and g.git("commit", "-m", "Regenerate START.md for " + slug, "--", *files)
    done = g.run([sys.executable, _s.tool("workflow-release", "scripts", "wiki.py"), "prepare", slug, "--commit"])
    done.returncode and print("NOTE: stale page: " + done.stdout)
    return g.git("rev-parse", "HEAD")


def nag(g, args):
    entry = _s.tool("workflow-docs", "scripts", "entry.py")
    if not os.path.exists(entry):
        return print("NOTE: entry.py is missing, so the template version was not checked. Fix: reinstall the skills", file=sys.stderr)
    seen = g.run([sys.executable, entry, "lag", "--new", args.slug, "--repo", g.root()])
    sys.stdout.write(seen.stdout)
    sys.stderr.write(seen.stderr)
    seen.returncode == 3 and sys.exit(2)


def bind_here(g, slug):
    bind = _s.tool("workflow-monitoring", "scripts", "sessions.py")
    if os.environ.get("CLAUDE_CODE_HOST_SESSION_ID") and os.path.exists(bind):
        done = g.run([sys.executable, bind, "bind", slug, "self"])
        print(done.stdout + done.stderr, end="")


def frozen_fields(g, args, lines, touches):
    bad = [t for t in touches if _s.surface(t) is None]
    if bad:
        g.no("%s isn't a GitHub surface. Fix: one of github:%s" % (", ".join(bad), ", github:".join(_s.SURFACES)))
    if _s.says_bump(args.goal):
        print("WARN: the goal text says %s; the operation records it with goal.py set %s --bump %s --why ..." % (
            _s.says_bump(args.goal), args.slug, _s.says_bump(args.goal)))
    held = _s.budget_of(g.config())
    eta = _s.monitor("auto", True).eta_new(g.root(), args.slug, lines, touches, held["minutes"], g.config())
    isinstance(eta, dict) and isinstance(eta.get("minutes"), int) and eta.setdefault("first", eta["minutes"])  # the frozen figure: a later edit shows (ETA_EDITED)
    return {"size": _s.size_of(lines, touches, g.root()), "budget": held,
            "eta": eta,
            "preflight": _s.monitor("replan", True).preflight_new(g.root(), g.config(), held["minutes"], touches)}


def plan_ahead(state, runs, step):
    return step == "plan" and _s.view(state, runs).get("preflight_answers", {}).get("answers", {}).get("plan") == "approve ahead"


TOOL_PATH = re.compile(r"^(skills/[^/]+/scripts/[^/]+|scripts/[^/]+|\.github/workflows/[^/]+)$")
EMPTY_SEARCHED = {"", "none", "n/a", "na", "x", "-", "tbd", "todo", "<searched>", "<online solutions searched and the one adopted>"}


def searched_gap(g, searched, touches):
    """"" or the SEARCH_ADOPT_MISSING refusal: a goal whose Touches add a new tool file (under skills/*/scripts/, scripts/ or .github/workflows/, absent at the base ref) must carry a Searched line
    naming the online solutions looked at and the one adopted, or why we build our own. It reads the field, it does not judge the search. dev/toy tests are not tools; a base ref that does not
    resolve skips the check with a NOTE (nothing is shown as checked). A check only ever refuses; it never widens a goal's files."""
    base = g.config()["base"]
    ref = next((r for r in ("origin/" + base, base) if g.run(["git", "rev-parse", "--verify", "--quiet", r]).returncode == 0), "")
    new = [t for t in touches if TOOL_PATH.match(t) and ref and g.run(["git", "cat-file", "-e", "%s:%s" % (ref, t)]).returncode != 0]
    if not ref and any(TOOL_PATH.match(t) for t in touches):
        print("NOTE: no base ref to compare with, so the Searched check was skipped")
    if not new or " ".join((searched or "").split()).lower() not in EMPTY_SEARCHED:
        return ""
    return ("this goal builds a tool (%s) and has no Searched line. Fix: --searched \"<the online solutions searched and the one adopted, or why we build our own>\" (SEARCH_ADOPT_MISSING)" % ", ".join(new[:3]))


def eta_line(fields):
    eta = fields.get("eta") or {}
    return "%d active minutes (%s)" % (eta.get("minutes", 0), eta.get("basis", "none"))


APP_MARK = "## Owner steps for the loop's app"
APP_STEPS = APP_MARK + """

Ignore these once the app is set up.

0. The loop's GitHub App exists and is installed on this repository with pull-requests write and contents read, and the signed-in gh can run workflows. This goal creates none of it.
1. Set the repository variables LOOP_APP_ID and LOOP_APP_LOGIN (the app's slug, without "[bot]"). Set both.
2. Set the repository secret LOOP_APP_KEY.
3. Turn on code-owner review on main's ruleset.
4. After an app-opened pull request merges with your review, remove the temporary bypass. Look at the first app-opened pull request: its author is the app and the quick-check workflow started.
"""
APP_BODY_LIMIT = 60000  # a workflow_dispatch input holds about 65,535 characters in all
APP_WAIT, APP_POLL = 120, 5
APP_NOTES = {
    "unset": "NOTE: this pull request is opened as your account. Owner step: set the repository variables LOOP_APP_ID and LOOP_APP_LOGIN and the repository secret LOOP_APP_KEY so the loop opens it as its GitHub App (the steps are in the pull request body).",
    "unreadable": "NOTE: could not read the repository variables, so this pull request is opened as your account. Owner step: set the repository variables LOOP_APP_ID and LOOP_APP_LOGIN and the repository secret LOOP_APP_KEY so the loop opens it as its GitHub App (the steps are in the pull request body).",
    "dispatch": "NOTE: the open-pr workflow could not be started (it must be on the base branch, and gh must be allowed to run workflows), so this pull request is opened as your account. Owner step: see the steps in the pull request body.",
    "late": "NOTE: the app route was tried and no pull request appeared in %d s, so it is opened as your account. Look at the open-pr workflow run and the repository secret LOOP_APP_KEY (with the variable set and the secret missing, each pr waits this long and leaves one red run)." % APP_WAIT,
}


def app_state(g):
    """"set" when the repository variable LOOP_APP_ID exists, "unset" when it does not, "unreadable" when gh cannot say. Names only: no value and no secret is ever read."""
    done = g.run(["gh", "variable", "list", "--json", "name"])
    if done.returncode:
        return "unreadable"
    try:
        names = [item.get("name") for item in json.loads(done.stdout or "[]")]
    except (ValueError, AttributeError):
        return "unreadable"
    return "set" if "LOOP_APP_ID" in names else "unset"


def app_body(body):
    """the body as a dispatch input: whole, or cut from the front so the owner-steps block (found by its marker line) and what follows it stay"""
    if len(body) <= APP_BODY_LIMIT:
        return body
    at = body.find(APP_MARK)
    if at < 0:
        return body[:APP_BODY_LIMIT]
    keep, cut = body[at:][:APP_BODY_LIMIT], "\n(the earlier text is cut here; see the goal file)\n\n"
    room = APP_BODY_LIMIT - len(keep) - len(cut)
    return body[:room] + cut + keep if room > 0 else keep


def app_found(g, state):
    done = g.run(["gh", "pr", "list", "--head", state["branch"], "--state", "open", "--json", "url"])
    try:
        return (json.loads(done.stdout or "[]") or [{}])[0].get("url", "") if not done.returncode else ""
    except (ValueError, AttributeError, IndexError):
        return ""


def app_open(g, state, base, body):
    """dispatch open-pr.yml and wait for its pull request; "" when none appears in time, None when the dispatch itself failed"""
    fields = ["-f", "branch=" + state["branch"], "-f", "base=" + base, "-f", "title=" + state["goal"][:70], "-f", "body=" + app_body(body)]
    if g.run(["gh", "workflow", "run", "open-pr.yml", "--ref", base] + fields).returncode:
        return None
    for _ in range(APP_WAIT // APP_POLL):
        time.sleep(APP_POLL)
        if url := app_found(g, state):
            return url
    return ""


def pr_open(g, state, base, info, body):
    for wait in (2, 5, 0):
        pushed = g.run(["git", "push", "-u", "origin", state["branch"]])
        if not pushed.returncode:
            break
        time.sleep(wait)
    if pushed.returncode:
        g.no("push failed:\n" + pushed.stderr)
    if info.get("state") == "OPEN":
        return info["url"]
    seen = app_state(g)
    if seen == "set":
        url = app_open(g, state, base, body)
        if url:
            return url
        seen = "late" if url == "" else "dispatch"
    print(APP_NOTES[seen])
    path = g.state_path(state["slug"]) + ".body"
    g.write(path, body)
    done = g.run(["gh", "pr", "create", "--base", base, "--head", state["branch"], "--title", state["goal"][:70], "--body-file", path])
    if done.returncode:
        if url := app_found(g, state):  # the workflow's late run won the race
            return url
        g.no("%s: %s" % ("gh pr create", done.stderr.strip()))
    return done.stdout.strip().splitlines()[-1]


def pr_text(g, state):
    import guards, private, records, role
    base, cfg = g.base_ref(state), g.config()
    body = pr_body(g.read(g.goal_file(state["slug"])), _s.view(state, g.state_dir()), cfg, role.setting_of(cfg),
                          "", regen_warnings(g, base)) + records.pr_lines(g.root(), state["slug"])
    found = private.scan(g.root(), base, {"pr-title": state["goal"][:70], "pr-body": body})
    stop = private.refusal(found, base) or private.cannot(g.root(), base)
    if stop:
        guards.refuse_no_try(state, stop[0], stop[1], stop[2], g.save)
    if found["state"] == "none":
        state.setdefault("log", []).append("%s %s" % (guards.now(), found["note"]))
    return body.replace("\n## Result\n", "\n## Result\n\n" + found["note"] + "\n", 1)


def verdicts(text):
    return [" ".join(item.split())[:200] for item in _s.VERDICT.findall(text or "")][:12]


def step_line(step, seen):
    flow = seen.get("flow") or {}
    spent = _s.tokens().fresh((seen.get("tokens") or {}).get(step))
    line = "\n- %s: %s" % (step, flow.get(step, "not run"))
    if spent:
        line += " (%s tokens)" % format(spent, ",")
    for item in ((seen.get("verdicts") or {}).get(step) or []):
        line += "\n  - verdict: " + item
    return line


def regen_warnings(g, base):
    git = lambda *args: g.git(*args, check=False)
    gone = [line for line in git("diff", "--name-only", "--diff-filter=D", "--no-renames", base + "...HEAD").splitlines() if line]
    scripts = [p for p in git("ls-files").splitlines() if p.endswith((".py", ".sh")) or p.startswith(".github/workflows/")]
    found = []
    for path in gone:
        named = git("grep", "-l", "-F", path, "--", *scripts).split() if scripts else []
        for script in named:
            found.append("WARN: %s names %s, which this goal deletes; it may write it back. Fix: update or delete %s in "
                         "this goal, or ask the operation session to widen touches" % (script, path, script))
    return found


def pr_body(goal_text, seen, cfg, setting, scan_note, warnings, base_note=""):
    depth, why = _s.depth_for(setting, seen)
    held, source = _s.budget(seen, cfg)
    parts = ["%dm" % held["minutes"] if held["minutes"] else "", "%s tokens" % format(held["tokens"], ",") if held["tokens"] else ""]
    body = goal_text + "\n## Result\n\nSkill flow:" + "".join(step_line(step, seen) for step in _s.STEPS) + "\n"
    body += seen.get("pr_lane", "")
    body += "\nReview depth: %s (%s).\n" % (depth, why)
    body += "Budget: %s (%s); spent: %s.\n" % (", ".join(p for p in parts if p) or "none set", source, _s.tokens_text(seen))
    body += scan_note + "\n"
    surfaces = [t for t in (seen.get("touches") or []) if t.startswith("github:")]
    if surfaces:
        body += "GitHub surfaces this goal changes: %s.\n" % ", ".join(surfaces)
    if base_note:
        body += base_note + "\n"
    if warnings:
        body += "\n" + "\n".join("- " + w for w in warnings) + "\n"
    return body + "\n" + APP_STEPS


def off_rows(text):
    bad, un = re.findall(r"^FAIL (\S+)", text, re.M), re.findall(r"^UNPROVEN ([^\s:]+)", text, re.M)
    return un if un and not bad and set(un) <= set(re.findall(r"^SKIPPED (\S+)", text, re.M)) else []


def off_line(text):
    return "\nLANE_OWED %s: skipped on this platform and never seen failing" % ", ".join(off_rows(text))


def off_reply(lane_line):
    m = re.search(r"^LANE_OWED (.+?):", lane_line, re.M)
    return m and ("%s\nPENDING: waiting for off-platform proof of %s. On a Linux or Mac runner run regression.py red ID --break "
                  "CMD for each, then here regression.py red ID --off-platform --runner NAME --commit SHA; then answer go on\nSTEP: pending\n"
                  % (lane_line, m.group(1))) or ""


def pr_fail(g, state, head, line, ids):
    wait = off_reply(line)
    if wait:
        print(re.sub(r"answer go on\s*STEP: pending", "run pr again", wait).strip())
        return 1
    g.private.pr_result(g.root(), g.config()["base"], head, state["branch"], False)
    g.failed_try(state, "regression lane failed: " + (", ".join(ids) or line.splitlines()[-1][:200]), "build",
                 "fix the failing rows, commit, then run pr again")
    return 1


def main_here(g, args):
    gitdir, common = (os.path.realpath(g.git("rev-parse", flag)) for flag in ("--git-dir", "--git-common-dir"))
    if gitdir == common and os.path.isdir(os.path.join(common, "loop", "worktrees")):
        g.no("--here in the repo's main checkout would leave it on a loop branch. Fix: git worktree add -b loop/%s "
             "%s origin/main, then run goal.py new there" % (args.slug, os.path.join(common, "loop", "worktrees", args.slug).replace(os.sep, "/")))


def owed(root, text):
    try:
        mod = _s.monitor("pool")
    except Exception:
        return []
    return mod.pr_owed(None, root, text)


def cmd_show(g, args):
    state = g.load(args.slug)
    state["resume_at"] = _s.resume_at(state, g.guards.moved_since_plan(g, state))
    state["minutes"] = {"charged": _s.active_minutes(state, None, g.config()), "wall": _s.wall_minutes(state)}
    for step, held in (state.get("tokens") or {}).items():  # first, so the output cap never cuts them
        if isinstance(held, dict):
            print("TOKENS %s: %s, %s calls, %s, peak context %s" % (step, ", ".join("%s %s" % (k, format(int(held.get(k) or 0), ",")) for k in (
                "input", "cache_read", "cache_write", "output", "reported") if held.get(k)), held.get("calls", 0), held.get("model") or "?",
                format(int(held.get("peak") or 0), ",")))
    print(json.dumps(state, indent=2))


import fit as _s  # noqa: E402
