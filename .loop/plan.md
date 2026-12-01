# v1.1.0 plan (owner's approved plan r2, C910, sha256 5f9ca8219a06)

v1.1.0 means: finish what is already building, add one way to see the whole system, retire principle 6, then a minimal release cut. Everything else moves to v1.2.0.

Order: 26, 25, 21, 23, docs-viewer, principle-6-inventory, 22, cut-v110

## Group: See it
18. The whole picture | One board, one map and one spec view for each repo, filled by a script. | v1.1.0
19. The console | One session answers for the owner from written rules; its spec page (CNSL-1 to 10) is still to land. | v1.1.0
25. The picture capability | Pictures at three linked levels, drawn by adopted skills; the drawing is the PRD. | v1.1.0
26. The full-picture hourly email | The hourly email shows every planned task, its goals and what blocks what, from one template file per email. | v1.1.0
- goal docs-viewer | One generated page in the template repo linking every principle and feature page, built or missing, with its pictures. | See it

## Group: Steer it
21. After untested merges | The checks are cleaned up after untested merges; an approval excuses only the change it names. | v1.1.0
- goal principle-6-inventory | The inventory of principle 6, then the goals the owner approves after reading it. | Steer it

## Group: Fast and cheap
1. Fast routine | Every goal sizes itself, asks the owner once at its start, and runs only the checks its size needs. | v1.1.0
2. The spec is in | The 33 approved pages are the spec; old pages point at the new ones. | v1.1.0
3. Side by side | Several goals run at once without the machine running out of memory. | v1.1.0
23. PR-reached rows | A pull request's test record covers exactly the rows it reaches. | v1.1.0
24. Every session has a token budget | Each session's model, context and tokens are read every 15 minutes; governors are capped. | v1.1.0

## Group: Less friction
20. Tests on GitHub | With GitHub available, a goal's full test run happens there, not on the Mac. | v1.1.0
22. A second repo adopts the template | A second repo adopts today's template now. | v1.1.0

## Group: The cut
- goal cut-v110 | When groups 1 to 4 are merged: the version moves to 1.1.0, the changelog lists every merged goal, and a draft release is created. | 16

## Group: Moving to v1.2.0
4. Quick checks | A slip is caught on the machine in a minute, before it costs a pull request. | v1.2.0
5. On GitHub | A goal is an issue and a pull request, a task is an issue, and a release is a milestone. | v1.2.0
6. Settings | Every number is one setting with a default and a reason. | v1.2.0
7. Timed and costed | You can see what each step took and cost. | v1.2.0
8. Pull request tests and the queue | A pull request runs only what it reaches, and merges without waiting. | v1.2.0
9. Identity and guards | The loop works as its own app, and approval is a GitHub review. | v1.2.0
10. Tests on pytest | Every test runs through pytest, marked with what it proves. | v1.2.0
11. Health, reviewer and red team | The loop checks its own rules, and a fresh reviewer gates plans and done reports. | v1.2.0
12. Board and questions | One board shows everything, and a question is one item on it. | v1.2.0
13. Machines and the package | A machine sets up the same way and the package installs from a release. | v1.2.0
14. Adapters | An outside system plugs in without changing the loop. | v1.2.0
15. Adoption | Another repo adopts the template with one command. | v1.2.0
16. Staging, production and the cut | Production holds only what is released. | v1.2.0
17. Decisions | Every choice the spec did not settle is recorded and waits as one issue. | v1.2.0
