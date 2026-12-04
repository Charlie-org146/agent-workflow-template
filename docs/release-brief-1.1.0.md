# v1.1.0 brief (minor, revision 5)

- What it's about: v1.1.0 is what is on main at the cut. It ships the spec approved on 2026-11-24 as far as it is built, and the 16 tasks of revision 4 as far as they landed. On main's list of 197 requirements, 2 are built and 114 are credited through older requirements (read 2026-12-03 19:25); the rest are listed in the gap list, and I place each one.
- Changed from revision 4: revision 4 made v1.1.0 the whole spec, done when every requirement's tests pass and it is tagged through the cut workflow (RLS-4). That is replaced on my words of 2026-12-03 ("let's start the template work for the 1.1", with the version plan of that evening): what isn't built moves to a later minor or is dropped, by my choice line by line, and the cut is made by hand, because the cut workflow is v1.3.0's work.

## Tasks

The 16 tasks of revision 4 stay as written. Each counts as far as it landed on main; what is unbuilt in it is in the gap list.

## Before the cut

1. Main's full test set is green on the cut commit, with no known-red entry a branch added (RLS-5). Read 2026-12-03 from the scheduled run on 6e48535ec, three tests fail today and each gets a fix: the Health page has no runbook line for the health-round routine; cut-complete hangs until its time limit (issue 6045); lanes-trace-nightly fails its nightly and pull-request lanes (issue 6042).
2. The wiki publish fix is merged, on GitHub's checks.
3. The gap list: every unbuilt requirement and the six unbuilt spec parts, each placed by me in a later minor or dropped (Delivered as written, before the cut).
4. The deliver-first issue is settled (RLS-5).

- Not in it: the production branch and the cut workflow (v1.3.0), Codex workers (v1.4.0, on Codex cloud), and everything the gap list moves.
- After it, in my order: v1.1.1 fixes only; v1.2.0 Delivered as written in code; v1.3.0 releases in code; v1.4.0 Codex cloud; then safety gates, How we build, and the console in the package; v2.0.0 the clean-up.
- Done when: the four lines above hold, I type the cut word, and v1.1.0 is tagged with its GitHub Release by hand, listing every task with its merged pull requests.

Revision 5, approved by the owner on 2026-12-03.
