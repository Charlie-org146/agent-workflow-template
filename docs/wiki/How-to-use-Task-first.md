<!-- workflow-docs -->
# How to use Task first

## What it's for

Task first: the operation schedules the owner's tasks ahead of fixes to its own tools. It is built (`skills/workflow-monitoring/scripts/schedule.py` line 2). Reviewed approves the wording; availability is shown separately. This page says what is true today and goes when the feature is built.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `workflow-monitoring` | Skill | The skill that carries TSK-1 (now FIRST-1); built (`skills/workflow-monitoring/scripts/schedule.py` line 2). | Run the command in the section below. |

### System diagram

```text
[Skill: workflow-monitoring | the operation session] --TSK-1 (now FIRST-1): built--> (the owner)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

TSK-1 (now FIRST-1) is built (`skills/workflow-monitoring/scripts/schedule.py` line 2). This page and the feature page [Task-first](Task-first) hold the description.

Each requirement and how it is delivered:

- TSK-1: Task first: the operation schedules my tasks ahead of fixes to its own tools. Built (`skills/workflow-monitoring/scripts/schedule.py` line 2); its id is now FIRST-1.

### Skill: workflow-monitoring
- **Say:** none
- **Command:** `/workflow-monitoring operate`

## URLs and deployments

- Wiki: [Task-first](https://github.com/jcl2018/agent-workflow-template/wiki/Task-first)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Links

- PRD page: [Task-first](Task-first)
- Backlog: [Backlog](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept v110-release-free-tag@96d05436e -->

<!-- kept v120-merge-gap-fresh-reader-2@06e35ff4c -->
