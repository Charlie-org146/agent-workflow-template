#!/bin/bash
# reads: skills/workflow-delivery/scripts/goal.py skills/workflow-monitoring/scripts/board_status.py
# reads: skills/workflow-monitoring/scripts/graph.py skills/workflow-monitoring/scripts/live_board.py
# reads: skills/workflow-monitoring/scripts/board_page.py skills/workflow-release/scripts/merge.py
# reads: skills/workflow-setup/scripts/setup.py
unset LOOP_SESSION_TOOL LOOP_OPERATION_SESSION  # a toy test never reaches a real session tool
# Proves that a merge makes no release (v110-spec-in-2) on a throwaway toy repo with a fake gh: no tag, no version bump, no release call, the RELEASE off block. usage: test-autorelease.sh [DIR]
unset LOOP_BATCH
export LOOP_PRIVATE_NAMES=/dev/null  # o675: no list stops the scan, so a toy names an explicit empty one
set -e
unset GITHUB_SERVER_URL GITHUB_REPOSITORY GITHUB_RUN_ID  # run cells and rendered Tests never depend on the runner
export LOOP_ROLE=worker  # goal.py and flow.py run only in a worker
here=$(cd "$(dirname "$0")/../.." && pwd)
. "$here/dev/toy/reap.sh"
export HOME=$(mktemp -d)  # setup.py writes the private settings under HOME
export USERPROFILE="$HOME"
d=${1:-$(mktemp -d)}; rm -rf "$d"; mkdir -p "$d"
"$here/dev/toy/make.sh" "$d"
export LOOP_FLOW="$d/flow.json"
export PATH="$here/dev/toy/fakegh:$PATH" FAKE_GH_DIR="$d/gh" FAKE_GH_ORIGIN="$d/origin.git"
goal="python3 $here/skills/workflow-delivery/scripts/goal.py"
merge() { FAKE_GH_PR_STATE=${PRS:-OPEN} python3 "$here/skills/workflow-release/scripts/merge.py" "$@"; }
cd "$d/repo"
python3 "$here/skills/workflow-setup/scripts/setup.py" --bare >/dev/null
git switch -q main; git merge -q --no-edit workflow-setup
python3 - <<'PY'
import json
c = json.load(open(".loop/config.json")); c["auto_merge"] = True
json.dump(c, open(".loop/config.json", "w"), indent=2)
PY
git commit -qam "Turn auto_merge on"; git push -q origin main
fails=0
ok() { echo "PASS: $1"; }
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
state() { python3 -c "import json,sys;print(json.load(open('$(git rev-parse --git-common-dir)/loop/runs/$1.json')).get('$2',''))"; }
remote_file() { git fetch -q origin; git show "origin/main:$1"; }

finish() {  # finish SLUG: a done goal with a pull request; MSG sets the commit subject
  local slug=$1
  git switch -q main; git pull -q origin main
  $goal new "$slug" --here --goal "Add $slug" --done "calc has $slug" >/dev/null
  printf '\n\ndef %s():\n    return 1\n' "${slug//-/_}" >> calc.py
  git add calc.py; git commit -qm "${MSG:-Add ${slug} to calc}"
  python3 - "$slug" <<'PY'
import sys
path = ".loop/goals/%s.md" % sys.argv[1]
text = open(path).read().replace("## Verify by hand\n", "## Verify by hand\n\n1. Open calc.py.\n   Expect: it has the new function.\n", 1)
open(path, "w").write(text)
PY
  git commit -qam "Verify steps for $slug"
  bash "$here/dev/toy/flow-done.sh" "$slug" && $goal pr "$slug" >/dev/null
  git push -q origin "loop/$slug" 2>/dev/null || true
  git switch -q "loop/$slug" 2>/dev/null || true
  python3 "$here/dev/toy/gapfix.py" record "$slug" --root "$PWD" --runs "$(git rev-parse --path-format=absolute --git-common-dir)/loop/runs" --branch "loop/$slug" >/dev/null  # the merge gate wants a fresh-reader record for the head
}

echo "== 1. a merged goal makes no release: no version bump, no changelog, no release call, the RELEASE off block"
finish one
export FAKE_GH_MERGE_BRANCH=loop/one
v0=$(remote_file VERSION)
out=$(merge one); echo "$out"
grep -q "^RELEASE off: one merged, no tag" <<<"$out" && grep -q "release.py cut one --bump patch" <<<"$out" && grep -q "release.py cut one --bump minor" <<<"$out" \
  && ok "the RELEASE off block names a cut command for each bump" || bad "released"
[ "$(remote_file VERSION)" = "$v0" ] && ok "VERSION on origin/main is unchanged" || bad "VERSION"
! git show origin/main:CHANGELOG.md >/dev/null 2>&1 && ok "no CHANGELOG written" || bad "CHANGELOG"
! grep -q "^release create" "$FAKE_GH_DIR/calls.log" && ok "no release call" || bad "release call"
[ "$(state one release)" != cut ] && ok "not recorded as cut" || bad "state"
out=$(PRS=MERGED merge one); grep -q "^RELEASE off: one merged" <<<"$out" && [ "$(remote_file VERSION)" = "$v0" ] && ok "a second run bumps nothing" || bad "twice"
[ "$(git log origin/main --format=%s | grep -c '^Release ')" = 0 ] && ok "no release commit" || bad "release commits"

echo "== 2. a breaking change merges and makes no release either; a goal never bumps a major at cut"
MSG="feat!: drop the old API" finish brk
export FAKE_GH_MERGE_BRANCH=loop/brk
out=$(merge brk); echo "$out"
grep -q "^RELEASE off: brk merged, no tag" <<<"$out" && [ "$(remote_file VERSION)" = "$v0" ] && ok "a breaking goal merges with no release and no bump" || bad "breaking"
(cd "$here" && python3 - <<'PY'
import sys; sys.path.insert(0, "skills/workflow-release/scripts")
import release
refused = ""
try:
    release.bump("1.2.3", "major")
except SystemExit as stop:
    refused = str(stop)
assert "MAJOR_GATE" in refused and "review.py promote" in refused, refused
assert release.bump("1.2.3", "minor") == "1.3.0" and release.bump("1.2.3", "patch") == "1.2.4" and release.bump("0.4.1", "patch") == "0.4.2"
PY
) && ok "a goal never bumps a major (MAJOR_GATE); minor and patch still bump" || bad "release.bump"

echo "== 3. a failing routine refuses the merge and shows under Needs you"
python3 - <<'PY'
import json
c = json.load(open(".loop/config.json")); c["routines"] = ["touch ../routine-ran", "false"]  # outside the repo, so later goals start clean
json.dump(c, open(".loop/config.json", "w"), indent=2)
PY
git switch -q main; git pull -q origin main; git commit -qam "Add routines"; git push -q origin main
finish rtn
export FAKE_GH_MERGE_BRANCH=loop/rtn
before=$(git rev-parse origin/main)
merge rtn && bad "merged past a failing routine" || ok "failing routine refused"
[ -f ../routine-ran ] && ok "the owner's routine ran" || bad "routine ran"
git fetch -q origin; [ "$(git rev-parse origin/main)" = "$before" ] && ok "nothing merged" || bad "merged"
state rtn release_error | grep -q "routine false" && ok "failure recorded on the goal" || bad "release_error"
(cd "$here" && python3 - "$d/repo" <<'PY'
import sys; sys.path.insert(0, "skills/workflow-monitoring/scripts")
import os
os.environ["LOOP_BOARD_HEALTH"] = "green"
import live_board
text = "\n".join(live_board.render(sys.argv[1]))
assert "Issues" in text and "rtn: the release failed" in text, text
PY
) && ok "shows under Issues" || bad "needs you"

echo "== 4. a failed merge is recorded and shown"
python3 - <<'PY'
import json
c = json.load(open(".loop/config.json")); c["routines"] = ["true"]
json.dump(c, open(".loop/config.json", "w"), indent=2)
PY
git switch -q main; git pull -q origin main; git commit -qam "Routines pass"; git push -q origin main
finish mrg
FAKE_GH_MERGE_FAIL=1 merge mrg && bad "merge failure ignored" || ok "failed merge refused"
state mrg release_error | grep -q "could not merge" && ok "merge failure recorded" || bad "merge error record"

echo "== 5. a merge never calls gh release create, so a failing release tool cannot refuse it"
finish half
export FAKE_GH_MERGE_BRANCH=loop/half
v=$(remote_file VERSION)
FAKE_GH_RELEASE_FAIL=1 merge half | grep -q "^RELEASE off: half merged" && ok "the merge succeeds with the release tool failing" || bad "release failure ignored"
[ -z "$(state half release_error)" ] && [ "$(remote_file VERSION)" = "$v" ] && ok "no release error recorded, VERSION unchanged" || bad "release record"
PRS=MERGED merge half | grep -q "^RELEASE off" && [ "$(remote_file VERSION)" = "$v" ] && ok "a retry changes nothing" || bad "retry"

echo "== 5b. a refusal never crashes on a goal state with no usable report"
setrep() {  # SLUG JSON: the goal state's report becomes that JSON value (a reset leaves null)
  python3 - "$(git rev-parse --git-common-dir)/loop/runs/$1.json" "$2" <<'PY'
import json, sys
state = json.load(open(sys.argv[1])); state["report"] = json.loads(sys.argv[2])
json.dump(state, open(sys.argv[1], "w"), indent=2)
PY
}
for kind in null str num; do
  case $kind in null) value=null ;; str) value='"an old note"' ;; num) value='{"text": 7}' ;; esac
  finish rep-$kind; export FAKE_GH_MERGE_BRANCH=loop/rep-$kind; setrep rep-$kind "$value"
  rc=0; out=$(FAKE_GH_MERGE_FAIL=1 merge rep-$kind 2>"$d/err-$kind.txt") || rc=$?
  err=$(cat "$d/err-$kind.txt")
  [ $rc -ne 0 ] && grep -q "^REFUSED: " <<<"$err" && ! grep -qE "Traceback|AttributeError|TypeError" <<<"$err$out" \
    && ok "a $kind report: the merge failure prints REFUSED on stderr, exit $rc, no traceback" || bad "a $kind report: refusal crashed or lost its text ($rc: ${err:0:160})"
  python3 - "$(git rev-parse --git-common-dir)/loop/runs/rep-$kind.json" "$kind" <<'PY' && ok "a $kind report: the failure is recorded on the goal in a dict report" || bad "a $kind report: nothing recorded"
import json, sys
state = json.load(open(sys.argv[1])); report = state["report"]
assert isinstance(report, dict) and "could not merge" in report["text"] and "could not merge" in state["release_error"]
if sys.argv[2] == "str":
    assert "the stored report was a str and was reset" in report["text"]
PY
done

echo "== 6. a stale page refuses the merge"
git switch -q main; git pull -q origin main; mkdir -p docs/wiki; echo page > docs/wiki/Calc.md; printf 'Calc\tcalc.py\n' > .loop/docs.tsv
git add -A; git commit -qm "Map the Calc page"; git push -q origin main
finish stale
FAKE_GH_MERGE_BRANCH=loop/stale merge stale && bad "merged past a stale page" || ok "stale page refused"
state stale release_error | grep -q "stale wiki pages" && ok "stale refusal recorded" || bad "stale record"

echo "== 7. the pull request body says nothing about checks"
! grep -qi "checks" "$FAKE_GH_DIR"/body-1 && grep -q "Skill flow:" "$FAKE_GH_DIR"/body-1 && ok "honest PR body" || bad "PR body"

echo "repo: $d/repo"
[ "$fails" = 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }
