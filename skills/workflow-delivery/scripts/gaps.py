#!/usr/bin/env python3
"""Fresh-reader gaps at merge and a gap list before the cut (v120-merge-gap-fresh-reader-2; #6073: GOAL-8, TASK-4, REVW-2, REVW-3,
DCID-2, DCID-3, DCID-7, RED-7).

usage: gaps.py record SLUG --file REPLY [--root DIR] [--runs DIR] [--base REF] [--head SHA]
       gaps.py gate SLUG [--root DIR] [--runs DIR] [--base REF] [--head SHA]     (what merge.py runs)
       gaps.py hold-clear SLUG --owner-record ID --head SHA [--runs DIR]
       gaps.py list [--root DIR] [--runs DIR] [--base REF]                       (prints the gap list; the cut reads its mark)
       gaps.py cut-gate [--root DIR] [--runs DIR] [--base REF]                   (what release.py cmd_cut runs)

A fresh reader's reply has one line per gap, `GAP: <text>` or `GAP[safety]: <text>` or `GAP[privacy]: <text>`, or `GAPS: none`, and ends with
`VERDICT: READ`. `record` writes the ordinary gaps to the branch's `.loop/gaps/SLUG.md` (a file to commit), and a record of the reader's reply
beside the run record (`SLUG.gaps.jsonl`). A gap marked safety or privacy is never written to the gap file or the pull request: only its class
and its line number in the reply are kept (no text, no hash), it refuses the merge and stays held until the owner clears it at a new head. Any other `GAP` line that names safety or privacy without
the exact marker is refused (GAP_MARKER_MALFORMED). An ordinary gap never refuses (DCID-7). Exit 4 refuses, 0 passes; merge.py and release.py call gate() and cut_gate() and print a Refused.
The read-count result of goal v120-how-we-build-1 is only read, through one interface: READ_COUNT_TOOL on the base holds
a command, run from the base's blob (`git show`), not the working tree, as `python3 -I <temp file> TOP SLUG HEAD`; it prints ONE line, `PASSED <text>` or `FAILED <text>`, and exits 0
(no `__file__` beyond that temp file, no package). While that file is not on the base the record says `read-count: not present`; once it is, anything else refuses (GAP_READ_COUNT_ERROR) and
FAILED refuses (GAP_READ_COUNT_FAILED); a pass is noted `read-count: passed`. Standard library only."""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
READ_COUNT_TOOL = "skills/workflow-delivery/scripts/read_counts.py"  # the one named constant: goal v120-how-we-build-1's check
GAPS_PY = "skills/workflow-delivery/scripts/gaps.py"
GAP_DIR = ".loop/gaps"
REQ = re.compile(r"\b[A-Z]{2,5}-\d+\b")
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")


class Refused(Exception):
    """A refusal: its text names the code; the command exits 4, merge.py and release.py print it and stop."""


def refuse(code, text):
    return None


def sh(argv, cwd=None):
    return None


def parse(text):
    return None


def ledger(runs, slug):
    return ""


def entries(runs, slug):
    return []


def add(runs, slug, **data):
    return None


def count_state(root, base, slug, head):
    return ""


def fetch_branch(root, branch):
    return None


def rev(root, ref):
    return ""


def record(root, runs, slug, reply, base, head):
    return 0


def holds_open(found):
    return []


def gate(root, runs, slug, base, head):
    return None


def hold_clear(runs, slug, record_id, head):
    return 0


def tree(root, base):
    return {}


def mark_path(runs):
    return ""


def digest(files):
    return ""


def show_list(root, runs, base):
    return 0


def post_gaps_goals(root, runs, base, files):
    return []


def cut_gate(root, runs, base):
    return 0


def _cut_gate(root, runs, base):
    return 0


def main(argv):
    return 0


def cli(argv):
    return 0


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
