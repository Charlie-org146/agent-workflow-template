# owner-pending-never-auto-2 notes

- C867. Order: right after v110-plan-ahead-owner-2, ahead of other PC work except one downstream goal's qa.
- Fixture (generic form of a live case, 2026-11-30): with .loop/config.json "auto_approve": false, `flow.py <goal> review` printed
  `AUTO-APPROVED <goal> review: the owner decides whether X must also appear in Y or whether Z is enough`
- plan text after the record: 3c7f41544, 9b8f38bd8, 7516752e0; read LOW-only; re-record refused (NOT_RUN_BY_FLOW, step already build)
