#!/bin/bash
# reads: skills/workflow-delivery/scripts/cover.py skills/workflow-delivery/scripts/cover_claims.py skills/workflow-delivery/scripts/cover_text.py skills/workflow-delivery/scripts/lane.py skills/workflow-delivery/scripts/flow.py
# reads: skills/workflow-delivery/scripts/flow_steps.py skills/workflow-delivery/scripts/goal_steps.py skills/workflow-delivery/scripts/sizing.py
# reads: skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/lanes.py skills/workflow-regression/scripts/row_reach.py
# reads: dev/toy/regression-pr-every-row.fixture.txt dev/toy/fakegh/gh dev/toy/fakegh/fake.py dev/toy/make.sh dev/toy/reap.sh
# Proves v120-cover-skips (#6073 route C): the skips rows GitHub runs and passes are claimed and none of the 12 runs locally; the macOS-only rows are
# named unclaimed (#6113); the claim reads regression_runs from the base: a differing working copy says so by name (RUNS_DRIFT), an unreadable base says
# RUNS_UNREAD, a base on mac keeps the local lane. No model is called. usage: test-cover-skips.sh
export LOOP_FREE_PCT=100 LOOP_MEMLINE_GAP=0  # MACHINE-5: a real reading never holds this toy's work
set -u
unset GITHUB_SERVER_URL GITHUB_REPOSITORY GITHUB_RUN_ID LOOP_SESSION_TOOL LOOP_OPERATION_SESSION GH_TOKEN GITHUB_TOKEN LOOP_COVER_IDS _LOOP_LANE_LABEL _LOOP_LANE_QUEUED _LOOP_LANE_STARTED _LOOP_LANE_NOTE _LOOP_LANE_PREP_BY _LOOP_LANE_HELD LOOP_LANE_LIMIT LOOP_LANE_PORT_BASE
here=$(cd "$(dirname "$0")/../.." && pwd)
. "$here/dev/toy/reap.sh"
export HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 GIT_AUTHOR_NAME=T GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=T GIT_COMMITTER_EMAIL=t@example.com
export USERPROFILE="$HOME"
d=$(mktemp -d)
toy_on_exit 'rm -rf "$d" "$HOME"'
part=${1:-all}
"$here/dev/toy/make.sh" "$d" >/dev/null || exit 1
export LOOP_FLOW="$d/flow.json" PATH="$here/dev/toy/fakegh:$PATH" FAKE_GH_DIR="$d/gh" TOY_LOG="$d/ran.log"
S="$here/skills/workflow-regression/scripts"; D="$here/skills/workflow-delivery/scripts"
reg() { python3 "$S/regression.py" "$@"; }
cd "$d/repo" || exit 1
python3 "$here/skills/workflow-setup/scripts/setup.py" --bare >/dev/null
git switch -q main; git merge -q --no-edit workflow-setup
fails=0
ok() { echo "PASS: $1"; }
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }
check() { if eval "$2"; then ok "$1"; else bad "$1"; fi; }
ran() { sort "$TOY_LOG" 2>/dev/null | tr '\n' ' '; }
fresh() { : > "$TOY_LOG"; }
common=$(cd "$(git rev-parse --git-common-dir)" && pwd)
R5='a cut-complete package-rows-tracked aut-email-secrets ls-plist'
mkdir -p dev src .github/workflows "$common/loop/runs" "$d/gh"
for r in $R5; do printf 'ok\n' > "src/$r.txt"; printf 'echo %s >> "$TOY_LOG"; grep -q ok src/%s.txt\n' "$r" "$r" > "dev/$r.sh"; done
printf '# id\tlevel\tcommand\tgoal\tseen_red\tdescription\tcategory\tlink\n' > .loop/regression.tsv
for r in $R5; do printf '%s\tland\tbash dev/%s.sh\tX-1\t2026-01-01\t%s works.\tcriterion\t\n' "$r" "$r" "$r" >> .loop/regression.tsv; done
printf 's\tmacOS only: GitHub runs Ubuntu\nt\tmacOS only: GitHub runs Ubuntu\n' > .loop/regression-skips.tsv
printf 'n\tnightly\tkept out of the PR shards\n' > .loop/regression-limits.tsv
cp "$here/dev/toy/regression-pr-every-row.fixture.txt" .github/workflows/regression-pr.yml  # the base text these claims assume: every row but the skips rows run on the pull request
python3 - <<'PY'
import json
c = json.load(open(".loop/config.json")); c["regression_runs"] = "actions"; c["base"] = "main"; c["min_free_memory_gb"] = 0
json.dump(c, open(".loop/config.json", "w"), indent=2)
PY
git add -A; git commit -qm "Rows and workflow"
mkdir -p "$d/github.com"; mv "$d/origin.git" "$d/github.com/o-r.git"; git remote set-url origin "$d/github.com/o-r.git"; git push -q origin main
printf '%s\n' '[{"type":"merge_queue"},{"type":"required_status_checks","parameters":{"required_status_checks":[{"context":"affected","integration_id":15368},{"context":"small","integration_id":15368}]}}]' > "$d/gh/rules.json"
export FAKE_GH_PRIVATE=false
git switch -q -c feat
for r in $R5; do printf 'changed\n' > "src/$r.txt"; done
git add -A; git commit -qm "Change every row's file"

# The harness: cover.lane around a stub lane that records its calls; cover.need around stub need_lane and over_caps.
H=$(cat <<'PYEND'
import json, os, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import cover
runs, slug, cfg = sys.argv[2], "g1", json.load(open(".loop/config.json"))
calls = []
def stub(runs_, slug_, step, spec, cfg_, wait=90):
    calls.append(os.environ.get("LOOP_COVER_IDS", ""))
    return "pass", "LANE stub", []
mode, step = sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "qa"
if mode == "lane":
    status, line, ids = cover.lane(stub, runs, slug, step, {}, cfg)
    print("STATUS", status); print(line); print("CALLS", json.dumps(calls))
elif mode == "need":
    over = lambda: ("over_caps called", "fix", "TEST_CAPS")
    ref = lambda r, s, reply, st: ("no lane", "fix", "LANE_MISSING") if not os.environ.get("HAVE_OK") else None
    print("NEED", json.dumps(cover.need(ref, over, runs, slug, "reply.txt", step)))
elif mode == "late":
    print("LATE", cover.late(runs, slug, cfg))
elif mode == "part":
    print(cover.pr_part(runs, slug))
PYEND
)
cov() { python3 -B -c "$H" "$D" "$common/loop/runs" "$@" 2>&1; }
reset() { rm -f "$common"/loop/runs/g1.cover.json; }

cfgset() { python3 - "$1" <<'PY'
import json, sys
c = json.load(open(".loop/config.json")); c["regression_runs"] = sys.argv[1]; json.dump(c, open(".loop/config.json", "w"), indent=2)
PY
}
echo "== cover-skips-on-github: none of the 12 runs locally"
reset; out=$(cov lane qa); echo "$out"
check "the claim runs no row locally: the stub lane is never called" '! grep -Eq "^CALLS \[\"[^\"]" <<<"$out"'
check "package-rows-tracked and cut-complete are covered (GitHub runs them)" 'grep -q "^COVERED 3 rows by L1; running 0 locally: none" <<<"$out"'
check "the two macOS-only rows are named unclaimed (#6113), not run and not covered" 'grep -q "unclaimed (#6113): aut-email-secrets, ls-plist" <<<"$out" && ! grep -Eq "locally: .*(aut-email-secrets|ls-plist)" <<<"$out"'
check "the run record keeps the unclaimed rows and an empty local list" 'python3 -c "
import json; d=json.load(open(\"$common/loop/runs/g1.cover.json\"))[\"claim\"]
raise SystemExit(0 if d[\"local\"]==[] and d[\"unclaimed\"]==[\"aut-email-secrets\",\"ls-plist\"] and \"package-rows-tracked\" in d[\"covered\"] else 1)"'
echo "== cover-runs-from-base: the base's regression_runs decides"
cfgset mac; reset; out=$(cov lane qa); echo "$out" | head -4
check "a working copy on mac over a base on actions prints RUNS_DRIFT naming both values and runs the whole lane" 'grep -q "RUNS_DRIFT" <<<"$out" && grep -q "regression_runs is mac here but actions on the base" <<<"$out" && grep -q "^CALLS \[\"\"\]" <<<"$out" && ! grep -q "^COVERED" <<<"$out"'
cfgset actions
git switch -q main; cfgset mac; git commit -qam "base on mac"; git push -q origin main; git switch -q feat; git merge -q --no-edit main 2>/dev/null; cfgset mac
reset; out=$(cov lane qa); echo "$out" | head -3
check "a base on mac keeps the local lane, silently (no RUNS_DRIFT, no COVER OFF line)" 'grep -q "^CALLS \[\"\"\]" <<<"$out" && ! grep -Eq "RUNS_DRIFT|COVER OFF" <<<"$out"'
git switch -q main; git rm -q .loop/config.json; git commit -qm "no config"; git push -q origin main; git switch -q feat; cfgset actions
reset; out=$(cov lane qa); echo "$out" | head -3
check "a base with no readable config prints RUNS_UNREAD and runs the whole lane, never a claim" 'grep -q "RUNS_UNREAD" <<<"$out" && grep -q "^CALLS \[\"\"\]" <<<"$out" && ! grep -q "^COVERED" <<<"$out"'
cfgset mac
reset; out=$(cov lane qa); echo "$out" | head -3
check "an unreadable base with the working copy on mac keeps the local lane, silently (RUNS, not RUNS_UNREAD or RUNS_DRIFT)" 'grep -q "^CALLS \[\"\"\]" <<<"$out" && ! grep -Eq "RUNS_UNREAD|RUNS_DRIFT|COVER OFF|^COVERED" <<<"$out"'
exit $((fails > 0))
