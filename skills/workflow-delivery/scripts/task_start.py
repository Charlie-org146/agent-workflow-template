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
CLEAN = ("clean", "off", "none")


def key_of(task, slug, kind, files=()):
    """One question per task, goal, class and the files the class names; not per occurrence."""
    return hashlib.sha1(("|".join([task, slug, kind] + sorted(files))).encode()).hexdigest()[:6]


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
    got = task_record.covers(top, slug, frozen)
    if got[0] != "covered":
        return False, got[1] if got[0] == "none" else "its done lines differ from the page's"
    items = [dict(item, n=n, approved=True, approvable=True, by="task") for n, item in enumerate(got[2], 1)]
    return True, {"task_record": got[1], "verdict": "approve", "items": items, "text": "opened by task record %s" % got[1]}
