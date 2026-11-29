# Package: one versioned package runs the same loop in every agent
Principle: 7 Reproducible, portable and adoptable

Principle 7, Reproducible, portable and adoptable · approved by you on 11-24 · 2 of 3 tools adopted, 2 in use today

*What it is:* Built at a release cut, installed at machine setup.

### Problem

- The loop only works on the machine and repo it grew up on.
- Two agents given the same skills shouldn't run two different loops.

### Where it runs

| Where | What happens there |
|---|---|
| At a release cut | The release workflow builds the package and attaches it to the GitHub Release. |
| At machine setup, and at each update | A machine in an adopting repo installs the version that is on production. |
| In every session | The agent, Claude Code or Codex, runs the same steps from the same package. |

### Functional requirements

- **PACK-1** (New) The loop ships as one versioned package of skills in the Agent Skills format, built by the release workflow and attached to each GitHub Release.
- **PACK-2** (New) The package works out of the box in each supported agent, Claude Code and Codex, and every agent runs the same steps, checks and records.
- **PACK-3** (New) A machine in an adopting repo installs only a version that is on production. The template's own machine runs main. Each says which version it runs.

### Non-functional requirements

- **PACK-4** (New, Portable) The same inputs give the same result on any machine: replaying a recorded toy goal on a second machine matches the golden result.

### Non-goals

- It doesn't set up a machine (Machines does).
- It doesn't adopt the template into another repo (Adoption does).
- It doesn't support an agent until a test proves the loop in it.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| PACK-1 | Releases with no package attached. | 0 | The release workflow already builds the package and attaches it. |
| PACK-2 | Supported agents in which a fresh install fails its first toy goal. | 0 | Not measured yet. |
| PACK-3 | Machines in adopting repos running something that isn't on production. | 0 | There is no production branch. |
| PACK-4 | Replays that differ from the golden result. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| PACK-1 | Every GitHub Release carries one package with its version stamped in. |
| PACK-1 | Two installs of one version are the same byte for byte. |
| PACK-2 | A fresh install runs a toy goal to a pull request in Claude Code, and again in Codex. |
| PACK-3 | A machine in an adopting repo, asked to install from main, refuses. |
| PACK-3 | The board shows each machine's version. |
| PACK-4 | A replay on a second machine matches the golden result, apart from clock times. |

### Settings

- This feature names no setting.

### Reference

- adopted: [Agent Skills format](https://agentskills.io/) The package's format. In use today.
- adopted: [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) The package is attached to each release. In use today.
- adapted: [Jest snapshots](https://jestjs.io/docs/snapshot-testing) The golden result a replay must match.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
