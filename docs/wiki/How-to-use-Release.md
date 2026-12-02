<!-- workflow-docs -->
# How to use Release

## What it's for

A major version (a milestone) ships only through a hard gate: every milestone issue closed, the full regression suite green, health green, every requirement Reviewed by you and no stale page. After the release candidate is cut only gate fixes enter, and promotion leaves a tag, a snapshot branch and a state report you can revert to (owner records o144 and o145).

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `review.py gate` | Command | Runs the five gate checks on a release candidate and prints `GATE PASS` or one `GATE REFUSED` line per failure, naming the issue, row, requirement or page. | `python3 skills/workflow-release/scripts/review.py gate v2`. |
| `review.py promote` | Command | Promotes a major: gate, tag `vX.0.0`, branch `release/vX`, main moved, state report published and mailed. The mail passes the same private-name scan as the page and hourly mail (same limits: a name split across lines or encoded is not caught) and goes only to mail.env's DIGEST_TO; a report the scan refuses, or cannot scan (no usable names list), is held and not mailed, and `promote` prints one `EMAIL held` line, but the release notes were already published from the same text. | `python3 skills/workflow-release/scripts/review.py promote v2 --owner-record ID`. |
| `review.py revert` | Command | Opens a pull request that puts main back on the `release/vX` snapshot. | `python3 skills/workflow-release/scripts/review.py revert v2`. |
| `promote.py gate` | Command | The promotion gate: production moves only to a main commit with a green full run, a green quick-checks run and a green local skips run, or one `REFUSED (PROMOTE_...)` line names why. | `python3 skills/workflow-release/scripts/promote.py gate SHA --skips-result "RESULT ... @ SHA"`. |
| `promote_settings.py health` | Command | Prints the exact branch protection and ruleset settings and names every one that is missing. | `python3 skills/workflow-release/scripts/promote_settings.py health`. |
| `release-waivers.tsv` | API/file contract | The owner's waivers for the gate, kept in the git folder outside the repo. | The operation session adds a line after you name the issue or row in your own words. |

### System diagram

```text
[Command: review.py gate | the operation session] --GATE PASS, or one GATE REFUSED line per failure--> (the owner)
[API/file contract: release-waivers.tsv | the git folder outside the repo] --the owner's waivers--> [Command: review.py gate | the operation session]
[Command: review.py gate | the operation session] --every check passes--> [Command: review.py promote | the operation session] --tag, release branch, main moved--> (GitHub)
[Command: review.py promote | the operation session] --state report--> (the owner's mail)
[Command: review.py revert | the operation session] --a pull request putting main back on the release branch--> (GitHub)
[Command: promote.py gate | the promote workflow on GitHub] --PROMOTE_OK, or one REFUSED (PROMOTE_...) line--> (the owner)
[Command: promote_settings.py health | the owner's machine] --one MISSING line per missing setting--> (the owner)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

Say these to the agent in the operation session; each feature page has the exact commands.

Release the work, or leave it unreleased for now:

```text
/workflow-release cut <slug>
/workflow-release leave <slug>
```

Every goal has a `Verify by hand` section: steps you can follow to see the change work, each with what to expect. `cut`
refuses without one, and refuses if a wiki page is stale or a requirement's regression row is missing or failing. It then
creates a draft GitHub release that carries those steps and the docs that changed, for you to publish. After a cut, the
agent publishes the wiki. No release is published without you. Nothing merges without you, unless the repo turns on
`auto_merge`, as this one does.

| You say | What happens |
|---|---|
| "Can v2 ship?" | The gate runs on the release candidate and lists every reason it would refuse, or prints `GATE PASS v2.0`. |
| "Move issue 7 to v2.1" | After your words are recorded, a `moved` waiver names the issue, and promotion moves it to the later milestone. |
| "Waive row stale-found, issue 9" | A `red` waiver names the row and its issue; the gate stops refusing that row. |
| "Promote v2" | If your words name `v2.0.0` and every check passes, it tags `v2.0.0`, keeps `release/v2`, moves main and mails the state report. |
| "Merge these goals together" | With `merge_batch` on (it is off by default), `merge.py g1 g2 [g3] --batch` puts up to 3 green goals on one draft pull request of their combined head and a GO on that head's green CI merges it with one release; a safety-class, major or conflicting goal goes alone, and a red batch dissolves to single merges. |
| "Go back to v2" | A pull request puts main's tree back on `release/v2`; you merge it. |

A commit that moves only stamp files carries the pass already recorded for the tested tree, so it needs no fresh CI run. The stamp files are `VERSION` (or the repo's version file), `CHANGELOG.md`, `.loop/regression-runs.tsv` and `.loop/regression-issues.tsv`. Two commits count as equal modulo stamps only when the diff between them adds or edits regular files at those paths: any other path, a symlink, a rename or a delete breaks the match. `merge.py` and the release head use that one compare (`tems` in `autorelease.py`), and `operate.py wiki-only` uses it too, so the record commit `goal.py pr` adds, a release bump and a wiki re-stamp keep the lane's pass.

With merge_queue on, the release is made in CI on push to main, not by merge.py. The adopted tool is `gh release create --generate-notes` in `release.yml` ([gh release create](https://cli.github.com/manual/gh_release_create)), so a merge adds no commit and no pull request. The part is the merged pull request's label `release:minor` or `release:major`, and patch when it has neither, as release-drafter does. The git tag is the version: `VERSION` and `CHANGELOG.md` are no longer written by each merge, the notes are the GitHub release's, and the release builds the package with the tag stamped into `VERSION` and attaches it. `update.py` reads that attached package first and falls back to the source archive.

Each requirement and how it is delivered:


### Command: review.py gate
- **Command:** `python3 skills/workflow-release/scripts/review.py gate vX [--ref REF] [--no-suite] [--suite-from RUN]`
- **Dry run:** the gate only reads, except that it saves its refusals to the git folder for the freeze; `--no-suite` skips the suite and health; `--suite-from RUN` reads the suite from that GitHub Actions run of the regression workflow instead of running it, and refuses "suite run does not cover the candidate" unless the run is on the candidate's commit, completed, fully reported with nothing UNRUN and logging every land or nightly row.
- **Reads:** the milestone's issues (gh), the run's logs when `--suite-from` is given (gh), a throwaway checkout of REF (default: the newest `vX.0.0-rc.N` tag, else `origin/staging`, else the base), the waivers and the owner-words records.
- **Writes:** `loop/gate/vX.json` in the git folder, with the run id as `suite_run` when `--suite-from` was given.
- **Exit codes:** 0 on `GATE PASS`; 1 with one `GATE REFUSED vX.0 (check): subject` line per failure.

### Command: review.py promote
- **Command:** `python3 skills/workflow-release/scripts/review.py promote vX --owner-record ID [--ref REF] [--suite-from RUN]`
- **Dry run:** none; a refused gate or owner record changes nothing.
- **Reads:** the same as the gate, and the owner-words record, which must name `vX.0.0`.
- **Writes:** tag `vX.0.0`, branch `release/vX`, main (fast-forward only), a GitHub release carrying the state report, and the report file `loop/gate/vX.0.0.md`; it mails the report when the machine's mail.env is set up.
- **Exit codes:** 0 when promoted (an `EMAIL not sent` line says the mail did not go); 1 on a gate refusal; nonzero with `OWNER_RECORD`, `REVIEW_ROLE` or `PROMOTE_PUSH`.

### Command: review.py revert
- **Command:** `python3 skills/workflow-release/scripts/review.py revert vX`
- **Dry run:** none.
- **Reads:** branch `release/vX` and the base.
- **Writes:** a branch `revert/vX-STAMP` and a pull request to the base; never the base itself.
- **Exit codes:** 0 with `REVERT PR`; nonzero when `release/vX` does not exist or the caller is a worker.

### Command: promote.py gate
- **Command:** `python3 skills/workflow-release/scripts/promote.py gate SHA --skips-result "RESULT <counts> @ SHA" [--run ID] [--repo O/R]`
- **Dry run:** the gate only reads (gh run list, git); promote.yml (dispatched with `sha`, `skips_result`, `milestone`) runs it and then fast-forwards production.
- **Reads:** the newest push run on main of regression.yml and of quick-checks.yml for exactly SHA, origin/main and origin/production.
- **Writes:** nothing; promote.yml pushes production (never forced) and the annotated tag `promote-<sha12>` (the commit, the run, the skips RESULT line); `promote.py log` lists them, `promote.py due` says when 5 goals are not on production, `promote.py bootstrap` cuts production (the owner's step).
- **Exit codes:** 0 with `PROMOTE_OK`; 2 with one `REFUSED (PROMOTE_RED|PROMOTE_PENDING|PROMOTE_MISSING|PROMOTE_SKIPS_RED|PROMOTE_SKIPS_MISSING|PROMOTE_NOT_MAIN|PROMOTE_SHA_MISMATCH)` line naming the commit and the fix.

### Command: promote_settings.py health
- **Command:** `python3 skills/workflow-release/scripts/promote_settings.py settings|health|pin`
- **Dry run:** all three only read; `health` reads the rulesets and the production environment by gh.
- **Reads:** the repository's rulesets, the `production` environment, .github/workflows.
- **Writes:** nothing; the settings are the owner's step.
- **Exit codes:** 0 when every setting is in place; 1 with one `MISSING name: setting` line per missing setting.

### API/file contract: release-waivers.tsv
- **Path:** `loop/release-waivers.tsv` in the git folder (outside the repo).
- **Fields:** `kind`, `subject`, `detail`, `owner record`: `moved`, `#7`, `v2.1`, `o12` or `red`, `row-id`, `#9`, `o13`.
- **Example:** `red	stale-found	#9	o13`
- **Writer:** the operation session, only after the owner's words naming the subject are recorded.
- **Reader:** `review.py gate` and `promote`; a line whose record is missing or does not name the subject waives nothing.

## URLs and deployments

- Wiki: [Release](https://github.com/jcl2018/agent-workflow-template/wiki/Release)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Links

- PRD page: [Release](Release)
- Backlog: [Backlog: Release](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept known-red-docs-release2@20a7ff2d -->
