#!/usr/bin/env python3
"""The fast item source of page.py (BR-TWO-SOURCES): what waits on the owner, read from the run records alone.

The full check-in costs about 25 s on a busy machine (merge checks per goal), so the 40 s tick cannot render it. This reads the
run records (well under a second) and writes the owner-waiting lines exactly as the check-in does, so an item seen by both sources
has one key and is paged once. Owner-waiting kinds, which come from here: a question a goal asks (waiting), a merge waiting on
review, a stalled goal, a goal whose worker is silent, a goal held with no worker. Every other Needs you line (pool, hook, config,
timer, archive, memory and plan holds, other repos) comes from the full check-in, which the background pass renders every 5 minutes;
those may lag. Its lines go through the same scan, hold and address path as every page."""
import datetime
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import board_lines  # noqa: E402
import board_status as bs  # noqa: E402
import graph  # noqa: E402
import live_board as lb  # noqa: E402
import review_view  # noqa: E402
from board_tasks import quoted  # noqa: E402


GH, BUDGET = 2.0, 5.0  # BR-PAGE-FAST-LIMIT: each gh call is cut at GH seconds and the calls together stop at BUDGET, so a slow GitHub cannot eat the tick
spent = [0.0]


def landed(root, folder, run):
    """True once the goal's pull request is merged on GitHub (the check-in hides such a goal); a merged answer is kept, it never changes."""
    cache, url = os.path.join(folder, "page-merged.json"), run.get("pr")
    seen = bs.read_json(cache) or {}
    if not url or not isinstance(seen, dict):
        return False
    if url not in seen and spent[0] < float(os.environ.get("LOOP_PAGE_GH_BUDGET") or BUDGET):  # past the budget the answer is unknown: not landed, so the page goes
        board_lines.TIMEOUT, began = float(os.environ.get("LOOP_PAGE_GH_LIMIT") or GH), time.time()
        got = board_lines.state(url, root)
        spent[0] += time.time() - began
        if got == "MERGED":
            seen[url] = 1
            with open(cache, "w") as handle:
                json.dump(seen, handle)
    return url in seen


def lines(root, now=None):
    """The owner-waiting Needs you lines, as the check-in writes them."""
    spent[0] = 0.0
    at = datetime.datetime.fromtimestamp(now, datetime.timezone.utc) if now else datetime.datetime.now(datetime.timezone.utc)
    folder, cfg = lb.loop_dir(root), bs.read_json(os.path.join(root, ".loop", "config.json")) or {}
    found, _ = graph.read_pool(os.path.join(folder, "session-pool.json"))
    taken, out = graph.assigned(found), []
    for run in lb.load(root):
        if graph.foreign(run) or not board_lines.shown(run) or run.get("status") == "failed" or (run.get("status") == "done" and not run.get("review_wait")) or not review_view.owners(root, run):
            continue  # the check-in's own filters: a goal it hides or has finished is not an item here either
        if run.get("status") == "done" and landed(root, folder, run):
            continue  # merged on GitHub: the check-in hides it, so no page for it
        slug, ask, state = run["slug"], run.get("waiting") or {}, graph.classify(run, taken, at, cfg)
        state = "held" if state == "silent" and run.get("step") == "pr" else state
        if state in ("retired", "merged"):
            continue
        run.get("review_wait") and out.append("%s: merge waiting on review; review.py record %s" % (slug, slug))
        if line := bs.stalled_line(run, state, at, cfg, lb.worker_of(run, taken)):
            out.append(line)
        elif state == "waiting":
            words = ask.get("words") or ["go on " + slug]
            out.append("%s asks: %s; options: %s; recommended: %s" % (slug, lb.plain(ask.get("ask"), 160), quoted(words), ask.get("recommend") or words[0]))
        elif state == "silent":
            out.append("%s: its worker has sent nothing for %dm; look at its session" % (slug, graph.silent_for(run, at) // 60))
        elif state == "held":
            out.append("%s is held with no worker; give it a session (sessions.py bind %s ID)" % (slug, slug))
    return out


def text(root, now=None):
    """A check-in-shaped text holding only those lines, for page.run."""
    rows = lines(root, now)
    return "fast source\n\nNeeds you\n%s\n\nComing up\n- fast source\n" % "\n".join("%d. %s" % (i, row) for i, row in enumerate(rows, 1))
