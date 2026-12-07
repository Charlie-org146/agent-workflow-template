#!/usr/bin/env bash
# The task-end round (TASK-4, #6073): task_end.py check and close refuse a task end with one check missing. One toy repo per case.
# Exits 0 only when every case behaves as asserted (a printed line alone never passes).
set -u
HERE="$(cd "$(dirname "$0")/.." && cd .. && pwd)"
TOOL="$HERE/skills/workflow-monitoring/scripts/task_end.py"
PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null 2>&1 || PY=python
FAILED=0
fail() { echo "FAILED: $1"; FAILED=$((FAILED + 1)); }
pass() { echo "ok: $1"; }
BASE="$(mktemp -d)"
trap 'rm -rf "$BASE"' EXIT
export HOME="$BASE/home"; mkdir -p "$HOME"

# A gh stub: prints a pull request whose checks have the conclusion in $GH_CONCLUSION, and sleeps $GH_SLEEP seconds first.
cat > "$BASE/gh" <<'STUB'
#!/usr/bin/env bash
sleep "${GH_SLEEP:-0}"
echo "{\"headRefOid\":\"0123456789abcdef\",\"statusCheckRollup\":[{\"conclusion\":\"${GH_CONCLUSION:-SUCCESS}\"}]}"
STUB
chmod +x "$BASE/gh"
export TASK_END_GH="$BASE/gh"

# A toy repo with task t1 listing goal g1: design, plan, run record, regression row, a clean worktree.
mk() {
  R="$BASE/$1"; rm -rf "$R"; mkdir -p "$R/.loop/tasks" "$R/.loop/goals" "$R/skills/workflow-delivery/scripts"
  ( cd "$R" && git init -q . )
  printf -- '- Goals: g1\n' > "$R/.loop/tasks/t1.md"
  printf 'x\n' > "$R/.loop/goals/g1.design.md"; printf 'x\n' > "$R/.loop/goals/g1.plan.md"
  printf 'g1-row\tland\ttrue\tg1\t2026-12-06\tGiven a, then b.\tcriterion\n' > "$R/.loop/regression.tsv"
  mkdir -p "$R-wt"; ( cd "$R-wt" && git init -q . )
  mkdir -p "$R/.git/loop/runs"
  printf '{"slug":"g1","pr":"https://example.test/pull/7","finding":"","waiting":null,"worktree":"%s"}\n' "$R-wt" > "$R/.git/loop/runs/g1.json"
  printf '# id\ttool\tresult\ttext\nrecords\t-\t-\tr\ndone-lines\t-\t-\td\nuncommitted\t-\t-\tu\nunreported\t-\t-\tn\nbuild-rules-reads\tskills/workflow-delivery/scripts/read_counts.py\t.loop/build-results/reads.txt\tG4\n' > "$R/checks.tsv"
  export TASK_END_CHECKS="$R/checks.tsv"
}
# expect NAME ROOT WANT_EXIT WANT_REGEX [close]: run check (or close), assert the exit status and that the output matches.
expect() {
  local name="$1" r="$2" want="$3" re="$4" cmd="${5:-check}" out code
  out="$($PY "$TOOL" "$cmd" t1 --root "$r" 2>&1)"; code=$?
  if [ "$code" != "$want" ]; then fail "$name: exit $code, wanted $want: $out"; return 1; fi
  if ! printf '%s\n' "$out" | grep -Eq "$re"; then fail "$name: output lacks /$re/: $out"; return 1; fi
  pass "$name"
}
closed_files() { ls "$1/.git/loop/runs" 2>/dev/null | grep -Ec '^t1\.(end\.md|closed)$'; }

# 1. all OK: exit 0, one line per check, each with its source and a clock time; the tool not on main reads NOT PRESENT.
mk c1
expect "all OK" "$R" 0 '^OK records .*\[source: .*; at [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]+Z\]'
out="$($PY "$TOOL" check t1 --root "$R" 2>&1)"
N=$(printf '%s\n' "$out" | grep -c '^\(OK\|NOT PRESENT\|MISSING\) ')
[ "$N" = 5 ] || fail "one line per check: $out"
printf '%s\n' "$out" | grep -q '^NOT PRESENT build-rules-reads: skills/workflow-delivery/scripts/read_counts.py is not on main' || fail "tool not on main is not NOT PRESENT: $out"
printf '%s\n' "$out" | grep -Ev '\[source: [^;]+; at [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]+Z\]$' | grep -q . && fail "a line lacks its source and time: $out"

# 2. close with all OK: closes, writes the list and the mark to the run folder, nothing under .loop/tasks; a second close rewrites nothing.
expect "close OK" "$R" 0 '^closed: t1' close
[ "$(closed_files "$R")" = 2 ] || fail "close OK: list and mark missing"
[ -z "$(ls "$R/.loop/tasks" | grep -v '^t1.md$')" ] || fail "close wrote under .loop/tasks"
sum1="$(cksum < "$R/.git/loop/runs/t1.end.md")"
expect "close twice" "$R" 0 '^already closed' close
[ "$sum1" = "$(cksum < "$R/.git/loop/runs/t1.end.md")" ] || fail "second close rewrote the list"

# 3. one missing check each: exit 3, that check named, close refused and nothing written.
refused() { # NAME ROOT REGEX
  expect "$1 (check)" "$2" 3 "$3" && expect "$1 (close refused)" "$2" 3 '^REFUSED: t1 stays open; nothing was changed' close
  [ "$(closed_files "$2")" = 0 ] || fail "$1: a refused close wrote files"
}
mk c2; rm "$R/.loop/goals/g1.plan.md"; refused "records missing" "$R" '^MISSING records: g1 has no plan record'
mk c3; GH_CONCLUSION=FAILURE expect "done line check not passed" "$R" 3 '^MISSING done-lines: g1: its checks have not passed at head 01234567'
GH_CONCLUSION=FAILURE expect "done line check not passed (close refused)" "$R" 3 '^REFUSED: t1 stays open; nothing was changed' close
mk c3b; : > "$R/.loop/regression.tsv"; refused "no regression row" "$R" '^MISSING done-lines: g1 has no regression row'
mk c4; echo dirt > "$R-wt/stray.txt"; refused "uncommitted file" "$R" '^MISSING uncommitted: g1 has uncommitted files'
mk c5; printf '{"slug":"g1","pr":"7","finding":"a finding","waiting":null,"worktree":"%s"}\n' "$R-wt" > "$R/.git/loop/runs/g1.json"; refused "unreported finding" "$R" '^MISSING unreported: g1 has an unreported finding'
mk c6; printf -- '- Goals:\n' > "$R/.loop/tasks/t1.md"; refused "empty goal list" "$R" '^MISSING task: the task lists no goals'
mk c7; rm "$R/.loop/tasks/t1.md"; refused "no task file" "$R" '^MISSING task: no task file'

# 3b. rows named slug:N cover done line N; fewer rows than done lines is MISSING; a bare slug row covers all.
mkgoal() { printf '# g1\n\n## Done lines\n\nFrozen.\n\n1. Given a, then b.\n2. Given c, then d.\n3. The standard package line.\n\n## Rule\n' > "$R/.loop/goals/g1.md"; }
mk d1; mkgoal; printf 'r1\tland\ttrue\tg1:1\t2026-12-06\td\tcriterion\nr2\tland\ttrue\tg1:2\t2026-12-06\td\tcriterion\n' > "$R/.loop/regression.tsv"; expect "suffixed rows cover every done line" "$R" 0 '^OK done-lines'
mk d2; mkgoal; printf 'r1\tland\ttrue\tg1:1\t2026-12-06\td\tcriterion\n' > "$R/.loop/regression.tsv"; refused "fewer rows than done lines" "$R" '^MISSING done-lines: g1 has no regression row for every done line'
mk d3; : > "$R/checks.tsv"; refused "empty check set" "$R" '^MISSING checks: the check set is empty'
mk d4; mkdir -p "$R/skills/workflow-delivery/scripts" "$R/.loop/build-results"; : > "$R/skills/workflow-delivery/scripts/read_counts.py"; : > "$R/.loop/build-results/reads.txt"; refused "empty result file" "$R" '^MISSING build-rules-reads: the result at .* does not say PASS'
mk d5; rm -rf "$R-wt/.git"; refused "worktree that is not a git repo" "$R" '^MISSING uncommitted: g1: git status failed'
mk d6; $PY "$TOOL" close t1 --root "$R" >/dev/null 2>&1; echo dirt > "$R-wt/stray.txt"; expect "close after closing, with a later stray file" "$R" 0 '^already closed' close
mk d7; printf -- '- Goals:\nnot a goal line\n' > "$R/.loop/tasks/t1.md"; refused "empty Goals line before another line" "$R" '^MISSING task: the task lists no goals'
grep -q '^records	' "$HERE/skills/workflow-monitoring/scripts/task_end_checks.tsv" && grep -q '^build-rules-defects	' "$HERE/skills/workflow-monitoring/scripts/task_end_checks.tsv" || fail "the shipped checks file lacks a fixed row"

# 4. a tool on main with an absent or failing result is MISSING; with a passing result it is OK.
mk c8; : > "$R/skills/workflow-delivery/scripts/read_counts.py"; refused "tool on main, result absent" "$R" '^MISSING build-rules-reads: no result at'
mk c9; : > "$R/skills/workflow-delivery/scripts/read_counts.py"; mkdir -p "$R/.loop/build-results"; echo "FAIL one" > "$R/.loop/build-results/reads.txt"; refused "tool on main, result failing" "$R" '^MISSING build-rules-reads: the result at .* does not say PASS'
mk c10; : > "$R/skills/workflow-delivery/scripts/read_counts.py"; mkdir -p "$R/.loop/build-results"; echo "PASS" > "$R/.loop/build-results/reads.txt"; expect "tool on main, result passing" "$R" 0 '^OK build-rules-reads'

# 5. an absent worktree prints NOT PRESENT with the reason, never a bare OK.
mk c11; rm -rf "$R-wt"; expect "absent worktree" "$R" 0 '^NOT PRESENT uncommitted: g1 has no worktree'
out="$($PY "$TOOL" check t1 --root "$R" 2>&1)"; printf '%s\n' "$out" | grep -q '^OK uncommitted' && fail "absent worktree read as a bare OK"

# 6. a gh call that outlasts the limit prints MISSING done-lines: timeout, and the close is refused.
mk c12; export TASK_END_TIMEOUT=1 GH_SLEEP=4
refused "gh timeout" "$R" '^MISSING done-lines: timeout'
unset TASK_END_TIMEOUT GH_SLEEP

if [ "$FAILED" = 0 ]; then echo "ALL PASS"; exit 0; fi
echo "$FAILED FAILED"; exit 1
