# The loop opens its pull requests as its GitHub App: a workflow mints the app's token at run time from the owner's secret, no session ever holds the key, and FEAT-4 case 3 passes on the loop's own pull request.

- Slug: app-opens-prs-2
- Review: one
- Touches: skills/workflow-delivery/scripts/fit_budget.py, .github/workflows/open-pr.yml, docs/wiki/How-to-use-Delivery.md
- ETA: 770 active minutes (estimate 616m plus a 25% margin)
- Searched: GitHub's actions/create-github-app-token, adopted in design D4 of v140-test-cases-mine-5; no new search in this goal

## Done lines

Frozen. A wrong done line needs a new goal.

1. goal.py pr pushes the goal's branch and has a workflow open the pull request with an installation token minted at run time from the repository variable LOOP_APP_ID and the Actions secret LOOP_APP_KEY; the pull request's author is the app.
2. No file in the repo and no session reads, prints, stores or moves the app's private key; it exists only in the Actions secret the owner places, and the token is minted inside the workflow run.
3. Until LOOP_APP_ID and LOOP_APP_KEY are set, goal.py pr opens the pull request as it does today and prints one NOTE naming the owner's setup step; nothing fails because the app is not set up.
4. After the owner's setup, FEAT-4 case 3 passes on a pull request the loop opened, and the FEAT-2 case 2 step treats that pull request as the loop's.
5. The pull request body lists the owner's steps in order: the variables LOOP_APP_ID and LOOP_APP_LOGIN, the secret LOOP_APP_KEY, then code-owner review on main's ruleset, then removing the temporary bypass after an app-opened pull request merges with the owner's review.
6. The goal changes no GitHub setting, variable or secret, and creates no app, key or identity.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
