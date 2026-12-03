# Codex workers: Codex goes first, Claude's limit is spared
Principle: 4 Cheap

Principle 4, Cheap · a draft from 12-02, not approved · 1 of 1 tools adopted, 1 in use today

*What it is:* The rule that picks Codex or Claude for each worker step. It has no command of its own; it runs inside goal routing.

### Problem

- In my words (12-02): "I want you to use up their token there", because of the Claude token limit.
- Today Codex runs only as a fallback after Claude hits its limit, and no one reads Codex's own remaining limit.
- Codex's sandbox limits writes, not reads: on 12-02 a Codex step read a made-up file outside its folder and printed a made-up token from its environment.

### Where it runs

| Where | What happens there |
|---|---|
| When a step is routed | Codex is picked first unless the step is on the Claude-only list or Codex's limit is spent. |
| While a step runs | The worker records which agent ran it and its tokens. |
| When Codex hits its limit | The step moves to Claude and says so. |
| In the check-in | Both limits show, and the share of steps Codex ran. |

### Functional requirements

- **CDX-1** (New) Every worker step runs on Codex first, except the steps on one Claude-only list I approve, which starts as `plan review, done review`. A step moves to Claude only when Codex can't start, fails its own checks twice, or has no limit left.
- **CDX-2** (New) Before routing, the worker reads Codex's remaining limit and reset time from Codex itself. Under `10%` left, the step starts on Claude. When the limit can't be read, the step still starts on Codex, and the check-in says the limit is unread.
- **CDX-3** (New) A Codex step runs the same steps, checks and records as a Claude step. It reads and writes none of my files outside its worktree, its commands have no network access, its environment holds no store path and no token, and it can't push, merge or post.
- **CDX-4** (New) Codex works only on repos I name in one setting. A private repo is added only by my own typed yes, as a privacy choice, because its code then goes to a second provider.
- **CDX-5** (New) Each step that moves from Codex to Claude records why, and the move shows in the check-in.

### Non-functional requirements

- **CDX-6** (New, Cheap) The check-in shows, computed and never typed: Codex's limit used and its reset, Claude's weekly use, and the share of worker steps Codex ran this week.

### Non-goals

- It doesn't pick the model or effort within an agent (Agent profiles, MEANS-2; Claude workers stay on Sonnet, low).
- It doesn't change what a step does or its checks (Goals).
- It doesn't run the governing or console sessions on Codex, or a helper launched from a Claude step: that helper uses its launcher's model.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| CDX-1 | Worker steps off the Claude-only list that ran on Claude while Codex had limit left. | 0 | All worker steps run on Claude first. |
| CDX-2 | Codex steps started with the limit under the floor. | 0 | Not measured yet; the limit isn't read. |
| CDX-3 | Codex steps that read outside their worktree, reached the network, saw a store path or token, or pushed, merged or posted. | 0 | Reads and the environment aren't limited today. |
| CDX-4 | Steps run on Codex in a repo not named in the setting. | 0 | Not measured yet. |
| CDX-5 | Moves from Codex to Claude with no reason recorded. | 0 | Not measured yet. |
| CDX-6 | Check-ins missing Codex's limit, Claude's use or the Codex share. | 0 | The check-in shows neither limit. |

### Tests

| ID | Test |
|---|---|
| CDX-1 | A step not on the Claude-only list starts on Codex. |
| CDX-1 | A step on the Claude-only list starts on Claude. |
| CDX-1 | A Codex step that fails its checks twice moves to Claude. |
| CDX-1 | With Codex not logged in, the step starts on Claude and records why. |
| CDX-2 | With Codex's limit under `10%`, the step starts on Claude. |
| CDX-2 | With the limit unreadable, the step starts on Codex, moves to Claude if Codex stops for its limit, and the check-in says the limit is unread. |
| CDX-3 | A Codex step passes the same done-line checks as a Claude step on the same toy goal. |
| CDX-3 | A Codex step that tries to push, merge or post is refused, and an open-sandbox profile is refused. |
| CDX-3 | A Codex step can't read a made-up file outside its worktree, and its environment holds no store path or token. |
| CDX-3 | A command in a Codex step that opens a network connection fails. |
| CDX-4 | A repo not named in the setting never starts a Codex step. |
| CDX-4 | A private repo added without my typed yes is refused. |
| CDX-5 | A move to Claude without a recorded reason fails the check. |
| CDX-5 | A move shows in the next check-in. |
| CDX-6 | The check-in shows both limits and the Codex share, and no one types them. |

### Settings

- `codex_repos`: the repos Codex may work on. Value: `agent-workflow-template`.
- `codex_floor`: the share of Codex's limit kept back. Value: `10%`.
- `claude_only_steps`: the steps that always run on Claude. Value: `plan review, done review`, until Codex has finished `5` goals with no review overturned.

### Reference

- adopted: [Codex CLI](https://github.com/openai/codex) The worker agent, run as it is with `codex exec`; in use today as the fallback.

### Revisions

- Draft 1, 2026-12-02: new page from my C1459 words.
