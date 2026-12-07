#!/usr/bin/env python3
"""Two ETA rows for live goals (v120-goal-records): eta-edited (FAIL: the stored ETA was changed from the figure frozen at the start, with no
owner record) and eta-drift (WARN: the goal file and the run record name two ETAs, with both figures). The checks live in the delivery skill's
records.py, read by path like auto.py is. Imported by rules.py; no command of its own. Standard library only."""
import glob
import importlib.util
import os

LIVE = ("running", "waiting", "failed", "stopped")


def records():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, "workflow-delivery", "scripts", "records.py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location("health_records", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rows(root, auto):
    """(rule, level, text) for each live goal's edited or drifting ETA; auto is the monitoring script's module."""
    held, out = records(), []
    for path in sorted(glob.glob(os.path.join(auto.loop_dir(root), "runs", "*.json"))) if held else []:
        run = auto.bs.read_json(path)
        if not isinstance(run, dict) or not run.get("slug") or run.get("status") not in LIVE:
            continue
        edited, drift = held.eta_edited(auto.eta_seen(root, run)), held.eta_drift(run)
        edited and out.append(("eta-edited", "FAIL", "%s has a stored ETA of %dm, edited from the %dm frozen at its start, with no owner record (ETA_EDITED)" % (
            run["slug"], edited[1], edited[0])))
        drift and out.append(("eta-drift", "WARN", "%s ETA_DRIFT: its goal file says %dm and its run record says %dm" % (run["slug"], drift[0], drift[1])))
    return out
