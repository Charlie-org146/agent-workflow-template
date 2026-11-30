# Plan: v110-session-budget-read (task 24 goal 1)

Written to match the code at head 6e9630573. The build came before this plan text; the order is in the PR notes (plan 13d50231a, first build 57ea59e8d, plan edits, hardening 793f160c8, round 2 and 3 fixes, 8dc33c2c2).

## Idea
One stdlib script, `skills/workflow-monitoring/scripts/session_reading.py`. It starts no model call and uses no network (BDGT-4). Imports allowed: argparse, datetime, fcntl, hashlib, json, os, re, stat, sys, time. No process, eval or import functions.

## Facts checked
- A real transcript line (`~/.claude/projects/<project>/<session>.jsonl`) of type `assistant` carries top-level `effort`, `isSidechain`, `requestId`, `cwd`, and `message.model` and `message.usage` (input, cache creation, cache read, output tokens). Checked on this machine's own files, and by a dry run over 30 minutes of real transcripts (13 sessions and 49 subagent files, every figure source `report`, effort and model reported for sessions).
- Subagent transcripts are their own files, `<project>/<session>/subagents/agent-*.jsonl`, and the parent file holds none of their usage lines (0 sidechain lines in the parent files checked). Duplicate requestId lines in about 3000 real cases carried identical usage.
- Codex sessions have no such file and are not listed.

## Reading (one JSON line per file per reading)
Fields: `session`, `kind` (`session` or `subagent`), `parent` (the parent session id for a subagent, else null), `role`, `at` (UTC `YYYY-MM-DDTHH:MM:SSZ`), `first`, `model`, `effort`, `context`, `tokens`, each with a `*_source` (`report`, `estimate` or `none`). An estimate row (no usage lines) has null tokens and context with source `estimate`, and adds `turns`, `weekly_pct` and `weekly_reset`.
- Tokens: the usage of every complete line, each requestId once (a line with no usable id is always counted), subagent (`isSidechain`) lines counted. A saved cumulative total per file is subtracted; if the total fell the reading starts again from the new total, never negative. A half-written last line is left for the next reading. A first reading counts a file's whole history and is marked `first`.
- Context, model and effort come from the last non-subagent, non-synthetic response. If none exists they are null with source `none`.
- Role: `worker` when the transcript's cwd is inside `.git/loop/worktrees/`, else `governor`, `unknown` with no cwd. The cwd is never saved.
- `weekly_pct` (0 to 100, else null) and `weekly_reset` (ISO time as UTC, else null) are account-wide figures from the caller (`--weekly-pct`, `--weekly-reset`); they sit on every estimate row and must not be summed across rows.
- Subagent rows are a separate part of the spend: sum them apart from the parent session's row.
- Only regular files under 256 MB (lstat): no named pipe, device or symlink. Names that are not plain short words are saved as a hash. Counts must be whole numbers of zero or more.

## Saving
Append only to `<home>/session-readings.jsonl`; state per file (folder hash and file name) in `<home>/session-readings.state.json`, written by temp file and rename BEFORE the append (a crash loses one reading and never counts tokens twice). A lock file (non-blocking flock) is taken before the state is read and skips an overlapping reading. The home folder and saved files are mode 0700 and 0600. `--dry-run` saves nothing and takes no lock.

## Privacy
Only numbers, the model and effort names (short words), the role, and file or folder names that pass the plain-word check are read or saved. No message text, tool input, cwd or project path is saved or printed, including on errors.

## Out of scope (named in the PR notes)
- Wiring the 15-minute run: a plain launchd or cron timer later; a timer that starts a model would fail BDGT-4.
- Rows with no new tokens are not skipped (goal 2 depends on the saved rows); no pruning or rotation; each run re-reads every transcript from the start; only the first line per requestId is kept; a rewrite that ends longer than the saved total is not seen; a lost state file counts history again; Codex sessions are not listed; cache reads are in `tokens`.
- Touches: operation-mac added `skills/workflow-monitoring/scripts`, `dev/toy` and `.loop/regression-relevel.tsv` through the tool.

## Toy (`dev/toy/test-session-reading.py`, own HOME, fake `claude` and `codex` commands on PATH, 28 checks)
Model, effort, context, tokens with source report; duplicate requestId once; worker and governor roles; no-usage session is estimate with `weekly_pct` and `weekly_reset`; second reading holds only new tokens; half-written last line; subagent-only lines give null with source none; rewritten shorter file never negative; corrupt middle line skipped; hostile keys, a deeply nested line and a named pipe do not stop the reading; the 24-hour window; a dry run saves nothing; a lock-held reading is skipped and appends nothing; a fake private string and cwd saved or printed nowhere; subagent rows name their parent; the same file name in two folders keeps two totals; files are 0600; bad `--hours` and `--weekly-pct` are ignored; imports only the allow list and no process, eval or import call; no fake command called.

## Package line (done line 4)
`python3 dev/package.py --static` is the 20 KB-per-script and file-count check (GRD-20) and passes; the `session-reading` row in `.loop/regression.tsv` (with its level entry in `.loop/regression-relevel.tsv`) runs the toy; `dev/toy/test-package-tracked.py` keeps its one failure that exists before this goal (worktree-only, 4 files counted) and gains no other.

Files: skills/workflow-monitoring/scripts/session_reading.py, dev/toy/test-session-reading.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 359
Gates: none
Classes: none
