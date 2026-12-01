# Plan: retire-safe

Files: skills/workflow-delivery/scripts/dlf.py, skills/workflow-delivery/scripts/safety_scan.py, skills/workflow-delivery/scripts/start_answer.py, skills/workflow-delivery/scripts/outcomes.py, docs/wiki/spec-SAFE.md, skills/workflow-docs/scripts/spec_data.tsv, dev/toy/test-dlf-stops.py, dev/toy/test-dlf-wire.py, dev/toy/test-one-review-decide.py, dev/toy/test-one-review-start.py, dev/toy/test-one-review-findings.py, dev/toy/test-task-first-3.py, dev/toy/test-full-auto-all.py, dev/toy/test-r22-judge.py, dev/toy/test-task-start.py, dev/toy/test-retire-safe.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: about 300
Gates: none
Classes: none

## Claims checked against the code (read-only)

- The class list is `dlf.SAFETY` (dlf.py:148), seven names; `WORDS` and `PATHS` key off it, by name and by index (`SAFETY[3]` private data, `SAFETY[6]` tests loosened in `classify`/`settle`).
- `safety_scan.py` unpacks all seven (`DELETE, MONEY, SECURITY, PRIVATE, STEWARD, PROMISE, TESTS = dlf.SAFETY`), so it moves with dlf.py.
- `start_answer.py:41` and `outcomes.py:105,326` only validate a class against `dlf.SAFETY`; they change only if their text names a dropped class.
- The private-name scan, hooks and rulesets (SCAN, GUARD, ACCS) are separate files and are not edited. The SECRET-in-diff path in `dlf.classify` belongs to the dropped private-data class; the private-name scan stays the guard (done line 4).
- Out: workflow-monitoring mailbox.py, schedule_load.py, auto.py keep their stricter lists; the PR notes name them as a known follow-up.
- No file is deleted.

## Build steps

1. Toy first, `dev/toy/test-retire-safe.py` (`# windows: ok`): a security-settings item no longer stops a start; a money item still does; a deleting-what-cannot-be-restored item still does; a loosened test still opens a finding; a private name is still refused by the scan. Seen red on today's code, then green.
2. dlf.py: SAFETY keeps three names (deleting, money, tests loosened or deleted); WORDS and PATHS drop the four that leave; index uses become name constants.
3. safety_scan.py: stop adding items, findings or closes for the four dropped classes; money, deletes and loosened tests unchanged.
4. spec-SAFE.md: SAFE-1 text exactly as start item 1 gives it; SAFE-2 and SAFE-3 narrowed to that list; hash row in spec_data.tsv.
5. Existing toys that name the dropped classes change only where they assert those classes; each changed assertion is listed for the console's rule-7 record and left uncommitted until it comes.
6. Regression rows that check only the dropped classes are retired or rewritten through regression.py, red first, each named in the PR; rows for the kept three stay unchanged.
7. The package and suite line.

## Test per done line

1: spec-SAFE and its hash row. 2: the new toy. 3: the rows plus the toy's three cases. 4: the private-name toy case. 5: start order. 6: package and suite.

## What could break

- Index uses of `SAFETY[n]` after the tuple shrinks (read each by name).
- Toys with counts of class waits (`full-auto-safety-waits` expects 25).
- Goals already holding a dropped class in a record.

## Out of scope

mailbox.py, schedule_load.py, auto.py; SCAN, GUARD, ACCS; any delete.

PENDING: none
