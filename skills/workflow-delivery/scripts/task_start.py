#!/usr/bin/env python3
"""A goal's start from its task's record (DLF-1.3 at a task's start), and the one question each later case asks.

open_by_task(g, slug) is the only way a start opens without the owner's typed line. It runs task_record.covers itself and
writes nothing for a goal that is not covered. Only the operation, or a worker for its own goal, may call it.
ask_once() scans the question's text for private names BEFORE it is mailed or marked asked; a refused scan or a failed send
leaves no mark, and a crash after the send and before the mark sends again (a repeated question, never a lost one).
Standard library only."""
import hashlib
import os
import time

import task_record

MAIL_WAIT_SECONDS = 30  # the longest the question's send may take; past it the send counts as failed and nothing is marked
CLEAN = ("clean", "off")  # "none" (no name list) and "broken" are never clean: the question fails closed (o675, finding 35)


def key_of(task, slug, kind, files=()):
    """One question per goal and item (the class and the files that class names; TD2975); not per occurrence and not per set of
    classes. `task` is kept for the callers' sake and is not part of the key."""
    return hashlib.sha1(("|".join([slug, kind] + sorted(files))).encode()).hexdigest()[:6]


def later_form(slug, kind, key):
    """The one answer form for a later safety class, matched to its key; anything else changes nothing."""
    return ["approve later %s %s %s" % (slug, kind, key), "refuse later %s %s %s" % (slug, kind, key)]


def later_question(slug, kind, files, key, listed):
    """The text the owner reads: what was found, the path it takes, the answer forms and what happens without one."""
    out = ["LATER CLASS %s: a %s item the task's page did not list was found%s." % (slug, kind, " on " + ", ".join(sorted(files)) if files else "")]
    out.append("Path: this question (an unlisted class asks once); a class the page lists takes the safe option with no question."
               if not listed else "Path: the page lists this class, so it takes the safe option and no question is asked.")
    out.append("Recommended: refuse. Answer with exactly one of:")
    out += ["  " + form for form in later_form(slug, kind, key)]
    out.append("An answer that does not match this key changes nothing; the part stays held and pr and merge refuse until a matching "
               "answer or `goal.py answer %s` from the operation." % slug)
    return "\n".join(out)


def answered(words, slug, kind, key):
    """'approve' or 'refuse' when the words are exactly the form for this key, else None (nothing changes)."""
    for form, verdict in zip(later_form(slug, kind, key), ("approve", "refuse")):
        if str(words).strip() == form:
            return verdict
    return None


def ask_once(marks, key, text, scan, mail, now=time.time):
    """marks: a dict kept in the run record. Returns 'sent', 'already', 'refused: ...' or 'failed'. The scan runs on the text
    first; the mark is written only after the mail went out."""
    if key in marks:
        return "already"
    state = scan(text)
    if state not in CLEAN:
        return "refused: the private-name scan said %s" % state
    began = now()
    try:
        sent = mail(text)
    except Exception:
        sent = False
    if not sent or now() - began > MAIL_WAIT_SECONDS:
        return "failed"
    marks[key] = int(now())
    return "sent"


def difference_question(slug, record, page_lines, frozen):
    """One question for done lines that differ from the page's: both sides with visible escapes, a recommendation and a default."""
    out = ["START DIFFERENCE %s: its frozen done lines are not the ones task record %s approved." % (slug, record), "Page:"]
    out += ["  " + repr(line) for line in page_lines] + ["Frozen:"] + ["  " + repr(line) for line in frozen]
    out.append("Recommended: reject, and open a new goal with the approved lines. Without an answer the goal does not build.")
    return "\n".join(out)


def may_open(role, branch, slug):
    """A worker may open only its own goal's start; the operation may open any."""
    return role != "worker" or branch == "loop/" + slug


def open_by_task(top, slug, frozen, role, branch):
    """(True, answer) when the goal's start opens on its task's record, else (False, why). Writes nothing itself."""
    if not may_open(role, branch, slug):
        return False, "%s may not be opened from %s: a worker opens only its own goal" % (slug, branch or "no branch")
    import dlf
    if not dlf.setting(top, slug)[0]:  # done line 5: deliver-first off for the goal's task, release or goal keeps the typed start
        return False, "deliver-first is off for %s, so its start is typed" % slug
    got = task_record.covers(top, slug, frozen)
    if got[0] != "covered":
        return False, got[1] if got[0] == "none" else "its done lines differ from the page's"
    items = [dict(item, n=n, approved=True, approvable=True, by="task") for n, item in enumerate(got[2], 1)]
    return True, {"task_record": got[1], "verdict": "approve", "items": items, "text": "opened by task record %s" % got[1]}


def frozen_lines(top, slug):
    """The goal's frozen done lines as goal.py keeps them: the stripped numbered lines of its committed goal file."""
    import re
    try:
        text = open(os.path.join(top, ".loop", "goals", slug + ".md"), encoding="utf-8").read()
    except OSError:
        return []
    part = text.split("## Done lines", 1)[-1].split("\n## ", 1)[0]
    return [line.strip() for line in part.splitlines() if re.match(r"\s*\d+\. ", line)]


def recheck(top, state):
    """"" while a start opened by a task record is still covered by it; else why not. Every gate asks it again, so a page edited
    or a row revoked after the start refuses pr and merge, and the old answer is never kept silently."""
    slug, rid = state.get("slug"), (state.get("start_answer") or {}).get("task_record")
    got = task_record.covers(top, slug, frozen_lines(top, slug))
    if got[0] == "covered" and got[1] == rid:
        return ""
    return "%s's start rested on task record %s, which no longer covers it (%s). Fix: the operation checks the task file, or the goal takes the typed start" % (
        slug, rid, got[1] if got[0] == "none" else "its done lines differ from the page's")


def cmd_task_start(g, args):
    """goal.py task-start SLUG: open the start from the task's record. Not covered: nothing is written and the typed start stays."""
    import decisions
    g.guards.operation_only(g, "open the start of", args.slug)
    state = g.held(args.slug)
    state.get("start_answer") and g.no("%s already has its start answer" % args.slug)
    frozen = g.done_lines(args.slug)
    ok, got = open_by_task(g.root(), args.slug, frozen, os.environ.get("LOOP_ROLE", ""), g.git("branch", "--show-current"))
    if not ok:
        res = task_record.covers(g.root(), args.slug, frozen)
        if res[0] == "differs":  # one question names the difference; the typed start holds the goal until it is answered
            record, page = res[1], res[2]
            text = difference_question(args.slug, record, page, frozen)
            scanned = g.private.scan(g.root(), None, texts={"difference": text})["state"]
            if scanned in CLEAN:  # scanned before it is stored
                state["start_difference"] = text
                g.save(state, "start differs from task record %s" % record)
            else:
                print("The difference question was not stored: the private-name scan said %s (no name list, or a broken scan, never reads clean)." % scanned)
        print("NOT OPENED %s: %s. The typed start stays: goal.py start-review %s" % (args.slug, got, args.slug))
        return 0
    runs = g.state_dir()
    os.path.exists(decisions.ledger(runs, args.slug)) or decisions.create(runs, args.slug, by="goal.py task-start")
    decisions.add(runs, args.slug, "start", task_record=got["task_record"], verdict="approve")
    state["start_answer"] = dict(got, at=decisions.stamp(), code="task")
    g.save(state, "start opened by task record %s" % got["task_record"])
    print("STARTED %s on task record %s. Nothing is asked of the owner at this start." % (args.slug, got["task_record"]))
    return 0


def within(path, names):
    return any(path.startswith(name) if name.endswith("/") else path == name for name in names)


def unlisted(top, slug, items):
    """The start items the task's page does not list, renumbered under their own code. Only a goal the task record COVERS (its
    page has it and its lines are equal) is relieved of listed items; any other goal is asked every item. A listed class with no
    files covers that class at any files; with files, the item's files must all be inside them."""
    got = task_record.covers(top, slug, frozen_lines(top, slug))
    if got[0] != "covered":
        return items
    listed = got[2]
    left = [item for item in items if not any(
        item["class"] == page["class"] and (not page["files"] or (item["files"] and all(within(f, page["files"]) for f in item["files"])))
        for page in listed)]
    return [dict(item, n=number) for number, item in enumerate(left, 1)]


def later_record(top, runs, state, kinds, files, safe):
    """A class the task's page did not list, found after the start: record ONE scanned question per (task, goal, class, files) in
    the goal's decisions, never twice. `safe` is dlf.safe: a text it changes holds a private name and is not stored. Mailing it
    is the operation's sender; the finding already holds that part and pr and merge refuse while it is open. `files` is a dict
    {class: its files}, or a list that every class shares."""
    import decisions
    slug, tasks = state["slug"], task_record.tasks_of(top, state["slug"])
    seen = {e.get("key") for e in decisions.entries(runs, slug) if e["kind"] == "later-question"}
    for kind in kinds:
        mine = files.get(kind) or [] if isinstance(files, dict) else files
        key = key_of(tasks[0] if len(tasks) == 1 else "", slug, kind, mine)
        text = later_question(slug, kind, mine, key, False)
        if key not in seen and safe(top, text) == text:
            decisions.add(runs, slug, "later-question", key=key, cls=kind, text=text)


def cmd_later_answer(g, args):
    """goal.py later-answer SLUG --owner-record ID: the owner's words, exactly one form of a stored later-class question, are
    recorded as that question's answer. Any other words change nothing. Closing the finding stays the operation's (finding-close)."""
    import decisions
    import start_answer
    g.guards.operation_only(g, "record the answer to a later question of", args.slug)
    state = g.held(args.slug)
    row = start_answer.owner_row(g, args.owner_record)
    row or g.no("no such owner-words record %s" % args.owner_record)
    runs = g.state_dir()
    asked = [e for e in decisions.entries(runs, args.slug) if e["kind"] == "later-question"]
    done = {e.get("key") for e in decisions.entries(runs, args.slug) if e["kind"] == "later-answer"}
    for e in asked:
        verdict = answered(row[2], args.slug, e["cls"], e["key"].split(":")[-1])
        if verdict and e["key"] not in done:
            decisions.add(runs, args.slug, "later-answer", key=e["key"], verdict=verdict, record=args.owner_record)
            print("RECORDED %s: %s later %s. The part stays held until the finding is closed (goal.py finding-close)." % (args.slug, verdict, e["cls"]))
            return 0
    g.no("%s matches no open later question of %s; nothing changed. The forms are in the question; the way out is goal.py answer." % (args.owner_record, args.slug))
