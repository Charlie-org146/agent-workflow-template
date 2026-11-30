# when anything waits on the owner, one page email reaches them within 5 minutes

- Slug: email-page
- Review: one
- Touches: not declared
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given an item waits on the owner, then one page email is sent within 5 minutes naming the goal, task, background (at most 5 lines), question, options with a recommendation, and the exact line to type and in which session; a toy shows it.
2. Given the item still waits, then a reminder goes after 2 hours, at most 3 emails for one item; an answered item sends none.
3. Every email goes only to the owner's one address and passes the private-name check before it is sent, or is held; no secret, token, home path or flow-file content is in it; a toy shows a held email.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

BOARD-4 (on spec-BOARD), verbatim from the owner-approved page (C846, r2):

- OLD: "Text is plain and reads on a phone. One email stream carries the check-ins, and I answer by reply."
- NEW: "Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply."

Choices: 1a dedicated sender account, 2a no quiet hours, 4a after task 25 and the two newsletter tasks, before the cleanup.

The owner's setup (sender account, app password, notify_email) is theirs; the goal never reads or writes the secrets or flow file.
