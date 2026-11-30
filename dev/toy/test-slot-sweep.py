#!/usr/bin/env python3
# windows: no (flock)
# reads: skills/workflow-regression/scripts/slots.py
"""Issue-5957-adjacent slot race (v110-gate-hygiene, done line 7): 20 lanes use an empty pool for the first time at once, three rounds. A waiter's
own ticket release and another waiter's sweep of the same dead ticket must not crash the queue (a crash made the lane run WITHOUT a slot), and no
two hold the one slot at once. Throwaway pools; no network. A different race from the toy timing in 5957's "collide" text."""
# Value: protects=a lane that waits behind a slot never loses its place to a sweep race; fails_when=slots._first raises FileNotFoundError when its sweep and a holder's own release remove the same dead ticket (red on the old code is PROBABILISTIC: it crashed in 4 of 4 runs here, 2 to 5 of 60 waiters each time, but a run can pass by luck); why_new=the race was unreproduced; seam=none; no_claim=a real second lane process on a loaded machine
import os
import subprocess
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
SLOTS = os.environ.get("SLOTS_DIR") or os.path.join(here, "..", "..", "skills", "workflow-regression", "scripts")
sys.path.insert(0, SLOTS)
sys.dont_write_bytecode = True
import slots  # noqa: E402

if len(sys.argv) > 2 and sys.argv[2] == "child":
    pool = sys.argv[1]
    slots.check(pool)
    seq, tfd, name = slots._ticket(pool, "stress")
    while slots._first(pool) != seq:
        time.sleep(0.005)
    fd, idx = slots._slot(pool, 1, "stress")
    while fd is None:
        time.sleep(0.005)
        fd, idx = slots._slot(pool, 1, "stress")
    t0 = time.time()
    time.sleep(0.03)
    t1 = time.time()
    os.close(fd)
    os.close(tfd)
    try:
        os.unlink(name)
    except OSError:
        pass
    print("OK %r %r" % (t0, t1))
    sys.exit(0)

crashes = overlaps = finished = 0
for _ in range(3):
    pool = os.path.join(tempfile.mkdtemp(prefix="slot-sweep-"), "pool")
    kids = [subprocess.Popen([sys.executable, os.path.abspath(__file__), pool, "child"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             env=dict(os.environ, SLOTS_DIR=SLOTS)) for _ in range(20)]
    outs = [k.communicate() for k in kids]
    spans = sorted(tuple(float(x) for x in o.split()[1:3]) for o, e in outs if o.startswith("OK"))
    finished += len(spans)
    crashes += sum(1 for o, e in outs if "Traceback" in e)
    overlaps += sum(1 for x, y in zip(spans, spans[1:]) if y[0] < x[1])
print("%s: 20 first-use waiters on an empty pool, three rounds: %d finished, %d crashed in the queue sweep, %d overlapping holds of the one slot" %
      ("PASS" if (finished, crashes, overlaps) == (60, 0, 0) else "FAIL", finished, crashes, overlaps))
sys.exit(0 if (finished, crashes, overlaps) == (60, 0, 0) else 1)
