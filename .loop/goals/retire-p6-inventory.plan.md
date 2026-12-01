# Plan: retire-p6-inventory

Files: docs/inventory/Principle-6-inventory.md
Lines: 650
Gates: private-name check on the page before commit
Classes: private data (the page must hold no private name, only kinds); security settings (read-only, none changed)

## Scope
One new read-only inventory page. No code, setting, row, hook, ruleset or other page changes; nothing under skills/workflow-monitoring, page.py, page_text.py, hourly.py, proctree.py, goal.py, .loop/plan.md, .loop/tasks or docs/wiki/How-to-use-Monitoring.md is touched. No network, no --live, no push by me. Private names appear by kind only (a downstream repo name, a person, a mail address, a home path, a key), never the word and never the list's contents. Never read or print secrets, mail.env or flow.json.

## Steps
1. List the requirement ids from docs/wiki/spec-SAFE.md (SAFE-1..3), spec-SCAN.md (SCAN-1..3), spec-GUARD.md (GUARD-1..3) and spec-ACCS.md (ACCS-1..5), with the one-line statement of each. Order: SAFE and its dependents first, then SCAN, GUARD, ACCS.
2. For each id enumerate its enforcers by kind, each with file and line or a setting name, found by read-only grep and reading: (a) code and checks (skills/workflow-delivery/scripts/private.py, safety_scan.py, guards.py; skills/workflow-monitoring govern_hook.py and reply_hook.py; the health guard reads); (b) hooks (git hooks and the Claude hooks the repo installs); (c) CI steps (.github/workflows/*.yml, permissions blocks, the workflows that rerun the hooks' checks); (d) rulesets and GitHub settings (main and production rulesets, secret scanning, push protection): no network, so each is named with where it is documented in the repo and marked `live value not queried`; (e) regression rows (.loop/regression.tsv rows whose criterion is one of these ids, plus rows whose command runs private.py, safety_scan.py or guards.py; counts recomputed at build time, not trusted from the starting list); (f) record paths (the start-item review, ruled closes, the console's C-records, owner-only safety approvals); (g) goals (running and queued, by slug, from .loop/goals and the queue).
3. For each entry state, in plain words, what turning it off exposes in practice (from the goal's own exposure text, checked against the code) and which running or queued goals depend on it, named by slug (owner-pending-never-auto-2, v110-plan-ahead-owner-2, template-pictures, email-page, email-hourly, row-approval-names-change and every goal's start review are the starting list; the page adds any others found).
4. Write docs/inventory/Principle-6-inventory.md. State its limits: live GitHub settings not queried; counts are as of the head named on the page.
5. Run the repo's private-name check on the page before commit (never reading its pattern list); it must pass. Commit the page.
6. Check done line 3: `git diff --name-only origin/main...HEAD` (no fetch; record `git rev-parse origin/main`) lists only the page and this goal's two files plus any tool-written goal bookkeeping named in the reply; `git status --porcelain` is clean. `docs.py check` does not flag the page (it sits outside docs/wiki).
7. Done line 4: the package and suite line is the delivery lane's own result for the final head; a partial lane run is called partial.

## Out of scope
Changing or retiring any enforcer; the renumbering of principles 7-9; any decision about keeping or dropping a check (each dependent goal decides for itself).
