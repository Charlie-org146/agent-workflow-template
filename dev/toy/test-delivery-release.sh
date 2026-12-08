#!/bin/bash
# reads: skills/workflow-delivery/scripts/goal.py skills/workflow-delivery/scripts/flow.py skills/workflow-delivery/scripts/fit.py
# reads: skills/workflow-delivery/scripts/private.py skills/workflow-docs/scripts/docs.py
# reads: skills/workflow-release/scripts/autorelease.py skills/workflow-release/scripts/merge.py
# reads: skills/workflow-release/scripts/release.py
# reads: skills/workflow-release/scripts/wiki.py skills/workflow-setup/scripts/setup.py
# reads: skills/workflow-release/SKILL.md skills/loop-files.md skills/ skills/workflow-release/scripts/
# The release half of delivery-prd (DEL-9, issue 129; the per-merge release cases of DEL-5 and issues 134, 154, 170 are gone, a merge makes no release) on a throwaway toy repo, with a
# test-local gh shim (dev/toy/release-gh.py) around dev/toy/fakegh and a pre-receive hook in the toy origin that stands in for a protected main.
# usage: test-delivery-release.sh [CASE]   CASE: norelease private wikiname firstpage wikinull docs (default: all). Prints PASS:/FAIL: lines; exits non-zero on any FAIL.
unset LOOP_SESSION_TOOL LOOP_OPERATION_SESSION LOOP_BATCH LOOP_PRIVATE_NAMES TOY_PROTECT TOY_PR_MODE  # its cases write the home's list (a row's explicit empty one would hide it)
set -u
export LOOP_ROLE=worker
here=$(cd "$(dirname "$0")/../.." && pwd); only=${1:-all}
. "$here/dev/toy/reap.sh"
export HOME=$(mktemp -d)
export USERPROFILE="$HOME"
mkdir -p "$HOME/.workflow-loop"; : > "$HOME/.workflow-loop/private-names"  # o675: no list stops the scan, so the home holds an empty one
d=$(mktemp -d); toy_on_exit 'rm -rf "$d" "$HOME"'
"$here/dev/toy/make.sh" "$d" >/dev/null || { echo "FAIL: toy repo"; exit 1; }
export LOOP_FLOW="$d/flow.json" FAKE_GH_DIR="$d/gh" FAKE_GH_ORIGIN="$d/origin.git" TOY_FAKEGH="$here/dev/toy/fakegh/gh"
mkdir -p "$d/shim" "$d/gh"
cp "$here/dev/toy/release-gh.py" "$d/shim/gh.py"  # the test-local gh shim
printf '#!/bin/bash\nexec python3 "%s/shim/gh.py" "$@"\n' "$d" > "$d/shim/gh"; chmod +x "$d/shim/gh"
export PATH="$d/shim:$PATH"
goal="python3 $here/skills/workflow-delivery/scripts/goal.py"
docs="python3 $here/skills/workflow-docs/scripts/docs.py"
wiki="python3 $here/skills/workflow-release/scripts/wiki.py"
cd "$d/repo" || exit 1
python3 "$here/skills/workflow-setup/scripts/setup.py" --bare >/dev/null
git switch -q main; git merge -q --no-edit workflow-setup
python3 - <<'PY'
import json
c = json.load(open(".loop/config.json")); c["auto_merge"] = True
json.dump(c, open(".loop/config.json", "w"), indent=2)
PY
echo old > old.py
$docs add Toy-notes --paths README.md >/dev/null
printf '<!-- workflow-docs -->\n# Toy notes\n\nThe toy is a tiny calculator; its readme says so.\n' > docs/wiki/Toy-notes.md
git add -A; git commit -qm "auto_merge on, old.py, a wiki page"; git push -q origin main
$docs publish >/dev/null
cat > "$d/origin.git/hooks/pre-receive" <<'SH'
#!/bin/bash
{ [ -n "${TOY_SERVER_MERGE:-}" ] || [ -z "${TOY_PROTECT:-}" ]; } && exit 0
while read -r old new ref; do
  if [ "$ref" = refs/heads/main ]; then
    echo refused >> refused.log
    echo "remote: error: ${TOY_HOOK_MSG:-GH006: Protected branch update failed for refs/heads/main.}" >&2; exit 1
  fi
done
SH
chmod +x "$d/origin.git/hooks/pre-receive"
R="$(cd "$(git rev-parse --git-common-dir)" && pwd)/loop/runs"
fails=0
ok() { echo "PASS: $1"; }
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
want() { [ "$only" = all ] || [ "$only" = "$1" ]; }
state() { python3 -c "import json,sys;print(json.load(open('$R/$1.json')).get('$2',''))"; }
origin_main() { git fetch -q origin; git rev-parse origin/main; }
remote_file() { git fetch -q origin; git show "origin/main:$1"; }
bumped() { python3 -c "import sys;n=[int(x) for x in sys.argv[1].split('.')];i={'major':0,'minor':1}.get(sys.argv[2],2);n[i]+=1;n[i+1:]=[0]*(2-i);print('.'.join(map(str,n)))" "$1" "$2"; }
releases() { python3 -c "import json,sys;print(sum(r['tag']==sys.argv[1] and (len(sys.argv)<3 or r['target']==sys.argv[2]) for r in json.load(open('$d/gh/releases.json'))))" "$@" 2>/dev/null || echo 0; }
merge() { FAKE_GH_PR_STATE=${PRS:-OPEN} FAKE_GH_MERGE_BRANCH=loop/$1 python3 "${MERGE:-$here/skills/workflow-release/scripts/merge.py}" "$1" 2>&1; }
list() { mkdir -p "$HOME/.workflow-loop"; printf '%s\n' "$@" > "$HOME/.workflow-loop/private-names"; }

finish() {  # finish SLUG [LINE]: a done goal with a pull request; PRE runs before the commit
  local slug=$1
  git switch -q main; git pull -q origin main
  $goal new "$slug" --here --goal "Add $slug" --done "calc has $slug" >/dev/null || bad "goal new $slug"
  printf '\n\ndef %s():\n    return 1\n%s\n' "${slug//-/_}" "${2:-}" >> calc.py
  ${PRE:-true}
  git add -A calc.py; git commit -qam "Add $slug to calc"
  python3 - "$slug" <<'PY'
import sys
path = ".loop/goals/%s.md" % sys.argv[1]
text = open(path).read().replace("## Verify by hand\n", "## Verify by hand\n\n1. Open calc.py.\n   Expect: it has the new function.\n", 1)
open(path, "w").write(text)
PY
  git commit -qam "Verify steps for $slug"
  bash "$here/dev/toy/flow-done.sh" "$slug" && $goal pr "$slug" >/dev/null || bad "goal $slug did not reach a pull request"
  git switch -q "loop/$slug" 2>/dev/null || true
  python3 "$here/dev/toy/gapfix.py" record "$slug" --root "$PWD" --runs "$(git rev-parse --path-format=absolute --git-common-dir)/loop/runs" --branch "loop/$slug" >/dev/null  # the merge gate wants a fresh-reader record for the head
}

if want norelease; then
  echo "== a merge makes no release (v110-spec-in-2): not on an open base, not on a protected base"
  finish fixone; v=$(remote_file VERSION)
  out=$(merge fixone); echo "$out" | tail -3
  grep -q "^RELEASE off: fixone merged, no tag" <<<"$out" && [ "$(remote_file VERSION)" = "$v" ] && [ "$(releases "v$(bumped "$v" patch)")" = 0 ] \
    && [ -z "$(git ls-remote --tags origin)" ] && [ "$(state fixone release)" != cut ] \
    && ok "a merge on an open base makes no release: VERSION unchanged, no release, no tag" || bad "norelease: open base"
  finish prot; v=$(remote_file VERSION)
  out=$(TOY_PROTECT=1 merge prot); echo "$out" | tail -3
  [ "$(remote_file VERSION)" = "$v" ] && [ ! -s "$d/origin.git/refused.log" ] && [ -z "$(git ls-remote --heads origin "release/*")" ] && [ "$(releases "v$(bumped "$v" patch)")" = 0 ] \
    && ok "a merge on a protected base pushes nothing, opens no release pull request and makes no release" || bad "norelease: protected base"
fi

if want private; then
  echo "== DEL-9: the scan before merge.py merges"
  finish leaky "# owner: acme-corp-secret"; before=$(origin_main); url=$(state leaky pr)
  list "# private names" "acme-corp-secret"
  out=$(merge leaky); rc=$?; echo "$out" | tail -1
  [ $rc -ne 0 ] && grep -q "(PRIVATE_NAME)" <<<"$out" && ! grep -q "acme-corp-secret" <<<"$(state leaky release_error)" && [ "$(origin_main)" = "$before" ] \
    && ! grep -qx "pr merge $url --merge" "$d/gh/calls.log" && ok "DEL-9: a private name in the branch refuses merge.py, nothing merged" || bad "DEL-9: private name"
  list "ok-name" "bad(pattern"
  out=$(merge leaky); rc=$?; echo "$out" | tail -1
  [ $rc -ne 0 ] && grep -q "(PRIVATE_LIST)" <<<"$out" && grep -q "line 2" <<<"$out" && [ "$(origin_main)" = "$before" ] \
    && ok "DEL-9: a broken list (invalid pattern) refuses merge.py, nothing merged" || bad "DEL-9: broken list"
  : > "$HOME/.workflow-loop/private-names"
  cp -R "$here/skills" "$d/skills"; rm "$d/skills/workflow-delivery/scripts/private.py"
  out=$(MERGE="$d/skills/workflow-release/scripts/merge.py" merge leaky); rc=$?; echo "$out" | tail -1
  [ $rc -ne 0 ] && grep -q "(PRIVATE_MODULE)" <<<"$out" && grep -q "workflow-delivery/scripts/private.py" <<<"$out" && [ "$(origin_main)" = "$before" ] \
    && ! grep -qx "pr merge $url --merge" "$d/gh/calls.log" && ok "DEL-9: private.py moved away refuses with PRIVATE_MODULE, nothing merged" || bad "DEL-9: module missing"
fi

if want wikiname || want firstpage || want wikinull; then
  git switch -q main; git pull -q origin main
  $goal new wk --here --goal "Wiki checks" --done "the wiki is checked" >/dev/null
fi

if want wikiname; then
  echo "== DEL-9: wiki publish scans every page"
  git switch -q main; git pull -q origin main
  printf 'Someone else wrote this page.\nIt mentions plantedname-x9 by mistake.\n' > docs/wiki/Other.md
  git add docs/wiki/Other.md; git commit -qm "A page the goal never touched"; TOY_SERVER_MERGE=1 git push -q origin main
  list "plantedname-x9"; head=$(git --git-dir="$d/origin.wiki.git" rev-parse main)
  out=$($wiki publish wk 2>&1); rc=$?; echo "$out" | tail -1
  err=$(state wk wiki_error)
  [ $rc -ne 0 ] && grep -q "wiki:Other:2" <<<"$err" && grep -q "(PRIVATE_NAME)" <<<"$err" && ! grep -q plantedname <<<"$err" \
    && [ "$(git --git-dir="$d/origin.wiki.git" rev-parse main)" = "$head" ] && ok "DEL-9: wiki publish stops on a planted name in an untouched page" || bad "DEL-9: wiki scan"
  : > "$HOME/.workflow-loop/private-names"
  git rm -q docs/wiki/Other.md; git commit -qm "Drop the page"; TOY_SERVER_MERGE=1 git push -q origin main
fi

if want firstpage; then
  echo "== #129: a wiki with no first page names the fix"
  mv "$d/origin.wiki.git" "$d/aside.wiki.git"
  out=$($wiki publish wk 2>&1); rc=$?; echo "$out" | tail -1
  mv "$d/aside.wiki.git" "$d/origin.wiki.git"
  [ $rc -ne 0 ] && grep -q "create the first page in the repo's Wiki tab, then run merge.py wk again" <<<"$(state wk wiki_error)" \
    && ok "#129: a wiki with no first page names the fix" || bad "#129: first page"
fi

if want wikinull; then
  echo "== a wiki refusal never crashes on a goal state with no usable report"
  for kind in null str; do
    case $kind in null) value=null ;; str) value='"an old note"' ;; esac
    python3 - "$R/wk.json" "$value" <<'PY'
import json, sys
state = json.load(open(sys.argv[1])); state["report"] = json.loads(sys.argv[2]); state.pop("wiki_error", None)
json.dump(state, open(sys.argv[1], "w"), indent=2)
PY
    mv "$d/origin.wiki.git" "$d/aside.wiki.git"
    rc=0; out=$($wiki publish wk 2>"$d/wiki-err.txt") || rc=$?
    mv "$d/aside.wiki.git" "$d/origin.wiki.git"
    [ $rc -eq 1 ] && grep -q "^WIKI REFUSED wk: .*create the first page in the repo's Wiki tab, then run merge.py wk again" <<<"$out" && ! grep -qE "Traceback|AttributeError" <<<"$out$(cat "$d/wiki-err.txt")" \
      && ok "a $kind report: the wiki refusal prints WIKI REFUSED on stdout with its fix, exit 1, no traceback" || bad "a $kind report: wiki refusal crashed or lost its text ($rc: ${out:0:160})"
    python3 - "$R/wk.json" "$kind" <<'PY' && ok "a $kind report: the wiki failure is recorded in a dict report" || bad "a $kind report: wiki failure not recorded"
import json, sys
state = json.load(open(sys.argv[1])); report = state["report"]
assert isinstance(report, dict) and "Wiki not published:" in report["text"] and state["wiki_error"]
if sys.argv[2] == "str":
    assert "the stored report was a str and was reset" in report["text"]
PY
  done
fi

if want docs; then
  echo "== #129: the docs say merge.py publishes"
  S="$here/skills/workflow-release/SKILL.md"; C="$here/skills/loop-files.md"
  # v110-spec-in-2 (done line 5, console C143 option a): SKILL.md says a merge makes no tag and no release; the loop-files.md half of the old
  # assertion (it still says merge.py publishes, at :275 and :311; outside this goal's Touches) is dropped, and named in the PR notes
  ! grep -iE "merge\.py[^.]*\bdrafts? (a|the) release" "$S" "$C" && grep -q "a merge makes no tag and no release" "$S" \
    && ! grep -q "publishes the release (no draft)" "$S" && ! grep -q "release PR" "$S" && grep -q "goal.py set SLUG --bump" "$S" \
    && ok "#129: SKILL.md says a merge makes no tag and no release, and only cut drafts" || bad "#129: docs"
  was=$fails
  for code in PRIVATE_NAME PRIVATE_LIST PRIVATE_MODULE RELEASE_PR_BLOCKED RELEASE_VERSION_MISMATCH RELEASE_EXISTS REQUIREMENT_MISSING; do
    grep -q "| \`$code\`" "$C" || bad "codes table lacks $code"
  done
  [ "$fails" = "$was" ] && ok "the release codes table lists every code"
fi

[ "$fails" = 0 ] || { echo "$fails FAILED"; exit 1; }
echo "ALL PASS"
