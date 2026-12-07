<!-- workflow-docs -->
# How to use Deliver first

## What it's for

Deliver first: a goal goes from plan to merge without waiting for the owner, unless it is a safety class. It is built (`skills/loop-files.md` line 1958, the `one_review` setting). Reviewed approves the wording; availability is shown separately. This page says what is true today and goes when the feature is built.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `workflow-delivery` | Skill | The skill that carries DLF-1 (now BDGT-5); built (`skills/loop-files.md` line 1958, the `one_review` setting). | Run the command in the section below. |

### System diagram

```text
[Skill: workflow-delivery | the agent session] --DLF-1 (now BDGT-5): built--> (the owner)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

DLF-1 (now BDGT-5) is built (`skills/loop-files.md` line 1958, the `one_review` setting). This page and the feature page [Deliver-first](Deliver-first) hold the description.

Each requirement and how it is delivered:

- DLF-1: Deliver first: a goal waits for me once, at its start. Built (`skills/loop-files.md` line 1958, the `one_review` setting); its id is now BDGT-5.

### Skill: workflow-delivery
- **Say:** none
- **Command:** `/workflow-delivery step SLUG STEP`

## URLs and deployments

- Wiki: [Deliver-first](https://github.com/jcl2018/agent-workflow-template/wiki/Deliver-first)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Links

- PRD page: [Deliver-first](Deliver-first)
- Backlog: [Backlog](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept v110-release-free-tag@96d05436e -->

<!-- kept v120-merge-gap-fresh-reader-2@06e35ff4c -->
