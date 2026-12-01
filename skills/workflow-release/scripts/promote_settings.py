#!/usr/bin/env python3
"""Task 16 goal 1, done line 14: the exact branch protection and ruleset settings for main and production (the OWNER's setting step), and a
health check that names every one that is missing.

usage: promote_settings.py settings          print the exact settings, one per line
       promote_settings.py health [--repo O/R]   exit 1 and name EVERY missing setting (read by gh; a fake gh in the rows)
       promote_settings.py pin               print the sha1 FULL_RUN_SHA must hold (of .github/workflows/regression.yml)

GitHub rulesets name bypass actors (roles, teams, apps), not workflows: lines 1 and 9 of the goal rest on these settings plus this health check,
which also lists any workflow that pushes production besides promote.yml. A GitHub Actions app push cannot be stopped by a ruleset."""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)

QUICK_CHECKS = "quick-checks"  # the one required check on main: the job name AND the workflow name (a row asserts the yml says it)
FULL_RUN_SHA = "213bc8b62db7cb8b151ed1f052bb7ad735504e9a"  # sha1 of the generated .github/workflows/regression.yml (`pin` prints it; set by the tool, never typed)
ACTIONS_APP = 15368  # the GitHub Actions app id: the one bypass actor of production
SETTINGS = (
    ("main-required-check", "ruleset on main: require the status check `%s` (integration GitHub Actions) and nothing that runs tests" % QUICK_CHECKS),
    ("main-merge-queue", "ruleset on main: turn the merge queue on (merge_group runs `%s`)" % QUICK_CHECKS),
    ("production-no-push", "ruleset on production: block every push, force push and deletion; the only bypass actor is the GitHub Actions app"),
    ("production-environment", "deployment environment `production`: deployment branches limited to main, the owner as required reviewer"),
    ("promote-tag-ruleset", "tag ruleset on promote-*: create by the GitHub Actions app only, no update, no delete"),
    ("full-run-pin", "regression.yml equals the generated text pinned by FULL_RUN_SHA in promote_settings.py"),
    ("single-mover", "no workflow but promote.yml pushes production"),
)


def gh(*argv):
    try:
        done = subprocess.run(("gh",) + argv, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        return json.loads(done.stdout) if done.returncode == 0 and done.stdout.strip() else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None


def rulesets(repo):
    base = "repos/%s" % (repo or "{owner}/{repo}")
    listed = gh("api", base + "/rulesets") or []
    return [gh("api", "%s/rulesets/%s" % (base, r.get("id"))) or r for r in listed], gh("api", base + "/environments/production")


def kinds(rule):
    return {r.get("type") for r in rule.get("rules", [])}


def on(rule, ref):
    return any(ref in (rule.get("conditions", {}).get("ref_name", {}).get("include") or []) for ref in (ref,))


def pin():
    try:
        return hashlib.sha1(open(os.path.join(".github", "workflows", "regression.yml"), encoding="utf-8").read().strip().replace("\r\n", "\n").encode()).hexdigest()
    except OSError:
        return ""


def pushers():
    """Workflow files other than promote.yml that push to production."""
    hit = re.compile(r"refs/heads/production|:production\b|origin\s+production\b|HEAD:production")
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(".github", "workflows", "*.y*ml"))
                  if os.path.basename(p) != "promote.yml" and hit.search(open(p, encoding="utf-8").read()))


def health(repo):
    sets, env = rulesets(repo)
    prod = [r for r in sets if on(r, "refs/heads/production") and r.get("target") == "branch"]
    main = [r for r in sets if on(r, "refs/heads/main") or on(r, "~DEFAULT_BRANCH")]
    tag = [r for r in sets if r.get("target") == "tag" and any("promote-" in x for x in r.get("conditions", {}).get("ref_name", {}).get("include", []))]
    checks = [c.get("context") for r in main for x in r.get("rules", []) if x.get("type") == "required_status_checks"
              for c in x.get("parameters", {}).get("required_status_checks", [])]
    bypass = lambda rs: {a.get("actor_id") for r in rs for a in r.get("bypass_actors", [])}
    policy = (env or {}).get("deployment_branch_policy") or {}
    reviewers = [p for p in (env or {}).get("protection_rules", []) if p.get("type") == "required_reviewers"]
    ok = {
        "main-required-check": QUICK_CHECKS in checks,
        "main-merge-queue": any("merge_queue" in kinds(r) for r in main),
        "production-no-push": bool(prod) and {"non_fast_forward", "deletion", "update"} <= set().union(*[kinds(r) for r in prod]) and bypass(prod) == {ACTIONS_APP},
        "production-environment": bool(env) and bool(policy.get("custom_branch_policies")) and bool(reviewers),
        "promote-tag-ruleset": bool(tag) and {"update", "deletion"} <= set().union(*[kinds(r) for r in tag]),
        "full-run-pin": bool(FULL_RUN_SHA) and FULL_RUN_SHA == pin(),
        "single-mover": not pushers(),
    }
    gone = [name for name, _ in SETTINGS if not ok[name]]
    for name, text in SETTINGS:
        if name in gone:
            print("MISSING %s: %s%s" % (name, text, " (also pushing production: %s)" % ", ".join(pushers()) if name == "single-mover" else ""))
    print("HEALTH OK: every setting is in place" if not gone else "HEALTH: %d of %d settings missing; set them (the owner's step), then run health again" % (len(gone), len(SETTINGS)))
    return 1 if gone else 0


def main(argv=None):
    top = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = top.add_subparsers(dest="cmd", required=True)
    sub.add_parser("settings")
    sub.add_parser("pin")
    item = sub.add_parser("health")
    item.add_argument("--repo", default="")
    args = top.parse_args(argv)
    if args.cmd == "settings":
        print("\n".join("%s: %s" % s for s in SETTINGS))
        return 0
    if args.cmd == "pin":
        print(pin())
        return 0
    return health(args.repo)


if __name__ == "__main__":
    sys.exit(main())
