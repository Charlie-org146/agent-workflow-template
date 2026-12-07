<!-- workflow-docs -->
# How to use Checks by size

## What it's for

Checks by goal size: one table says which checks each size of goal runs. It is built (`skills/workflow-delivery/scripts/sizing.py` line 2). Reviewed approves the wording; availability is shown separately. This page says what is true today and goes when the feature is built.

In the built sizing code (`sizing.py`), a file name in a goal's Files list is not read as a word of a safety class (a file named `test-sysmap-publish.py` is not destructive for its name); a repo's `risky_paths` still judge the paths.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `workflow-delivery` | Skill | The skill that carries CBS-1 (now SIZE-2); built (`skills/workflow-delivery/scripts/sizing.py` line 2). | Run the command in the section below. |

### System diagram

```text
[Skill: workflow-delivery | the agent session] --CBS-1 (now SIZE-2): built--> (the owner)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

CBS-1 (now SIZE-2) is built (`skills/workflow-delivery/scripts/sizing.py` line 2). This page and the feature page [Checks-by-size](Checks-by-size) hold the description.

Each requirement and how it is delivered:

- CBS-1: Checks by goal size: one table says which checks each size runs. Built (`skills/workflow-delivery/scripts/sizing.py` line 2); its id is now SIZE-2.

### Skill: workflow-delivery
- **Say:** none
- **Command:** `/workflow-delivery step SLUG STEP`

## URLs and deployments

- Wiki: [Checks-by-size](https://github.com/jcl2018/agent-workflow-template/wiki/Checks-by-size)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Links

- PRD page: [Checks-by-size](Checks-by-size)
- Backlog: [Backlog](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept v120-merge-gap-fresh-reader-2@06e35ff4c -->
