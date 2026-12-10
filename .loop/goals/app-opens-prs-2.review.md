PASS

- The review reader found no BAR; the done lines hold against the diff and the three plan parts match.
- The adversarial reader found no BAR; it found no way for the key or token to leak and no way to get two pull requests or none.
- SCOPE-Q1: no, every change maps to a done line or a plan part.
- SCOPE-Q2: no, neither the goal nor the plan has a "Not in this goal" list.
- SCOPE-Q3: no, the how-to page has no Non-goals section and nothing goes against one.
- The review commit ea40db87d gives a dispatch that fails at once its own NOTE, in place of the wrong "no pull request in 120 s" wording.
- NOTE 2 (no stdin fallback for a body gh rejects) is left as built; that body takes the old route and done line 3 still holds.
