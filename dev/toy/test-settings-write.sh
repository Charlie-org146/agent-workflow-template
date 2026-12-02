#!/bin/bash
# reads: skills/workflow-setup/scripts/update.py skills/workflow-setup/scripts/settings.py skills/workflow-setup/scripts/setup.py skills/workflow-delivery/scripts/private.py
# Test settings.py reference --write in an isolated clone (its own .git and HOME): it replaces the tail of loop-files.md from the
# "# Settings reference" heading with the generated text and leaves the part before it byte for byte, a second write changes
# nothing, a missing or doubled heading, or a top-level section after it, is refused with the file untouched; and setup refuses a staged file holding the
# fixture's fake name while the scan runs. usage: test-settings-write.sh
set -u
unset LOOP_SESSION_TOOL LOOP_OPERATION_SESSION LOOP_BATCH GITHUB_SERVER_URL GITHUB_REPOSITORY GITHUB_RUN_ID
here=$(cd "$(dirname "$0")/../.." && pwd)
export HOME=$(mktemp -d) USERPROFILE=$HOME PYTHONDONTWRITEBYTECODE=1
export LOOP_PRIVATE_NAMES="$here/dev/toy/fixtures/private-names-fake.txt"
d=$(mktemp -d)
git clone -q "$here" "$d/c" || exit 1
cd "$d/c" || exit 1
for f in skills/workflow-setup/scripts/settings.py skills/workflow-setup/scripts/setup.py skills/workflow-setup/scripts/update.py skills/loop-files.md; do cp "$here/$f" "$f"; done  # the clone tests the files as they stand here, committed or not
S=skills/workflow-setup/scripts/settings.py
L=skills/loop-files.md
fails=0
ok() { echo "PASS: $1"; }
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
python3 - <<'PY'
t = open('skills/loop-files.md', newline='').read()
i = t.index('# Settings reference')
open('prefix.txt', 'w', newline='').write(t[:i])
open('skills/loop-files.md', 'w', newline='').write(t[:i] + '# Settings reference\n\nstale text\n')
PY
python3 $S reference --write >/dev/null 2>&1
python3 $S reference > ref.txt
python3 - <<'PY' && ok "--write replaces the tail with the generated text and keeps the part before the heading byte for byte" || bad "write result"
t = open('skills/loop-files.md', newline='').read()
i = t.index('# Settings reference')
assert t[:i] == open('prefix.txt', newline='').read() and t[i:] == open('ref.txt', newline='').read()
PY
cp $L once.txt
python3 $S reference --write >/dev/null 2>&1
cmp -s $L once.txt && ok "a second --write changes nothing" || bad "second write changed the file"
python3 - <<'PY'
t = open('skills/loop-files.md', newline='').read()
open('none.md', 'w', newline='').write(t.replace('# Settings reference', 'Settings reference'))
open('twice.md', 'w', newline='').write(t + '\n# Settings reference\n')
open('later.md', 'w', newline='').write(t + '\n# Another section\n\nprose\n')
PY
for v in none twice later; do
  cp $L keep.txt; cp $v.md $L
  python3 $S reference --write >out.txt 2>&1; rc=$?
  [ $rc != 0 ] && grep -q SETTINGS_WRITE_HEADING out.txt && cmp -s $L $v.md && ok "a $v heading is refused and the file is left alone" || bad "$v heading: rc=$rc"
  cp keep.txt $L
done
git init -q "$d/r" && cd "$d/r" && git config user.email t@t && git config user.name t && git commit -q --allow-empty -m init
printf 'zzfake-private-name-9317 is here\n' > other.md && git add other.md
python3 "$d/c/skills/workflow-setup/scripts/setup.py" --bare > "$d/setup1.txt" 2>&1
grep -q SETUP_PRIVATE_NAME "$d/setup1.txt" && ! grep -q '^WROTE' "$d/setup1.txt" && ok "setup refuses a staged file holding the fake name and writes nothing" || bad "planted name not refused: $(grep -c . "$d/setup1.txt") lines"
: > "$d/empty.txt"
LOOP_PRIVATE_NAMES="$d/empty.txt" python3 "$d/c/skills/workflow-setup/scripts/setup.py" --bare > "$d/setup2.txt" 2>&1
grep -q '^WROTE' "$d/setup2.txt" && ok "the same repo with an empty names file goes through (the scan is what catches the name)" || bad "empty list: setup did not proceed"
[ "$fails" = 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }
