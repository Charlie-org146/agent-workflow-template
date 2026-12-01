#!/usr/bin/env python3
"""R22 (overnight mode) at a goal's start review (r22-start-answer): while the owner's own typed switch is the start one, a delegated
console record `approve start SLUG CODE[ except N,N] via R22` answers a start review that has safety items; every use goes to a
ledger. switch() is a deliberate twin of workflow-monitoring's r22_lines.switch (a toy runs one table of rows through both).
Never imports start_answer. Standard library only; any fault here leaves the words untouched, so every refusal is today's."""
import json
import os
import re
import unicodedata

SUFFIX = " via R22"
SHAPE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
DELEGATED = re.compile(r"operation-top:delegated:TD[0-9]+:DOC-2:r[0-9]+")
START_ANSWER = re.compile(r'"(\\[ntr]|\s)*(approve|reject)(\\[ntr]|\s)+start\b', re.I)  # the same test every other consumer applies to a row
CONTROL = re.compile(r"[\x00-\x1f\x7f\x85  ]")


def me():
    return os.environ.get("LOOP_OPERATION_SESSION") or "operation"


def switch(path):
    """(line index, time) of the start switch while R22 is on, else None. A start is a 5-field row whose who is exactly what
    `--from owner` writes (no ':' and not 'operation-top...') and whose words are exactly 'start overnight mode' (ASCII spaces
    collapsed, lowercased, one trailing '.'); ANY later row that mentions overnight mode, whoever wrote it, and any later line that
    is not a 5-field row, ends it."""
    try:
        with open(path, encoding="utf-8") as handle:
            lines = [line.rstrip("\n") for line in handle]
    except (OSError, UnicodeError):
        return None
    on = None
    for index, line in enumerate(lines):
        cols = line.split("\t")
        if len(cols) != 5:
            on = None if line and on else on
            continue
        try:
            words = json.loads(cols[3])
        except ValueError:
            words = cols[3]
        text = words if isinstance(words, str) else str(words)
        said = re.sub(r"[\s\-_]+", "", "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if unicodedata.category(c) != "Cf"))
        strict = re.sub(r" +", " ", text).strip(" ").lower()
        strict = strict[:-1] if strict.endswith(".") else strict
        if cols[2] == me() and ":" not in cols[2] and not cols[2].startswith("operation-top") and strict == "start overnight mode" and SHAPE.fullmatch(cols[1]):
            on = (index, cols[1])
        elif "overnightmode" in said:
            on = None
    return on


def unwrap(path, rid, who, words, at, review, slug):
    """(words for the form check, admitted, reason). Only a marked record while R22 is on is touched; with R22 off, or on any
    fault, the words come back untouched and today's refusal follows."""
    try:
        if not (isinstance(words, str) and words.endswith(SUFFIX)):
            return words, False, ""
        on = switch(path)
        if on is None:
            return words, False, ""
        if not DELEGATED.fullmatch(who):
            return words, False, "its who is not a delegated record"
        if not review["items"]:
            return words, False, "the review has no safety items"
        if words != words.strip() or CONTROL.search(words) or words.count(SUFFIX) != 1 or words.startswith("reject"):
            return words, False, "its words are not exactly an approve form and ' via R22'"
        if not (re.fullmatch(r"[a-z0-9-]+", slug) and re.fullmatch(r"o[0-9]+", rid) and re.fullmatch(r"[0-9a-f]{6}", review["code"])):
            return words, False, "the goal, record or code is not in the form a ledger line takes"
        with open(path, encoding="utf-8") as handle:
            lines = [line.rstrip("\n") for line in handle]
        mine = [(i, line.split("\t")) for i, line in enumerate(lines) if line.split("\t")[0] == rid and len(line.split("\t")) == 5]
        if len(mine) != 1 or not START_ANSWER.match(mine[0][1][3]) or mine[0][0] <= on[0]:
            return words, False, "its row is not after the start switch row"
        if not (SHAPE.fullmatch(at) and SHAPE.fullmatch(review["at"]) and at > on[1] and at > review["at"]):
            return words, False, "it is not later than the start switch and the review message"
        if words[:-len(SUFFIX)] != words[:-len(SUFFIX)].rstrip():
            return words, False, "its words are not exactly an approve form and ' via R22'"
        return words[:-len(SUFFIX)], True, ""
    except Exception:  # noqa: BLE001 - any fault is "not R22": the old refusal follows
        return words, False, ""


def ledger_add(loop, goal, code, rid, approved, total, at):
    """One line per use, once: goal, code, record, approved/total, time. A bad field or an unreadable ledger refuses."""
    if not (re.fullmatch(r"[a-z0-9-]+", goal) and re.fullmatch(r"[0-9a-f]{6}", code) and re.fullmatch(r"o[0-9]+", rid) and SHAPE.fullmatch(at)):
        raise ValueError("a ledger field is not valid")
    path = os.path.join(loop, "r22-starts.tsv")
    try:
        with open(path, encoding="utf-8") as handle:
            old = handle.read()
    except FileNotFoundError:
        old = ""
    except (OSError, UnicodeError) as err:
        raise ValueError("the R22 ledger cannot be read: %s" % type(err).__name__)
    if any(row.split("\t")[:3] == [goal, code, rid] for row in old.split("\n")):
        return
    line = ("\n" if old and not old.endswith("\n") else "") + "%s\t%s\t%s\t%d/%d\t%s\n" % (goal, code, rid, approved, total, at)
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
    finally:
        os.close(fd)


def record(loop, goal, code, rid, items, at):
    """Called after the mark is pushed: the switch must still be on; then the ledger line."""
    path = os.path.join(loop, "owner-words.tsv")
    on = switch(path)
    try:
        with open(path, encoding="utf-8") as handle:
            mine = [(i, line.rstrip("\n").split("\t")) for i, line in enumerate(handle) if line.split("\t")[0] == rid]
    except (OSError, UnicodeError):
        mine = []
    if on is None or len(mine) != 1 or len(mine[0][1]) != 5 or mine[0][0] <= on[0] or not mine[0][1][1] > on[1]:
        raise ValueError("R22 was ended or restarted while the answer was being accepted; nothing was accepted")
    ledger_add(loop, goal, code, rid, sum(1 for item in items if item["approved"]), len(items), at)
