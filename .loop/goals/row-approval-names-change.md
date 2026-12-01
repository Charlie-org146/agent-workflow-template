# an approved-row line excuses only the change it was written for

- Slug: row-approval-names-change
- Review: one
- Touches: not declared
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
