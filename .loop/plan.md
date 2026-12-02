# Draft, for the owner's approval: the v1.1.0 plan, r3 (the trim and the middle-path release gate)

Written by operation-top on 2026-12-01 for C972 ("the trimmed plan … the middle path … add it as a requirement first"). It builds on plan r2 (approved C910, sha 5f9ca8219a06) and on the release-gate count (owner-console/v110-release-gate-count-2026-12-01.md, sha e40f4998dea2). Nothing is frozen or started. **This plan waits for your approval of RLS-5's new wording**, which the console is drafting because spec-RLS is at its 5-functional cap. None of the three gate goals is frozen or built before that.

## What changes from r2
### Trimmed from v1.1.0 (moved to v1.2.0, each named on the v1.2.0 milestone)
- Task 21: paused-status, 2e and ruled-test-close (o359).
- Task 25: template-pictures (item 306) and picture-levels (the downstream repo).
- Principle 6: the least-access (ACCS), guards (GUARD) and private-name-scan (SCAN) retirements. **retire-safe stays in v1.1.0**, and its draft (sha 324d5d02f9e9) still needs your answers.

### Kept in v1.1.0 (unchanged from r2 unless noted)
- Group 1, See it: task 26 email-templates (#6020, being fixed), docs-viewer (started, o1264), task 19's CNSL spec page.
- Group 2, Steer it: #6011 row-approval (at compare), owner-pending-never-auto-2 (waits for your morning answers), review-mail-scan (started, paused for #6020), rules-inventory (started, o1265), retire-safe.
- Group 3, Fast and cheap: done (task 23 merged #6002; task 24 done).
- Group 4, Less friction: task 22's docs-regen-template and the newsletter research (the downstream repo).
- **Group 5, the cut, is replaced by the middle-path gate below.** It's still minimal: a draft release you publish.

## Group 5 (new): the middle-path release gate, three goals in order, then the cut
1. **`main-green`**: main passes the full test set on GitHub.
   - Fix the 5 red families: L1 cover (cover-lane, lvl-l1-cover, lvl-l1-select, lvl-table-refused, plus cover-claim and lvl-l1-pin), settings docs (3), generated tables (publish-tables-regen), the cut gate (cut-fails-checks, cut-complete, plus task-first-4's time) and the slow email-page-rules.
   - Close each stale "Regression:" issue whose row now passes, naming the passing run.
   - No row is loosened or waived to get green. Each fix shows its row red first.
   - Size: M to L.
2. **`findings-clear`**: v1.1.0's own findings are settled.
   - Each open goal-record finding (31 in the Mac's ledgers, with 6 merged goals among them, plus the PC's, counted in full first) is either closed by a ruling (yours or the console's under its rules) or moved, by name, to the v1.2.0 milestone.
   - The 14 "Deferred red-team breaks" issues are ruled or fixed.
   - Every other v1.1.0 milestone issue, carry row and PR known gap goes by name to v1.2.0.
   - The rulings are your and the console's time. The code part is M.
3. **`promote-minor`**: the gate and promote handle a minor release, strictly.
   - `review.py gate` and `promote` work for v1.1.0 (minor milestones and tags, not major only).
   - The gate refuses on any red test (no waivers), on any open goal-record finding, and on open milestone issues.
   - promote writes release notes from the merged goals.
   - VERSION and the tags agree (#5883).
   - Size: M.
4. **`cut-v110`** (r2's goal, now its last step): run `review.py promote` for v1.1.0 once 1 to 3 have merged. That makes the version, the changelog and a draft GitHub release, which **you publish**.

Moved to v1.2.0: the production branch merged by a GitHub Actions workflow (RLS-4's branch part), RLS-6 (cut within 10 minutes) and RLS-7 (ETA by due date).

## Requirement first
RLS-5's new wording is approved (C973, your "approve RLS-5 as drafted"). It lands in spec-RLS.md byte for byte, with its spec hash row, as promote-minor's first done line. The three gate goals' done lines quote it, and they come to you once you approve this plan.

## Order
#6011 → #6020 (task 26) → owner-pending-never-auto-2 (your answers) → docs-viewer, rules-inventory, review-mail-scan → retire-safe (your answers) → the downstream repo's docs-regen and research → main-green → findings-clear → promote-minor → cut-v110.

## Size
Gate goals about L in total (5 to 8 goal-days). The kept group 1 and 2 goals are already under way.

## Your answer
- "approve plan r3", after you approve RLS-5's wording. Or change any line.
