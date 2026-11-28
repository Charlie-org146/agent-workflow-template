#!/usr/bin/env python3
"""The console in the package (CNSL-5, CNSL-6, CNSL-9, CNSL-10). Read-only: nothing is written.

usage: console.py start   print the console's brief: its rules page with both lists, its four routines with their schedules,
                          and the places of its records, its rules and its timer log, all naming this repo's own files
       console.py rules   print one line each for S1, S2, P1, P2, P3 and T2: a tick, a cross or ?, and the number from the settings
The repo's lists file is the `console.file` setting (.loop/config.json); with none set the package defaults in ../console are used.
"""
import argparse
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import console_rules as cr  # noqa: E402
import graph  # noqa: E402


def page(root, cfg, data, name, default):
    """The repo's own page when its lists file names one that exists, else the package page, with {placeholders} filled."""
    own = cr.within(root, data.get(name)) if name in data else ""
    path = own if own and os.path.isfile(own) else os.path.join(cr.PACKAGE, default)
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    num = cr.settings(cfg)
    fill = dict(num, lists=cr.lists_file(root, cfg)[0] or "the package defaults", records=data.get("records"), rules=data.get("rules"),
                log=data.get("timer_log"), silent=graph.silent_limit(cfg) // 60)
    for key, value in fill.items():
        text = text.replace("{%s}" % key, str(value))
    return text.rstrip("\n")


def start(root):
    cfg = cr.config(root)
    refused = cr.broken(root, cfg) if cr.active(root, cfg) else ""
    if refused:
        print("REFUSED: " + refused)
        return 1
    data = dict(cr.read(os.path.join(cr.PACKAGE, "console.json")) or {}, **cr.lists(root, cfg))
    print("Console brief for %s" % os.path.basename(root))
    print()
    print("Rules page (%s)" % data.get("rules"))
    print(page(root, cfg, data, "rules", "rules.md"))
    print()
    print("Routines")
    print(page(root, cfg, data, "timers", "timers.md"))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("start", "rules"))
    args = parser.parse_args()
    root = cr.top(os.getcwd())
    if args.command == "start":
        return start(root)
    refused = cr.broken(root, cr.config(root))
    if refused:
        print("REFUSED: " + refused)
        return 1
    print("\n".join(cr.lines(root)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
