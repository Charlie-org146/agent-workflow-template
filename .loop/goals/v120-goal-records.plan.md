# Plan record: v120-goal-records

## ETA note

The approved goal text states an ETA of 450 active minutes (estimate 360m plus a 25% margin). goal.py new does not take an ETA flag: during the freeze, `frozen_fields` in fit_budget.py calls the ETA estimator (`eta_new`, from the monitoring skill) with the done lines, the Touches list and the configured budget, and `fit.eta_line` printed the result, 305 active minutes (243m plus a 25% margin), into the freeze commit and the run record. The goal file line is restored to the approved 450 by the console's ruling. The run record's stored ETA still holds the tool's 305 figure; the ETA record work of this goal (done line 3) must keep the two from drifting silently.
