#!/usr/bin/env python3
"""A ruled fix (v110-ruled-test-close-2): a finding of the class "a test loosened or deleted" matches by its path, so a fix
can't make the rescan clean. It may close as fixed only when --record names a console record (Cnnn, from the file named by
LOOP_CONSOLE_RECORDS) whose answer field is ONLY `APPROVES <slug> <file>` tokens, separated by "; ", with a token for every file of the
finding that still matches and one for at least one of the finding's own files. Nothing looser approves: text before, between
or after the tokens, a bare ANSWERED or a sentence is refused. An owner-words record (oNNNN) does not approve yet: its exact line form waits on owner item 194.
Only the id is ever printed or recorded: no text of a record reaches a refusal, a log, a decision row, a commit or a PR.
Standard library only."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safety_scan  # noqa: E402

SHAPE = re.compile(r"(o|C)(\d+)")


def refuse(text):
    sys.exit("REFUSED: %s (ONE_REVIEW_CLOSE)" % text)


def parse(answer):
    """The answer as a list of (slug, file) pairs when it is ONLY `APPROVES <slug> <file>` tokens, single spaces, separated by "; " and
    ending after the last token; anything before, between or after the tokens gives None."""
    found = [re.fullmatch(r"APPROVES ([^\s;]+) ([^\s;]+)", part) for part in answer.split("; ")]
    return [m.groups() for m in found] if all(found) else None


def one_files(top, names, head, point):
    """Refuse a name that is not ONE file: a directory, a glob or a pathspec. A file that is gone at the head (a deleted test) is still a file at the base."""
    for name in names:
        kinds = [safety_scan.git(top, "cat-file", "-t", "%s:%s" % (ref, name)) for ref in (head, point)]
        any(code == 0 and out.strip() == "blob" for code, out in kinds) or refuse("%s is not one existing file (a directory, glob or pathspec is refused on a ruled close)" % name)


def console_answer(ident):
    """The answer field of the one console record line with this id, or a fixed refusal."""
    where = os.environ.get("LOOP_CONSOLE_RECORDS", "")
    where or refuse("console records are not available here: LOOP_CONSOLE_RECORDS is not set")
    try:
        fd = os.open(os.path.realpath(where), os.O_RDONLY)
        try:
            info = os.fstat(fd)
            with os.fdopen(fd, "rb", closefd=False) as handle:
                raw = handle.read()
        finally:
            os.close(fd)
    except OSError:
        refuse("console records are not available here: the file can't be read")
    who = getattr(os, "getuid", None)  # no getuid on Windows: the owner can't be shown, so the check fails closed
    who and info.st_uid == who() and not info.st_mode & 0o022 or refuse("console records are not available here: the file is not private to this user")
    lines = [x for x in raw.decode("utf-8", "replace").split("\n") if re.match(r"%s \| " % re.escape(ident), x)]
    len(lines) == 1 or refuse("record %s is not in the console records exactly once" % ident)
    fields = lines[0].split(" | ")
    len(fields) == 6 or refuse("record %s is not a console line of six fields" % ident)
    return fields[3]


def check(top, slug, orig, matching, record):
    """Refuse, naming the part, unless `record` approves this goal's ruled fix of these files; returns the id."""
    shaped = SHAPE.fullmatch(record or "")
    shaped or refuse("--record is a console id like C123")
    shaped.group(1) == "o" and refuse("record %s: the owner-words form is pending owner item 194; a ruled fix takes a console record" % record)
    answer = console_answer(record)
    pairs = parse(answer)
    pairs or refuse("record %s: the answer is not only APPROVES tokens (text before, between or after the tokens is refused)" % record)
    any(s != slug for s, _ in pairs) and refuse("record %s has a token for another goal" % record)
    given = {f for _, f in pairs}
    short = [p for p in matching if p not in given]
    short and refuse("record %s has no APPROVES token for this goal and %s" % (record, ", ".join(short)))
    any(p in given for p in orig) or refuse("record %s has no APPROVES token for this goal and any of the finding's own files" % record)
    return record


def not_taken(top, slug, item, record, files=()):
    """True when a pr-diff finding of the class "a test loosened or deleted" is released as not taken by an approving console record
    (v110-gate-hygiene, line 6); refuses, naming the part, when the record does not approve it. Any other finding gets False."""
    if set(item["classes"]) != {safety_scan.TESTS}:
        return False
    own = list(item.get("orig") or item["files"])
    extra = [f for f in files if f not in item["files"]]
    extra and refuse("--files %s is not one of the finding's own files; a record-backed close takes none" % ", ".join(extra))
    check(top, slug, own, own, record)  # a token for every file of the finding, as the ruled fix needs
    return True


def hand_note(cfg, state):
    """What pr says where the merge won't go through merge.py: its holds can't be enforced on a merge by hand."""
    if not state.get("one_review") or cfg.get("auto_merge") is True and state.get("release") != "ask":
        return ""
    return "NOTE: a merge done by hand doesn't run merge.py's one-review checks, so they are not enforced on it"
