# Adoption: any repo adopts the template and stays current
Principle: 7 Reproducible, portable and adoptable

Principle 7, Reproducible, portable and adoptable · approved by you on 11-24 · 2 of 3 tools adopted, 0 in use today

*What it is:* A tool of its own, plus an update routine in each adopting repo.

### Problem

- I can't give the loop to another repo of mine without copying files by hand.
- A repo that copied the files once falls behind the template, with nothing to say so.

### Where it runs

| Where | What happens there |
|---|---|
| As a tool | One command adopts a repo, through Copier. |
| In the adopting repo, on each template release | Renovate opens one update pull request. |
| In the adopting repo's health | Health fails a repo that has fallen behind. |

### Functional requirements

- **ADOPT-1** (New) Any repo adopts the template with one safe command, run through Copier. A second run changes nothing.
- **ADOPT-2** (New) An adopted repo holds only its own data and records its template version. A file the template owns can't be edited there: the change goes to the template as a pull request.
- **ADOPT-3** (New) Renovate opens one pull request for each new template release, naming the old and new versions. A green minor update merges by itself, and a major waits for me.

### Non-functional requirements

- **ADOPT-4** (New, Sensed) An adopting repo further behind the template than `1 minor version` fails its health as behind the template.
- **ADOPT-5** (New, Fast) An update pull request opens in an adopting repo within `1 hour` of a template release.

### Non-goals

- It doesn't write the adopting repo's own pages, briefs or settings.
- It never copies secrets or private names into another repo.
- It doesn't adopt a repo I haven't asked for.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| ADOPT-1 | Adoptions that changed on a second run. | 0 | Adoption is by hand only. |
| ADOPT-2 | Template-owned files edited in an adopting repo. | 0 | Not measured yet. |
| ADOPT-3 | Template releases with no update pull request in an adopting repo. | 0 | The updater is home-made. |
| ADOPT-4 | Adopting repos behind by more than the limit. | 0 | Not measured yet. |
| ADOPT-5 | Share of template releases whose update pull request opened within the limit. | At least `9 in 10` | Never. Updates are by hand. |

### Tests

| ID | Test |
|---|---|

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `template_lag_max` | 1 minor version | An adopting repo further behind the template than this fails health. |
| `template_update_limit` | 1 hour | An update pull request opens within this of a template release. |

### Reference

- adopted: [Copier](https://copier.readthedocs.io/) Adopts the template and applies its updates. Not in use yet.
- adopted: [Renovate](https://docs.renovatebot.com) Opens the update pull request for each template release. Not in use yet.
- adapted: [GitHub template repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template) A repo started from a template.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
