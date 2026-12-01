# while R22 is on, a console record citing R22 can answer a start review, and every use is listed for the owner

- Slug: r22-start-answer
- Review: one
- Touches: skills/workflow-delivery/scripts/start_answer.py, skills/workflow-monitoring, dev/toy, .loop/regression.tsv
- ETA: 510 active minutes (estimate 407m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. judge() accepts a record of kind DELEGATED-R22 for a start review with safety items ONLY while R22 is on, where on means the latest owner-typed record (--from owner, typed by you in the operation-mac session) of "start overnight mode" or "end overnight mode" is the start one; a switch typed only to the console does not count, so you type each switch in operation-mac as well; the console record must cite R22 and carry the exact start form.
2. Each use is appended to a ledger file (goal, code, record, time), and the check-in lists every R22 start since the owner's last typed line.
3. When R22 is off, the old refusals hold exactly; toys show both cases, red first.
4. Nothing else changes: relayed records still never answer, and no check is switched off.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
