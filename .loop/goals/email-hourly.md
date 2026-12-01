# every hour, one email shows the owner the whole picture

- Slug: email-hourly
- Review: one
- Touches: not declared
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given the hour turns, then one email lists every planned release, task and goal with progress and ETA, what slipped and what waits on the owner, in the board's order and readable on a phone; a toy shows the layout.
2. Given nothing changed, then the hour's email says so in one line.
3. A missed or failed send is recorded and retried once, never blocks a goal, and the same address and private-name rules as goal A apply.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

BOARD-4 (on spec-BOARD), verbatim from the owner-approved page (C846, r2):

- OLD: "Text is plain and reads on a phone. One email stream carries the check-ins, and I answer by reply."
- NEW: "Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply."

Choices: 1a dedicated sender account, 2a no quiet hours, 4a after task 25 and the two newsletter tasks, before the cleanup.

The owner's setup (sender account, app password, notify_email) is theirs; the goal never reads or writes the secrets or flow file.

Progress includes a 'Merged' section: every pull request merged today and since the last email, newest first, each with its PR, goal and task (C860). Line 1's layout toy shows this section.
