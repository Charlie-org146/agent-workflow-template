# Task 26 (owner C905, first priority): the hourly email shows the full picture from one template file per email; every planned task, what it is, its goals and status; each goal with its task, repo, machine and worker; what blocks what

- Slug: email-templates
- Review: one
- Touches: .loop/plan.md, .loop/tasks, skills/workflow-monitoring, skills/workflow-delivery, docs/wiki, dev/toy, .loop/regression.tsv
- ETA: 1075 active minutes (estimate 857m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each email has one template file, `templates/hourly.txt` and `templates/page.txt`, and the email's layout lives only there; a toy that edits a section heading in the template sees it in the next rendered email with no code change.
2. Given a toy repo whose plan lists five tasks, two with task files and three without, then the hourly email's Tasks section lists all five in plan order with name, what-it-is, goals done of planned and status; a task with no goals shows "not started", never "not tracked". Seen red on today's hourly.py.
3. Given a task file line `- Depends on:` and `- Priority:`, then the email's Blocked by and Blocks columns, the 🔥 rank, the critical-path line and the what-blocks-what tree come from them; a toy with a two-deep chain shows both levels.
4. A goal records its task when frozen (`goal.py new --task`), and the Goals table shows it; a goal with none shows "(—)" and is listed under "no task number yet".
5. A status matched to a PR only by text search is marked ≈, one not found is marked ❓, and each kind is named in "Unknown right now"; a toy goal with a linked PR shows no mark.
6. "Today you asked for" lists the owner's asks from that day's owner records in the repo (the o-lines under .loop) only; never the console's private records file and never chat transcripts; a relayed message is not counted.
7. The email passes the private-name scan before it is sent; a toy with a refused word sends nothing and names the place, not the word.
8. The plan is in the repo as `.loop/plan.md`, written in this goal from the owner's approved v1.1.0 plan; the email reads nothing outside the repo except mail.env, and a toy with a plan only outside the repo shows its tasks as missing, never read.
9. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
