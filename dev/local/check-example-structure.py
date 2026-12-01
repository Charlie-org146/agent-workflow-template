#!/usr/bin/env python3
"""Local check, never run in CI: does skills/workflow-monitoring/templates/structure.txt say what the owner's private example says?
usage: check-example-structure.py <path to the private example>   (or set EXAMPLE_COPY to it; the path is never stored anywhere)
It compares the section headings, the table columns, the page's fields, the status marks, the bar and the rank mark, and prints ONLY counts and positions:
never a line, a heading or a cell of the example. Exit 0 when nothing differs, 1 on a difference, 2 when the example could not be read or parsed."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "workflow-monitoring", "scripts"))
HEAD = re.compile(r"^(\S+ [A-Z][A-Z ]*[A-Z])(?:\s{2,}|\s*\(|$)")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def blocks(text):
    """The fenced blocks of the example's two drafts: (hourly lines, page lines)."""
    found = re.findall(r"```text\n(.*?)```", text, re.S)
    if len(found) < 2:
        raise ValueError("fewer than two drafts")
    return found[0].split("\n"), found[1].split("\n")


def extract(text):
    hourly, page = blocks(text)
    out = {"hourly": {"parts": [], "head": "", "subject": ""}, "page": {"parts": [], "fields": [], "head": "", "subject": ""}}
    for kind, lines in (("hourly", hourly), ("page", page)):
        part = out[kind]
        last = None
        for line in lines:
            if line.startswith("Subject:"):
                part["subject"] = line.split()[1] if len(line.split()) > 1 else ""
            elif kind == "hourly" and HEAD.match(line) and not line.startswith("|"):
                last = HEAD.match(line).group(1)
                if line.startswith(last.split()[0] + " {") or "{" in last:
                    continue
                part["parts"].append([last, None])
            elif line.startswith("|") and "{" not in line and not re.match(r"^\|[-\s|]+$", line):
                if kind == "page" and not part["fields"] and cells(line)[0] in ("Goal",):
                    pass
                if part["parts"] and part["parts"][-1][1] is None and cells(line)[0] not in ("Goal", "Task", "Repo", "Waiting", "Blocks", "Reminder"):
                    part["parts"][-1][1] = cells(line)
            elif kind == "page" and line.startswith("|") and "{" in line and len(cells(line)) == 2 and cells(line)[0] in ("Goal", "Task", "Repo", "Waiting", "Blocks", "Reminder"):
                part["fields"].append(cells(line)[0])
            elif kind == "page" and re.match(r"^\S+ (?:\{|[A-Za-z])", line) and not part["head"] and not line.startswith(("Subject", "—", "|")):
                part["head"] = line.split()[0]
            elif kind == "page" and line[:1] in ("📝", "❓", "👉"):
                part["parts"].append([line.split()[0], None])
            if kind == "page" and line.startswith("|") and not re.match(r"^\|[-\s|]+$", line) and cells(line)[0] == "#":
                part["parts"][-1][1] = cells(line)
            if kind == "hourly" and not part["head"] and re.match(r"^📊 ", line):
                part["head"] = line.split()[0]
    return out, text


def compare(example_text):
    ex, raw = extract(example_text)
    import mail_html
    mine = mail_html.structure()
    for kind in mine:
        extras = mine[kind].get("extras", [])
        mine[kind]["parts"] = [(h, c) for h, c in mine[kind]["parts"] if h not in extras]  # the owner-ruled extra sections follow the example and are not in it
    diffs = []
    for kind in ("hourly", "page"):
        a, b = ex[kind], mine[kind]
        if len(a["parts"]) != len(b["parts"]):
            diffs.append("%s: %d sections, structure.txt has %d" % (kind, len(a["parts"]), len(b["parts"])))
        for i, ((ha, ca), (hb, cb)) in enumerate(zip(a["parts"], b["parts"]), 1):
            ha.split()[0] == hb.split()[0] and (ha == hb or kind == "page") or diffs.append("%s: heading %d differs" % (kind, i))
            (ca or []) == (cb or []) or diffs.append("%s: columns of section %d differ (%d against %d)" % (kind, i, len(ca or []), len(cb or [])))
        a["head"] == b["head"] or diffs.append("%s: head mark differs" % kind)
        a["subject"] == b["subject"] or diffs.append("%s: subject mark differs" % kind)
    ex["page"]["fields"] == mine["page"]["fields"] or diffs.append("page: fields differ (%d against %d)" % (len(ex["page"]["fields"]), len(mine["page"]["fields"])))
    marks = mine["marks"]
    lost = ["status#%d" % i for i, m in enumerate(marks["status"], 1) if m not in raw] + ["bar#%d" % i for i, m in enumerate(marks["bar"][:2], 1) if m not in raw] + ["rank"] * (marks["rank"] not in raw) \
        + [k for k in ("estimate", "unknown") if marks[k] not in raw]
    lost and diffs.append("marks: %d of structure.txt's marks are not in the example (%s)" % (len(lost), ", ".join(lost)))
    return diffs


def main(argv):
    path = (argv[1] if len(argv) > 1 else "") or os.environ.get("EXAMPLE_COPY", "")
    if not path:
        print("no example given: pass its path or set EXAMPLE_COPY")
        return 2
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        diffs = compare(text)
    except BaseException as err:  # noqa: BLE001 - never print a message, a snippet or a path: the class name and the kind of step only
        print("could not check (%s)" % type(err).__name__)
        return 2
    print("DIFFERENCES (%d): " % len(diffs) + "; ".join(diffs) if diffs else "OK: structure.txt matches the example's sections, columns, fields and marks")
    return 1 if diffs else 0


if __name__ == "__main__":
    try:
        code = main(sys.argv)
    except SystemExit as err:
        code = err.code if isinstance(err.code, int) else 2
    sys.exit(code)
