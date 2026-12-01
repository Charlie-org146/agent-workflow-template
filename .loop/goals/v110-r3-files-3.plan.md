# Plan: v110-r3-files-3

Copy plan r3's public text and the task 28-30 files into the repo, with a covers() toy. Drafts are named by sha only; no path to them appears in any committed file.

0. Precondition: this branch is cut from main, which holds #6020 (merge commit 95326845edea); `.loop/plan.md` is #6020's r2 copy before the replace.
1. Replace .loop/plan.md with the r3 public draft (sha256 6167e6c121394256cfae7f5c6400213bcdc864f593db77222caa3c234d1fe501). Expect: `shasum -a 256` of the draft equals that full hash, `cmp` draft vs .loop/plan.md prints nothing, and `shasum -a 256 .loop/plan.md` equals it too.
2. Write .loop/tasks/task-28.md, task-29.md, task-30.md from the tasks page (sha256 9c3d47afe2b15a43b1a148c90de8bccbf91f8e0fe2c87ced1167379abfda3ce0, checked before use). Each holds `- Release: v1.1.0`, its `- Goals:` line listing ONLY its own goals (6, 3, 3), the exact line `- Page: tasks-28-30 | 9c3d47afe2b15a43b1a148c90de8bccbf91f8e0fe2c87ced1167379abfda3ce0 | o1266`, and `- Lines <goal>: [...]` for ALL 12 page goals, byte-exact to the page, because task_record checks every heading of the one shared page against the file's Lines. Expect: each file has 12 Lines lines, the three files' Lines are identical, and each Lines value equals the page's done lines for that goal.
3. A toy dev/toy/test-r3-task-files.py (fixtures only, temp dir outside the repo, no network): a fixture page is built from the committed Lines and its sha is swapped into the Page line of fixture copies; a fixture ledger row names task-28, task-29 and task-30 with a sha256 token. It shows covers() opens each of the 12 goals only through its own task file; a goal in no Goals line refuses; a goal on two task files refuses ("is on 2 task files"); changing one Lines entry in any file refuses that file's goals and no other task's; wrong page sha, wrong record and missing sha token refuse. It is seen red first on a tree without the files.
4. .loop/regression.tsv gets one row (r3-task-files) for the toy, added by regression.py add, and .loop/regression-relevel.tsv its default level row; nothing else in either changes.
5. Before commit: grep every staged file for the three path markers named in the build brief: an absolute home path, a tilde path and the drafts folder name (counts 0), run `private.py scan --base origin/main` and the commit hook's own scan; if anything trips, stop and report before committing. Check commit messages for path markers.
6. `git diff --name-only origin/main...HEAD` equals exactly: .loop/plan.md, .loop/tasks/task-28.md, task-29.md, task-30.md, dev/toy/test-r3-task-files.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/goals/v110-r3-files-3.plan.md and .loop/goals/v110-r3-files-3.md; `git status --porcelain` shows no untracked strays (no bytecode).
7. Done line 4, the package line, is produced by goal.py's own pr step. The PR notes say why every task file carries all 12 Lines (one shared page; task_record checks every heading) and name the task_record fix as a v1.2.0 carry.

Files: .loop/plan.md, .loop/tasks/task-28.md, .loop/tasks/task-29.md, .loop/tasks/task-30.md, dev/toy/test-r3-task-files.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 400
Gates: none
Classes: none
