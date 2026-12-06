# Template v1.2.0 goal G3: the goal records. Every goal keeps a plan record and a review record, an ETA that passes is marked missed and never silently extended, and each page has exactly one writer.

- Slug: v120-goal-records
- Review: one
- Touches: skills/workflow-delivery/scripts, skills/workflow-docs/scripts, skills/workflow-health/scripts, dev/toy, .loop/regression.tsv, docs
- ETA: 305 active minutes (estimate 243m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Plan record. A goal cannot pass its plan step without a plan record committed on its branch in the same step (DCID-8): `.loop/goals/<slug>.plan.md` exists, is non-empty, and carries the goal's done lines by number. A plan step that ends with no record is refused.
2. Review record. A goal cannot pass review without a review record committed on its branch: pass or fail and the reasons (REVW-3, DCID-2). The pull request lists the goal's records. This goal reads the review tool's read-count result from goal G4 and adds no count check of its own, for the build-rule tools present on main when this goal is reviewed; a tool not yet shipped is listed as not present, not MISSING. The record is committed before the review begin step rotates the reply: flow_steps.py (`in_session`, line 37, and `start`, line 75) and flow.py (`main`, line 184) each do `os.replace(reply, reply + ".last")`, so a rotation overwrites an earlier `.review.txt.last` and an earlier review reply is lost (seen on a goal). The rotation never overwrites a reply that is not yet committed as a record: it is refused, or the reply is committed first.
3. Missed ETA. When a goal's active minutes pass its ETA, its ETA entry is marked `missed` with the cause and the time; it is never extended without an owner record (`--eta-extend N` with `--owner-record`, once). A silent extension (the ETA field changed with no owner record) is refused. A goal whose ETA is `missed` shows on the health report until the owner picks ship, extend once, or defer.
4. One writer per page. A wiki or spec page has exactly one writer at a time on any machine (DOC-2.2). A second writer, a write while the page's lock is held by another writer, is refused with the holder's name; the lock is released on every exit path and a stale lock past its limit is named, never taken over silently.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
