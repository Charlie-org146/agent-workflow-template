# every hourly run leaves one line saying what happened, with no names

- Slug: hourly-outcome-log
- Review: one
- Touches: skills/workflow-monitoring, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 550 active minutes (estimate 439m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each hourly run appends exactly one line to the tick log: the time, the outcome (sent, held, quiet or failed), and a short reason code (for example HELD_PRIVATE_NAME, QUIET_NO_CHANGE, SEND_ERROR_<kind>). It never includes a name, an address, a subject line, message text or a path.
2. The line is written by hourly.py or a small helper module. page.py doesn't grow (it's near its 20 KB cap).
3. A toy shows each of the four outcomes leaves its line, red first on today's code. Another toy shows a planted fake name never appears in the line.
4. Nothing else changes: the email's content, timing, recipient and hold rules are untouched.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
