# Design notes: hourly-email-live-sources (goal notes, not done lines)

Size: medium. Owner approval: template o380. Hold the hourly email: this goal changes no sending.

## Cause
At 63269c7f0, `email_model.build` reads the check-in text and the local run records (134 stale "running" of 442), and `plan_view` reads `.loop/tasks`. A section therefore shows whatever the last check-in said, and a goal whose record never closed shows as running.

## The owner's open-items source
The console's file, one item per line: `N. {repo} {release} · {task} · {goal}: … Type in {session}: …`. It lives on the Mac. Its path is configurable (a config key, never a literal in code or in a done line). A missing or unreadable file is reported under NEEDS YOU by name (done line 5).

## Size note
`email_model.py` is 19,766 bytes against the 20,000 cap: the new source readers go in a new file, not in it.
