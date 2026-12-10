# Plan: the loop opens its pull requests as its GitHub App (app-opens-prs-2)

Plan step, written before any review pass. It builds the design in the second idea reply (recorded 18:47, after the first was cleared; no secret list anywhere) and adds no file outside the three frozen Touches. It does not change the six done lines.

Files: skills/workflow-delivery/scripts/fit_budget.py, .github/workflows/open-pr.yml, docs/wiki/How-to-use-Delivery.md
Lines: 165 estimated (open-pr.yml about 55, fit_budget.py about 75 for the name check, dispatch, poll and the body's owner-steps block, the how-to page about 35)
Gates: quick-checks and regression-pr, the two checks that run on a pull request; no gate is added and no GitHub setting, variable or secret changes
Classes: safety (a workflow that holds an app token and a secret reference; a third-party action pinned by sha), github (a new workflow file)

## Done lines

The six done lines are frozen. Each names the part that meets it.

1. goal.py pr pushes the branch and has a workflow open the pull request with a minted installation token from LOOP_APP_ID and LOOP_APP_KEY, authored by the app: parts 1 and 2.
2. No file and no session reads, prints, stores or moves the key: part 1 reads the secret only inside the run; part 2 never lists secrets and never reads a value.
3. Until the app is set up, goal.py pr opens the pull request as today and prints one NOTE naming the owner's setup step: part 2's fallback.
4. After the setup, FEAT-4 case 3 passes on an app-opened pull request, and the FEAT-2 case 2 step (quick-checks.yml, already accepting LOOP_APP_LOGIN with or without "[bot]") treats it as the loop's: nothing to change in quick-checks.yml; the first app-opened pull request is the proof.
5. The pull request body lists the owner's steps in the done line's order: part 3 puts them on the how-to page, and part 2 appends the same steps, as one fixed block, to the text pr_body builds, so every pull request body carries them whichever route opens it.
6. The goal changes no GitHub setting, variable or secret and creates no app, key or identity: no part does.

## Parts, in build order

Part 1: `.github/workflows/open-pr.yml` (new).
- Trigger: workflow_dispatch only, inputs branch, base, title, body. Workflow permissions: contents read.
- One job, run only when vars.LOOP_APP_ID is non-empty (`if: ${{ vars.LOOP_APP_ID != '' }}`).
- Step 1 mints the token with actions/create-github-app-token, pinned to a full 40-hex commit sha with the version tag as a trailing comment; inputs app-id from vars.LOOP_APP_ID and private-key from secrets.LOOP_APP_KEY, owner and repositories limited to this repository, permissions pull-requests write and contents read. The sha is read at build time from the action's public tag with one read-only call; if it cannot be read, the build stops (never a tag).
- Step 2 sets GH_TOKEN to the step's token, then: if `gh pr list --head <branch> --state open` finds one, print its url and stop; otherwise `gh pr create --base --head --title --body`. Inputs reach the shell through env variables, never interpolated into the script text.
- No step prints the token or the key; the action masks them.

Part 2: `fit_budget.py` pr_open.
- After the push and the existing "already open" return, call a new helper that runs `gh variable list --json name` and looks for the name LOOP_APP_ID. No secret list of any kind and no value is read (console C5211). Unreadable list, missing name, or any gh error means "not set up".
- Set up: `gh workflow run open-pr.yml --ref <base>` with the four inputs (body from a file, cut at 60,000 characters with a pointer line if longer), then poll `gh pr list --head <branch> --json url` about every 5 seconds for up to 120 seconds; return the url when found.
- Not set up, or nothing appears in time (including a variable set with the secret missing, where the mint step fails): print one NOTE naming the owner's setup step (the how-to page's steps), then run gh pr create exactly as today. If the workflow had started, its late run finds the open pull request and stops, so there is no second pull request.
- pr_body gets a fixed "Owner steps for the loop's app" block (the four steps of part 3, in order), appended after the existing lines, before pr_open sends the body either way.
- Nothing fails because the app is not set up; the push failure path is unchanged.

Part 3: `docs/wiki/How-to-use-Delivery.md`.
- A short section "Opening pull requests as the loop's app", placed after the paragraph on the pull request's own record commit and before the clock table, with the owner's steps in the done line's order: the variables LOOP_APP_ID and LOOP_APP_LOGIN, the secret LOOP_APP_KEY, code-owner review on main's ruleset, then removing the temporary bypass after an app-opened pull request merges with the owner's review. It names what the NOTE means and that the first pull request after this one merges is the first the app can open (the workflow must be on main to be dispatched).

## Risks and build notes

- The new workflow file must be on main before it can be dispatched, so this goal's own pull request opens the old way.
- Whether checks trigger on an app-opened pull request: GitHub does not run workflows for events made with the job's own token, but does for an installation token. The proof is the first app-opened pull request showing quick-checks started; the owner's steps say to look.
- LOOP_APP_LOGIN: GitHub shows an app's author as its slug plus "[bot]"; quick-checks already accepts both forms; the how-to page tells the owner to type the slug without it.
- No test file is in Touches, so the pr_open fallback and the poll have no unit test in this goal. Widening Touches is the operation's call; the plan does not widen it. The proof for the fallback is the unchanged path (a repo with no variable behaves as today).
- gh workflow run needs the signed-in gh to have actions write; if not, the dispatch fails and the fallback runs.
- The build waits for the owner's start word.

## Tests

None added in this goal (see the risk above). Each frozen done line is checked at review by reading the three files against it, and by FEAT-4 case 3 and the FEAT-2 case 2 step after the owner's setup.
