# a read-only inventory of everything principle 6 enforces and what turning each part off exposes

- Slug: retire-p6-inventory
- Review: one
- Touches: not declared
- ETA: 405 active minutes (estimate 323m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. A page lists every check, hook, CI step, ruleset, GitHub setting, regression row, record path and goal that enforces SCAN, SAFE, GUARD or ACCS, each with its file and line or setting name.
2. Each entry says plainly what turning it off exposes in practice, and which running or queued goals depend on it.
3. It is read-only: no code, setting, row, hook, ruleset or page outside the new inventory page changes, and the private-name check passes on that page.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
