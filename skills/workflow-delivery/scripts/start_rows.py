"""The start review's message, its answer forms and the owner-words row lookup, moved unchanged out of start_answer.py (a pure move, for
its byte cap, r22-start-answer); start_answer re-exports owner_row for task_start.py. Standard library only."""
import json
import os


def forms(slug, code, items):
    out = ["approve start %s %s" % (slug, code)]
    items and out.append("approve start %s %s except N,N" % (slug, code))
    return out + ["reject start %s %s" % (slug, code)]


def message(g, state):
    review = state["start_review"]
    out = ["START REVIEW %s: %s" % (state["slug"], state.get("goal", "")), "Done lines (frozen):"] + g.done_lines(state["slug"])
    state.get("start_difference") and out.append(state["start_difference"])  # a task page's done lines differ from these
    out.append("Safety items:" if review["items"] else "Safety items: none found, none added.")
    for item in review["items"]:
        where = ", ".join(item["files"]) or "no repository files"
        what = "%s (%s); recommended: %s" % (item["action"], where, item["recommend"]) if item["approvable"] else "not approvable: no concrete action"
        out.append("%d. %s: %s [%s]" % (item["n"], item["class"], what, "found by the scan" if item["by"] == "scan" else "added by operation"))
        item.get("text") and out.append("   new text of %s on %s:\n   %s" % (item["id"], item["page"], item["text"].replace("\n", "\n   ")))
    out += ["Answer with exactly one of:"] + ["  " + form for form in forms(state["slug"], review["code"], review["items"])]
    out.append("Without an answer the goal can have its idea and plan, but it doesn't build. A refused item takes the safe option.")
    return "\n".join(out)


def owner_row(g, rid):
    try:
        with open(os.path.join(os.path.dirname(g.state_dir()), "owner-words.tsv"), encoding="utf-8") as handle:
            rows = [line.rstrip("\n").split("\t") for line in handle]
        found = [row for row in rows if len(row) == 5 and row[0] == rid]
        return (found[0][1], found[0][2], json.loads(found[0][3])) if len(found) == 1 else None
    except (OSError, ValueError):
        return None
