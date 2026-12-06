# Plan notes: v120-cover-skips

## ETA record

goal.py new wrote `- ETA: 265 active minutes (estimate 209m plus a 25% margin)`. Cause: fit_budget.eta_line(fields) prints the figure the monitor's eta_new computed at freeze from the three done lines and three touched files; it does not know the scope the approved text carries. The approved text sets 225 active minutes, and the commit after the freeze made the goal file byte-identical to it. If a later step rewrites the ETA, the build stops and reports.
