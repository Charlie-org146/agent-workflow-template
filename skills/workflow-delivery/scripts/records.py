#!/usr/bin/env python3
"""A goal's plan and review records (DCID-8, REVW-3): each is a file on the goal's branch, read from HEAD, so an uncommitted file does not count.

Imported by guards.py (the record step) and flow_steps.py (the rotation of a review reply); it has no command of its own. A goal started
before the `records` rule (guards.RULES) is exempt, like every earlier rule. Standard library only."""
import os
import re
import subprocess

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
SHOW_LIMIT = 60


def show(top, rel):
    """The text of rel at HEAD in the repository at top, or None when it is not committed there."""
    try:
        done = subprocess.run(["git", "-C", top, "show", "HEAD:" + rel], capture_output=True, encoding="utf-8", errors="replace", timeout=SHOW_LIMIT)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.replace("\r", "") if done.returncode == 0 else None


def done_numbers(top, slug):
    """The done line numbers of the goal file at HEAD."""
    goal = show(top, ".loop/goals/%s.md" % slug) or ""
    block = goal.split("## Done lines", 1)[-1].split("\n## ", 1)[0] if "## Done lines" in goal else ""
    return [int(n) for n in re.findall(r"^(\d+)\. ", block, re.M)]


def carries(plan, number):
    """The plan names a done line by number: `done line N`, or a list item `N.` / `- N:` after a line that says `done line`."""
    if re.search(r"(?i)\bdone lines? (?:[\d, ]*\band )?%d\b|\bdone lines?[^\n]*\b%d\b" % (number, number), plan):
        return True
    item = re.compile(r"^\s*(?:[-*]\s*)?%d\s*[.:)]\s" % number)
    seen = False
    for line in plan.splitlines():
        seen = seen or "done line" in line.lower()
        if seen and item.match(line):
            return True
    return False


def plan_record(top, slug):
    """(why, fix, code) when the plan record is missing, empty or names a done line by no number; else None."""
    path = ".loop/goals/%s.plan.md" % slug
    text = show(top, path)
    fix = "write %s, name each done line by number, and commit it in the plan step, then record again" % path
    if text is None or not text.strip():
        return "plan refused: no committed plan record %s" % path, fix, "PLAN_UNRECORDED"
    missing = [n for n in done_numbers(top, slug) if not carries(text, n)]
    if missing:
        return "plan refused: the plan record names no done line %s" % ", ".join(str(n) for n in missing), fix, "PLAN_UNRECORDED"
    return None


def review_ok(top, slug):
    """True when the review record is committed with a PASS or FAIL word and a reason line."""
    text = show(top, ".loop/goals/%s.review.md" % slug)
    lines = [x for x in (text or "").splitlines() if x.strip()]
    return len(lines) >= 2 and bool(re.search(r"\b(PASS|FAIL)\b", text))


def review_record(top, slug):
    """(why, fix, code) when the review record is missing or not shaped; else None."""
    path = ".loop/goals/%s.review.md" % slug
    if review_ok(top, slug):
        return None
    return ("review refused: no committed review record %s with PASS or FAIL and its reasons" % path,
            "write %s (a line with PASS or FAIL, then the reasons), commit it, then record again" % path, "REVIEW_UNRECORDED")


def rotate(reply, step, top, slug, on):
    """Move a step's reply to reply + '.last'. A review reply never goes over an earlier `.last` unless the review record is committed:
    then the earlier `.last` is kept as `.last.N` first, so no review reply is lost. `on` is whether the records rule binds this goal."""
    last = reply + ".last"
    if step == "review" and on and os.path.exists(last) and os.path.exists(reply):
        if not review_ok(top, slug):
            raise SystemExit("REFUSED: an earlier review reply (%s) would be overwritten and no review record is committed. Fix: write "
                             ".loop/goals/%s.review.md with the earlier review's result and commit it, then run the step again (REVIEW_UNRECORDED)"
                             % (os.path.basename(last), slug))
        n = 1
        while os.path.exists("%s.%d" % (last, n)):
            n += 1
        os.replace(last, "%s.%d" % (last, n))
    os.replace(reply, last)


def pr_lines(top, slug):
    """The pull request's line listing the goal's records that are committed on its branch (DCID-2, REVW-3)."""
    names = [(kind, ".loop/goals/%s.%s.md" % (slug, kind)) for kind in ("design", "plan", "review")]
    held = ["%s %s" % (kind, rel) for kind, rel in names if show(top, rel)]
    return "\nRecords on this branch: %s.\n" % ("; ".join(held) if held else "none committed")


def gate(state, step, result):
    """The record step's refusal (why, fix, code) for a plan or review that ends done with no committed record, else None. Binds a goal whose
    step began after the `records` rule (state rules_at), or that was stamped at its freeze with the rule (rules_at idea). A goal with no stamp
    of the rule (one that predates it, with no rules_at entry at all) is not bound."""
    stamps = state.get("rules_at") if isinstance(state.get("rules_at"), dict) else {}
    held = stamps.get(step)
    held = stamps.get("idea") if held is None else held
    if result != "done" or step not in ("plan", "review") or "records" not in (held or []):
        return None
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    return (plan_record if step == "plan" else review_record)(top, state.get("slug", "")) if top else None


def eta_edited(seen):
    """(frozen, stored) minutes when a run record's stored ETA differs from the figure stamped at the freeze (ETA_EDITED); an owner extension
    lives apart in eta_extend, and a record frozen before the figure was kept is never read as edited."""
    eta = seen.get("eta") if isinstance(seen.get("eta"), dict) else {}
    first, held = eta.get("first"), eta.get("minutes")
    return (first, held) if isinstance(first, int) and isinstance(held, int) and first != held else None


def eta_drift(run):
    """(goal file minutes, run record minutes) when the goal file at the worktree's HEAD names another ETA than the run record (ETA_DRIFT)."""
    eta, tree, slug = run.get("eta") if isinstance(run.get("eta"), dict) else {}, run.get("worktree"), run.get("slug")
    if not (isinstance(eta.get("minutes"), int) and tree and slug and os.path.isdir(tree)):
        return None
    found = re.search(r"^- ETA: (\d+) active minutes", show(tree, ".loop/goals/%s.md" % slug) or "", re.M)
    return (int(found.group(1)), eta["minutes"]) if found and int(found.group(1)) != eta["minutes"] else None
