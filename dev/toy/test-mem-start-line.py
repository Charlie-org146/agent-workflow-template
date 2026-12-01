#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-regression/scripts/memline.py skills/workflow-regression/scripts/lanestop.py skills/workflow-regression/scripts/lanes_cli.py skills/workflow-regression/scripts/runs.py skills/workflow-monitoring/scripts/replan.py skills/workflow-monitoring/scripts/board_status.py skills/workflow-monitoring/scripts/graph.py skills/workflow-setup/scripts/settings.py
"""mem-start-line (MACHINE-5): new work starts only inside the memory start line (25% free), a running lane stops when swap
passes 95%, a reading is the lower of two a gap apart, the settings move the line, a held goal names its limit. Fake readings
only (LOOP_FREE_PCT, LOOP_SWAP_PCT); the clock is injected by writing stored readings; the gap is 0.2 s. No lane, no real memory."""
import json
import os
import subprocess
import sys
import tempfile
import time

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for part in ("workflow-regression", "workflow-monitoring", "workflow-setup", "workflow-delivery"):
    sys.path.insert(0, os.path.join(root, "skills", part, "scripts"))
os.environ.pop("LOOP_ROLE", None)
for key in ("LOOP_FREE_GB", "LOOP_MACHINE", "LOOP_FREE_PCT", "LOOP_SWAP_PCT"):
    os.environ.pop(key, None)
os.environ["LOOP_MEMLINE_GAP"] = "0.2"
fails = 0


def check(ok, what):
    global fails
    print("%s: %s" % ("PASS" if ok else "FAIL", what))
    fails += not ok


repo = tempfile.mkdtemp(prefix="memline-")
subprocess.run(["git", "init", "-q", repo], check=True)
os.makedirs(os.path.join(repo, ".loop"))
os.chdir(repo)
store = os.path.join(repo, ".git", "loop", "memline.json")

import memline  # noqa: E402
import replan  # noqa: E402


def fake(free, swap=None):
    os.environ["LOOP_FREE_PCT"] = str(free)
    os.environ["LOOP_SWAP_PCT"] = "" if swap is None else str(swap)
    if swap is None:
        os.environ.pop("LOOP_SWAP_PCT")


def seed(free, swap, age):
    """A stored reading `age` seconds old: the injected clock."""
    os.makedirs(os.path.dirname(store), exist_ok=True)
    json.dump({"free": free, "swap": swap, "at": time.time() - age}, open(store, "w"))


def hold(cfg=None, wait=False):
    return memline.hold(repo, cfg or {}, wait)


# Done line 1: the start line holds a start at 24% free and lets it through at 26 and 25; swap is not a start gate.
fake(26, 94)
seed(26, 94, 0.3)
check(hold() == "", "26% free with swap 94% holds nothing")
fake(24, 50)
seed(24, 50, 0.3)
text = hold()
check(text == "memory start line: 24% free (held; starts at 25% free; setting memory_start_line)", "24%% free holds with the exact text: %s" % text)
fake(25, 50)
seed(25, 50, 0.3)
check(hold() == "", "25% free is inside the line")
fake(26, 99)
seed(26, 99, 0.3)
check(hold() == "", "swap at 99% does not hold a start")

# the held text through the callers, and floor 0 does not turn the line off
fake(24, 50)
seed(24, 50, 0.3)
check(replan.memory_hold({"min_free_memory_gb": 0}).startswith("memory start line: 24% free"), "min_free_memory_gb 0 does not turn the start line off")
import graph  # noqa: E402
goals = [{"slug": "a-goal", "depends": []}, {"slug": "b-goal", "depends": []}]
seed(24, 50, 0.3)
start, held = graph.ready(goals, {}, 0, {}, "")
check(not start and len(held) == 2 and held[0][1].startswith("memory start line: 24% free"), "graph.ready holds both goals with the memory start line text: %s" % held[:1])
fake(26, 50)
seed(26, 50, 0.3)
start, held = graph.ready(goals, {}, 0, {}, "")
check(len(start) == 2, "at 26% free every ready goal gets a worker in the same pass")
fake(26, 50)
start, held = graph.ready(goals, {}, 1, {}, "")
check(len(start) == 1 and "lane_limit sets how many lanes run at once" in held[0][1] and "0 is unlimited" in held[0][1] and "one heavy job" not in held[0][1], "a goal held by full slots names the lane_limit capacity and that 0 is unlimited: %s" % held[:1])

# graph.ready pairs too (TD2744): a start decides on the lower of two readings, a first start waits one interval
def pair_start(first, second):
    seq = [first, second, second]
    real = memline.read
    memline.read = lambda: (float(seq.pop(0)), 50.0) if seq else (float(second), 50.0)
    try:
        os.path.exists(store) and os.remove(store)
        began = time.time()
        got = graph.ready(goals, {}, 0, {}, "", pair=True)
        return got, time.time() - began
    finally:
        memline.read = real


(start, held), took = pair_start(20, 40)
check(not start and held[0][1].startswith("memory start line: 20% free"), "a low reading then a high one cannot start work (the lower rules): %s" % held[:1])
(start, held), took = pair_start(40, 20)
check(not start and held[0][1].startswith("memory start line: 20% free"), "a high reading then a low one cannot start work (the lower rules)")
(start, held), took = pair_start(40, 40)
check(len(start) == 2 and 0.15 < took < 3, "two high readings start every ready goal, and a first start waits one interval (%.2f s)" % took)
os.environ["LOOP_FREE_PCT"] = "24"
os.environ["LOOP_SWAP_PCT"] = "50"
seed(24, 50, 0.05)
start, held = graph.ready(goals, {}, 0, {}, "")
check(len(start) == 2, "a display call (pair false) never sleeps and never holds on one reading")

# Done line 2: a reading is the lower of two a gap apart
fake(20, 90)
seed(30, 96, 0.3)
check(memline.steady(repo, False)[:2] == (20, 90), "30 then 20 free, 96 then 90 swap gives 20 and 90 (the lower of the two)")
seed(10, 50, 0.3)
fake(40, 50)
check(memline.steady(repo, False)[0] == 10, "a dip to 10 then 40 gives 10")
fake(24, 50)
os.remove(store)
check(memline.steady(repo, False)[2] is False and hold() == "", "one reading with nothing stored never holds (wait false)")
seed(24, 50, 0.1)
check(memline.steady(repo, False)[2] is False, "a stored reading under one gap old is not a pair")
for what, write in (("corrupt", lambda: open(store, "w").write("{not json")), ("empty", lambda: open(store, "w").write("")),
                    ("wrong types", lambda: open(store, "w").write('{"free": "x", "swap": [], "at": "y"}')),
                    ("future", lambda: seed(24, 50, -500)), ("old", lambda: seed(24, 50, 50))):
    write()
    check(memline.steady(repo, False)[2] is False, "a %s stored reading is not a pair and never raises" % what)
started = time.time()
fake(24, 50)
os.remove(store)
check(hold(wait=True).startswith("memory start line: 24% free"), "wait true takes a second reading and holds at 24%")
check(0.15 < time.time() - started < 3, "a cold wait sleeps one gap once")

# fail open: no reading never holds or stops
for key in ("LOOP_FREE_PCT", "LOOP_SWAP_PCT"):
    os.environ.pop(key, None)
os.environ["LOOP_FREE_GB"] = "1"
check(hold(wait=True) == "" and memline.swap_stop(repo, {}) == "", "a toy faking GB reads no percent: nothing held or stopped")
del os.environ["LOOP_FREE_GB"]
os.environ["LOOP_SWAP_PCT"] = "abc"
os.environ["LOOP_FREE_PCT"] = "-5"
check(memline.read() == (None, None) and hold(wait=True) == "", "unreadable or negative numbers never hold")
fake(26)
check(memline.read() == (26.0, None) and memline.swap_stop(repo, {}) == "", "one unreadable number leaves the other deciding, and swap None never stops")

# Done line 1, the stop: swap over 95 stops, 95 is inside, a single swing never stops
fake(26, 96)
check(memline.swap_stop(repo, {}).startswith("swap at 96% (stop at 95%)"), "swap at 96% stops a running lane")
fake(26, 95)
check(memline.swap_stop(repo, {}) == "", "swap at 95% is inside")
fake(26, 95.7)
check(memline.swap_stop(repo, {}) == "swap at 96% (stop at 95%)", "swap at 95.7% stops and reads 96%, never 95")
state = {"n": 0}
real_read = memline.read


def swing():
    state["n"] += 1
    return (26.0, 98.0 if state["n"] == 1 else 50.0)


memline.read = swing
check(memline.swap_stop(repo, {}) == "", "one reading of 98 followed by 50 never stops")
memline.read = real_read
start = time.time()
fake(26, 40)
check(memline.swap_stop(repo, {}) == "" and time.time() - start < 0.15, "swap under the stop costs no sleep")

# Done line 4: the settings move the line with no code change
fake(30, 91)
seed(30, 91, 0.3)
check(hold({"memory_start_line": "40% free"}) .startswith("memory start line: 30% free (held; starts at 40% free"), "memory_start_line 40% free holds at 30%")
check(memline.swap_stop(repo, {"memory_swap_stop": 90}).startswith("swap at 91% (stop at 90%)"), "memory_swap_stop 90 stops at 91%")
check(memline.line({"memory_start_line": "abc", "memory_swap_stop": "x"}) == (25, 95), "unreadable settings fall back to 25 and 95")
check(memline.line({}) == (25, 95) and memline.line({"memory_start_line": "0% free"})[0] == 0, "a missing key is the default and 0% free never holds")
fake(0, 50)
seed(0, 50, 0.3)
check(hold({"memory_start_line": "0% free"}) == "", "0% free as the line never holds")
check(memline.line({"memory_swap_stop": "100%"})[1] == 100 and memline.line({"memory_start_line": " 30 % FREE "})[0] == 30, "the grammar takes capitals, spaces and a percent sign")
import settings  # noqa: E402
names = [row[0] for row in settings.SETTINGS_ROWS] if hasattr(settings, "SETTINGS_ROWS") else []
src = open(os.path.join(root, "skills", "workflow-setup", "scripts", "settings.py")).read()
check('"memory_start_line", REPO, "25% free"' in src and '"memory_swap_stop", REPO, 95' in src, "settings.py has both rows with the defaults 25% free and 95")
cfg = json.load(open(os.path.join(root, ".loop", "config.json")))
check(cfg.get("memory_start_line") == "25% free" and cfg.get("memory_swap_stop") == 95 and cfg.get("min_free_memory_gb") == 3.0, "config.json holds the two keys and keeps the GB floor")

# Parsers on recorded real output
check(memline.parse_mac("System-wide memory free percentage: 40%", "vm.swapusage: total = 2048.00M  used = 1221.50M  free = 826.50M  (encrypted)") == (40.0, 100 * 1221.5 / 2048), "recorded macOS output")
check(memline.parse_mac("System-wide memory free percentage: 40%", "vm.swapusage: total = 2.00G  used = 1024.00M  free = 1.00G")[1] == 50.0, "the G unit and mixed units")
check(memline.parse_mac("x", "y") == (None, None), "changed macOS text reads None")
check(memline.parse_mac("System-wide memory free percentage: 40%", "vm.swapusage: total = 0.00M  used = 0.00M  free = 0.00M")[1] == 0.0, "swap total 0 is swap 0")
meminfo = "MemTotal:       16000000 kB\nMemAvailable:    4000000 kB\nSwapTotal:             0 kB\nSwapFree:              0 kB\n"
check(memline.parse_linux(meminfo) == (25.0, 0.0), "recorded Linux meminfo, no swap is swap 0")
check(memline.parse_linux(meminfo.replace("SwapTotal:             0", "SwapTotal:       1000").replace("SwapFree:              0", "SwapFree:         100"))[1] == 90.0, "Linux swap percent")

# A lane about to run rows waits at 24% free and exits 6 with no try used (MEMORY_WAIT), and runs at 26%
code = ("import sys; sys.path[:0]=%r; import lanes_cli; lanes_cli.wait_memory(%r)" % ([os.path.join(root, "skills", "workflow-regression", "scripts")], repo))
env = dict(os.environ, LOOP_FREE_PCT="24", LOOP_SWAP_PCT="50", LOOP_MEMORY_WAIT_SECONDS="1", LOOP_MEMLINE_GAP="0.1", LOOP_LANES_DIR=tempfile.mkdtemp())
done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=repo)
check(done.returncode == 6, "a lane at 24%% free waits then exits 6 (rc %d)" % done.returncode)
env.update(LOOP_FREE_PCT="26")
done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=repo)
check(done.returncode == 0, "a lane at 26% free and swap 50% runs")
env.update(LOOP_SWAP_PCT="96")
done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=repo)
check(done.returncode == 6, "no new lane starts while swap is over the stop (rc %d)" % done.returncode)

# The stop inside a lane: rows already run stay, the rest are left, the exit is 6 and the note starts with MEMORY_WAIT
os.makedirs(os.path.join(repo, ".loop"), exist_ok=True)
note = os.path.join(repo, "note.txt")
code = ("import sys; sys.path[:0]=%r; import runs, lanestop, slots; "
        "print('HALT', lanestop.halted(%r), lanestop.halted(%r), lanestop.TEXT)" % ([os.path.join(root, "skills", "workflow-regression", "scripts")], repo, repo))
env = dict(os.environ, LOOP_FREE_PCT="26", LOOP_SWAP_PCT="97", LOOP_MEMLINE_GAP="0.1", _LOOP_LANE_NOTE=note)
done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=repo)
check("SWAP_STOP: swap at 97% (stop at 95%)" in done.stdout and "HALT True True" in done.stdout, "lanestop announces the stop once and keeps the rest left: %s" % done.stdout[-120:])
check(os.path.exists(note) and open(note).read().startswith("MEMORY_WAIT: SWAP_STOP"), "the stop is written as a MEMORY_WAIT note, which lane_run turns into the machine's fault with no try used")
env.update(LOOP_SWAP_PCT="60")
done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=repo)
check("HALT False False" in done.stdout, "swap at 60% never stops the lane")

# Script sizes: every script stays under package.py's cap
big = [f for part in ("workflow-regression", "workflow-monitoring", "workflow-setup", "workflow-delivery")
       for f in (os.path.join(root, "skills", part, "scripts", n) for n in os.listdir(os.path.join(root, "skills", part, "scripts")) if n.endswith(".py"))
       if os.path.getsize(f) >= 20480]
check(not big, "every script is under 20,480 bytes: %s" % big)

print("%d failed" % fails)
sys.exit(1 if fails else 0)
