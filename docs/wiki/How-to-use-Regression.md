<!-- workflow-docs -->
# How to use Regression

## What it's for

Keeps every requirement and defect tied to a test that runs, and shows the results, including red proof recorded from another runner or owed to another machine, without blocking a goal.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `workflow-regression` | Skill | Keeps every requirement and defect tied to a test that runs. | Say "Run the land tests" or "What's untested?". |
| `regression.py` | Command | Adds, runs and proves the test rows. | `python3 skills/workflow-regression/scripts/regression.py run ID`. |
| `lanes_cli.py` | Command | Names the rows a change can affect. | `python3 skills/workflow-regression/scripts/lanes_cli.py affected PATH...`. |
| `.loop/regression.tsv` | API/file contract | The table of every test row. | `regression.py add` writes a row; `regression.py run` runs it. |
| regression-round | Scheduled routine | The scheduled regression round. | Its Runbook is on the [Regression](Regression) page; run the tests by hand with `regression.py run`. |

### System diagram

```text
[Command: regression.py | the repo checkout] --add writes a row--> [API/file contract: .loop/regression.tsv | the repo]
[Command: lanes_cli.py | the repo checkout] --names the rows a change can affect--> [API/file contract: .loop/regression.tsv | the repo]
[Scheduled routine: regression-round | GitHub Actions] --runs every row on schedule--> [Command: regression.py | the repo checkout]
[Skill: workflow-regression | the agent session] --add, red, run, sync--> [Command: regression.py | the repo checkout]
[Command: regression.py | the repo checkout] --files it--> (GitHub issue per failing row)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

Say these to the agent in the operation session; each feature page has the exact commands.

Keep tests visible and enforced:

```text
/workflow-regression sync
/workflow-regression red <id> --break "<a command that breaks the code>"
/workflow-regression run land
/workflow-regression workflow
```

Under `LOOP_CASES_ONLY=1` (set in `regression-pr.yml`) a pull request's shards run only the rows naming a before-merge case, found by `cases.py rows` in the workflow-docs skill beside this one; `regression.py run` refuses if that file is missing and never falls back to every row. The scheduled run on main runs every row. When `--tree` is given and no whole-tree row was selected, `regression.py run` says so in a line, `TREE: no whole-tree row among the N selected; nothing to run here`; its result and exit do not change. Three covered rows, `feat-4-c1`, `feat-4-c2` and `feat-4-c4`, run only in `owner-cases-daily.yml`; `levels.py` excuses them by console C4907, and an excuse is never a pass.

A row must be seen failing once before it counts. Known failures don't block, and each other failing row gets one issue.

| You say | What happens |
|---|---|
| "Run the land tests" | Every land test runs; each failing test gets one GitHub issue, and a test that passes again closes its issue. |
| "Add a test for DEL-1 that runs the delivery toy suite" | A test row is added and tied to that requirement. |
| "Prove the cache test can fail" | The test runs against deliberately broken code, and is marked seen failing or flagged as proving nothing. |
| "What's untested?" | Requirements with no test, draft tests and tests never seen failing are listed. |
| "List every test" | Every test, grouped by feature, with its kind, what it guards, what it checks and its last result. |
| "Write the GitHub workflow" | The GitHub Actions run is written, so the same tests run there on its schedule. |
| "Which tests does this change reach?" | The rows the change can affect are listed. Any change but one only to NO_EFFECT files such as VERSION or a goal file, a deleted file included, also reaches the root runners, on Windows as on Linux. An edit to `.loop/regression.tsv` or `.loop/regression-known.tsv` re-runs only the rows whose own line changed, plus the rows whose command or directly named script names `.loop/regression.tsv` and the rows that run tools on the repo's own files (TOP-DECISION 46, widened). A row that reads the table only through an unnamed helper isn't re-run on a table edit; the gate's full suite and the pull request's CI still run it. |
| (a test shows ENV) | Windows could not start it under low memory (exit 0xC0000142 and like codes), even on the lane's one rerun of it: it is not a failure, so rerun it when memory allows. |

**Old words and the new levels**

The level words are L0, L1 and L2. These places still take an old word; each line says where and what to type now.

| Where you still type it | Old words | New |
|---|---|---|
| `regression.py add --level` (column 2 of `.loop/regression.tsv`) | land, nightly, draft, covered | the same four words; give the level with `--test-level L0`, `L1` or `L2` (a row that is not ready is made with `--level draft --test-level L1` and readied with `level ID --ready`) |
| `regression.py run` and the Actions `target` | land, nightly | `run L1` and `run L2` (L0 too); `run land` and `run nightly` still work |
| `goal_levels` in `.loop/config.json` | land, nightly | L0, L1, L2: an old word is read as L1 (land) or L2 (nightly), with a line telling you to change it |
| `ci_levels` in `.loop/config.json` | land, nightly | unchanged: the old words |
| `.loop/regression-limits.tsv` | land, nightly | unchanged: the old words |

**Run targets**

Every place that takes a target, and what it does with it.

| Where | What it takes and does |
|---|---|
| `regression.py run` | L0, L1, L2, land, nightly or a row id; a row named like a level means the level; for a level or an old word it waits for memory (LANE_MEMORY) and takes a slot; a row id runs that one row with no wait |
| `regression.py run --ids` | a comma list of row ids: it waits for memory and takes a slot, as a lane does |
| `regression.yml` (Actions `target`) | land, nightly or L2; L0 and L1 only when the table is armed; or a row id; anything else is refused (BAD_TARGET); a covered row's id is refused (COVERED_ROW); a draft is named in a `not run: draft` line and never run; it runs on GitHub's runner, so no memory wait and no slot |
| `suite time` | only a plain `run nightly` (no --reuse, --tier or --kind) appends its time and prints SUITE_TIME; a hand `run L2` does not |
| `ci_levels` | the pull request check regression-pr.yml runs L1 when the table is armed (ci_levels no longer steers it) and land or nightly otherwise; the scheduled workflow's default levels word still follows it |
| `review.py` | the release gate runs `regression.py run nightly` when no GitHub run is named; its major gate checks a covered row through its covers on a levelled table |
| `goal lane` | `run land --reuse --tier goal` plans from goal_levels (L0 by default; L1 or L2; an old word is read as L1 or L2); GitHub's L1 run on regression-pr.yml is the cover, pinned by cover.py |

Each requirement and how it is delivered:

- REG-4: When tests run. Example, from the lanes-reuse test: given a first run on unchanged content, when a second run happens, then it reuses the first and runs no test. Also (was REG-1): Three kinds of tests. Example, from the refused-unmet test: given a criterion with no test, when a release is cut, then it is refused.

### Skill: workflow-regression
- **Say:** "Add a test for DEL-1 that runs the delivery toy suite"
- **Command:** `/workflow-regression add ID --level land --command "cmd" --goal DEL-1`

### Command: regression.py
- **Command:** `python3 skills/workflow-regression/scripts/regression.py run ID` (also `add`, `red`, `sync`)
- **Dry run:** a run without `--live` prints `WOULD` lines for the issues it would open or close.
- **Reads:** `.loop/regression.tsv`, the rows' commands and `.loop/regression-limits.tsv`.
- **Writes:** `.loop/regression-runs.tsv`; with `--live`, one GitHub issue per failing row.
- **Exit codes:** 0 when every selected row passed; nonzero when one failed.
- **Run order:** inside a time budget, selected rows run closest to the change first: rows that name a changed file, then rows whose requirement is in the diff, then the rest, shortest first. Rows past the budget are left to the full run.
- **Row limits:** every row runs under the run's row limit (300 seconds in a pull-request run). `.loop/regression-limits.tsv` lists the owner's exceptions: a number gives one row its own limit in seconds, and the word `nightly` keeps a nightly row out of the pull-request shards while the nightly run still runs it. Each entry has an approved line in `dev/toy/approved-row-changes.tsv`.
- **Approved row changes:** a changed, moved or removed row in `.loop/regression.tsv` passes the check only if `dev/toy/approved-row-changes.tsv` has a line for that row that names a record and matches the change: `row id`, `record`, `what changed`, `kind` (`changed`, `removed` or `historic`), `hash` and `from`, the hash being the first 12 hex of the sha256 of the row's exact text (the line, id and tabs included). A fresh line is needed every time the row changes; an older line for another text excuses nothing, and a moved row needs a line too. Nobody types a hash: run `python3 dev/toy/row_approval.py write <id> <record> <what changed>` (add `--removed` for a removed row; it prints the finished line), `hash <id>` prints the working row's hash, and `backfill` wrote today's lines. After main moves, merge main (never rebase) and run `write` again. Lines starting `skip:`, `setup:`, `known:`, `limit:` or `nightly:` keep three columns and are read by other tests.

### Command: lanes_cli.py
- **Command:** `python3 skills/workflow-regression/scripts/lanes_cli.py affected [--level land|nightly|all] PATH...`
- **Dry run:** none needed: it only reads.
- **Reads:** the row table and each test script's `# reads:` header.
- **Writes:** nothing.
- **Exit codes:** 0 after it prints `AFFECTED n of m rows`, with `ALWAYS`, `UNMAPPED` and `DELETED` lines where they apply.

### API/file contract: .loop/regression.tsv
- **Path:** `.loop/regression.tsv`
- **Fields:** id, level, command, goal, seen_red, description, category and link, tab separated.
- **Example:** `reg2-wording`, level `land`, a `grep` command and the goal `REG-2`.
- **Writer:** `regression.py add`, or by hand.
- **Reader:** `regression.py run`, the lane, the docs Tests tables and health.

## URLs and deployments

- Wiki: [Regression](https://github.com/jcl2018/agent-workflow-template/wiki/Regression)
- Milestone: [Regression](https://github.com/jcl2018/agent-workflow-template/milestone/7)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Automations and schedules

The land tests also run in GitHub Actions on the workflow's schedule (every 4 hours, `17 */4 * * *`) once `Write the GitHub workflow` has been merged; a failing test keeps one open issue. The job that runs the tests checks out the full history, so a test that compares a past merge can run there.

## Runbooks

### regression-round
- **Serves:** REG-4, HLT-4, REG-4, AUT-1, AUT-1.
- **Schedule:** every 4 hours (`regression_cron` in `.loop/config.json`, default `17 */4 * * *`; the scheduled run is L2, every row that has a command to run) and by hand: the Actions tab (Run workflow on `regression`, with `target` L0, L1, L2 or one row id) or `gh workflow run regression.yml`. `off` stops the schedule only.
- **Steps:** Start the `regression` workflow (`.github/workflows/regression.yml`): its "Run the rows" step runs every row of level L2 of `.loop/regression.tsv`, keeps one issue per failing row, the rows are split over sixteen parallel jobs (a matrix, each row in exactly one shard, each row given the job time that is left), and a final `summary` job merges every shard's results into one run summary, one table per feature, ending with how many shards reported and how many rows were skipped for out of job time. Each of the sixteen row jobs checks out the full history, so a row that compares a past merge on main can read it there. Runs are grouped per ref, so a branch run never waits behind a release tag run. On main a newer run waits and never cancels a running one, so one run writes issues at a time; on other branches a newer run still cancels the one it supersedes. GitHub keeps one pending run per group, so a waiting run can be replaced by a newer one, and the next schedule runs again. A local `regression.py run` is not this run: it can write records and, with `--live` only (a token in the environment writes nothing), open issues, so do not use it in place of the workflow. A row runs without the job's token, its runner files and the runner's own `REGRESSION_SHARD`, `REGRESSION_LEVELS`, `REGRESSION_TARGET` and `REGRESSION_CLEANUP`, so a row that runs the workflow's code (the `workflow-same-as-run` row) runs every row it is given. The health round that follows reads the newest suite-time artifact this workflow keeps. The written workflow also has a `matrix-smoke` job that runs `dev/toy/matrix-smoke.py --agent ci` on Linux and keeps the dated record as an artifact. A local `run --live` whose GraphQL issue list times out reads the issues over REST, 100 a page, before it gives up, and then it changes no issue. The lane names every file a row reads with forward slashes, on Windows too, and matches a changed path with either slash form.
- **Full run:** a full run executes every row of the levels the run covers, which on the schedule is every row of level L2 in `.loop/regression.tsv` (a row whose state says it is not ready is named in a `not run` line and never run, and a row proved by its covers is not run itself; a by-hand run at L0 or L1 runs fewer rows and is not a full run) against the checked-out repo with no row left out and no reuse of an earlier result, and records each real result as the row ends. It opens, updates or closes one `defect` issue per failing row, tagged with its feature only when `feature_labels` is true. A row that exits 77 is `SKIPPED`, never `PASS`, and opens no issue. A row skipped because the job ran out of time is also `SKIPPED` and files no issue of its own; at L2 it turns the run red and is named in the one issue `Regression: L2 skipped rows`, and a run with such a row is not a full run, so say so and run it again. At L2 a skip by design (a row on the skip list) counts as run and is shown apart as `# exempt`. A failing row's one issue is labelled `l2-red` and is named in the main-red goal's issue; the run never reverts anything. Working out which rows a change affects (`lanes_cli.py affected`) holds at most 32 million characters of file text at once and answers each file-and-path question once, so a large repo stays under about 200 MB (#4151). The rows that run first in a lane are the goal's new and changed rows, then failure reruns, then rows that reach a changed file, then the picks, so a base merge never leaves the goal's own rows to the scheduled suite (#531); a failing row that ends in `| grep -q` shows its own text in the lane (#3911). A failing row whose output names a missing tool (node, pnpm, npm, npx, yarn) or a POSIX-only module such as fcntl is printed `NOTRUN`, not `FAIL`; with a row that exits 77 it is counted as not runnable here, never blocks qa, which records `N pass; M not runnable here`, and files one `other-machine` to-do per goal listing them (REG-10, #4492). Any change to a file that isn't NO_EFFECT, a deletion included, also runs the root runners; a change only to NO_EFFECT files such as a release's VERSION or a goal's `.loop/goals/` file runs none, on Windows too (#4554). A row that exits 0xC0000142 or a like Windows start code is rerun once, after the other rows; one still dying is `ENV` with its exit code, never `FAIL`, and a skip never overwrites a row's last result (#4639).
- **Output:** the run summary (a header with totals and the run time, then one table per feature) and one open issue per failing row, whose body holds the row's last 40 output lines (a line saying it printed nothing when it did, never an empty block); the regression digest is the failing-test part of the health round's digest comment and email, which the health round posts after this run.
- **Never:** never run a subset, `--reuse` or `--tier` on a scheduled run; never report a row as passed that did not run; never write results by hand into `.loop/regression-runs.tsv`; never close an issue while its row fails; never push, merge or release.
- **Check:** the run summary's passed, known, failed and skipped counts add up to the number of L2 rows in `.loop/regression.tsv` (rows not ready and rows proved by their covers excluded; a row listed in `.loop/regression-known.tsv` counts as known, with its reason); each failing row has exactly one open issue; every `SKIPPED` row names its reason (cannot run here, or out of job time); the run time is real and under the time budget; a row with an entry in `.loop/regression-limits.tsv` keeps its own limit, or stays out of pull-request runs and still runs in the scheduled L2 run.


## Links

- PRD page: [Regression](Regression)
- Backlog: [Backlog: Regression](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept fast-3min@d0a4c4b38 -->

Before a push, run `python3 skills/workflow-regression/scripts/slots.py slots`: `SLOTS used/cap` counts open PRs with any check not COMPLETED. Exit 1 means full, 2 could not count; `.loop/config.json` key `check_slots` defaults to 2.
