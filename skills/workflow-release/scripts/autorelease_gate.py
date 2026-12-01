"""Moved verbatim out of autorelease.py so that script stays under package.py's 20 KB cap (v110-main-checks-green); autorelease.py imports every name back."""
import json
import os
import re
import release
import subprocess
import sys
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)


def sh(args, cwd=None):
  try:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)
  except OSError as error:
    return subprocess.CompletedProcess(args, 127, "", str(error))


def fail(state, text):
  state["release_error"] = text if len(text) <= 400 else text[:330] + " ... " + text[-65:]
  report, note = state.get("report"), ""
  if not isinstance(report, dict):
    note = "" if report is None else "(the stored report was a %s and was reset) " % type(report).__name__
    report = state["report"] = {}
  report["text"] = ("%s %sRelease failed: %s" % (str(report.get("text") or ""), note, text)).strip()[:600]
  if state.get("release") != "merged":
    state["status"] = "failed"
  release.save(state, "release failed: " + text[:200])
  sys.exit("REFUSED: " + text)


RED = ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ACTION_REQUIRED")


def local_gap(top, slug, head):
  """None, or the refusal, when the goal's cover claim has no passing local run of the skips rows (done line 1 of v110-quick-github-tests):
  a goal on the full-lane route has no claim and is held by its own lane gate."""
  if not slug:
    return None
  common = sh(["git", "rev-parse", "--git-common-dir"], cwd=top).stdout.strip()
  gap = ("REFUSED (CI_LOCAL_MISSING): goal %s has no readable run record with a claim or a recorded full-lane route (head %s). Nothing merged. Fix: "
         "run the lane (flow.py %s qa), record it again, then merge.py again." % (slug, head[:12], slug))
  try:
    data = json.load(open(os.path.join(os.path.abspath(os.path.join(top, common)), "loop", "runs", slug + ".cover.json")))
  except (OSError, ValueError):
    return gap
  claim = data.get("claim") if isinstance(data, dict) else None
  if not claim:
    return None if isinstance(data, dict) and (data.get("off") or data.get("route")) else gap  # a recorded route-local goal ran the full lane
  moved = sh(["git", "merge-base", "--is-ancestor", str(claim.get("head") or "x"), head], cwd=top).returncode
  if moved:
    return gap.replace("has no readable run record with a claim or a recorded full-lane route", "has a local run on a head the pull request does not contain")
  result = str(claim.get("result") or "")
  failed = re.search(r"(\d+) failed", result)
  if result and failed and failed.group(1) == "0" and not re.search(r"[1-9]\d* unproven", result):
    return None
  return ("REFUSED (CI_LOCAL_MISSING): the skips rows have no passing local run recorded for goal %s (head %s). Nothing merged. Fix: run the "
          "local-only rows (flow.py %s qa), record it again, then merge.py again." % (slug, head[:12], slug))


def status_held(state, url, number, seen=None):
  """Refuse (RELEASE_STATUS_*, RELEASE_CHECKS_FAILED) if the release PR head has no passing status or is red."""
  red = [str(c.get("name") or c.get("context")) for c in (seen or {}).get("statusCheckRollup") or []
    if isinstance(c, dict) and (c.get("conclusion") in RED or c.get("state") in RED)]
  why = state.get("release_status") in ("failure", "untested") and state.get("release_status_why")
  if red and not why:
    fail(state, "the release PR %s (#%s) can't merge: required checks failed: %s. No owner merge is needed. Fix the cause, "
      "run merge.py %s again (RELEASE_CHECKS_FAILED)"
      % (url, number, ", ".join(sorted(set(red))[:8]), state["slug"]))
  if not why:
    return
  fail(state, "the release PR %s (#%s) can't merge: %s. No owner merge is needed. Fix the cause, run merge.py %s again "
    "(%s)" % (url, number, why, state["slug"], "RELEASE_STATUS_" + state["release_status"].upper().replace("FAILURE", "FAILED")))
