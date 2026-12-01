#!/bin/bash
# reads: skills/loop-files.md
# Defect test for issue 89: a removed feature group name must not come back. No model is called.
# The groups are the page names in .loop/docs.tsv (minus Home); Milestones is gone (Release is a feature page again,
# with its own PRD and How-to-use page), and the docs feature is "Documentation", not "Criteria and tests". A
# How-to-use-<Feature> page is the feature's guide (DOC-18), not a group. usage: test-stale-groups.sh [ROOT]
set -u
unset LOOP_SESSION_TOOL LOOP_OPERATION_SESSION  # a toy test never reaches a real session tool
here=$(cd "$(dirname "$0")/../.." && pwd); root=${1:-$here}
. "$here/dev/toy/reap.sh"
cd "$root" || exit 1
bad=0
no() { echo "FAIL: $1"; bad=1; }
groups=$(grep -v '^#' .loop/docs.tsv | cut -f1 | grep -vx Home)
removed="Milestones"
specs=$(awk -F'\t' '$1=="page"{print $2}' skills/workflow-docs/scripts/spec_data.tsv 2>/dev/null)  # the spec pages the registry names

# the wiki titles, its headings, and the pages in .loop/docs.tsv
for g in $removed; do
  grep -q "^$g	" .loop/docs.tsv && no "docs.tsv has a $g page"
  [ -e "docs/wiki/$g.md" ] && no "the wiki has a $g page"
  grep -qE "^#+ +$g( |$)" docs/wiki/*.md && no "a wiki heading names the group $g"
done
for f in docs/wiki/*.md; do
  n=$(basename "$f" .md)
  [ "$n" = Home ] || [ "$n" = Tests ] || [ "$n" = Viewer ] || [[ "$n" == How-to-use-* ]] || grep -qx "$n" <<<"$groups" || grep -Fqx "$n.md" <<<"$specs" || no "wiki page $n is not a feature group"
done

# the old name of the Documentation group, in the places that list groups
grep -nE "^\| Criteria and tests \|" skills/loop-files.md && no "loop-files.md calls Documentation 'Criteria and tests'"
grep -rnE "Criteria and tests" README.md skills/loop-files.md docs/ROADMAP.md && no "the old name 'Criteria and tests' came back"

# a page list that names the groups must not name a removed one
for g in $removed; do
  grep -nE "pages \(.*\b$g\b" README.md docs/ROADMAP.md skills/loop-files.md && no "a page list names $g"
  grep -nE "^\| $g \|" skills/loop-files.md && no "loop-files.md parts table has $g"
done

# the step word and its skill stay: they are not a group
grep -q "workflow-release" .loop/docs.tsv || no "the release step's skill left docs.tsv"
[ $bad = 0 ] && echo "PASS: no removed feature group comes back" || exit 1

# a spec page is not a feature group when spec_data.tsv names it (done line 3 of v110-spec-in-2); an unregistered spec-*
# page and a non-spec page missing from docs.tsv still fail. Run on a scratch root so the real wiki is untouched.
if [ -z "${1:-}" ]; then
  scratch() { # $1 = extra wiki page name
    d=$(mktemp -d); mkdir -p "$d/.loop" "$d/docs/wiki" "$d/skills/workflow-docs/scripts"
    cp .loop/docs.tsv "$d/.loop/"; cp -R skills/loop-files.md "$d/skills/"; cp README.md "$d/"; mkdir -p "$d/docs"; cp docs/ROADMAP.md "$d/docs/"
    printf 'Home\n' > "$d/docs/wiki/Home.md"; printf '# %s\n' "$1" > "$d/docs/wiki/$1.md"
    printf 'page\tspec-foo.md\t1\tabc\n' > "$d/skills/workflow-docs/scripts/spec_data.tsv"; echo "$d"
  }
  d=$(scratch spec-foo); bash "$here/dev/toy/test-stale-groups.sh" "$d" >/dev/null 2>&1 && echo "PASS: a spec page named in spec_data.tsv is not flagged" || no "a spec page named in spec_data.tsv is flagged as not a feature group"
  d=$(scratch spec-bar); bash "$here/dev/toy/test-stale-groups.sh" "$d" >/dev/null 2>&1 && no "an unregistered spec-bar page passes" || echo "PASS: an unregistered spec-* page still fails"
  d=$(scratch Stray);    bash "$here/dev/toy/test-stale-groups.sh" "$d" >/dev/null 2>&1 && no "a non-spec page missing from docs.tsv passes" || echo "PASS: a non-spec page missing from docs.tsv still fails"
  [ $bad = 0 ] || exit 1
fi
