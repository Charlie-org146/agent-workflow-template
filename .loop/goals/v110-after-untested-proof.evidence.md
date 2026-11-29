# Evidence: v110-after-untested-proof (task 21 goal 1)

Facts only. Sources: GitHub run 46200263921 (workflow regression, push at 14437c760, completed, conclusion failure, read with `gh run view --log-failed`), the committed record `.loop/regression-runs.tsv` at ab24021ef, and `git log ab24021ef..14437c760` over the files each row's command and toy name. No row was run for this table and no row was run on ab24021ef.

## Done line 1: the GitHub half

- Run 46200263921 (14437c760): completed, failure, **44 red rows** (list below); the 44 match the count operation-mac gave. 14437c760 contains the merges of tasks 20, 3 and 16 (the production gate, #5966) on top of ab24021ef.
- Run 46204016522 (71ee5f1bb, push, workflow regression): **queued** at the time of this read (created 2026-11-28T23:57:00Z). Not polled. Per operation-mac (C351) the next scheduled regression run on main at 71ee5f1bb or later is read at the 20:35 PST deadline; if none comes, this run stands in, named "dry".
- The local half (the skips rows) has not run: it waits for operation-mac's word; codex-key-commands is "not run: live Codex".

## Done line 2: red rows, their baseline and candidate commits

Baseline = the row's status in `.loop/regression-runs.tsv` at ab24021ef (status, date, commit the record was made at). Candidates = commits in ab24021ef..14437c760 that touch a file the row's command or its toy's `# reads:` line names. **A candidate is not a blame**: no diff was read row by row, so every row is listed as cause unknown with its candidates; no issue is drafted from this table until operation-mac and top agree the list.

| row | job | baseline at ab24021ef | candidate commits (count; first two) |
|---|---|---|---|
| adopt-set-1 | regression (5) | PASS 2026-11-27 4495d93d3902 | 12; 14437c760 / 97cb6e2fc |
| adopt-set-3 | regression (6) | PASS 2026-11-27 c739d0b8dcfa | 12; 14437c760 / 97cb6e2fc |
| adopt-set-5 | regression (7) | PASS 2026-11-27  | 12; 14437c760 / 97cb6e2fc |
| aut-email-file | regression (12) | PASS 2026-11-27 dd00f2364c17 | 12; 14437c760 / 97cb6e2fc |
| cover-claim | regression (7) | PASS 2026-11-27 dd00f2364c17 | 7; 14437c760 / 97cb6e2fc |
| cover-lane | regression (11) | PASS 2026-11-27 dd00f2364c17 | 7; 14437c760 / 97cb6e2fc |
| cut-fails-checks | regression (4) | PASS 2026-11-25  | 5; 14437c760 / 97cb6e2fc |
| docs-import-rows-pass | regression (7) | PASS 2026-11-27  | 4; 97cb6e2fc / f7b10631a |
| docs-v2-repo-passes | regression (9) | PASS 2026-11-25  | 0; no commit touches its files |
| gap-floor-default-3 | regression (8) | absent | 9; 14437c760 / 97cb6e2fc |
| grd2-limits-in-settings | regression (0) | PASS 2026-11-25  | 9; 14437c760 / 97cb6e2fc |
| grd2-time-stop | regression (15) | PASS 2026-11-25  | 9; 14437c760 / 97cb6e2fc |
| hands-off-fallback | regression (10) | absent | 4; 14437c760 / 92a21248a |
| held-all | regression (12) | PASS 2026-11-27  | 5; 14437c760 / 97cb6e2fc |
| home-guard-catches-leak | regression (14) | PASS 2026-11-27 f193b2c55f09 | 12; 14437c760 / 97cb6e2fc |
| lvl-l1-cover | regression (3) | PASS 2026-11-27  | 6; 14437c760 / 97cb6e2fc |
| lvl-l1-pin | regression (7) | PASS 2026-11-27 dd00f2364c17 | 6; 14437c760 / 97cb6e2fc |
| lvl-l1-select | regression (2) | PASS 2026-11-27  | 6; 14437c760 / 97cb6e2fc |
| lvl-table-refused | regression (8) | PASS 2026-11-27 dd00f2364c17 | 4; 97cb6e2fc / f7b10631a |
| make-room-3-package | regression (9) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| make-room-b-3-package | regression (12) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| no-done-line-refused | regression (0) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| package-caps-held | regression (11) | PASS 2026-11-27  | 0; no commit touches its files |
| package-gate-head | regression (7) | PASS 2026-11-27  | 12; 14437c760 / 97cb6e2fc |
| package-passes | regression (8) | PASS 2026-11-27  | 0; no commit touches its files |
| package-passes-3800 | regression (8) | PASS 2026-11-27  | 0; no commit touches its files |
| package-static-toy | regression (14) | PASS 2026-11-27  | 0; no commit touches its files |
| pkg-secret-print-4-sizes | regression (6) | PASS 2026-11-26  | 0; no commit touches its files |
| plan-sizes | regression (14) | PASS 2026-11-28 79f6c702350f | 7; 14437c760 / 97cb6e2fc |
| pods-size | regression (4) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| rel-ci-release | regression (12) | PASS 2026-11-24  | 3; 14437c760 / f7b10631a |
| release-fix-pr-releases | regression (11) | absent | 1; 14437c760 |
| release-hold-red | regression (6) | PASS 2026-11-24  | 1; 14437c760 |
| release-static-rules | regression (13) | PASS 2026-11-27  | 0; no commit touches its files |
| review-findings-skill-lines | regression (10) | PASS 2026-11-26  | 0; no commit touches its files |
| rows-pr-full | regression (7) | PASS 2026-11-27 52a3f45b7e8e | 5; 14437c760 / 97cb6e2fc |
| settings-default-row | regression (7) | PASS 2026-11-26  | 7; 14437c760 / 97cb6e2fc |
| settings-overridden | regression (6) | PASS 2026-11-26  | 7; 14437c760 / 97cb6e2fc |
| settings-reference-fresh | regression (6) | PASS 2026-11-27  | 3; 14437c760 / 148437e9a |
| settings-render-fresh | regression (4) | PASS 2026-11-25  | 0; no commit touches its files |
| setup-fit | regression (15) | PASS 2026-11-28 79f6c702350f | 12; 14437c760 / 97cb6e2fc |
| shard-balance | regression (0) | PASS 2026-11-27 69ecadfa7770 | 5; 14437c760 / 97cb6e2fc |
| sync-check-preview | regression (14) | PASS 2026-11-27 4495d93d3902 | 15; 14437c760 / 97cb6e2fc |
| trim-package-98 | regression (4) | PASS 2026-11-26  | 12; 14437c760 / 97cb6e2fc |

- Baseline PASS recorded: 41 rows. Baseline absent (BASELINE UNKNOWN, no issue): gap-floor-default-3, hands-off-fallback, release-fix-pr-releases.
- Rows with no commit touching their files (flaky, environment-bound or a file the row reads that this method does not see; listed as CAUSE UNKNOWN): docs-v2-repo-passes, package-caps-held, package-passes, package-passes-3800, package-static-toy, pkg-secret-print-4-sizes, release-static-rules, review-findings-skill-lines, settings-render-fresh.
- Memory floor: this GitHub run has no free_gb tag; a row red on a runner is not tagged.

## Done line 3: the docs check

`python3 skills/workflow-docs/scripts/docs.py check` on this tree (main at 71ee5f1bb plus this goal's plan file; run before this evidence file was written), exit 0:

```
DOCS OK: 22 pages
```

No finding: no stale page, no format or link finding. (Nothing from this goal's own files.)
