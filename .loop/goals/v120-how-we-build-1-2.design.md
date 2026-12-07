# Design: v120-how-we-build-1-2

Source: the frozen goal file .loop/goals/v120-how-we-build-1-2.md (done lines 1 to 3); the build follows the accepted plan in .loop/goals/v120-how-we-build-1-2.plan.md.

## Problem
Two owner rules are only written down. A brief that builds a tool is not asked what was searched and adopted, and a reviewer's "read in full" mark carries no count, so reads.py takes the reviewer's word.

## Approaches
A. Extend what exists: a Searched field checked where frozen fields are read (fit_budget.frozen_fields), and a READ-COUNT line checked in reads.bad_read against the tool's own line count of the diff. Low cost, standard library only.
B. A new script holding both checks. Higher cost and a second owner for the refusal codes. Rejected.

## Chosen
A, as the plan describes: SEARCH_ADOPT_MISSING for done line 1, READ_COUNT_MISMATCH for done line 2, tests as toy cases seen RED first on GitHub, and the package line as done line 3.

## Open questions
None for the owner.
