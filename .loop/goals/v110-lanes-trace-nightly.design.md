# v110-lanes-trace-nightly design

## Problem
lanes-trace (level nightly, own limit 1800 in regression-limits.tsv) is picked on PR shards: L2 picks land and nightly rows, and
the only filter that drops a nightly row from PR shards is `completion.off_pr`, which reads the word `nightly` in the limits file.
That word replaces the number, so the 1,800 s limit would be lost; and test-move-only and test-skip-list pin the number
(a `nightly:1800` value fails both, and "no assertion changes").

## Approaches
1. Value `nightly:1800` in the limits file, parsed by limit() and off_pr. Cost: small. Risk: breaks two existing assertions.
2. A separate nightly-only list in completion.py (`NIGHTLY_ONLY`), unioned into off_pr; the limits line stays `lanes-trace 1800`,
   so limit() and every existing assertion are untouched. Cost: small. Risk: a row id in code; the list is one tuple with a
   comment naming the owner record.
Chosen: 2.

## Done lines
1. off_pr returns NIGHTLY_ONLY (minus protected), so the shard and tree filters in regression.py drop lanes-trace; a toy in
   dev/toy/test-lanes-trace-nightly.py runs the selection and shows it is out, red on main 8cf65b35b first.
2. limit() is unchanged (1800 still read); the toy checks limit==1800 and the known line is byte-identical.
3. Only lanes-trace joins off_pr; toy checks off_pr equals the limits-file nightly set plus lanes-trace.
4. Package line.
Open questions: none for the owner.
