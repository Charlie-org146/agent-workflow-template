<!-- workflow-docs -->
# How to use Automation

## What it's for

Runs health on your always-on machine (the Mac, or a Windows PC with `local register`;.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `automation.py` | Command | Posts the digest comment each round and installs the local schedule. | `python3 skills/workflow-health/scripts/automation.py digest`. |
| `mail.py` | Command | Mails the owner the round's digest, at most once. | `python3 skills/workflow-health/scripts/mail.py send`. |
| `.loop/config.json` | API/file contract | The schedule and digest settings. | Say "Run health every 12 hours instead"; it changes `health_cron`. |

### System diagram

```text
[API/file contract: .loop/config.json | the repo] --schedule and digest settings--> [Command: automation.py | the always-on machine]
[Command: automation.py | the always-on machine] --posts the digest each round--> (GitHub issue comment)
[Command: automation.py | the always-on machine] --hands over the digest--> [Command: mail.py | the always-on machine]
[Command: mail.py | the always-on machine] --mails it at most once--> (the owner's inbox)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

Say these to the agent in the operation session; each feature page has the exact commands.

| You say | What happens |
|---|---|
| "Set up the scheduled routines" | The regression workflow is written to run every 4 hours in GitHub Actions (public repo), for you to merge; health runs every 4 hours on your Mac, never in Actions. |
| "Run health every 12 hours instead" | `health_cron` changes in `.loop/config.json` and your Mac's next round follows it; no workflow is written. |
| "Turn off the scheduled health run" | Scheduled health runs write nothing and say the routine is off; you can still start one by hand. |
| "Post the automation digest" | One comment on the pinned digest issue lists what ran, the health findings table (feature, group, rule, severity, finding, issue), the new, still-open and fixed issues per feature (Other when none), and a request per open issue. |

| "Write the scheduled regression run again" | The regression workflow is rewritten from the current config, so its schedule matches. |

Each requirement and how it is delivered:

- AUT-1: Routines run where they can run fully. Example, from the ci-summary test: given the nightly run, when it ends, then it writes a results table to the job summary.

### Command: automation.py
- **Command:** `python3 skills/workflow-health/scripts/automation.py digest [--owner L]` or `local status`
- **Dry run:** `automation.py local tick --dry-run` shows what a tick would run.
- **Reads:** the workflow files, `.loop/config.json` and the issues of the round.
- **Writes:** one comment on the pinned digest issue; `local install` writes the launch agent.
- **Exit codes:** 0 after it posts or prints; nonzero when an install is refused.

### Command: mail.py
- **Command:** `python3 skills/workflow-health/scripts/mail.py send`
- **Dry run:** none: `mail.py test` sends one fixed test mail through the configured sender.
- **Reads:** the digest comment and the sender's secrets, never printed.
- **Writes:** the digest comment's marker (`mailing`, then `mailed`).
- **Exit codes:** every outcome is one `MAIL:` line ending in a code; the codes are below.

### API/file contract: .loop/config.json
- **Path:** `.loop/config.json`
- **Fields:** `health_cron`, `digest_owner`, `digest_mail` and the `automation` list.
- **Example:** `"digest_mail": "cloudflare"` picks the Cloudflare sender.
- **Writer:** workflow-setup writes the defaults; the owner edits a value.
- **Reader:** the scheduled rounds, the digest and the mail step.

Desk-only setup (the folded AUT-9): `setup.py desk` lists every desk-only setup step once, and `desk check` ends with DESK OK when none is left.

## URLs and deployments

- Wiki: [Automation](https://github.com/Charlie-org146/agent-workflow-template/wiki/Automation)
- Milestone: [Automation](https://github.com/Charlie-org146/agent-workflow-template/milestone/10)
- Releases: https://github.com/Charlie-org146/agent-workflow-template/releases

## Automations and schedules

Regression runs every 4 hours in GitHub Actions for a public repo, or on your Mac; health runs every 4 hours on your always-on machine and never in Actions. `health_cron` in `.loop/config.json` changes the health schedule, and one digest per round is posted to the pinned digest issue. Each routine's Runbook is kept in the repo, where its one-line scheduled prompt points.

The quick-checks workflow has a step named "case machinery check" that runs `bash dev/toy/test-owner-cases.sh -m "not case"`, the machinery tests, on every pull request, merge-queue run and push to main. A step named "owner cases (before merge, every PR)" then runs `bash dev/toy/test-owner-cases.sh -m "case and not daily"`, so a red owner case blocks the merge; the FEAT-4 tests carry the daily mark and are left out. The `regression-pr.yml` workflow sets `LOOP_CASES_ONLY=1` on its shards, so a pull request runs only the regression rows that name a before-merge case. On a pull request it also has a step that runs `cases.py guard` against the base and fails, naming the case, when the loop's app login (repository variable LOOP_APP_LOGIN) added, changed or deleted a case row. These three case steps run even when an earlier quick-checks step failed, so their results always show. FEAT-4's owner cases run once a day at 08 UTC in `owner-cases-daily.yml`, read only, and the Confidence figures read its latest run on main for covered rows, with no result when that run is over 48 hours old. The regression-pr shard step reads the repository variable LOOP_APP_LOGIN, and the job `case-3-pr` in `owner-cases-daily.yml` only prints that it waits for app setup Part 2, with read-only permissions, until the app token is placed.

<!-- automation:begin -->
### Automation

Health and regression, then each `automation` entry in `.loop/config.json`; to add one, add an entry.

| Routine | What it does | State | Cadence | Runs on | Last run | Owed by you |
|---|---|---|---|---|---|---|
| [health](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Health#health-round) | Checks the repo, files findings. | on (declared) | every 4 hours | this Mac (launch agent agent-workflow-template-health-regression) | docs.py automation | confirm it is live: docs.py automation |
| [regression](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Regression#regression-round) | Runs the regression rows. | on (declared) | every 4 hours | this Mac (launch agent agent-workflow-template-health-regression) | docs.py automation | confirm it is live: docs.py automation |
| digest email | Mails the round's digest. | on (declared) | cron `with each health round` | this Mac (launch agent agent-workflow-template-health-regression) | docs.py automation | confirm it is live: docs.py automation |
<!-- automation:end -->

## Links

- PRD page: [Automation](Automation)
- Backlog: [Backlog: Automation](https://github.com/Charlie-org146/agent-workflow-template/milestones)

<!-- kept fast-3min@d0a4c4b38 -->
