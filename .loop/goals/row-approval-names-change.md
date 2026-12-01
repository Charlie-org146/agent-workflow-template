# an approved-row line excuses only the change it was written for

- Slug: row-approval-names-change
- Review: one
- Touches: dev/toy/row_approval.py, dev/toy/test-row-approval.py, dev/toy/test-tasks.py, dev/toy/approved-row-changes.tsv, .loop/regression.tsv, .loop/regression-relevel.tsv, docs/wiki/How-to-use-Regression.md
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a regression row whose command or criterion changes against main, then the check passes only if approved-row-changes.tsv has a line for that row that names a record AND matches the change (a short hash of the row's new text, written by a tool command); an older line for the same row no longer excuses it. A toy shows a stale line refused, red first on today's code.
2. Given a removed row, then a line must name the removal and its record; a toy shows a removal with only an "added" line refused.
3. Every existing line keeps passing for the rows as they stand on main (no current row turns red), and the tool command that writes a line prints the hash; nobody types it by hand.
4. C858's task-first-3 line lands here.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

C859's condition, verbatim: "'no current row turns red' must hold by the tool writing hash lines for today's rows in the same commit, never by exempting old lines from the hash rule".

C858's line: task-first-3<TAB>C858<TAB>tightened after the fact: the command keeps both greps and adds a third

Order: after the email goals and task 25.

## PR notes

An approved-row line now excuses only the change it was written for. dev/toy/approved-row-changes.tsv plain lines have six columns (row id, record, what changed, kind changed/removed/historic, hash, from); the hash is the first 12 hex of the sha256 of the row's exact bytes, taken from git bytes split on newline. A changed, moved or removed row in .loop/regression.tsv passes only if a line's hash and from match its text; an older line for another text, a historic line, a duplicated id, a three-column plain line and a removal with only a changed line are each refused. The new tool dev/toy/row_approval.py writes every line and prints it (`write`, `hash`, `backfill`); nobody types a hash. The check in dev/toy/test-tasks.py calls it (19,839 bytes, under the 20 KB cap).

C859: today's rows keep passing through tool-written hash lines in the same commit, never by exempting old lines: `backfill` rewrote the 92 plain lines from origin/main's file (59 changed, 33 historic, 0 removed); the 22 prefixed lines (skip:, setup:, known:, limit:, nightly:) and every record and reason are byte for byte as before. C858: the task-first-3 row already holds the tightened three-grep command on main, so the row is NOT edited; the tool's `write` added C858's line (hash and from both 731bfe35caa5).

Other goals: a three-column plain line written before this merges is refused with "merge main (never rebase) and run: python3 dev/toy/row_approval.py write <id> <record> <what changed>". After main moves, merge main (never rebase) and run `write` again.

Plan record: the build rules in the plan record supersede two stale lines of the plan file ("a pure move needs no line" and "replace the task-first-3 row"): BR-NO-MOVE-EXCUSE (a moved, byte-identical row with no line fails, as today; the owner approved this goal as "only tightens") and BR-TASK-FIRST-3. Reads: plan reads round 1 at plan sha f4e709fc (CEO and eng fix needed, design and red-team pass; the findings are the named build rules) and the full-diff read a904533618fa30f69 at head 0f12194a3 (pass). Stated limit: `from -` is accepted for a line above the backfill marker (position, not a fixed list); a hand-added `from -` line above the marker would still need the row's exact current hash, so it excuses no more than a typed hash and is stricter than today's any-edit excuse.

Red first: the three new rows (row-approval-stale-line, row-approval-removed-line, row-approval-no-hand-hash) were seen red with a stubbed check that accepts every change; that run changed only field 5 (the red date) of those rows. The `regression.py add` tool also wrote three lines in .loop/regression-relevel.tsv. Touches (run state): the seven files the build changed. dev/toy/test-move-only.py has one failing check ("regression imports every moved name back from regression_rows") that fails the same on a clean checkout of main's head; it is not from this change.

Merge of main 5e1ce338b: in .loop/regression-runs.tsv main's run stamps were kept, a deviation from "both sides", because the table holds one row per id (keeping both would duplicate ids).
