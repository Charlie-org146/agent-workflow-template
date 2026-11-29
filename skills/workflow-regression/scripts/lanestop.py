"""A running lane stops between rows when swap passes memory_swap_stop (MACHINE-5). The row in progress finishes; rows already
run stay recorded; the rest are left and the lane exits 6 (EXIT_ENV, no try used) through a MEMORY_WAIT note."""
import json
import os

import memline
import slots

TEXT = []


def halted(root):
    """True once swap is over the stop (the lower of two readings a gap apart); the stop is announced once, and the rest stay left."""
    if TEXT:
        return True
    try:
        cfg = json.load(open(os.path.join(root, ".loop", "config.json")))
    except (OSError, ValueError):
        cfg = {}
    if not isinstance(cfg, dict):
        cfg = {}
    why = memline.swap_stop(root, cfg)
    if why:
        TEXT.append(why)
        said = "SWAP_STOP: %s; the row in progress finished; nothing lost: run this same command again; no try used" % why
        print(said, flush=True)
        slots.note("MEMORY_WAIT: " + said)
    return bool(why)
