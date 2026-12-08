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
A refused record turns off auto-merge on its own pull request; a home path or private-name hit in an ordinary gap refuses (GAP_PRIVATE).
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
    raise Refused("%s (%s)" % (text, code))


def sh(argv, cwd=None):
    done = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout


def parse(text):
    """(ordinary gaps, [(class, reply line number)] held) of a reply, or a refusal."""
    body = [(n, l.strip()) for n, l in enumerate(text.replace("\r", "").split("\n"), 1) if l.strip()]
    if not body or body[-1][1] != "VERDICT: READ":
        refuse("GAP_VERDICT", "the reply's last line is not `VERDICT: READ`")
    ordinary, held, none = [], [], False
    for number, line in body[:-1]:
        marked = re.match(r"^GAP\[(safety|privacy)\]:\s*(\S.*)$", line)
        plain = re.match(r"^GAP:\s*(\S.*)$", line)
        if marked:
            held.append((marked.group(1), number))  # the class and the reply's line number only: the text is not kept
        elif plain:
            plain_text = plain.group(1)
            re.search(r"safety|privacy", plain_text, re.I) and refuse("GAP_MARKER_MALFORMED", "a GAP line names safety or privacy without the exact marker GAP[safety]: or GAP[privacy]:")
            ordinary.append(plain_text)
        elif re.match(r"^GAPS:\s*none\s*$", line, re.I):
            none = True
        elif re.match(r"^\W*GAP", line, re.I):
            refuse("GAP_MARKER_MALFORMED", "a line starts with GAP but is not `GAP:`, `GAP[safety]:`, `GAP[privacy]:` or `GAPS: none`")
    none and (ordinary or held) and refuse("GAP_MARKER_MALFORMED", "`GAPS: none` with GAP lines in one reply")
    none or ordinary or held or refuse("GAP_REPLY_EMPTY", "the reply has no GAP line and no `GAPS: none`")
    return ordinary, held


def ledger(runs, slug):
    return os.path.join(runs, slug + ".gaps.jsonl")


def entries(runs, slug):
    try:
        text = open(ledger(runs, slug), encoding="utf-8").read()
    except OSError:
        return []
    out = []
    for line in text.split("\n"):
        if line.strip():
            try:
                out.append(json.loads(line))
            except ValueError:
                refuse("GAP_LEDGER", "%s's gap record is unreadable" % slug)
    return out


def add(runs, slug, **data):
    os.makedirs(runs, exist_ok=True)
    with open(ledger(runs, slug), "a", encoding="utf-8", newline="") as handle:
        handle.write(json.dumps(dict(data, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), sort_keys=True) + "\n")


def count_state(root, base, slug, head):
    """The read-count result of goal v120-how-we-build-1's check for this head. Its interface: the file READ_COUNT_TOOL on the base holds
    a command: `python3 -I <temp file> TOP SLUG HEAD` printing ONE line, `PASSED <text>` or `FAILED <text>`, exit 0. Not on the base: the note
    'read-count: not present'. On the base: any other output, a nonzero exit, a timeout or an unreadable blob refuses (GAP_READ_COUNT_ERROR), FAILED refuses (GAP_READ_COUNT_FAILED)."""
    if sh(["git", "cat-file", "-e", "%s:%s" % (base, READ_COUNT_TOOL)], root)[0] != 0:
        return "read-count: not present"
    folder = None
    try:  # the base's blob (never the working tree: a pull request cannot edit its own check), run as its own process: no exec, no compile
        blob = subprocess.run(["git", "show", "%s:%s" % (base, READ_COUNT_TOOL)], cwd=root, capture_output=True, timeout=60)
        if blob.returncode or not blob.stdout.strip():
            raise ValueError("blob")
        folder = tempfile.mkdtemp(prefix="readcount-")
        tool = os.path.join(folder, "read_counts.py")
        with open(tool, "wb") as handle:
            handle.write(blob.stdout)
        done = subprocess.run([sys.executable, "-I", tool, root, slug, head], capture_output=True, text=True, timeout=60)
        said = re.match(r"^(PASSED|FAILED)(?: (.*))?$", done.stdout.strip())
        if done.returncode or not said or "\n" in done.stdout.strip():
            raise ValueError("answer")
    except Exception as error:  # an unreadable, unrunnable or malformed check fails closed
        refuse("GAP_READ_COUNT_ERROR", "the read-count check is on %s but could not be run (%s)" % (base, type(error).__name__))
    finally:
        folder and shutil.rmtree(folder, ignore_errors=True)
    said.group(1) == "PASSED" or refuse("GAP_READ_COUNT_FAILED", "the read-count check failed for %s at %s: %s" % (slug, head[:12], (said.group(2) or "")[:120]))
    return "read-count: passed"


def fetch_branch(root, branch):
    """merge.py's batch path: the gate reads the branch as it is on origin, so a failed fetch refuses (GAP_FETCH_ERROR) rather than reading a stale ref."""
    (branch and not sh(["git", "fetch", "-q", "origin", str(branch)], root)[0]) or refuse("GAP_FETCH_ERROR", "could not fetch the goal branch %s from origin, so the gap record cannot be checked against it" % branch)


def rev(root, ref):
    code, out = sh(["git", "rev-parse", ref], root)
    code and refuse("GAP_HEAD", "cannot resolve %s" % ref)
    return out.strip()


def disarm(root, runs, slug):
    pr, gh = "", os.environ.get("GAPS_GH") or "gh"
    try:
        pr = str(json.load(open(os.path.join(runs, slug + ".json"))).get("pr") or "").split("/")[-1]
        if not pr:
            return "no pull request in the run record"
        code, out = sh([gh, "pr", "view", pr, "--json", "autoMergeRequest", "-q", ".autoMergeRequest != null"], root)
        if not code and out.strip() == "false":
            return "auto-merge is not armed on %s" % pr
        if not code and out.strip() == "true" and not sh([gh, "pr", "merge", pr, "--disable-auto"], root)[0]:
            return "auto-merge disarmed on %s" % pr
    except Exception:  # noqa: BLE001
        pass
    return "auto-merge on %s could not be read or turned off. Fix: gh pr merge %s --disable-auto (GAP_AUTOMERGE)" % (pr, pr) if pr else "no readable run record"


def armed_note(gap, armed, pr):
    return " Auto-merge is armed on %s, so GitHub could merge it past this refusal. Fix: gh pr merge %s --disable-auto (GAP_AUTOMERGE)" % (pr, pr) if gap and armed else ""


def private_refusal(root, ordinary):
    import private
    homes = sum(1 for g in ordinary if private.HOME_DIR.search(g))
    found = private.scan(root, None, {"gap": "\n".join(ordinary)}) if ordinary else {}
    if homes or found.get("state") in ("hit", "broken", "none"):  # o675: no list never reads clean, as private.refusal; off on purpose passes
        refuse("GAP_PRIVATE", "an ordinary gap holds %d home path(s) and %d private-name hit(s) (scan %s); nothing was written" % (
            homes, len(found.get("hits") or []), found.get("state", "skipped")))


def record(root, runs, slug, reply, base, head):
    try:
        return _record(root, runs, slug, reply, base, head)
    except Refused as why:
        raise Refused("%s; %s" % (why, disarm(root, runs, slug)))
    except Exception as error:  # noqa: BLE001
        raise Refused("the gap record could not be made (%s) (GAP_INTERNAL); %s" % (type(error).__name__, disarm(root, runs, slug)))


def _record(root, runs, slug, reply, base, head):
    try:
        text = open(reply, encoding="utf-8").read()
    except OSError:
        refuse("GAP_REPLY", "the reply file cannot be read")
    ordinary, held = parse(text)
    private_refusal(root, ordinary)
    head = rev(root, head)
    note = count_state(root, base, slug, head)
    path = os.path.join(root, GAP_DIR, slug + ".md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = "# Gaps: %s\n\nRead at %s by a fresh reader.\n\n" % (slug, head[:12]) + ("\n".join("- " + g for g in ordinary) if ordinary else "No gaps.") + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(body)
    blob = sh(["git", "hash-object", path], root)[1].strip()
    seen = {k for e in entries(runs, slug) for k in e.get("issues", [])}
    keys = sorted({"%s:%s" % (m, slug) for g in ordinary for m in REQ.findall(g)} - seen)
    for kind, number in held:
        add(runs, slug, kind="hold", gap=kind, key="%s:%d" % (kind, number), head=head)
    add(runs, slug, kind="read", base_head=head, reply=hashlib.sha256("\n".join(ordinary).encode()).hexdigest(), blob=blob, gaps=len(ordinary), note=note, issues=keys)
    print("RECORDED %s: %d gap line(s) in %s; %s" % (slug, len(ordinary), os.path.relpath(path, root).replace(os.sep, "/"), note))
    for key in keys:
        print("SPEC_CHANGE_ISSUE %s (one issue per requirement and goal; dry run: not opened here)" % key)
    held and refuse("GAP_HELD", "%d gap(s) marked safety or privacy are held for the owner (only the class and the reply line number are kept; nothing stored or posted)" % len(held))
    return 0


def holds_open(found):
    cleared = {(e.get("key"), e.get("hold_head")) for e in found if e["kind"] == "hold-clear"}
    return [e for e in found if e["kind"] == "hold" and (e["key"], e["head"]) not in cleared]


def gate(root, runs, slug, base, head):
    """None, or exits 4 naming why: the merge gate."""
    found = entries(runs, slug)
    holds_open(found) and refuse("GAP_HELD", "%s has a gap marked safety or privacy held for the owner" % slug)
    reads = [e for e in found if e["kind"] == "read"]
    reads or refuse("GAP_READER_MISSING", "%s has no fresh-reader gap record. Fix: record the reader's reply: gaps.py record %s --file REPLY" % (slug, slug))
    last, head = reads[-1], rev(root, head)
    count_state(root, base, slug, head)
    stale = "GAP_READER_STALE", "the gap record was read at %s, not at %s; record a fresh reader's reply at the head" % (last["base_head"][:12], head[:12])
    path = "%s/%s.md" % (GAP_DIR, slug)
    if last["base_head"] != head:
        sh(["git", "merge-base", "--is-ancestor", last["base_head"], head], root)[0] and refuse(*stale)
        code, merges = sh(["git", "rev-list", "--merges", "%s..%s" % (last["base_head"], head)], root)
        (code or merges.strip()) and refuse("GAP_READER_STALE", "the branch was merged up (or its history could not be read) since the gap record at %s; record a fresh reader's reply at the head" % last["base_head"][:12])
        import reads
        run = lambda a: (lambda r: (r.returncode, r.stdout))(subprocess.run(a, cwd=root, capture_output=True, text=True, timeout=60))
        differ = reads.own(run, base, head, last["base_head"]) - {path}  # the one later commit may touch only the gap file (bookkeeping aside)
        differ and refuse(*stale)
    got = subprocess.run(["git", "show", "%s:%s" % (head, path)], cwd=root, capture_output=True)
    if got.returncode == 0:
        made = subprocess.run(["git", "hash-object", "--stdin"], cwd=root, input=got.stdout, capture_output=True)
        made.stdout.decode().strip() != last["blob"] and refuse(*stale)
    elif last["blob"]:
        refuse(*stale)
    print("OK gaps %s: %d gap line(s) at %s; %s" % (slug, last["gaps"], head[:12], last["note"]))
    return None


def hold_clear(runs, slug, record_id, head):
    record_id.strip() or refuse("GAP_HOLD_RECORD", "clearing a hold needs the owner's record id")
    open_ = holds_open(entries(runs, slug))
    open_ or refuse("GAP_HOLD_NONE", "%s has no open hold" % slug)
    moved = [e for e in open_ if e["head"] != head]
    moved or refuse("GAP_HOLD_HEAD", "a hold clears only at a new head, not the head it was recorded at")
    for e in moved:
        add(runs, slug, kind="hold-clear", key=e["key"], hold_head=e["head"], head=head, owner_record=record_id)
    print("CLEARED %d hold(s) on %s at %s (record %s)" % (len(moved), slug, head[:12], record_id))
    return 0


def tree(root, base):
    code, out = sh(["git", "ls-tree", "-r", base, "--", GAP_DIR], root)
    code and refuse("CUT_NO_GAP_LIST", "the base %s cannot be read, so no gap list can be made" % base)
    files = {}
    for line in out.splitlines():
        meta, _, name = line.partition("\t")
        files[name] = meta.split()[2]
    return files


def mark_path(runs):
    return os.path.join(runs, "gap-list.json")


def digest(files):
    return hashlib.sha256("\n".join("%s %s" % (n, files[n]) for n in sorted(files)).encode()).hexdigest()


def show_list(root, runs, base):
    files = tree(root, base)
    total = 0
    for name in sorted(files):
        for line in sh(["git", "show", "%s:%s" % (base, name)], root)[1].splitlines():
            if line.startswith("- "):
                print("%s: %s" % (os.path.basename(name)[:-3], line[2:]))
                total += 1
    h = digest(files)
    os.makedirs(runs, exist_ok=True)
    with open(mark_path(runs), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"hash": h, "base": base, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, handle)
    print("GAP LIST: %d goal file(s), %d gap line(s), hash %s" % (len(files), total, h[:12]))
    return 0


def post_gaps_goals(root, runs, base, files):
    """Slugs of goals merged after gaps.py reached the base that have no gap file: ancestry of their merge commit, never a clock."""
    code, added = sh(["git", "log", "--diff-filter=A", "--format=%H", "-1", base, "--", GAPS_PY], root)
    start = added.strip()
    if code or not start:
        return []  # the gate is not on the base yet: no goal is post-G1
    sh(["git", "rev-parse", "--is-shallow-repository"], root)[1].strip() == "true" and refuse(
        "GAP_SHALLOW", "this clone is shallow, so whether a goal merged before the gate cannot be told; fetch the full history, then cut again")
    gh, bad = os.environ.get("GAPS_GH") or "gh", []
    for path in sorted(glob.glob(os.path.join(runs, "*.json"))):
        try:
            state = json.load(open(path))
        except (OSError, ValueError):
            continue
        if not isinstance(state, dict) or state.get("release") not in ("merged", "cut") or not state.get("pr") or not state.get("slug"):
            continue
        slug = state["slug"]
        if "%s/%s.md" % (GAP_DIR, slug) in files:
            continue
        code, oid = sh([gh, "pr", "view", str(state["pr"]).split("/")[-1], "--json", "mergeCommit", "-q", ".mergeCommit.oid"], root)
        oid = oid.strip()
        if code or not oid:
            bad.append(slug + " (merge commit unreadable)")
        else:
            known = sh(["git", "merge-base", "--is-ancestor", oid, start], root)[0]
            known not in (0, 1) and refuse("GAP_ANCESTRY", "git could not tell whether %s's merge commit is before the gate; the cut is refused, not guessed" % slug)
            known == 1 and bad.append(slug)  # merged after the gate landed and has no gap file
    return bad


def cut_gate(root, runs, base):
    try:
        return _cut_gate(root, runs, base)
    except Refused:
        raise
    except Exception as error:  # a gate that cannot read refuses; the message names the kind only
        refuse("GAP_INTERNAL", "the gap list gate could not read its inputs (%s)" % type(error).__name__)


def _cut_gate(root, runs, base):
    files = tree(root, base)
    try:
        mark = json.load(open(mark_path(runs)))
    except (OSError, ValueError):
        mark = {}
    mark.get("hash") == digest(files) or refuse("CUT_NO_GAP_LIST", "no gap list was produced for the current set of merged goals. Fix: run gaps.py list (or cutcheck.py --gaps), then cut again")
    missing = post_gaps_goals(root, runs, base, files)
    missing and refuse("CUT_NO_GAP_LIST", "merged after the gap gate landed but have no gap file: %s" % ", ".join(missing))
    print("OK gap list %s for %d goal file(s)" % (mark["hash"][:12], len(files)))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="gaps.py")
    ap.add_argument("cmd", choices=["record", "gate", "hold-clear", "list", "cut-gate"])
    ap.add_argument("slug", nargs="?", default="")
    ap.add_argument("--file", default="")
    ap.add_argument("--root", default="")
    ap.add_argument("--runs", default="")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--owner-record", default="")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root) if args.root else sh(["git", "rev-parse", "--show-toplevel"])[1].strip()
    runs = os.path.abspath(args.runs) if args.runs else os.path.join(os.path.abspath(os.path.join(root, sh(["git", "rev-parse", "--git-common-dir"], root)[1].strip())), "loop", "runs")
    if args.cmd in ("record", "gate", "hold-clear") and not args.slug:
        refuse("GAP_USAGE", "name the goal")
    if args.cmd == "record":
        return record(root, runs, args.slug, args.file, args.base, args.head)
    if args.cmd == "gate":
        return gate(root, runs, args.slug, args.base, args.head) or 0
    if args.cmd == "hold-clear":
        return hold_clear(runs, args.slug, args.owner_record, rev(root, args.head))
    return show_list(root, runs, args.base) if args.cmd == "list" else cut_gate(root, runs, args.base)


def cli(argv):
    try:
        return main(argv)
    except Refused as why:
        print("REFUSED: %s" % why, file=sys.stderr)
        return 4
    except Exception as error:  # a gate that cannot read refuses; the message names the kind, never the reply's text
        print("REFUSED: the gap gate could not read its inputs (%s) (GAP_INTERNAL)" % type(error).__name__, file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
