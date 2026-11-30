# Plan: v110-session-budget-read (task 24 goal 1)

## Idea
One stdlib script, `skills/workflow-monitoring/scripts/session_reading.py`, run every 15 minutes by the existing schedule. No model call, no network (BDGT-4).

## Reading
- Source "report": each session's own transcript (`~/.claude/projects/*/<sessionId>.jsonl`). Every assistant line carries `message.model`, `effort`, and `message.usage`.
- Per session it saves: model, effort, context size (last turn's input + cache read + cache creation), tokens since the last reading (summed usage from the saved byte offset), role (governor or worker, from the sessions bind state), and a `source` field per figure.
- Source "estimate": a session with no usage lines (another agent or platform). Tokens are the account weekly % delta times its turns x context share. The record says `estimate`. It is never printed as measured.
- Saves one JSON line per session per reading to `<loop home>/session-readings.jsonl` (append only), plus offsets in `session-readings.offsets.json`. A dry run prints without saving.

## Toy (`dev/toy/test-session-reading.py`, isolated HOME)
1. Fixture transcript with usage: record has model, effort, context, tokens, each `report`.
2. Second run reads only new lines (tokens since last reading).
3. Fixture with no usage: record says `estimate`, never `report`.
4. Script source has no anthropic/claude/subprocess/urllib import, and a PATH with a failing `claude` stub is never called.

## Files (exact)
- new: `skills/workflow-monitoring/scripts/session_reading.py`
- new: `dev/toy/test-session-reading.py`
- append: `.loop/regression.tsv`
- the goal's Touches line says only regression.tsv. It needs the two paths added (frozen done lines are unchanged).

## Overlap
- `v110-gate-hygiene`: `skills/workflow-regression/scripts/slots.py`, `dev/toy/test-lane-control.sh`, `dev/toy/test-merge-batch.py`. No overlap.
- `v110-board-note`: `skills/workflow-monitoring/scripts/graph.py`, `dev/toy/test-mem-start-line.py`, `.loop/regression.tsv` (also appends, so merge conflict is trivial). No other overlap.
- I touch no board file, so the build need not wait except for the regression.tsv append order.

Files: skills/workflow-monitoring/scripts/session_reading.py, dev/toy/test-session-reading.py, .loop/regression.tsv
Lines: 170
Gates: none
Classes: none
