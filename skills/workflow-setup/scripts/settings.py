#!/usr/bin/env python3
"""Settings: reference [--write], fill-repo, fill-private, show."""
import argparse
import functools
import importlib.util
import json
import os
import re
import subprocess
import sys

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")

REPO, PRIVATE = "repo", "private"
RISKY = ["^\\.github/", "(^|/)auth", "(^|/)migrations?/", "(^|/)(schema|data)\\b"]
TABLE = [
    ("promote_after_goals", REPO, 5, "Merges ahead of production that start a promotion."),
    ("base", REPO, "production", "The branch goals start from and pull requests target."),
    ("agent_command", REPO, [], "The command that runs a goal in the background; the prompt is its last argument."),
    ("check_slots", REPO, 2, "Open PRs with unfinished checks allowed before a push."),
    ("parallel", REPO, 0, "Workers running at once; 0 means unlimited."),
    ("cadence", REPO, "30", "Minutes between operation check-ins, 1 to 60, or off."),
    ("board_max_age", REPO, 5, "Minutes after which an unchanged board card shows as stale."),
    ("checkin_every", REPO, 10, "Least minutes between mailed check-ins, 5 to 10; sent only on a change."),
    ("auto_approve", REPO, False, "true approves what a flow step leaves for the owner, logged auto-approved."),
    ("auto_merge", REPO, False, "true lets the release step merge a goal's PR and publish."),
    ("merge_queue", REPO, False, "true: GitHub's merge queue checks a moved base; merge.py waits for MERGED."),
    ("merge_batch", REPO, False, "true lets merge.py --batch merge 2-3 green goals as one."),
    ("review_hold", REPO, False, "true: merge.py waits (REVIEW_HOLD) for the operation session's review.py record."),
    ("pr_bumps_version", REPO, False, "true moves the last version number once on a goal's branch."),
    ("version_file", REPO, "VERSION", "The file holding the version; a release bumps it, writes the changelog."),
    ("routines", REPO, [], "Commands the release step runs on the base before it merges."),
    ("regression_cron", REPO, "17 */4 * * *", "Five cron fields: when the full regression runs; off is off."),
    ("health_cron", REPO, "47 */4 * * *", "Five cron fields: when health, the judge and its digest run on the Mac; or off."),
    ("judge_env", REPO, "ANTHROPIC_API_KEY", "No longer read."),
    ("judge_setup", REPO, "", "No longer read; old configs stay valid."),
    ("digest_owner", REPO, "", "Who the digest comment mentions; empty is the repo owner (an organisation: none)."),
    ("digest_mail", REPO, "cloudflare", "How the round's digest is mailed: cloudflare, smtp or off; keys stay in Actions secrets."),
    ("smtp_host", REPO, "smtp.gmail.com", "The SMTP server digest_mail smtp uses (with the DIGEST_SMTP_* secrets)."),
    ("smtp_port", REPO, 465, "465 (TLS) or 587 (STARTTLS) for digest_mail smtp."),
    ("review_depth", REPO, "full", "full runs the whole plan and review pipeline and refuses a condensed run; condensed allows one."),
    ("plan_fix_reads", REPO, 2, "Most fix reads a plan gets after its reviews, on the changes only; wording findings are build notes."),
    ("criteria", REPO, True, "true: docs check enforces the PRD page contract (Problem, Requirements, Non-goals, Success metrics, Tests)."),
    ("wiki_dir", REPO, "docs/wiki", "The folder of wiki pages."),
    ("risky_paths", REPO, RISKY, "Regexes for paths whose goals need extra care."),
    ("step_limit", REPO, 0, "Seconds a flow step may run when the flow file sets none; 0 is built-in."),
    ("goal_levels", REPO, "L0", "Row levels a goal lane plans from: L0 (the default), L1 or L2 (every row)."),
    ("regression_runs", REPO, "", "Where the full regression runs: actions (public repo) or mac (private repo, each Mac tick); setup records it."),
    ("machine_setup", REPO, [], "Machine setup items (allow, routine, secret, connector) machine.py applies on adoption."),
    ("automation", REPO, [], "Routines the Automation table lists: {name, does, cadence, runs}."),
    ("deliver_first", REPO, {}, "Default on. {goal: {ID: false}, task: {...}, release: {...}} turns it off for a scope (most specific wins); set only with dlf.py set deliver_first off --scope S --id ID --owner-record R."),
    ("one_review", REPO, False, "true: a goal asks the owner once, at its start (DLF-1.3). Read from committed config. false: later stops wait again; open findings stay."),
    ("topics", REPO, {}, "Home's Topic column: {topic: [feature pages]} in order; unlisted pages go under Other; empty: no column."),
    ("ci_levels", REPO, "nightly", "Target of scheduled and tag regression runs: nightly (every row) or land."),
    ("l1_minutes", REPO, 10, "L1's time goal on a pull request, in minutes; a longer run prints missed: and why."),
    ("time_budget_minutes", REPO, 240, "Active minutes before no new step starts; 0 is none."),
    ("max_merge_rounds", REPO, 8, "Merge rounds goal.py pr may take before it waits."),
    ("max_active_goals", REPO, 20, "Goals live at once (or parallel, if smaller); 0 is none."),
    ("plan_pause_percent", REPO, 80, "Weekly plan % above which no goal starts; 0 is off."),
    ("min_free_memory_gb", REPO, 3, "Free GB below which no lane or goal starts; 0 off."),
    ("memory_start_line", REPO, "25% free", "Free memory to start work, 'N% free'."),
    ("memory_swap_stop", REPO, 95, "Swap % over which a lane stops."),
    ("eta_margin_percent", REPO, 25, "Percent added to a goal's estimate for its hard ETA, 0 to 300."),
    ("token_budget", REPO, 0, "Tokens a goal may spend before no new step starts; 0 means none."),
    ("max_suite_seconds", REPO, 1900, "Longest the full suite may take (slowest of the last 3 runs); qa refuses a goal over it."),
    ("test_budget_minutes", REPO, 15, "Minutes one in-loop test run may take, 15 or more; later rows wait for the full suite."),
    ("prep_budget_minutes", REPO, 15, "Minutes a lane may spend before its first test row, 15 or more; past it, it stops."),
    ("step_budget_minutes", REPO, 30, "Minutes one review or ship step may take, 15 or more."),
    ("stale_branch_days", REPO, 14, "Days a local branch on no remote may sit before health lists it."),
    ("mend", REPO, False, "true lets watch start a fresh agent for a failed goal."),
    ("mend_wait", REPO, 120, "Seconds a failed goal waits before a mender starts."),
    ("max_tries", REPO, 3, "Failed tries a goal gets before it stops and files a finding."),
    ("resume_on_limit", REPO, False, "true lets watch resume a goal that hit a usage limit."),
    ("limit_wait", REPO, 1800, "Seconds to wait after a usage limit before resuming."),
    ("watch_interval", REPO, 20, "Seconds between rounds of watch."),
    ("agent_files", REPO, ["CLAUDE.md", "AGENTS.md"], "Agent entry files setup wires the loop block into; [] turns wiring off."),
    ("template_repo", REPO, "", "The template's GitHub repo (owner/name) update reads releases from, if the package names none."),
    ("milestones_source", REPO, "", "Opt-in: url:<link> or mcp:<server>:<id> (mcp:notion: plus 32 hex), an outside Milestones page docs sync follows."),
    ("reply_hook", REPO, True, "false turns off the reply-format hook (setup.py --reply-hook installs it) in the operation session."),
    ("govern_hook", REPO, True, "false turns off the govern-only hook (edits, commits, pushes refused in the operation session)."),
    ("full_auto", REPO, False, "Off keeps every gate; true lets the operation session take a worker's recommended option, safety ones wait."),
    ("pool_size", REPO, 20, "Idle worker sessions the pool keeps; low, the operation session asks you for more."),
    ("silent_minutes", REPO, 30, "Minutes of silence before a worker shows under Needs you; LOOP_SESSION_QUIET (s) overrides."),
    ("console", REPO, {"file": "", "ready_wait": 10, "late_factor": 2, "merge_within": 15, "gate_stale": 30}, "Console: its lists file (empty = no console) and rule numbers."),
    ("feature_labels", REPO, False, "true tags each health and regression issue feature:<Page>, creating the label."),
    ("workers", REPO, "", "app: no background process; an untaken goal waits for sessions.py bind. auto: a background agent if no session can start."),
    ("command", PRIVATE, ["claude", "-p"], "Flow file: the agent command that runs each flow step unattended."),
    ("allowed_tools", PRIVATE, [], "Flow file: tools a step's agent may use (--allowedTools); empty adds nothing."),
    ("model", PRIVATE, "", "Flow file: the model a step's agent uses, passed as --model; empty keeps the command's own."),
    ("suite", PRIVATE, {"idea": "built-in", "plan": "built-in", "review": "built-in", "qa": "built-in", "ship": "built-in"},
     "Flow file: the skill for each step; built-in runs delivery's own routine."),
    ("steps", PRIVATE, {}, "Flow file: a skill for any one step, replacing the suite's."),
    ("overrides", PRIVATE, {}, "Flow file: per step {skill, model, allowed_tools} that replace the defaults above."),
    ("env", PRIVATE, {}, "Flow file: environment that puts the skills in their unattended mode."),
    ("probe", PRIVATE, [], "Flow file: a command that prints probe_expect when the skills run unattended."),
    ("probe_expect", PRIVATE, "unattended", "Flow file: the word the probe must print."),
    ("leak_prefixes", PRIVATE, [], "Flow file: case-insensitive regexes the package scan blocks in any file or file name."),
    ("full_markers", PRIVATE, {}, "Flow file: per step, strings a full plan or review reply must contain, e.g. {\"review\": [\"...\"]}."),
    ("limit", PRIVATE, 2700, "Flow file: seconds one flow step may run."),
    ("lane_limit", PRIVATE, 2, "Flow file: full regression lanes at once on this machine; more wait (0 is unlimited)."),
    ("rules", PRIVATE, [], "Health file: your own health rules, each {name, command, fix}."),
    ("repos", PRIVATE, [], "Followed repos: one path a line in the repos file, shown on the board."),
    ("notify_email", PRIVATE, False, "Flow file: true mails you each new check-in event through mail.py; per machine."),
    ("machine_sync", PRIVATE, False, "Sync machines."),
    ("notify_budget", PRIVATE, 20, "Daily mail budget."),
]
FLOW_KEYS = ("command", "allowed_tools", "model", "suite", "steps", "overrides", "env", "probe", "probe_expect", "full_markers", "limit")
DEPTHS = ("full", "condensed")


def keys(home):
    return [row for row in TABLE if row[1] == home]


def shown(value):
    return json.dumps(value) if not isinstance(value, str) else value or "(empty)"


HEAD = ["| Setting | Default | What it does |", "|---|---|---|"]


def rows(home):
    return ["| `%s` | `%s` | %s |" % (k, shown(d), t) for k, _, d, t in keys(home)]


def reference():
    out = ["# Settings reference", "",
           "Generated by `settings.py reference --write`; do not edit by hand. Setup writes both halves with these defaults.",
           "", "## Repo settings", "", "In `.loop/config.json`, committed and shared. 0 for `parallel` means unlimited.", "",
           *HEAD]
    out += rows(REPO)
    out += ["", "## Private settings", "", "Outside the repo, never committed: `~/.workflow-loop/flow.json` (or `$LOOP_FLOW`), "
            "`~/.workflow-loop/health.json` (or `$LOOP_HEALTH`) and `~/.workflow-loop/repos`.", "",
            *HEAD]
    out += rows(PRIVATE)
    return "\n".join(out) + "\n"


def write_json(path, data, mode=None):
    path = os.path.realpath(path)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if mode is None and os.path.exists(path):
        mode = os.stat(path).st_mode & 0o777
    temp = "%s.%d.tmp" % (path, os.getpid())
    try:
        with os.fdopen(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode or 0o644), "w") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")
        if mode:
            os.chmod(temp, mode)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.remove(temp)


def load(path):
    try:
        with open(path) as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return {}


DESK_DOC = """Phone-first onboarding (#4805): list every setup step that needs a desk, run each once up front, and check that a phone-only
session can start a goal.

usage: setup.py desk list [--repo DIR]         each desk-only step with its state (done, listed, open)
       setup.py desk run [--repo DIR]          verify what can be verified, print each open desk step once with how to do it
       setup.py desk done STEP [STEP ...]      record that you did a desk step (the app's own setting is the truth)
       setup.py desk check [--repo DIR]        DESK OK when nothing is left at the desk and a phone-only start works; else one GAP line each

A phone over Remote Control can read check-ins and mail, answer, approve and start goals, but the app refuses session starts from
it, so everything the app needs trusted, approved or signed in must be done once at the desk. Steps a file can prove (private
names file, mail.env present, the agent command on the PATH, Codex login) are verified by `run`, never read: only whether the file
exists. The rest are recorded with `done`. The record is machine-local (`$LOOP_DESK_HOME`, else ~/.workflow-loop/desk.json) and
holds step names and times only. With `workers: app` in the repo config a goal waits for a bound session when the app refuses
one, so check lists that too. Writes nothing in the repo.
"""


HEALTH_RULES = {"_comment": "rules: [{name, group (a health group or repo), feature, command (words; exit 0 pass, 2 warn, 1 fail), fix, "
                "break (a command that makes it fail)}]. off: {default rule: reason}.", "rules": [], "off": {}}


def repo_defaults():
    return {k: d for k, _, d, _ in keys(REPO)}


RETIRED = ("criteria_max", "max_regression_rows", "health_script_bytes", "health_skill_lines")


def check_depth(held, path):
    if "review_depth" in held and held["review_depth"] not in DEPTHS:
        sys.exit("REFUSED: review_depth is %r in %s. Fix: full or condensed." % (held["review_depth"], path))


def repo_help(held):
    found = held.get("_help") if isinstance(held.get("_help"), dict) else {}
    return dict({k: t for k, _, _, t in TABLE if k in ("review_depth",)}, **found)


def private_path():
    return os.path.expanduser(os.environ.get("LOOP_FLOW") or "~/.workflow-loop/flow.json")


def fill_private(path=None):
    path = path or private_path()
    held = load(path)
    added = [k for k in FLOW_KEYS if k not in held]
    help_ = dict(held.get("_help") or {})
    new = dict(held)
    for key, _, default, text in TABLE:
        if key in FLOW_KEYS:
            new.setdefault(key, default)
            help_.setdefault(key, text.split(": ", 1)[-1])
    suite = new.get("suite")
    if isinstance(suite, dict) and not any(suite.values()) and not new.get("steps"):
        new["suite"] = dict.fromkeys(("idea", "plan", "review", "qa", "ship"), "built-in")
        added.append("suite")
    new["_help"] = help_
    if new != held:
        write_json(path, new, 0o600)
    health = health_path()
    if not os.path.exists(health):
        write_json(health, {"rules": []}, 0o600)
    repos = os.path.expanduser("~/.workflow-loop/repos")
    if not os.path.exists(repos):
        os.makedirs(os.path.dirname(repos), exist_ok=True)
        open(repos, "w").close()
        os.chmod(repos, 0o600)
    return added


def health_path():
    return os.path.expanduser(os.environ.get("LOOP_HEALTH") or "~/.workflow-loop/health.json")


@functools.lru_cache(None)
def names():
    """The owner's private-name patterns, from private.py."""
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-delivery", "scripts", "private.py")
        spec = importlib.util.spec_from_file_location("private_names", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        state, found, _ = mod.patterns()
        return tuple(p for _, p in found) if state == "on" else ()
    except Exception:
        return ()


def private_value(text):
    text, home = str(text), os.path.expanduser("~")
    return bool((len(home) > 1 and home in text) or any(p.search(text) for p in names())
                or re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+|\b(?:sk-|ghp_|github_pat_|xox[abp]-|AKIA)[\w-]{8,}|\b[A-Za-z0-9]{41,}\b", text))


def resolve(repo):
    """[(setting, value, layer, home)]."""
    held, flow, health = load(os.path.join(repo, ".loop", "config.json")), load(private_path()), load(health_path())
    named = lambda var, path: "$" + var if os.environ.get(var) else path.replace(os.path.expanduser("~"), "~")
    homes = {"flow": named("LOOP_FLOW", private_path()), "health": named("LOOP_HEALTH", health_path())}
    rows = []
    for key, home, default, _ in TABLE:
        src = health if key == "rules" else flow
        at = ".loop/config.json" if home == REPO else "~/.workflow-loop/repos" if key == "repos" else homes["health" if key == "rules" else "flow"]
        value, layer = default, "default"
        if home == PRIVATE and key in src:
            value, layer = src[key], "local"
        if key in held:
            value, layer = held[key], "repo" if home == REPO else "repo (local setting in a committed file)"
        rows.append((key, value, layer, at))
    return rows


def show(repo, as_json):
    out = []
    for key, value, layer, at in resolve(repo):
        value = sorted(value) if key == "env" and isinstance(value, dict) else value
        out.append((key, "(withheld: holds a private value)" if private_value(json.dumps(value)) else value, layer, at))
    if as_json:
        return print(json.dumps([dict(zip(("setting", "value", "layer", "home"), r)) for r in out], indent=2))
    print("| setting | value | layer | home |\n|---|---|---|---|")
    print("\n".join("| %s | %s | %s | %s |" % (k, v if isinstance(v, str) else shown(v), layer, at) for k, v, layer, at in out))
    print("NOTE: scripts read repo values directly; a local value wins only where its own home is read")


def fill_repo(path):
    held = load(path)
    check_depth(held, path)
    source = held.get("milestones_source", "")
    if source and not re.fullmatch(r"url:\S+|mcp:(?!notion:)\w[\w-]*:\S+|mcp:notion:[0-9a-f]{32}", str(source)):
        sys.exit("REFUSED: milestones_source is %r in %s. Fix: url:<link>, mcp:<server>:<id>, mcp:notion:<32 hex>." % (source, path))
    added = [k for k in repo_defaults() if k not in held]
    merged = dict(held, **{k: v for k, v in repo_defaults().items() if k not in held})
    merged["_help"] = repo_help(held)
    import agents
    merged["automation"] = agents.fill_automation(merged, os.path.dirname(os.path.dirname(os.path.abspath(path))))
    if merged != held:
        write_json(path, merged)
    rules = os.path.join(os.path.dirname(os.path.abspath(path)), "health-rules.json")
    if not os.path.exists(rules):
        write_json(rules, HEALTH_RULES)
    return added


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("reference").add_argument("--write", action="store_true")
    sub.add_parser("fill-repo").add_argument("--repo", default=".")
    sub.add_parser("fill-private").add_argument("--file", default="")
    sh = sub.add_parser("show")
    sh.add_argument("--repo", default=".")
    sh.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.command == "reference":
        text = reference()
        if args.write:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "settings.md")
            with open(path, "w") as handle:
                handle.write(text)
            print("WROTE " + os.path.normpath(path))
        else:
            print(text, end="")
        return 0
    if args.command != "fill-private":
        top = subprocess.run(["git", "-C", args.repo, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or args.repo
    if args.command == "show":
        show(top, args.json)
    elif args.command == "fill-repo":
        path = os.path.join(top, ".loop", "config.json")
        print("FILLED %s: %s" % (path, ", ".join(fill_repo(path)) or "nothing missing"))
    else:
        added = fill_private(args.file or None)
        print("FILLED %s: %s" % (args.file or private_path(), ", ".join(added) or "nothing missing"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
