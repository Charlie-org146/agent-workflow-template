#!/bin/bash
# reads: skills/workflow-release/scripts/release.py skills/workflow-release/scripts/autorelease.py
# Proves the release step picks a next version that is never an existing tag (#5883) on a throwaway repo with a local bare origin: VERSION 1.0.112 behind tags up to v1.0.168. Nothing is tagged outside the temp dir, nothing is released or pushed to a real remote, and the real VERSION is untouched. usage: test-release-free-tag.sh
set -e
here=$(cd "$(dirname "$0")/../.." && pwd)
real=$(cat "$here/VERSION" 2>/dev/null || true)
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git init -q --bare "$d/origin.git"; git init -q "$d/repo"; cd "$d/repo"
git remote add origin "$d/origin.git"
echo 1.0.112 > VERSION; git add VERSION; git commit -qm v
for n in $(seq 112 168); do git tag v1.0.$n; done
git push -q origin --tags
git tag v1.0.169-rc1; git tag -d v1.0.168 >/dev/null  # an rc tag is ignored; a tag only on origin still counts
fails=0
ok() { echo "PASS: $1"; }
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
pick() { python3 - "$here" "$@" <<'PY'
import sys, os
sys.path.insert(0, os.path.join(sys.argv[1], "skills", "workflow-release", "scripts"))
import release
mode, version = sys.argv[2], sys.argv[3]
print(release.bump(release.base_version(version, ".") if mode == "new" else version, "patch"))
PY
}
tags=$(git ls-remote --tags origin | sed 's#.*refs/tags/##')
old=$(pick old 1.0.112); new=$(pick new 1.0.112)
{ echo "$tags" | grep -qx "v$old"; } && ok "the old pick v$old is an existing tag (seen red)" || bad "the old pick v$old is not an existing tag"
[ "$new" = 1.0.169 ] && ! echo "$tags" | grep -qx "v$new" && ok "the fixed pick v$new is after the newest tag and free" || bad "the fixed pick is $new"
[ "$(pick new 1.0.200)" = 1.0.201 ] && ok "VERSION newer than every tag: the next after VERSION" || bad "VERSION newer than every tag"
[ "$(cat VERSION)" = 1.0.112 ] && [ "$(git ls-remote --tags origin | wc -l)" = 57 ] && ok "nothing is tagged or pushed by the picks" || bad "the toy changed its repo"
[ "$(cat "$here/VERSION" 2>/dev/null || true)" = "$real" ] && ok "the real VERSION is left as it is" || bad "the real VERSION changed"
[ $fails = 0 ] && echo "ALL PASS" || { echo "$fails failed"; exit 1; }
