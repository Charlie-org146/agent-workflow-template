# Plan: the loop opens its pull requests as its GitHub App (app-opens-prs-2)

Plan step, written before the review passes and revised after them. It builds the design in the second idea reply (recorded 18:47, after the first was cleared; no secret list anywhere) and adds no file outside the three frozen Touches. It does not change the six done lines.

Files: skills/workflow-delivery/scripts/fit_budget.py, .github/workflows/open-pr.yml, docs/wiki/How-to-use-Delivery.md
Lines: 185 estimated (open-pr.yml about 65, fit_budget.py about 85 for the name check, dispatch, poll, the create fallback and the body's owner-steps block, the how-to page about 35)
Gates: quick-checks and regression-pr, the two checks that run on a pull request; no gate is added and no GitHub setting, variable or secret changes
Classes: safety (a workflow that holds an app token and a secret reference; a third-party action pinned by sha), github (a new workflow file)

## Done lines

The six done lines are frozen. Each names the part that meets it.

1. goal.py pr pushes the branch and has a workflow open the pull request with a minted installation token from LOOP_APP_ID and LOOP_APP_KEY, authored by the app: parts 1 and 2.
2. No file and no session reads, prints, stores or moves the key: part 1 reads the secret only inside the run; part 2 never lists secrets and never reads a value.
3. Until the app is set up, goal.py pr opens the pull request as today and prints one NOTE naming the owner's setup step: part 2's fallback. It also never fails because the app is not set up, including when the late workflow run wins the race (part 2's create step).
4. After the setup, FEAT-4 case 3 passes on an app-opened pull request, and the FEAT-2 case 2 step (quick-checks.yml, already accepting LOOP_APP_LOGIN with or without "[bot]") treats it as the loop's: nothing to change in quick-checks.yml; the first app-opened pull request is the proof, checked by FEAT-4 case 3's own script row.
5. The pull request body lists the owner's steps in the done line's order: part 3 puts them on the how-to page, and part 2 appends the same steps, as one fixed block, to the text pr_body builds, so every pull request body carries them whichever route opens it.
6. The goal changes no GitHub setting, variable or secret and creates no app, key or identity: no part does.

## Parts, in build order

Part 1: `.github/workflows/open-pr.yml` (new).
- Trigger: workflow_dispatch only, inputs branch, base, title, body. Workflow permissions: contents read.
- One job, run only when vars.LOOP_APP_ID is non-empty (`if: ${{ vars.LOOP_APP_ID != '' }}`), with a first step that exits with an error unless the branch input starts with `loop/` (so a direct dispatch cannot open a pull request from any other branch).
- The job has no checkout, so the pull request step sets `GH_REPO: ${{ github.repository }}` in its env; every gh call there also passes `--repo`.
- Step 1 mints the token with actions/create-github-app-token, pinned to a full 40-hex commit sha with the version tag as a trailing comment. Inputs: app-id from vars.LOOP_APP_ID, private-key from secrets.LOOP_APP_KEY, the repository only, `permission-pull-requests: write` and `permission-contents: read` (the action's own input names, checked against the pinned version's action.yml when the sha is read). The sha is found with one read-only call on the action's public tag, peeled to its commit (an annotated tag gives a tag object first; the build follows it to the commit and checks the type is commit); if it cannot be read or peeled, the build stops, never a tag.
- Step 2 sets GH_TOKEN to the step's token, then: if `gh pr list --head <branch> --state open` finds one, print its url and stop; otherwise `gh pr create --base --head --title --body-file` (the body is written to a file from the env variable). Inputs reach the shell through env variables, never interpolated into the script text.
- No step prints the token or the key; the action masks them.

Part 2: `fit_budget.py` pr_open and pr_body.
- After the push and the existing "already open" return, a new helper runs `gh variable list --json name` (repository variables) and looks for the name LOOP_APP_ID. No secret list of any kind and no value is read (console C5211). Unreadable list, missing name, or any gh error means "not set up". The helper uses g.run without check and the returncode, stdout and json already imported.
- Set up: `gh workflow run open-pr.yml --ref <base>` with the four inputs given as `-f` fields (not `-F`, so no value is read as a file or typed); the body is cut so the whole inputs stay under about 60,000 characters, and the cut removes the earlier text and keeps the owner-steps block. If the installed gh cannot take the body this way, the build sends the inputs as JSON on stdin. Then poll `gh pr list --head <branch> --json url` about every 5 seconds for up to 120 seconds; return the url when found.
- Not set up, or nothing appeared: print one NOTE naming the owner's setup step; the wording differs when the workflow was dispatched ("the app route was tried and no pull request appeared in 120 s; check the workflow run and the secret LOOP_APP_KEY"). Then run gh pr create as today but without check=True: if it fails, run `gh pr list --head <branch> --json url` again and return that url if a pull request is now open (the late workflow won); fail only if none is found.
- pr_body gets a fixed "Owner steps for the loop's app" block (the four steps of part 3, in order, closing with "ignore once the app is set up"), appended after the existing lines. It passes through private.scan like the rest of the body.
- The push failure path and the "already open" return are unchanged.

Part 3: `docs/wiki/How-to-use-Delivery.md`.
- A bold-lead paragraph "Opening pull requests as the loop's app", after the paragraph on the pull request's own record commit and before the clock table, in that page's own style. Step zero: the app exists and is installed on this repository with pull-requests write and contents read (the goal creates none of it), and the signed-in gh can run workflows. Then the four steps in the done lines' order: the repository variables LOOP_APP_ID and LOOP_APP_LOGIN (set both; the slug without "[bot]"), the secret LOOP_APP_KEY, code-owner review on main's ruleset, then removing the temporary bypass after an app-opened pull request merges with the owner's review. A sentence under step four says to check the first app-opened pull request's author and that quick-checks started.
- The diagram line and the goal.py "Writes" line on the page say the pull request may be opened by the workflow as the app.

## Risks and build notes

- The new workflow file must be on main before it can be dispatched, so this goal's own pull request opens the old way.
- Checks on an app-opened pull request: one opened with the job's own token does not trigger them, one opened with an installation token does. The proof is the first app-opened pull request.
- With the variable set and the secret missing, each goal.py pr waits the full 120 seconds before the fallback; the NOTE says so. Nothing can see the secret, by rule.
- The body goes to the workflow as an input (about 65,535 characters in all); it is cut as above.
- Anyone with write access can dispatch the workflow from a branch of their own; the in-job `loop/` check only guards against a mistaken dispatch, not against a writer, who can edit the workflow on their own branch; only an environment restriction on the secret binds a writer. LOOP_APP_KEY stays a repository secret, as the goal and the owner's setup step read; scoping it to a GitHub environment is a later hardening item, not this goal (decided: console C5214).
- No test file is in Touches, so the pr_open fallback and poll have no test in this goal; Touches are not widened for a test: only owner cases are tests, so no non-owner test is added (decided: console C5214). Done lines 1 and 4 are shown at the after-merge step, on the first pull request the loop opens as the app after the owner's setup, where FEAT-4 case 3 passing is the evidence; no done line changes. Existing tests that compare pr_body text, if any, run in quick-checks and regression-pr on the pull request.
- Build notes from the reads (wording and order, no change of scope): the body cut finds the owner-steps block by a fixed marker line, because pr_text appends the record lines after what pr_body builds; an unreadable variable list gets its own NOTE wording ("could not read repository variables"), separate from "not set up" and from "dispatched, nothing appeared"; with the variable set and the secret missing, each goal.py pr also leaves one red workflow run besides the wait, and the NOTE says so; the build looks for existing tests that compare pr_body text before it writes the block, not at review.
- The build waits for the owner's start word.

## Tests

None added in this goal (decided: console C5214, above). Each frozen done line is checked at review by reading the three files against it, and by FEAT-4 case 3 and the FEAT-2 case 2 step after the owner's setup.
