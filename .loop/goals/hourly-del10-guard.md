# hourly.py gets the DEL-10 process guard; no-done-line-refused passes

- Slug: hourly-del10-guard
- Review: one
- Touches: skills/workflow-monitoring/scripts/hourly.py, dev/toy, .loop/regression.tsv, skills/workflow-monitoring/scripts/page.py, skills/workflow-monitoring/scripts/page_text.py
- ETA: 335 active minutes (estimate 266m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. hourly.py sets the DEL-10 guard like its siblings and the DEL-10 check passes on it.
2. no-done-line-refused passes.
3. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes
- One DEL-10 guard line (`os.environ.update(GIT_TERMINAL_PROMPT=...)`, 126 B, no trailing comment) in each of skills/workflow-monitoring/scripts/hourly.py, page.py and page_text.py, one commit per file. DEL-10's scan covers every skills/*/scripts/*.py, so all three were needed; page.py and page_text.py were added to Touches by operation-mac (top confirmed).
- Red first on main's content (throwaway worktree, own HOME): `bash dev/toy/test-rows.sh DEL-10` fails with "hourly.py starts processes without the guard" and the row no-done-line-refused fails (RESULT 0 passed, 1 failed). Green on this branch: DEL-10 PASS, no-done-line-refused PASS, dev/toy/test-email-hourly.py rc 0.
- Size check (dev/toy/test-email-hourly.py:355, at most 20,480 B each), measured after merging main (541dbf5f9, which brought in #6015): hourly.py 13,307, page.py 20,469, page_text.py 7,709, notify.py 20,354, mailbox.py 19,857. Before the merge the branch had page.py 20,148 and page_text.py 7,048; page.py has 11 B of margin now.
- Overlap: #6015 merged first (its page.py and page_text.py changes are in main), and this branch merged main with an ordinary merge, keeping both sides; email-templates also edits these files, so a same-spot insertion may conflict textually there (a duplicated guard line would be harmless).
