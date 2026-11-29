# Task 3 of v1.1.0, Side by side (owner o1086, changed by o1160): new work starts only inside the memory start line, 25% free as MACHINE-5's page says, a running lane stops when swap passes 95%, one heavy job at a time stays, and a held goal names its limit (MACHINE-6). The GB floor min_free_memory_gb stays until this goal lands; lane_limit 2 and check_slots 2 stay as capacity limits.

- Slug: v110-mem-start-line-2
- Review: one
- Touches: skills/workflow-regression, skills/workflow-monitoring, skills/workflow-setup, .loop/config.json, dev/toy, .loop/regression.tsv
- ETA: 535 active minutes (estimate 425m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given faked readings of 26% free with swap at 94%, a ready goal gets a worker in the same pass. At 24% free no new worker or lane starts. With swap at 96%, a running lane stops with its work kept and no try used, and no new lane starts; 95% is inside.
2. A reading is the lower of two taken a set interval apart (a minute by default, shorter in the toy), so one swing never stops or starts work.
3. With memory inside the start line, every ready goal gets a worker, heavy jobs still run one at a time, and a goal held back names its limit on the board, such as "memory start line: 22% free" or "one heavy job at a time".
4. Changing `memory_start_line` or `memory_swap_stop` in the settings moves the line with no code change.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
