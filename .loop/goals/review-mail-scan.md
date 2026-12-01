# review.py's mail goes through the same private-name scan and hold as the page and hourly mail

- Slug: review-mail-scan
- Review: one
- Touches: not declared
- ETA: 405 active minutes (estimate 322m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given review.py sends a mail, then it passes the same private-name scan and hold path as page.py and hourly.py before any send, and a held mail isn't sent.
2. A toy plants a fake name in a review mail and shows it held, red first on today's code.
3. review.py's recipient is fixed to the owner's own address (DIGEST_TO); no other recipient is possible, shown by a toy.
4. Nothing else changes and no check loosens.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

Owner/console C904. review.py email() at skills/workflow-release/scripts/review.py:267-278, called at :319 (promote vX only, by hand). Recipient today is DIGEST_TO (mail.py:132, :173). Text is the release state report (public release notes).

## PR notes

- The three owner limits (o1263) are kept: the private-name scan and hold run before review.py's mail and the matched name is never printed; no secret value is read and no mail.env, flow or secrets file is written (the toy uses a temp HOME and its own mail.env with fixture values, and a stub sender); only toys and rows are added and no existing check or row is loosened or removed.
- New module `skills/workflow-release/scripts/mail_hold.py` (review.py had 241 bytes spare; it is now 20,430 of 20,480). It fails closed: a hit, a scan that cannot run, a gate that does not load and an odd answer all hold the mail. The held line carries only fixed words and the unit names (subject, body), never the matched word, a path, a variable or an exception text.
- One change to the send path beyond the hold, for done line 3: `email()` now drops DIGEST_TO from the process environment before reading mail.env, so the recipient can only be mail.env's DIGEST_TO (before, a mail.env without one fell back to the environment's value).
- `promote` prints a held mail as it is (the old `Fix: mail` hint named a command that does not exist); every other reason prints as before.
- OUT OF SCOPE, stated plainly: the scan holds the MAIL only. `promote` runs `gh release create` with the same report text BEFORE the mail step, so a private name in the report is already public in the release notes when the hold happens. This is raised as a separate finding.
- Same scan, same limits as the page and hourly mail: a name split across lines, entity-encoded or written as a look-alike is not caught; a names list holding only comments passes; `DIGEST_MAIL_API` in the process environment can still choose the destination host (older than this goal, outside done line 3).
- The wiki line is in `docs/wiki/How-to-use-Release.md` (Release.md is a pointer page). No GitHub-run PASS is claimed: the lane ran 11 local rows and 814 rows are claimed covered by L1 pending the pull request recheck.
- Plan reads (plan sha 126a050ca at head 6d1ed5317): CEO a5cc78e1130f901a4, design af0c75806e98c3f4e, eng a268c7a0dbb4f147d, red-team a9d8884c4afa4f8d7 and ae1bb8a31e98cefee (all pass); review at head db0b0359a: aa399a1088f23dc80 and a17dd512892e5a2f9 (pass).
