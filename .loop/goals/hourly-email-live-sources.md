# The hourly email builds each section from its one live source, never from the check-in text or stale run records

- Slug: hourly-email-live-sources
- Review: one
- Touches: skills/workflow-monitoring/scripts/email_model.py
- ETA: 305 active minutes (estimate 244m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each section names its one source in code and in the docs: NEEDS YOU: the owner's open items; TASKS: the task table; GOALS: running goals from every machine's live records, with machine, worker, step and ETA; MERGED TODAY: merged pull requests; WHAT BLOCKS WHAT: the task table's links. No section reads the check-in text.
2. A goal whose pull request is merged or closed, or whose record is paused, stopped or older than its ETA by a set limit, is never listed as running. It is listed once under its real state, or left out.
3. A goal running on another machine appears with that machine and worker.
4. Given the same sources, the email body is byte-identical. A fixture toy pins the full plain-text body for a fixed state: seen red on 63269c7f0's code, green after.
5. A section whose source can't be read says so by name. It never falls back to stale data.
6. The private-name scan and hold are unchanged.
7. The docs and test checks pass, and no test is loosened.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
