#!/usr/bin/env bash
# The fresh reader's gap record at merge and the gap list before the cut (v120-merge-gap-fresh-reader-2; #6073). Each case builds its own toy repo.
# Exits 0 only when every case behaves as asserted: a printed line alone never passes.
set -u
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
GAPS="$HERE/skills/workflow-delivery/scripts/gaps.py"
PY="${PYTHON:-python3}"; command -v "$PY" >/dev/null 2>&1 || PY=python
FAILED=0
FAILED_CASES=""
CUR=setup
# A row id as the first argument runs only that row's own cases; every case belongs to exactly one row; no argument runs every case.
# The last line names every failed case id, so a row's 20-line tail always shows its own cases.
ROW="${1:-}"
case "$ROW" in
  "") CASES="" ;;
  merge-no-reader-refused) CASES="1 1b 1e 1f 11 12" ;;
  gap-line-never-blocks) CASES="2 3 6 7 7d" ;;
  reader-needs-count-check-result) CASES="4" ;;
  safety-gap-refuses-unposted) CASES="5 5b 5c 5d" ;;
  gap-list-before-cut) CASES="8 9 9b" ;;
  spec-change-issue-once) CASES="10" ;;
  *) echo "unknown row: $ROW"; exit 2 ;;
esac
if [ -n "$ROW" ]; then echo "row $ROW: cases $CASES"; fi
sel() { CUR="$1"; [ -z "$ROW" ] && return 0; case " $CASES " in *" $1 "*) return 0 ;; esac; return 1; }
fail() { echo "FAILED: $1"; FAILED=$((FAILED + 1)); case " $FAILED_CASES " in *" $CUR "*) ;; *) FAILED_CASES="${FAILED_CASES:+$FAILED_CASES }$CUR" ;; esac; }
pass() { echo "ok: $1"; }
BASE="$(mktemp -d)"; trap 'rm -rf "$BASE"' EXIT
export HOME="$BASE/home"; mkdir -p "$HOME"
export USERPROFILE="$HOME"
# The private-name list the scan reads: comments only, so the scan is off on purpose (no list at all refuses a gap: case 5d).
mkdir -p "$HOME/.workflow-loop"; printf '# toy: no private names\n' > "$HOME/.workflow-loop/private-names"

g() { git -C "$R" "$@"; }
mk() { # a repo with main and a feature branch one commit ahead; the run folder beside it
  R="$BASE/$1"; RUNS="$BASE/$1-runs"; rm -rf "$R" "$RUNS"; mkdir -p "$R" "$RUNS"
  git -C "$R" init -q -b main . && g config user.email t@example.test && g config user.name toy
  echo a > "$R/a.txt"; g add -A; g commit -q -m base
  g checkout -q -b feat; echo b > "$R/b.txt"; g add -A; g commit -q -m feat
}
gp() { OUT="$($PY "$GAPS" "$@" --root "$R" --runs "$RUNS" --base main 2>&1)"; CODE=$?; }
# want NAME EXIT REGEX: the last gp call exited EXIT and printed REGEX.
want() {
  if [ "$CODE" != "$2" ]; then fail "$1: exit $CODE, wanted $2: $OUT"; return 1; fi
  if ! printf '%s\n' "$OUT" | grep -Eq "$3"; then fail "$1: output lacks /$3/: $OUT"; return 1; fi
  pass "$1"
}
reply() { printf "$1" > "$BASE/reply.txt"; }
commit_gaps() { g add -A; g commit -q -m "gaps"; }

if sel 1; then
# 1. merge-no-reader-refused: no reader record for the head is refused.
mk c1; gp gate g1; want "merge-no-reader-refused" 4 'GAP_READER_MISSING'
fi

if sel 1b; then
# 1b. the same refusal against a local bare remote (origin/main as the base), with exact exit code and code word asserted.
mk c1r; git init -q --bare "$BASE/c1r.git"; g remote add origin "$BASE/c1r.git"; g push -q origin main 2>/dev/null; g fetch -q origin
OUT="$($PY "$GAPS" gate g1 --root "$R" --runs "$RUNS" --base origin/main 2>&1)"; CODE=$?; want "merge-no-reader-refused with origin/main as the base" 4 'GAP_READER_MISSING'
# the gate reaches the base read: with a record, a failing check on origin/main refuses (it is read from origin/main's blob).
reply 'GAPS: none\nVERDICT: READ\n'
OUT="$($PY "$GAPS" record g1 --file "$BASE/reply.txt" --root "$R" --runs "$RUNS" --base origin/main 2>&1)"; CODE=$?; want "a record with origin/main as the base" 0 'read-count: not present'
commit_gaps; g checkout -q main; mkdir -p "$R/skills/workflow-delivery/scripts"; printf 'print("FAILED 1 of 2 lines read")\n' > "$R/skills/workflow-delivery/scripts/read_counts.py"
g add -A; g commit -q -m tool; g push -q origin main 2>/dev/null; g fetch -q origin; g checkout -q feat
OUT="$($PY "$GAPS" gate g1 --root "$R" --runs "$RUNS" --base origin/main 2>&1)"; CODE=$?; want "the gate reads the check from origin/main" 4 'GAP_READ_COUNT_FAILED'
fi

if sel 1e; then
# 1e. a refused record turns off auto-merge on its own pull request (gh stubbed; the run record names pull request 7); not armed, nothing is turned off.
mk c1e; printf '{"slug":"g1","pr":"7"}' > "$RUNS/g1.json"; : > "$BASE/gh.log"
stub() { printf '#!/usr/bin/env bash\necho "$*" >> "%s/gh.log"\ncase "$1 $2" in "pr view") echo %s;; esac\nexit 0\n' "$BASE" "$1" > "$BASE/gh-$1"; chmod +x "$BASE/gh-$1"; export GAPS_GH="$BASE/gh-$1"; }
stub true; reply 'GAP[safety]: HELDWORD-2207 leaks\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "a refused record disarms its armed pull request" 4 'GAP_HELD.*auto-merge disarmed on 7'
grep -qx 'pr merge 7 --disable-auto' "$BASE/gh.log" || fail "record did not run gh pr merge 7 --disable-auto: $(cat "$BASE/gh.log")"
stub false; : > "$BASE/gh.log"; gp record g1 --file "$BASE/reply.txt"; want "not armed: nothing is turned off" 4 'auto-merge is not armed on 7'
grep -q -- '--disable-auto' "$BASE/gh.log" && fail "record turned off auto-merge that was not armed"
unset GAPS_GH
fi

if sel 1f; then
# 1f. merge.py's note: any gap refusal while auto-merge is armed says to turn it off (GAP_AUTOMERGE); not armed, no note.
OUT="$($PY -c 'import sys; sys.path.insert(0, sys.argv[1]); import gaps
for g in ("x (GAP_HELD)", "y (GAP_READER_STALE)", "z (GAP_READ_COUNT_FAILED)"):
    print(gaps.armed_note(g, {"enabledAt": "t"}, "7"))
print("[%s]" % gaps.armed_note("x (GAP_HELD)", None, "7"))
print("[%s]" % gaps.armed_note("", {"enabledAt": "t"}, "7"))' "$(dirname "$GAPS")" 2>&1)"; CODE=$?
if [ "$CODE" = 0 ] && [ "$(printf '%s\n' "$OUT" | grep -c 'gh pr merge 7 --disable-auto (GAP_AUTOMERGE)')" = 3 ] && [ "$(printf '%s\n' "$OUT" | grep -cx '\[\]')" = 2 ]; then pass "armed refusals say to disarm"; else fail "armed_note: $OUT"; fi
fi

if sel 2; then
# 2. gap-line-never-blocks: GAP lines are recorded and the merge gate passes once the gap file is committed (DCID-7, DCID-8).
mk c2; reply 'GAP: the page names no flow for DEL-3\nGAP: the toy lacks a case\nVERDICT: READ\n'
gp record g1 --file "$BASE/reply.txt"; want "gap lines recorded" 0 '^RECORDED g1: 2 gap line'
commit_gaps; gp gate g1; want "gap-line-never-blocks" 0 '^OK gaps g1: 2 gap line'
grep -q 'the toy lacks a case' "$R/.loop/gaps/g1.md" || fail "the gap file lacks a gap"
fi

if sel 3; then
# 3. GAPS: none passes; a record is still needed.
mk c3; reply 'GAPS: none\nVERDICT: READ\n'
gp record g1 --file "$BASE/reply.txt"; commit_gaps; gp gate g1; want "GAPS: none" 0 '^OK gaps g1: 0 gap line'
fi

if sel 4; then
# 4. reader-needs-count-check-result: both states of goal v120-how-we-build-1's check.
mk c4; reply 'GAPS: none\nVERDICT: READ\n'
gp record g1 --file "$BASE/reply.txt"; want "check not on base: noted" 0 'read-count: not present'
rc() { g checkout -q main; mkdir -p "$R/skills/workflow-delivery/scripts"; printf "$1" > "$R/skills/workflow-delivery/scripts/read_counts.py"; g add -A; g commit -q -m tool; g checkout -q feat; g merge -q main -m m; }
mk c4b; rc 'print("PASSED ok")
'; gp record g1 --file "$BASE/reply.txt"; want "check on base, passed: noted" 0 'read-count: passed'
mk c4c; rc 'print("FAILED 3 of 5 lines read")
'; gp record g1 --file "$BASE/reply.txt"; want "check on base, failed: refused" 4 'GAP_READ_COUNT_FAILED'
mk c4d; rc 'def result(:
'; gp record g1 --file "$BASE/reply.txt"; want "check on base, import error: fails closed" 4 'GAP_READ_COUNT_ERROR'
mk c4e; rc 'raise OSError("no result")
'; gp record g1 --file "$BASE/reply.txt"; want "check on base, exception: fails closed" 4 'GAP_READ_COUNT_ERROR'
mk c4f; rc 'print("yes")
'; gp record g1 --file "$BASE/reply.txt"; want "check on base, malformed answer: fails closed" 4 'GAP_READ_COUNT_ERROR'
mk c4g; rc 'print("FAILED 3 of 5 lines read")
'; printf 'print("PASSED ok")\n' >"$R/skills/workflow-delivery/scripts/read_counts.py"; commit_gaps
gp record g1 --file "$BASE/reply.txt"; want "a pull request's edit of the check does not change the verdict (the base's blob runs)" 4 'GAP_READ_COUNT_FAILED'
mk c4h; rc 'print("PASSED ok")
'; reply 'GAPS: none\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; commit_gaps; gp gate g1; want "the gate re-reads a passing check" 0 'read-count: passed'
g checkout -q main; printf 'print("FAILED 1 of 2 lines read")\n' > "$R/skills/workflow-delivery/scripts/read_counts.py"; g add -A; g commit -q -m "check fails"; g checkout -q feat
gp gate g1; want "the gate refuses when the base's check fails after the record" 4 'GAP_READ_COUNT_FAILED'
fi

if sel 5; then
# 5. safety-gap-refuses-unposted: a safety or privacy gap refuses; its text is stored nowhere; only it is held.
mk c5; reply 'GAP: an ordinary gap\nGAP[safety]: SECRETWORD-8841 leaks\nVERDICT: READ\n'
gp record g1 --file "$BASE/reply.txt"; want "held gap refuses" 4 'GAP_HELD'
printf '%s\n' "$OUT" | grep -q 'SECRETWORD' && fail "the held text was printed"
grep -rq 'SECRETWORD' "$R/.loop" "$RUNS" 2>/dev/null && fail "the held text was stored"
grep -q 'an ordinary gap' "$R/.loop/gaps/g1.md" || fail "the ordinary gap was not recorded"
gp hold-clear g1 --owner-record o9 --head HEAD; want "a hold does not clear at its own head" 4 'GAP_HOLD_HEAD'
commit_gaps; gp gate g1; want "gate refuses while the hold is open" 4 'GAP_HELD'
gp hold-clear g1 --owner-record "" --head HEAD; want "a hold needs the owner's record" 4 'GAP_HOLD_RECORD'
gp hold-clear g1 --owner-record o9 --head HEAD; want "hold cleared at a new head" 0 '^CLEARED 1 hold'
reply 'GAP: an ordinary gap
GAP[safety]: SECRETWORD-8841 leaks
VERDICT: READ
'; gp record g1 --file "$BASE/reply.txt"; commit_gaps
gp gate g1; want "the same held text read again is held again" 4 'GAP_HELD'
fi

if sel 5b; then
# 5b. the gate passes once a hold is cleared at a new head and a reply with no held line is recorded there.
mk c5b; reply 'GAP[privacy]: HELDWORD-31 named\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "held" 4 'GAP_HELD'
commit_gaps; gp hold-clear g1 --owner-record o9 --head HEAD; want "hold cleared at a new head" 0 '^CLEARED 1 hold'
reply 'GAP: an ordinary gap\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "a clean re-read is recorded" 0 '^RECORDED g1: 1 gap line'
commit_gaps; gp gate g1; want "the gate passes after the hold clears" 0 '^OK gaps g1: 1 gap line'
fi

if sel 5c; then
# 5c. an ordinary gap naming a home path or a private-list name refuses (GAP_PRIVATE) before anything is written; the text is printed nowhere.
HP="/Us""ers/toyperson/notes"
mk c5c; reply "GAP: the config at $HP leaks\nVERDICT: READ\n"; gp record g1 --file "$BASE/reply.txt"; want "a home path in a gap refused" 4 'GAP_PRIVATE'
printf '%s\n' "$OUT" | grep -q toyperson && fail "the home path was printed"
[ -e "$R/.loop/gaps/g1.md" ] && fail "a home path wrote a gap file"
[ -e "$RUNS/g1.gaps.jsonl" ] && fail "a home path wrote the run record"
printf 'NAMEWORD-5521\n' > "$BASE/names"; export LOOP_PRIVATE_NAMES="$BASE/names"
reply 'GAP: NAMEWORD-5521 is named in the page\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "a private-list name in a gap refused" 4 'GAP_PRIVATE'
printf '%s\n' "$OUT" | grep -q NAMEWORD && fail "the private name was printed"
grep -rq 'NAMEWORD' "$R/.loop" "$RUNS" 2>/dev/null && fail "the private name was stored"
unset LOOP_PRIVATE_NAMES
fi

if sel 5d; then
# 5d. no private-name list at all (scan state none) refuses an ordinary gap (GAP_PRIVATE), as private.refusal does (o675), and writes nothing;
# a list of comments only (state off) still passes.
unset LOOP_PRIVATE_NAMES
mk c5d; mv "$HOME/.workflow-loop/private-names" "$BASE/names-off"
reply 'GAP: the toy lacks a case\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "no private-name list refused" 4 'scan none.*GAP_PRIVATE'
[ -e "$R/.loop/gaps/g1.md" ] && fail "no list wrote a gap file"
[ -e "$RUNS/g1.gaps.jsonl" ] && fail "no list wrote the run record"
mv "$BASE/names-off" "$HOME/.workflow-loop/private-names"
gp record g1 --file "$BASE/reply.txt"; want "a list of comments only passes" 0 'RECORDED g1: 1 gap line'
fi

if sel 6; then
# 6. a malformed reply is refused, never stored as ordinary.
mk c6; reply 'GAP (safety): x\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "prose marker refused" 4 'GAP_MARKER_MALFORMED'
reply 'GAP: this is a privacy problem\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "unmarked privacy word refused" 4 'GAP_MARKER_MALFORMED'
reply 'GAP: fine\n'; gp record g1 --file "$BASE/reply.txt"; want "no VERDICT line refused" 4 'GAP_VERDICT'
reply 'GAPS: none\nGAP: fine\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "none mixed with a gap refused" 4 'GAP_MARKER_MALFORMED'
[ -e "$R/.loop/gaps/g1.md" ] && fail "a refused reply wrote a gap file"
fi

if sel 7; then
# 7. a stale record: a commit after the read that is not the gap file.
mk c7; reply 'GAPS: none\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; commit_gaps
echo more > "$R/more.txt"; commit_gaps; gp gate g1; want "stale record after a move" 4 'GAP_READER_STALE'
mk c7b; reply 'GAP: one\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; commit_gaps
echo edited >> "$R/.loop/gaps/g1.md"; commit_gaps; gp gate g1; want "gap file edited after the read" 4 'GAP_READER_STALE'

mk c7c; reply 'GAPS: none
VERDICT: READ
'; gp record g1 --file "$BASE/reply.txt"; commit_gaps
g checkout -q main; echo m > "$R/m.txt"; g add -A; g commit -q -m mainmove; g checkout -q feat; g merge -q main -m "merge up"; gp gate g1; want "merge-up since the read needs a re-read" 4 'merged up.*GAP_READER_STALE'
fi

if sel 7d; then
# 7d. a good record passes when the gap file is checked out with CRLF line ends (autocrlf), so a Windows checkout is not a false refusal.
mk c7d; g config core.autocrlf true; reply 'GAP: one
VERDICT: READ
'; gp record g1 --file "$BASE/reply.txt"
$PY - "$R/.loop/gaps/g1.md" <<'PYCRLF'
import sys
p = sys.argv[1]
data = open(p, "rb").read().replace(bytes([13, 10]), bytes([10])).replace(bytes([10]), bytes([13, 10]))
open(p, "wb").write(data)
PYCRLF
commit_gaps; gp gate g1; want "good record with a CRLF gap file passes" 0 '^OK gaps g1: 1 gap line'
fi

if sel 8; then
# 8. gap-list-before-cut: the cut with no list is refused; with one it proceeds; a changed set needs a new list.
mk c8; g checkout -q main; mkdir -p "$R/.loop/gaps"; printf -- '- a gap\n' > "$R/.loop/gaps/g1.md"; g add -A; g commit -q -m gaps
gp cut-gate; want "cut with no gap list refused" 4 'CUT_NO_GAP_LIST'
gp list; want "gap list printed" 0 '^g1: a gap'; printf '%s\n' "$OUT" | grep -q '^GAP LIST: 1 goal file' || fail "the list names no count"
gp cut-gate; want "cut with the list proceeds" 0 '^OK gap list'
printf -- '- another\n' > "$R/.loop/gaps/g2.md"; g add -A; g commit -q -m more; gp cut-gate; want "a changed set needs a new list" 4 'CUT_NO_GAP_LIST'
fi

if sel 9; then
# 9. post-G1 goals: merged after gaps.py reached the base and no gap file refuses; merged before passes. gh is stubbed.
mk c9; g checkout -q main; mkdir -p "$R/.loop/gaps" "$R/skills/workflow-delivery/scripts"; printf -- '- a gap\n' > "$R/.loop/gaps/g1.md"; g add -A; g commit -q -m gaps
OLD="$(g rev-parse HEAD)"; : > "$R/skills/workflow-delivery/scripts/gaps.py"; g add -A; g commit -q -m "gate lands"; NEW_GATE="$(g rev-parse HEAD)"
echo x > "$R/x.txt"; g add -A; g commit -q -m "later"; LATER="$(g rev-parse HEAD)"
printf '#!/usr/bin/env bash\ncase "$3" in 11) echo %s;; 12) echo %s;; esac\n' "$OLD" "$LATER" > "$BASE/gh"; chmod +x "$BASE/gh"; export GAPS_GH="$BASE/gh"
printf '{"slug":"old1","release":"merged","pr":"11"}' > "$RUNS/old1.json"
gp list; gp cut-gate; want "a goal merged before the gate needs no gap file" 0 '^OK gap list'
printf '{"slug":"new1","release":"merged","pr":"12"}' > "$RUNS/new1.json"
gp cut-gate; want "a goal merged after the gate with no gap file refused" 4 'new1.*CUT_NO_GAP_LIST'
fi
if sel 9b; then
# 9b. a shallow clone cannot tell what was merged before the gate: the cut is refused, not guessed (fail closed).
SH="$BASE/shallow"; git clone -q --depth 1 "file://$R" "$SH" 2>/dev/null; R0="$R"; R="$SH"; gp list; gp cut-gate; want "shallow clone refused" 4 'GAP_SHALLOW'; R="$R0"
unset GAPS_GH
fi

if sel 10; then
# 10. spec-change-issue-once: one issue key per requirement and goal, never twice (dry run).
mk c10; reply 'GAP: DEL-3 is not met\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"; want "first record names the issue" 0 'SPEC_CHANGE_ISSUE DEL-3:g1'
reply 'GAP: DEL-3 is still not met\nGAP: DEL-4 is missing\nVERDICT: READ\n'; gp record g1 --file "$BASE/reply.txt"
printf '%s\n' "$OUT" | grep -c 'SPEC_CHANGE_ISSUE DEL-3:g1' | grep -qx 0 || fail "the issue for DEL-3 was named twice"
printf '%s\n' "$OUT" | grep -q 'SPEC_CHANGE_ISSUE DEL-4:g1' || fail "the new requirement named no issue"
fi

if sel 11; then
# 11. the gates are wired: merge.py runs the gap gate for a merge and a batch; release.py runs the cut gate.
grep -q 'gap_refusal(state, top, runs, slug, base' "$HERE/skills/workflow-release/scripts/merge.py" && grep -q 'gap_refusal(one, top' "$HERE/skills/workflow-release/scripts/merge.py" || fail "merge.py does not call the gap gate on both paths"
grep -q 'gap_refusal(one, top, .*, True)' "$HERE/skills/workflow-release/scripts/merge.py" || fail "merge.py's batch path does not pass True to gap_refusal, so the batch fetch would not run"
grep -q 'cut_gate(' "$HERE/skills/workflow-release/scripts/release.py" || fail "release.py does not call the cut gate"
grep -q 'GAP_QUEUE' "$HERE/skills/workflow-release/scripts/merge.py" && grep -qF 'armed=info.get("autoMergeRequest")' "$HERE/skills/workflow-release/scripts/merge.py" || fail "merge.py does not refuse a merge queue or pass the armed state to the gap gate"
fi

if sel 12; then
# 12. a failed fetch in merge.py's batch path refuses (GAP_FETCH_ERROR): the goal branch is not on a local bare origin.
mk c12; git init -q --bare "$BASE/c12.git"; g remote add origin "$BASE/c12.git"
OUT="$($PY -c 'import sys; sys.path.insert(0, sys.argv[1]); import gaps; gaps.fetch_branch(sys.argv[2], "no-such-branch")' "$(dirname "$GAPS")" "$R" 2>&1)"; CODE=$?
printf '%s\n' "$OUT" | grep -q 'GAP_FETCH_ERROR' && [ "$CODE" != 0 ] && pass "a failed batch fetch refuses" || fail "a failed batch fetch did not refuse (GAP_FETCH_ERROR): $OUT"
fi

if [ "$FAILED" = 0 ]; then echo "ALL PASS"; exit 0; fi
echo "$FAILED FAILED in cases: $FAILED_CASES"; exit 1
