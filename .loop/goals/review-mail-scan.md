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
