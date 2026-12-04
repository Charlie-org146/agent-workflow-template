#!/usr/bin/env python3
"""The text of the three git hooks `setup.py --git-hooks` writes (seed.py imports it; run alone it does nothing).

The pre-push stub holds two whole-line blocks: GUARD_BLOCK before READ (a stub that starts inside its own hooks folder's chain
refuses at once) and CHAIN_BLOCK after `run push` (it runs a pre-push.local beside it once the scan passes). previous() takes
those two blocks out of a new stub's text, which is the text setup wrote before they existed, so that text is not stored twice."""

MARK = "workflow-loop-hook"
GUARD = {"pre-commit": ["staged"], "commit-msg": ['message "$1"'], "pre-push": ["push"]}
STUB = """#!/bin/sh
# %(mark)s
P='%(py)s' S='%(priv)s' U='%(setup)s'
fix() { echo "%(name)s hook: $1. Fix: python3 '$U' --git-hooks (to skip once, git's own --no-verify is yours to decide)" >&2; exit 1; }
[ -x "$P" ] || P=$(command -v python3) || fix "python3 is not on PATH, so the private-name scan cannot run"
[ -f "$S" ] || fix "private.py is gone (the skills moved?)"
run() { "$P" "$S" hook "$@"; case $? in 0) ;; 1|2) exit 1;; 142) echo "%(name)s hook: the scan took too long and was killed: a pattern in the private-name list is too slow" >&2; exit 1;; 64) fix "the hook is wired wrong";; *) fix "the scan failed unexpectedly";; esac; }
%(body)s"""
READ = 'T=$(mktemp) || fix "no temp file"; trap \'rm -f "$T"\' EXIT; cat > "$T"\n'
GUARD_BLOCK = """D=$(CDPATH= cd -P -- "$(dirname -- "$0")" 2>/dev/null && pwd -P) || fix "the hooks folder cannot be read"
[ "${LOOP_HOOK_CHAIN_DIR:-}" != "$D" ] || { echo "pre-push hook: pre-push.local runs this hook again (it is a copy of the stub or a link to it). Fix: remove or rename pre-push.local" >&2; exit 1; }
"""
CHAIN_BLOCK = """L="$D/pre-push.local"
if [ -e "$L" ] || [ -L "$L" ]; then
  [ -e "$L" ] || { echo "pre-push hook: pre-push.local is a link whose target is missing. Fix: remove or rename the link to switch it off" >&2; exit 1; }
  [ -x "$L" ] || { echo "pre-push hook: pre-push.local is not executable. Fix: make it executable, or remove or rename it to switch it off" >&2; exit 1; }
  LOOP_HOOK_CHAIN_DIR="$D" "$L" "$@" < "$T" || exit $?
fi
"""
NOTE_WRITE = "NOTE: pre-push.local is beside pre-push; the pre-push just written runs it after the private-name scan passes"
NOTE_REMOVE = "NOTE: pre-push.local is left in place; --remove never touches it"


def stub(name, py, priv, setup):
    push = name == "pre-push"
    body = (GUARD_BLOCK + READ if push else "") + "".join("run %s%s\n" % (line, ' < "$T"' if push else "") for line in GUARD[name])
    return STUB % {"mark": MARK, "name": name, "py": py, "priv": priv, "setup": setup, "body": body + (CHAIN_BLOCK if push else "")}


def previous(text):
    """The stub setup wrote before the chain: the new stub's text without its two blocks."""
    return text.replace(GUARD_BLOCK, "", 1).replace(CHAIN_BLOCK, "", 1)
