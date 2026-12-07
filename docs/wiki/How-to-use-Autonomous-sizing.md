<!-- workflow-docs -->
# How to use Autonomous sizing

## What it's for

Autonomous sizing: the loop sizes each goal and picks its checks itself. It is built (`skills/workflow-delivery/scripts/sizing.py` line 2). Reviewed approves the wording; availability is shown separately. This page says what is true today and goes when the feature is built.

In the built sizing code (`sizing.py`), a file name in a goal's Files list is not read as a word of a safety class (a file named `test-sysmap-publish.py` is not destructive for its name); a repo's `risky_paths` still judge the paths.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `workflow-delivery` | Skill | The skill that carries ASZ-1 (now SIZE-1); built (`skills/workflow-delivery/scripts/sizing.py` line 2). | Run the command in the section below. |

### System diagram

```text
[Skill: workflow-delivery | the agent session] --ASZ-1 (now SIZE-1): built--> (the owner)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

ASZ-1 (now SIZE-1) is built (`skills/workflow-delivery/scripts/sizing.py` line 2). This page and the feature page [Autonomous-sizing](Autonomous-sizing) hold the description.

Each requirement and how it is delivered:

- ASZ-1: Autonomous sizing: the loop sizes each goal and picks its checks itself. Built (`skills/workflow-delivery/scripts/sizing.py` line 2); its id is now SIZE-1.

### Skill: workflow-delivery
- **Say:** none
- **Command:** `/workflow-delivery step SLUG STEP`

## URLs and deployments

- Wiki: [Autonomous-sizing](https://github.com/jcl2018/agent-workflow-template/wiki/Autonomous-sizing)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Links

- PRD page: [Autonomous-sizing](Autonomous-sizing)
- Backlog: [Backlog](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept v120-merge-gap-fresh-reader-2@06e35ff4c -->
