# The Health runbook names the mail settings file by its schedule-home form, not a home-folder path, so the wiki hold (C2743) can lift

- Slug: v110-wiki-mail-path-cleanup
- Review: one
- Touches: dev/toy/fixtures/Health.md, docs/wiki/How-to-use-Health.md, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv
- ETA: 425 active minutes (estimate 339m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given dev/toy/fixtures/Health.md and docs/wiki/How-to-use-Health.md at the fix head, when each is searched for `~/.workflow-loop`, then neither has a match; in each, the Output field names the file as `<schedule home>/mail.env` (`LOOP_SCHEDULE_HOME`), and every other byte of both files is as at main.
2. The guide's runbook block stays a byte copy of the fixture's (health-2 done line 2): row health-round-runbook-guide passes at the fix head unchanged.
3. New land row runbook-no-home-path, category defect, link: the issue this goal opens: given the two files, when the row greps them for `~/.workflow-loop`, then it fails if any line matches and prints the file and line number only. It is seen red on GitHub at a head that has the row and not the fix (C2296), recorded with `regression.py red <id> --off-platform --runner linux-ci --commit <red sha>`.
4. GitHub's checks pass at the fix head; no other test or row changes. After merge, main's first regression.yml push run is green for the new row. The C2743 hold lifts only on the owner's tap, given after this goal merges and that run is green (C2819); nothing lifts it by itself.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
