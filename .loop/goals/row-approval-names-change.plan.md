# Plan: row-approval-names-change

Design: the idea record (.git/loop/runs/row-approval-names-change.idea.txt), done lines frozen in the goal file.

## URGENT, outside this plan

None.

## Implementation plan

Today: `unapproved()` in `dev/toy/test-tasks.py` (line ~227) lets a changed or removed row in `.loop/regression.tsv` pass when its id is the first column of any line in `dev/toy/approved-row-changes.tsv`. Any later edit of an approved row passes. The tsv has 115 lines: 93 plain row ids, and 22 prefixed lines (`skip:` 13, `setup:` 3, `known:` 3, `limit:` 2, `nightly:` 1) that other toys read (test-skip-list.py, test-move-only.py, cutgate.py messages). Those 22 name no row text and are left alone.

### 1. The line format (dev/toy/approved-row-changes.tsv)

Prefixed lines are exactly those whose first column starts with `skip:`, `setup:`, `known:`, `limit:` or `nightly:` (22 today); they keep three columns, byte for byte. Every other line is a plain row line: 92 today (115 less the header and the 22), not 93.
A plain line has six tab-separated columns: `row id`, `record`, `what changed`, `kind`, `hash`, `from`. `kind` is `changed`, `removed` or `historic`.
- `hash`: first 12 hex of sha256 of the working row's exact text (the whole tsv line, id and tabs included, no newline; bytes as read, so CR or trailing spaces change it) for `changed`; for `removed`, the same of main's last text of that row.
- `from`: the same hash of main's text of the row at the merge base, written by the tool for every new line; the check requires both. Backfilled lines carry `-` (the old text was never recorded); that is accepted and stated: such a line excuses a change only to today's exact text.
- `historic`: a superseded earlier line of a duplicated id, or a line whose id is absent from both main and the working file today (28 plain ids, per the engineering reader). Hash `-`, from `-`. The check never matches a historic line, so it excuses nothing; nothing is deleted. No digging in main history.
The header comment lists all six column names.

### 2. The check (dev/toy/test-tasks.py, `unapproved()` and callers; about 30 lines)

- `.loop/regression.tsv` ids must be unique: a duplicated id fails the check outright (so an unchanged copy cannot mask an edited one).
- For each `-` row of the diff against the merge base: if the identical text is present anywhere in the working file it is a move and is not a change. Else the working row with that id decides: present means a `changed` line with matching `hash` and (`from` equal to main's text hash or `-`); absent means a `removed` line with matching `hash`. Anything else is listed with the id, the kind and hashes wanted, and the exact `row_approval.py write ...` command to run.
- Several lines per id are allowed as history; at least one must match. An older line for another text never excuses it.
- Format check: plain lines have six columns, a known kind, a 12-hex hash (or `-` only for `historic`, or in `from`), non-empty record and reason, no embedded tabs; prefixed lines keep today's rule. A prefixed id is told apart by the exact prefix set above, never by a colon.
- test-skip-list.py, test-move-only.py and cutgate.py read only prefixed lines or the file name; a toy case feeds test-skip-list.py's problem functions a six-column plain line plus prefixed lines, so this is a stated guarantee, not an accident of its `len == 3` filter.

### 3. The tool command (no hand-typed hash)

`dev/toy/row_approval.py` (new, about 80 lines). It rejects tabs and newlines in its arguments and always prints the finished line.
- `hash <id>` prints the hash of the working row.
- `write <id> <record> <what changed> [--removed]` appends the full line: `hash` from the working file, `from` and `removed` text from `git show <merge base>:.loop/regression.tsv`; if the id is not on main for `--removed` it fails with a clear message.
- `backfill` rewrites the 92 plain lines in the same commit, hashing main's file (`git show origin/main:.loop/regression.tsv`), never the working tree, so a row this branch changes (task-first-3) is not hidden. A line whose id is present on main and in the working file gets `changed`, main's text hash, `from` `-`; present on main but absent from the working file gets `removed`. A line whose id is absent from main and the working file gets `historic`. Four ids have two plain lines (tasks-rows-only-added, rows-pr-full, pr-body-by-file, settings-reference): the later line takes the hash and the earlier becomes `historic`. It prints every id it handled, per kind, for the reviewer, and changes no record or reason text. An id absent from main but present in the working file (a row this branch adds or re-keys) makes it stop and print the id. C859: no row turns red because the tool writes today's lines in this commit; no old line is exempted from the hash rule.

### 4. Toys (dev/toy/test-row-approval.py new, about 150 lines; each seen failing first on today's code, staged against the old `unapproved` signature before it changes)

- A stale line (right id, old hash) refuses an edited row; today's code passes it.
- A row edited again after approval is refused; a row matching its hash and from passes.
- A removed row with only a `changed` line, or only an old `added:` style line like task-first-3's, is refused (done line 2); with a `removed` line and the right hash it passes. A removed row re-added with identical text needs no line; removed twice, the old line does not excuse the second.
- A pure move needs no line. A duplicated id in the working file fails. A malformed hash, a missing kind, a tab in a field, or a three-column plain line fails the format check.
- Backfill on a fixture: hashes main's file not the working tree; marks absent ids `historic`; picks the later of two lines; leaves prefixed lines byte for byte; never changes record or reason text.
- The real file: for each id with a plain line, the newest line's hash equals main's current row when the row is on main (no current row turns red); older lines are not tested.
- The old negative controls in test-tasks.py stay (new signature).

### 5. Regression rows and C858's line

- `.loop/regression.tsv`: one `land` row for the new toy per done line, keyed `row-approval-names-change:1` to `:3`, committed first then seen red by a break command (a stubbed check that accepts any id).
- C858 (done line 4): the `task-first-3` row is replaced by the tightened command from the goal's Notes: it keeps both greps and adds a third, as the Notes line states. That row change gets its own approved line in the new format from the tool, hash included.
- The package and suite line (done line 5): `ship.py`-style package check and the full suite run once at the end of the build, named in full.

### 6. Docs

`docs/wiki/How-to-use-Regression.md`: the line format, the kinds, the tool commands, and the rule that a changed row needs a fresh line. No owner-reviewed page changes.

## Build rules (named)

1. Delete nothing: no line, row or file is removed.
2. Only tighten: any change that lets a row pass that failed before is a stop-and-report to operation-mac.
3. The 22 prefixed lines stay byte for byte.
4. Hashes come from the tool, never typed.
5. Red first for every toy; name the exact command in every PASS.
6. No `--force`, no history rewrite, push only through the tools.

Files: dev/toy/approved-row-changes.tsv
Files: dev/toy/test-tasks.py
Files: dev/toy/row_approval.py
Files: dev/toy/test-row-approval.py
Files: .loop/regression.tsv
Files: docs/wiki/How-to-use-Regression.md
Lines: 320
Gates: none
Classes: none

## Before pr (operation-mac, picture-spec-3 lesson)

goal.py needs one plan-review READ marked full over the whole diff plus the plan before pr; re-record with `flow.py row-approval-names-change plan --again` then.
