# Adapters: outside systems plug in without changing the loop
Principle: 7 Reproducible, portable and adoptable

Principle 7, Reproducible, portable and adoptable · approved by you on 11-24 · 1 of 1 tools adopted, 1 in use today

*What it is:* A registry, read when an integration is added and each time it runs.

### Problem

- Every outside system the loop talks to is one more place it can write by mistake.
- Adding a system shouldn't mean editing the loop's own code.

### Where it runs

| Where | What happens there |
|---|---|
| When an integration is added | It is registered as an adapter, switched off. |
| Each time an adapter runs | It reads, shows what it would change, and writes only if its switch is on. |
| On the board | Each adapter shows its state and its count of changes. |

### Functional requirements

- **ADAPT-1** (New) Every outside system is an opt-in adapter in one registry, added without changing the loop's code.
- **ADAPT-2** (New) An adapter connects through the Model Context Protocol where a server exists, and I attach each connector myself.
- **ADAPT-3** (New) An adapter reads by default. It shows its state and what it would change, and it writes only behind a switch I turn on, with each change counted.

### Non-functional requirements

- None.

### Non-goals

- It doesn't write an adapter for a system I haven't asked for.
- It doesn't cover GitHub itself: the loop's access there is Least access.
- It never stores a system's keys in the repo.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| ADAPT-1 | Outside systems reached by code that isn't a registered adapter. | 0 | Not measured yet. |
| ADAPT-2 | Adapters connected by a route of their own where a server exists. | 0 | Not measured yet. |
| ADAPT-3 | Adapter writes made with the switch off. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| ADAPT-1 | Adding a toy adapter changes no file in the loop's code. |
| ADAPT-1 | An adapter that isn't in the registry can't run. |
| ADAPT-2 | An adapter for a system that has a server uses that server. |
| ADAPT-2 | A connector the loop tries to attach by itself is refused. |
| ADAPT-3 | An integration with its switch off can't write. |
| ADAPT-3 | Each change an adapter makes shows in its count. |

### Settings

- This feature names no setting.

### Reference

- adopted: [Model Context Protocol](https://modelcontextprotocol.io/specification) How an adapter connects to an outside system. In use today.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
