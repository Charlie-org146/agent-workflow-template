#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-monitoring/scripts/machines.py skills/workflow-monitoring/scripts/machines_snapshot.py skills/workflow-monitoring/scripts/email_sources.py
"""machines-snapshot-roundtrip (hourly-email-live-sources, done line 3): a SNAPSHOT carries each goal's worker, ETA, hold_at, held_at,
last-word time and active minutes spent; published to a local bare origin, fetched by a second clone and read back by the hourly
email's reader, every field is equal. A snapshot written by older code, without those fields, reads as unreadable, never as a guess.
Two toy clones of one bare origin; no network."""
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.join(HERE, "..", "..", "skills", "workflow-monitoring", "scripts")
FAILS = []


def check(name, ok, seen=""):
    print(("PASS: " if ok else "FAIL: ") + name)
    if not ok:
        FAILS.append(name)
        os.environ.get("TOY_DEBUG") and print("   DEBUG", str(seen)[:2000])


def git(cwd, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run(["git", "-c", "commit.gpgsign=false"] + list(args), cwd=cwd, env=env, capture_output=True, text=True)


def iso(at):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    tmp = os.path.realpath(tmp)
    origin, mac, pc = (os.path.join(tmp, n) for n in ("origin.git", "mac", "pc"))
    git(tmp, "init", "-q", "--bare", "-b", "main", origin)
    for clone in (mac, pc):
        git(tmp, "clone", "-q", origin, clone)
    with open(os.path.join(tmp, "flow.json"), "w") as f:
        json.dump({"machine_sync": True}, f)
    os.environ.update(LOOP_FLOW=os.path.join(tmp, "flow.json"), LOOP_MACHINE_NAME="mac-fixture", HOME=tmp, USERPROFILE=tmp)
    for name in ("LOOP_ROLE", "LOOP_POD_ID", "CLAUDE_SESSION_ID", "LOOP_SESSION_QUIET"):
        os.environ.pop(name, None)
    loop = os.path.join(mac, ".git", "loop")
    os.makedirs(os.path.join(loop, "runs"))
    now = time.time()
    held = {"slug": "rt-held", "goal": "g", "status": "running", "step": "build", "worker": "session", "session": {"name": "w-held"}, "updated": iso(now - 120)}
    full = {"slug": "rt-goal", "goal": "g", "status": "running", "step": "review", "worker": "session", "session": {"name": "rt-worker"},
            "eta": {"minutes": 100}, "eta_extend": [{"by": 20}], "hold_at": iso(now - 600), "updated": iso(now - 60), "log": [iso(now - 45 * 60) + " start review"]}
    for run in (held, full):
        with open(os.path.join(loop, "runs", run["slug"] + ".json"), "w") as f:
            json.dump(run, f)
    with open(os.path.join(loop, "held.json"), "w") as f:
        json.dump({"rt-held": iso(now - 300)}, f)
    sys.path.insert(0, os.path.abspath(MON))
    import machines  # noqa: E402
    os.chdir(mac)  # the snapshot finds the runs from the git dir as git names it, relative to where it runs: the repo top, as the check-in runs it
    snap = machines.snapshot(mac, {})
    os.chdir(tmp)
    goals = {g["slug"]: g for g in snap.get("goals", [])}
    g = goals.get("rt-goal", {})
    check("the SNAPSHOT carries each goal's worker, ETA (with its extension), hold_at, last-word time and active minutes spent",
          g.get("worker") == "session rt-worker" and g.get("eta") == 120 and g.get("hold_at") == full["hold_at"] and g.get("held_at") == ""
          and g.get("last") == full["updated"] and isinstance(g.get("spent"), int) and 44 <= g["spent"] <= 46, g)
    check("held_at comes from the held file, as the board reads it", goals.get("rt-held", {}).get("held_at") == iso(now - 300), goals.get("rt-held"))
    check("the old fields stay as they were", all(goals.get(s, {}).get(k) == v for s, k, v in (("rt-goal", "status", "running"), ("rt-goal", "step", "review"), ("rt-goal", "moved_to", ""))) and snap.get("machine") == "mac-fixture", snap)
    ok = machines.write_ref(machines.SNAP + "mac-fixture", snap, "", mac)
    got, _ = machines.read_ref(machines.SNAP + "mac-fixture", pc)
    check("published to origin and fetched by the other clone, the SNAPSHOT is equal, every new field included", ok and got == json.loads(json.dumps(snap)), got)
    try:
        import email_sources  # noqa: E402  guarded: absent on 63269c7f0, where these cases are red, not an ImportError
    except ImportError:
        email_sources = None
    os.environ["LOOP_MACHINE_NAME"] = "pc-fixture"
    rows, errs, note = email_sources.peers(pc, now, {}) if email_sources else ([], ["no reader"], "")
    back = {g["slug"]: g for _, _, g in rows}
    check("the hourly email's reader reads the fetched SNAPSHOT back field for field", not errs and not note and back == goals, (errs, note, back))
    old = dict(snap, goals=[{k: v for k, v in x.items() if k in ("slug", "status", "step", "moved_to")} for x in snap["goals"]])
    blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=pc, input=json.dumps(old), capture_output=True, text=True).stdout.strip()
    git(pc, "update-ref", machines.SNAP + "mac-fixture", blob)
    rows, errs, note = email_sources.peers(pc, now, {}) if email_sources else ([], [], "")
    check("a SNAPSHOT from older code, without the new fields, reads as that machine unreadable, not as a guess", not rows and errs == ["mac-fixture's records are not readable here (old snapshot)"], (rows, errs))

print("ALL PASS" if not FAILS else "FAILED: %d" % len(FAILS))
sys.exit(1 if FAILS else 0)
