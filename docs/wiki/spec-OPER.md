# Operation: one session governs the loop, and workers build
Principle: 8 Autonomous and human-friendly

Principle 8, Autonomous and human-friendly · approved by you on 11-24 · 2 of 5 tools adopted, 2 in use today

*What it is:* A session that is always on, with one session for each machine.

### Problem

- Without one place that governs, goals stall on each other and nobody acts.
- A session that both governs and builds ends up approving its own work.

### Where it runs

| Where | What happens there |
|---|---|
| In the operation session, all the time | It relays my words, makes process choices and acts on what has stalled. |
| On each machine | One machine session starts workers and writes the machine log. |
| In each worker session | One worker builds one goal. |

### Functional requirements

- **OPER-1** (New) There are three layers: one operation session that only governs, one session for each machine, and workers that build one goal each. Each is a Claude Code session.
- **OPER-2** (New) My words go to the machines word for word, on fixed message forms. A machine's message is never my approval.
- **OPER-3** (New) In full auto the operation session decides process choices by itself and numbers each one. Anything that is mine goes to me as a question.
- **OPER-4** (New) It acts at once on a green pull request left unmerged, a stuck goal, an idle worker or a stale status, and every wait has a named cause and an owner.
- **OPER-5** (New) Routines and publishing stay under my control. Each routine turns off or reschedules with one setting, and writes nothing without its secrets. Publishing to the GitHub wiki never deletes or overwrites a page it didn't write, and can be undone.

### Non-functional requirements

- **OPER-6** (New, Autonomous) No platform limit ever leaves the loop waiting for my typing. Each limit, such as a session's message cap, is counted before it's reached, and the loop works inside it by design, never by routing around it through another session.
- **OPER-7** (Changed, Fast) Nothing waits silently. A goal silent for `30 minutes` is acted on, and a tool fault never stops a goal: the step takes the tool's own fallback at once, quotes the refusal word for word and opens one issue.
  - *What changed:* Your DEL-22.4, joined to the limit on how long a goal may stay silent, which is a setting.
- **OPER-8** (New, Sensed) Every machine session writes one line to its machine log each minute and at every event, and the operation schedules from that log, not from memory. Each decision cites the line it used, and health fails a machine whose log is older than `5 minutes`.

### Non-goals

- It doesn't build. Workers do.
- It doesn't decide anything that is mine (Questions and Safety classes).
- It never routes around a guard or a platform limit through another session.
- It doesn't choose which of my tasks comes first by its own taste (Task first).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| OPER-1 | Operation sessions that built, merged or edited code. | 0 | The govern hook stops the operation session from merging by hand. |
| OPER-2 | Words of mine relayed in other words, plus approvals taken from a machine's message. | 0 | Not measured yet. |
| OPER-3 | Process choices made with no number. | 0 | On 11-23 the operation session numbered its decisions up to TD1434. |
| OPER-4 | Waits with no named cause or owner. | 0 | fast-cut waited about 14 hours for answers on 11-23. |
| OPER-5 | Routines with no off switch, plus pages published over something the loop didn't write. | 0 | Not measured yet. |
| OPER-6 | Times the loop waited for my typing because of a platform limit. | 0 | Not measured yet. |
| OPER-7 | Goals stopped by a planning-tool fault, plus goals silent past the limit with no action. | 0 | On 11-21 two goals stopped on a planning-tool fault. |
| OPER-8 | Scheduling decisions that cite no log line. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| OPER-1 | An operation session that tries to merge or edit code is refused by the govern hook. |
| OPER-2 | A relayed message carries my words unchanged. |
| OPER-2 | A machine's message is never taken as my approval. |
| OPER-3 | Each process choice has a number, and the list shows on the board. |
| OPER-4 | A green pull request left unmerged is acted on at the next check. |
| OPER-4 | Every wait on the board names its cause and its owner. |
| OPER-5 | Turning a routine off in the settings stops its next run. |
| OPER-5 | Publishing leaves a page it didn't write untouched. |
| OPER-5 | A published change is undone by one command. |
| OPER-6 | A session near its message cap batches its messages before the cap is reached. |
| OPER-6 | A step that a guard refused is never sent through another session. |
| OPER-7 | A goal silent past the limit is acted on, and the action is logged. |
| OPER-7 | A stand-in guard refuses with "evidence". The goal goes on through the fallback, its record quotes the refusal, and one issue is opened. |
| OPER-8 | A machine whose log is older than the limit fails health. |
| OPER-8 | A decision to start a goal cites the log line it read. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `silent_limit` | 30 minutes | A goal silent for this long is acted on. |
| `machine_log_max_age` | 5 minutes | A machine whose log is older than this fails health. |

### Reference

- adopted: [Claude Code sessions and hooks](https://code.claude.com/docs) The operation session, the machine sessions, the workers and the hooks that guard them. In use today.
- adopted: [GitHub wiki](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis) Where pages are published. In use today.
- adapted: [Google SRE incident command](https://sre.google/sre-book/managing-incidents/) One session governs, and others do the work.
- adapted: [Kubernetes controller reconcile loop](https://kubernetes.io/docs/concepts/architecture/controller/) Act at once on anything that drifts from the plan.
- adapted: [Circuit breaker](https://martinfowler.com/bliki/CircuitBreaker.html) A known fault switches to a declared fallback, and the switch is recorded.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
