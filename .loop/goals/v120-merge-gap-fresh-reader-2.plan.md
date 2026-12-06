# Plan notes: v120-merge-gap-fresh-reader-2

## ETA record

goal.py new wrote `- ETA: 320 active minutes (estimate 256m plus a 25% margin)`. Cause: fit_budget.eta_line(fields) prints the figure the monitor's eta_new computed at freeze from the four done lines and the nine touched files; it does not know the scope the approved text carries. The approved text sets `- ETA: 600 active minutes (estimate 480m plus a 25% margin)`, and the commit after the freeze made the goal file byte-identical to it. If a later step rewrites the ETA, the build stops and reports.
