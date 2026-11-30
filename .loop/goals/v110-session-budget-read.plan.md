# Plan: v110-session-budget-read (task 24 goal 1)

## Idea
One stdlib script, `skills/workflow-monitoring/scripts/session_reading.py`. It starts no model call and uses no network (BDGT-4).

## Facts checked
- A real transcript line (`~/.claude/projects/*/<sessionId>.jsonl`) of type `assistant` carries top-level `effort`, `isSidechain`, `requestId`, `cwd`, and `message.model` and `message.usage` (input, cache creation, cache read, output tokens). Checked on this machine's own session file before the build.
- Codex sessions have no such file. A session with no usage lines is the estimate path.

## Reading
- Per session (transcript modified in the last `--hours`, default 24) it saves one JSON line: session id, role, time, model, effort, context size, tokens since the last reading, each with a source (`report`, `estimate` or `none`), and `first` (true for a session's first reading).
- Tokens: the usage of every complete line, each requestId once, sidechain (subagent) lines included. A saved cumulative total per session is subtracted; if the total fell (transcript rewritten) the reading starts again from the new total, never negative. A half-written last line is left for the next reading.
- Context size, model and effort come from the last non-sidechain response. Missing effort is null with source `none`.
- Role: `worker` when the transcript's cwd is inside `.git/loop/worktrees/`, else `governor`, else `unknown`. The cwd itself is never saved.
- No usage lines: tokens and context are null, source `estimate`, with the turn count and the caller's `--weekly-pct` (null if not given). Never shown as measured.
- Append only to `<home>/session-readings.jsonl`; totals in `<home>/session-readings.state.json` (temp file then rename, written after the append). A lock file skips a second reading that overlaps. `--dry-run` saves nothing.

## Added in the second round (build steps, after the plan records)
- `weekly_reset`: an optional field on estimate rows, ISO UTC or null, from `--weekly-reset`, saved as given. Additive: no existing field changes.
- Toy case, 24-hour window: a transcript older than `--hours` gets no reading.
- Toy case, corrupt middle line: it is skipped and never fatal; the other lines still count.
- Toy case, error path: a malformed line holding the fake private string makes no output or error that carries its text.

## Privacy
Only numbers, the model and effort names, the role and the session id are read or saved. No message text, tool input, cwd or project path is saved or printed. The files sit under the loop home, outside git and published pages.

## Out of scope
- Wiring the 15-minute run: this goal ships the script and its proof. The timer entry (a plain launchd/cron timer, never a Claude session or routine) is later work. A timer that starts a model would fail BDGT-4.
- Finding the account's weekly %: the caller passes it. Rotation of the readings file.
- Touches: operation-mac added `skills/workflow-monitoring/scripts` and `dev/toy` to this goal's Touches through the tool.

## Toy (`dev/toy/test-session-reading.py`, own HOME, fake `claude` and `codex` commands on PATH)
Model, effort, context, tokens with source report; a duplicate requestId counted once; role worker; no-usage session is estimate; second reading holds only new tokens; a half-written last line; a sidechain line counted; a rewritten shorter transcript never negative; a fake private string and cwd path saved nowhere; a second reading during a lock is skipped; no fake command called; imports only an allow list (argparse, datetime, fcntl, json, os, sys, time), no `os.system`.

## Package line (done line 4)
`python3 dev/package.py --static` is the 20 KB-per-script and file-count check (GRD-20) and passes; the `session-reading` row in `.loop/regression.tsv` runs the toy; `dev/toy/test-package-tracked.py` keeps its one failure that exists before this goal (worktree-only, 4 files counted) and gains no other.

Files: skills/workflow-monitoring/scripts/session_reading.py, dev/toy/test-session-reading.py, .loop/regression.tsv
Lines: 260
Gates: none
Classes: none
