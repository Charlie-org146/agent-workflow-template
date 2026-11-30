Files: skills/workflow-delivery/scripts/outcomes.py, skills/workflow-delivery/scripts/goal.py, dev/toy/test-ruled-test-close.py, .loop/regression.tsv
Lines: 200
Gates: none
Classes: a test loosened or deleted (the fix path for one path-matched class; no assertion weakened)

# Plan
1. outcomes.py proven_fix (~l.237-250): split `left`. Any class other than "a test loosened or deleted" left -> old refusal word for word. Only the test class left -> require --record: it must be found in the ledger (owner rows via auto.owner_rows (skills/workflow-monitoring/scripts/auto.py, imported as notify.py:252 does); console C-records from the console record store), and its text must name this slug and one of the finding's files. Each missing part gets its own refusal (no --record / id not in ledger / record does not name goal / record does not name file / reader's last line not VERDICT: FIXED). Existing row, red-run and reader checks keep running.
2. close() (~l.267-290): signature gains record=""; proof gains "record", recorded by decisions.add.
3. cmd_close + goal.py l.320: --record argument.
4. Toy dev/toy/test-ruled-test-close.py, own HOME, isolated clone, no --live: owner-record and console-record closes; refusals for no id, unknown id, record naming another goal or file, reader not FIXED; another path-matched class still refuses. Red first on old code; regression.tsv row with recorded red run.
5. Standard package line. Touches to add: skills/workflow-delivery/scripts, dev/toy.
Overlap: #5998 edits settle() ~l.113; my hunks l.237-250 and l.267-290 are far away. Merge main first at build; re-merge when #5998 lands; name hunks in PR notes. Open point: where console C-records are stored and how to read them; confirm before build.


## Revision (final; after plan reads of 828620cd4, all three B1; TD3098 spec for the C store)
- Record kinds, id shape ^(o\d+|C\d+)$ (other shapes refused with their own line).
- oNNNN: read from the owner-words ledger via auto.owner_rows (skills/workflow-monitoring/scripts/auto.py; imported the way notify.py:252 does). Rows whose who column starts "operation-top" (relays and delegated) do NOT count for a safety class: only the owner's own words. The ledger id must exist; the row's ids column or text names the slug (boundary match) and the row text names a file of the finding.
- Cnnn: the records file path comes ONLY from the env var LOOP_CONSOLE_RECORDS (never hard-coded, never in a committed file, never copied; read-only). Line format `C<n> | HH:MM | question | answer | rests on | spec change`. The id must match `^C<n> \|` on exactly ONE line; that line must hold the slug (or its plain name) and a file path of the finding, each by boundary match (the old slug v110-ruled-test-close is a prefix of -2), and the answer field must start with ANSWERED. Unset or unreadable env var -> a clear refusal. Only the C-id is printed or recorded: no text from the record goes to any log, decision row, commit or PR.
- Refusals name each missing part separately, record checks before the reader check: no --record / bad shape / not in ledger (or store unset/unreadable) / not exactly one line / names another goal / names no file of the finding / answer not ANSWERED / (o-row from operation-top) not an owner's own words / reader's last line not VERDICT: FIXED.
- proven_fix: compare set(left) == {safety_scan.TESTS}; any other class left -> the old refusal, word for word. Existing row, red-run and reader checks keep running. proof gains "record" (id only); close() passes it to decisions.add. goal.py ~l.320: exactly one added arg line ("--record", default ""), named in the PR notes (2c and 2d also edit that line); cmd_close passes args.record.
- Toy dev/toy/test-ruled-test-close.py: throwaway repo and own HOME (copies the setup of dev/toy/test-one-review-findings.py), FIXTURE console records file in the toy's temp dir (never the real one). Cases: owner o-record closes and decision carries the id; fixture C-record closes; no id; bad shape; unknown id; old slug only; no file; answer not ANSWERED; two lines with same id; env unset; delegated top row refused; reader not FIXED; another path class (old refusal text unchanged). Red first on old code via regression.py red <id> --break <restore old outcomes.py>; row with # windows: ok and # reads: headers. A later edit of the file reopens the finding (inherent; noted).
- PR notes: the PC has no C-file, so there a ruled close needs an o-record or the console's text pasted into the PR. Name the goal.py arg line and the early CHECK lines of the first plan record (they were written before any read) and paste the real verdicts.

## Revision 2 (after red-team reads of 41696cb35: A B1-B8, B B1-B2; plan reads were OK)
Matching, pinned:
- Slug match has NO plain-name alternative: the goal slug only, lookaround (?<![\w.-])slug(?![\w.-]) (so v110-ruled-test-close never matches v110-ruled-test-close-2, nor -2 matches -20).
- File match is against item["files"] only (never the --files additions), lookaround (?<![\w./-])path(?![\w.-]) so dev/tests/a.py or a.py.bak never names tests/a.py. At least one of the finding's files must appear.
- Ids are compared by exact equality: o-row r[0] == id, exactly ONE such row (zero or many -> refused, each its own text); C-line: ^C<n> \| on exactly one line.
- C-line: split on " | " must give exactly 6 fields, else refused. Slug, file and the ANSWERED prefix are all checked in the ANSWER field (field 4) plus "rests on" (field 5), not the question or spec-change fields.
- o-row approval: the ids column of the ledger holds rule ids, not slugs, so it is NOT used. The row text (json.loads) must name slug and file AND must be an approval: it must start (after trim, case-insensitive) with "approve" or "approved". A row that says no or only mentions the goal is refused ("record does not approve"). Open for operation-mac to confirm the rule.
- o-row who: not starting "operation-top" (relays and delegated). Blocklist stays since the ledger has no owner-only value; flagged for operation-mac.
- Shape check on --record runs first, before any echo; only the id and fixed strings reach a refusal, log or decision row.
- LOOP_CONSOLE_RECORDS file: open with errors="replace" inside try; unreadable -> fixed text with no path or error text; refused unless the file is owned by the current user and not group or world writable.
Toy, pinned:
- Every negative case has a valid regression row with a recorded red run and a FIXED reader, so the record check is the only thing that can refuse; each case asserts its own message substring, and the toy fails a case refused for a different reason. Order in proven_fix: rescan, then row and red-run checks, then record checks, then the reader check.
- The toy drives the CLI (goal.py finding-close --record ...) in a subprocess and prints one distinct PASS or FAIL line per case, so old code gives a real FAIL per case (argparse error asserted as the reason), not a TypeError crash. The red run is read for those FAIL lines.
- --break restores outcomes.py and goal.py from a fixed sha: git show 6b3684d2e:<path> > <path> (the merge base), not from HEAD.
- Added cases: o-row that says no; o-row naming only the old slug; o-row id prefix (o12 vs o123); file naming only dev/tests/a.py; a --files addition named in the record but not in the finding; C line with " | " inside a field; C file world-writable; non-UTF-8 byte in the C file.
