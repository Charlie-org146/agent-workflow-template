# v110-release-free-tag notes

## PR notes (ready for the PR)

- Docs check on main 63269c7f0 (clean detached worktree): none of the five How-to pages (Deliver-first, Delivery, Fast-checks, Task-first, Documentation) was STALE there. Main showed only STALE Viewer.md and Viewer.html (differs from a fresh render) and the Windows-only CRLF SPEC_PAGE_HASH findings.
- How-to-use-Deliver-first, -Delivery, -Fast-checks and -Task-first went STALE on this branch only because of free-tag's own change in skills/workflow-release/scripts/release.py (commit 1d184cd83, the unreadable-origin message).
- How-to-use-Documentation went STALE because of free-tag's own docs/wiki/spec-RLS.md change (C1259), which sits under skills/workflow-docs via spec_data.tsv.
- All five are re-stamped with a `kept` marker and no prose change (C1267); I read the pages and none says anything the change makes false.
- spec_data.tsv: the spec-RLS.md hash row follows the new page text (approved).
- lanes-trace-nightly fails in run 46763752326; C1267 says it is main's known red, so it was not checked here.
