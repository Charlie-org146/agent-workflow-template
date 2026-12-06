# Review record: v120-goal-records

PASS after fixes. One fresh read-only reviewer read 891 of 891 diff lines at e7bbc685 and failed it on 15 findings; the fixes below are committed with this record.

- F1 fixed: records.show reads git output as UTF-8 and returns None on a missing git or a timeout.
- F2, F3 fixed in part: the PAGE_WRITER refusal always names the lock file and covers any OSError on the lock; a hard-killed writer's lock stays until removed by hand, as done line 4 asks (a stale lock is named, never taken over).
- F4 fixed: the toy now calls guards.check_record and records.gate, the pull request lines, and checks each writer and rotation call site by name.
- F10 fixed: the pull request body lists the goal's committed records (records.pr_lines in fit_budget.pr_text). Done line 3's missed mark and health row are the existing ledger and eta rows, tested by the eta-ledger and eta-health rows; the new eta-edited and eta-drift rows are added here.
- F5, F6, F13, F15 noted, not changed: wording in the plan, a regex dot, the loose done-line match, an import order.
- F7: the ETA_DRIFT row and stop text come from the console's ruling G3-1, not from a done line.
- F8: keeping the earlier reply as .last.1 is the "never lost" side of done line 2; the refusal without a committed record is the other.
- F9: the health rows read records.py by path and show nothing if the delivery skill is absent (UNREAD is not raised); noted.
- F11, F12: the record check reads the repository of the process's directory, like the rest of the record step; ETA_EDITED reads only a figure stamped at the freeze, so running goals are never refused.
- Build deviations from the plan: the eta-edited and eta-drift rows live in a new health script, eta_goal.py, and records.py, so auto.py is unchanged and every script stays under 20480 bytes.
- Nothing was run locally (tests run on GitHub only): no row has been seen red or green yet.
