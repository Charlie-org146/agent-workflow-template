#!/usr/bin/env python3
"""The two lists of a task's brief and of a goal (FIT-2, task approval): "In this task" / "Not in this task" in the approved briefs
file, "In this goal" / "Not in this goal" in a goal file's body (never line 1). Text only: an item is compared as written after
ASCII space and tab collapse and a final period dropped; case and punctuation count, a non-breaking space never matches.
Every parse refuses rather than guesses: a duplicate, empty or missing list, a list inside a fence, a `<!--`, a mixed list.
Standard library only."""
import hashlib
import os
import re


class Refused(Exception):
    pass


def norm(item):
    return re.sub(r"[ \t]+", " ", item).strip().rstrip(".").strip()


def need(ok, why):
    if not ok:
        raise Refused(why)


def brief_section(text, n, title=None):
    """(milestone, body) of `### N. title` under a `## Template, milestone vX.Y.Z` heading: the lines after it to the next `## ` or
    `### ` line. Refused: no such task, two of them, another repo's heading, an indented heading, a `<!--` in the section."""
    need(re.fullmatch(r"[1-9][0-9]*", str(n)) is not None, "N must be ASCII digits with no leading zero")
    fence, head, found = "", "", []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        mark = re.match(r"(`{3,}|~{3,})", line)
        if mark:
            fence = "" if fence and line.startswith(fence) else (fence or mark.group(1))
            continue
        if fence:
            continue
        need(not re.match(r" {1,3}#{1,6} ", line), "an indented heading line in the briefs file")
        if line.startswith("## "):
            head = line
        elif line.startswith("### %s. " % n):
            found.append((head, i))
    need(len(found) == 1, "task %s appears %d times in the briefs file" % (n, len(found)))
    heading, at = found[0]
    need(title is None or lines[at] == "### %s. %s" % (n, title), "task %s is not titled %r" % (n, title))
    got = re.fullmatch(r"## Template, milestone (v[0-9]+\.[0-9]+\.[0-9]+)", heading)
    need(got is not None, "task %s sits under %r, not a Template section" % (n, heading.strip()))
    body = []
    for line in lines[at + 1:]:
        if line.startswith("## ") or line.startswith("### "):
            break
        body.append(line)
    body = "\n".join(body)
    need("<!--" not in body, "a comment in task %s" % n)
    return got.group(1), body


def brief_items(body):
    """(in_items, not_in_items) of a task section: `- In this task:` and `- Not in this task:` bullets, items inline separated by `; `
    or nested as `  - ` lines (never both in one bullet)."""
    out = []
    for name in ("In this task", "Not in this task"):
        lines = body.split("\n")
        at = [i for i, line in enumerate(lines) if re.match(r"- %s:" % name, line)]
        need(len(at) == 1, "%s appears %d times" % (name, len(at)))
        inline = lines[at[0]].split(":", 1)[1].strip()
        nested = []
        for line in lines[at[0] + 1:]:
            if not line.startswith("  "):
                break
            got = re.match(r"  - (\S.*)$", line)
            need(got is not None, "a line inside %s that is not one `  - ` item" % name)
            nested.append(got.group(1))
        need(not (inline and nested), "%s mixes an inline list and nested items" % name)
        items = [norm(x) for x in (inline.split("; ") if inline else nested)]
        need(items and all(items), "%s is empty" % name)
        out.append(items)
    return out[0], out[1]


def sections_text(text):
    """The exact text of the two goal sections, from `## In this goal` to the end of `## Not in this goal`, and the part of the file
    before it (title included) for the comment scan."""
    need(text.count("\n## In this goal\n") == 1 and text.count("\n## Not in this goal\n") == 1, "a goal list heading is missing or repeated")
    start = text.index("\n## In this goal\n") + 1
    end = text.index("\n## Not in this goal\n") + 1
    need(start < end, "the Not in list comes before the In list")
    past = end + len("## Not in this goal\n")
    after = re.search(r"^## ", text[past:], re.M)
    stop = past + after.start() if after else len(text)
    return text[start:stop], text[:stop]


def goal_items(text):
    """(in_items, not_in_items) of a goal file: every non-blank line of a list is one single-line `- ` item."""
    block, upto = sections_text(text)
    need("<!--" not in upto, "a comment before the end of the goal's lists")
    need(not re.search(r"^\s*(`{3,}|~{3,})", block, re.M), "a fence inside a goal list")
    parts = re.split(r"^## Not in this goal\n", block, flags=re.M)
    out = []
    for part in (parts[0].split("\n", 1)[1], parts[1]):
        items = []
        for line in part.split("\n"):
            if line.strip():
                got = re.match(r"- (\S.*)$", line)
                need(got is not None, "a goal list line that is not one single-line `- ` item: %r" % line[:40])
                items.append(norm(got.group(1)))
        need(items and all(items), "a goal list is empty")
        out.append(items)
    need(not ({norm(x) for x in out[0]} & {norm(x) for x in out[1]}), "an item is in both goal lists")
    return out[0], out[1]


def beyond(goal_in, goal_not, brief_in, brief_not):
    """[(list, item, paste)]: goal In items not among the brief's In items; brief Not-in items the goal's Not-in list lacks."""
    bi, gn = {norm(x) for x in brief_in}, {norm(x) for x in goal_not}
    out = [("In this goal", x, "") for x in goal_in if norm(x) not in bi]
    return out + [("Not in this goal", x, "- " + x) for x in brief_not if norm(x) not in gn]


def sha_of(block):
    return hashlib.sha256(block.encode("utf-8")).hexdigest()


def write_sections(text, ins, nots):
    """The goal file text with the two sections before `## Verify by hand`; a newline in an item is collapsed, a `#` start refused."""
    one = lambda x: re.sub(r"[ \t\r\n]+", " ", x).strip()  # ASCII whitespace only: a non-breaking space stays
    for item in ins + nots:
        need(one(item) and not one(item).startswith("#"), "a list item that is empty or starts with #")
    need(not ({norm(x) for x in ins} & {norm(x) for x in nots}), "an item is in both goal lists")
    block = "## In this goal\n%s\n\n## Not in this goal\n%s\n\n" % ("\n".join("- " + one(x) for x in ins), "\n".join("- " + one(x) for x in nots))
    need(text.count("## Verify by hand") == 1, "the goal template has no single Verify by hand section")
    return text.replace("## Verify by hand", block + "## Verify by hand", 1)


def goal_lists(top, slug):
    """(in_items, not_in_items, sha) read from the working-tree goal file, or Refused (a goal frozen without lists has none)."""
    path = os.path.join(top, ".loop", "goals", slug + ".md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        raise Refused("the goal file can't be read")
    gin, gnot = goal_items(text)
    return gin, gnot, sha_of(sections_text(text)[0])


def state_sha(top, slug):
    """lists_sha of the goal's run state `<git common dir>/loop/runs/<slug>.json`, or "" (a goal frozen before this had none)."""
    import json
    import task_record
    try:
        path = os.path.join(task_record.gate_module().common_dir(top) or "", "loop", "runs", slug + ".json")
        return str(json.load(open(path, encoding="utf-8")).get("lists_sha") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def freeze_check(top, slug, ins, nots):
    """Refused naming the first item beyond the brief of any task file that lists the goal and carries a `Brief:` line; nothing else."""
    import task_record
    for name in task_record.tasks_of(top, slug):
        got = task_record.brief_of(top, name)
        if got is None:
            continue
        bin_, bnot = brief_items(got["body"])
        found = beyond([norm(x) for x in ins], [norm(x) for x in nots], bin_, bnot)
        need(not found, "%s: %s is beyond task %s's brief (%s)%s" % (
            slug, found[0][1] if found else "", got["n"], found[0][0] if found else "", ("; paste: " + found[0][2]) if found and found[0][2] else ""))
