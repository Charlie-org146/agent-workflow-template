#!/usr/bin/env python3
"""The check-in's R22 lines (r22-start-answer): whether R22 (overnight mode) is on, and every use of a console record that answered a
start review under it. Read-only; reads owner-words.tsv, the ledger and the run records directly, and imports nothing from the
delivery skill, so switch() below is a deliberate twin of r22.switch (a toy runs one table of rows through both). Standard library only."""
import datetime
import json
import os
import re
import unicodedata

SHAPE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
HEAD1, HEAD2 = "R22 starts (since the owner's last typed line):", "R22 starts, this ON period and the last 24 hours:"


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
        said = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
        strict = re.sub(r" +", " ", text).strip(" ").lower()
        strict = strict[:-1] if strict.endswith(".") else strict
        if cols[2] == me() and ":" not in cols[2] and not cols[2].startswith("operation-top") and strict == "start overnight mode" and SHAPE.fullmatch(cols[1]):
            on = (index, cols[1])
        elif "overnight mode" in said:
            on = None
    return on


def ledger(path):
    """[(goal, code, record, approved/total, time)] ; [] when there is no ledger; None when it cannot be read."""
    try:
        with open(path, encoding="utf-8") as handle:
            rows = [line.rstrip("\n").split("\t") for line in handle]
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError):
        return None
    return [r for r in rows if r != [""]] if all(len(r) == 5 or r == [""] for r in rows) else None


def line(row):
    return "- %s (%s) by %s, %s items approved, %s" % (row[0], row[1], row[2], row[3], row[4])


def lines(root, now=None):
    try:
        import auto
        folder = auto.loop_dir(root)
        words = os.path.join(folder, "owner-words.tsv")
        now = now or auto.stamp()
        on, used = switch(words), ledger(os.path.join(folder, "r22-starts.tsv"))
        out = ["R22 ON since %s" % on[1]] if on else []
        if used is None:
            return out + ["R22 ledger unreadable"]
        typed = ""
        try:
            with open(words, encoding="utf-8") as handle:
                for raw in handle:
                    cols = raw.rstrip("\n").split("\t")
                    if len(cols) == 5 and cols[2] == me():
                        typed = max(typed, cols[1])
        except (OSError, UnicodeError):
            typed = ""
        day = (datetime.datetime.strptime(now, "%Y-%m-%dT%H:%M:%SZ") - datetime.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
        edge = min(on[1], day) if on else day
        for head, rows in ((HEAD1, [r for r in used if r[4] >= typed]), (HEAD2, [r for r in used if r[4] >= edge])):
            (on or rows) and out.extend([head] + ([line(r) for r in rows] or ["- none"]))
        runs = os.path.join(folder, "runs")
        for name in sorted(os.listdir(runs)) if os.path.isdir(runs) else []:
            try:
                answer = (json.load(open(os.path.join(runs, name), encoding="utf-8")) or {}).get("start_answer") or {}
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(answer, dict) and (answer.get("r22") or str(answer.get("text", "")).endswith(" via R22")):
                if not any(r[0] == name[:-5] and r[2] == answer.get("record") for r in used):
                    out.append("R22 use missing from the ledger: %s" % name[:-5])
        return out
    except Exception:  # noqa: BLE001 - a fault here must show, never hide the section
        return ["R22 lines unavailable"]
