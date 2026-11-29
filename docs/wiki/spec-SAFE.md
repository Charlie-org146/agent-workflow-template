# Safety classes: a short list of things only I decide
Principle: 6 Private and guarded

Principle 6, Private and guarded · approved by you on 11-24 · 0 of 1 tools adopted, 0 in use today

*What it is:* A fixed list, checked at a goal's freeze and before any action in a class.

### Problem

- Some actions can't be undone or cost money, and no goal should take one by itself.
- On 11-23 the record refused relayed words five times for a safety class, and each time I had to type them myself.

### Where it runs

| Where | What happens there |
|---|---|
| At a goal's freeze | A goal that touches a class is sized large (Checks by size). |
| Before any action in a class | The step stops and asks me one question (Questions). |
| In the operation session | A relayed message is never taken as my word for a class. |

### Functional requirements

- **SAFE-1** (Changed) The safety classes are one fixed list: deleting what can't be restored, money, security and sandbox settings, private data, and steward merges.
  - *What changed:* The list is yours, from DLF-1.3. It now has one home.
- **SAFE-2** (New) A goal that meets a safety class stops and waits for my word, whatever its size. My word is my own approval on GitHub, never a relayed message.
- **SAFE-3** (New) No setting, size or light form removes a safety class. A change to the list is a pull request I approve.

### Non-functional requirements

- None.

### Non-goals

- It doesn't list everything that stops a goal: a change to a feature's promise and a loosened test are in Deliver first.
- It doesn't ask the question (Questions does).
- It doesn't guard branches or names (Guards and Private-name scan do).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| SAFE-1 | Actions in a class with no class on record. | 0 | The list is written inside Deliver first's text. |
| SAFE-2 | Goals that passed a safety class with no word of mine. | 0 | On 11-23 the record refused relayed words five times, and nothing passed a class. |
| SAFE-3 | Changes to the list with no approval of mine. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| SAFE-1 | A goal that would delete what can't be restored is marked with its class at the freeze. |
| SAFE-2 | A small goal that touches a security setting is sized large and waits for my word. |
| SAFE-2 | A message relayed by the operation session doesn't count as my word for a class. |
| SAFE-3 | A settings change that removes a safety class is refused. |
| SAFE-3 | A light form that skips a safety class is refused when the table is read. |

### Settings

- This feature names no setting.

### Reference

- adapted: [GitHub environments with required reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) A named person approves a protected action.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
