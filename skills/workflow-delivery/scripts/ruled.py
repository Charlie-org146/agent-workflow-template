#!/usr/bin/env python3
"""A ruled fix (v110-ruled-test-close-2): a finding of the class "a test loosened or deleted" matches by its path, so a fix
can't make the rescan clean. It may close as fixed only when --record names an approving record: an owner-words record
(oNNNN, who exactly "operation", text starting approve) or a console record (Cnnn, from the file named by
LOOP_CONSOLE_RECORDS, answer starting ANSWERED). Each must name this goal and every file of the finding that still matches.
Only the id is ever printed or recorded: no text of a record reaches a refusal, a log, a decision row, a commit or a PR.
Standard library only."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SHAPE = re.compile(r"(o|C)(\d+)")
NEGATION = re.compile(
    r"\b(no|not|never|dont|cannot|cant|wont|reject\w*|refus\w*|disapprove\w*|hold|wait|instead|unless|without|defer\w*|later|stop|only after)\b",
    re.I)


def refuse(text):
    sys.exit("REFUSED: %s (ONE_REVIEW_CLOSE)" % text)


def named(text, token, lead):
    """The token stands alone in the text: no name character before it, and after it none, but a full stop may end it."""
    return bool(re.search(r"(?<![%s])%s(?![\w-]|\.\w)" % (lead, re.escape(token)), text))


def names_goal(text, slug):
    return named(text, slug, r"\w.-")


def names_file(text, path):
    return named(text, path, r"\w./-")


def approves(text, prefix, slug, paths):
    """The text begins with its approval word and holds no word of refusal, once the goal and file names are taken out."""
    plain = text.replace("’", "'").replace("'", "")
    for token in [slug] + list(paths):
        plain = plain.replace(token, " ")
    return bool(re.match(prefix, text.strip())) and not NEGATION.search(plain)


def owner_row(top, ident):
    """The one owner-words row with this id, or a fixed refusal."""
    import fit
    try:
        auto = fit.monitor("auto", True)
        rows = [r for r in auto.owner_rows(top) if r[0] == ident]
    except Exception:
        refuse("the owner-words ledger can't be read here")
    len(rows) == 1 or refuse("record %s is not in the owner-words ledger exactly once" % ident)
    row = rows[0]
    row[2] == "operation" or refuse("record %s is not the owner's own words (its who is not operation)" % ident)
    try:
        text = json.loads(row[3])
    except ValueError:
        text = None
    isinstance(text, str) or refuse("record %s has no readable text" % ident)
    return text, text


def console_line(ident):
    """(answer text twice, for the one console record line with this id, or a fixed refusal."""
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
    info.st_uid == os.getuid() and not info.st_mode & 0o022 or refuse("console records are not available here: the file is not private to this user")
    lines = [x for x in raw.decode("utf-8", "replace").split("\n") if re.match(r"%s \| " % re.escape(ident), x)]
    len(lines) == 1 or refuse("record %s is not in the console records exactly once" % ident)
    fields = lines[0].split(" | ")
    len(fields) == 6 or refuse("record %s is not a console line of six fields" % ident)
    return fields[3], fields[3]


def check(top, slug, orig, matching, record):
    """Refuse, naming the part, unless `record` approves this goal's ruled fix of these files; returns the id."""
    shaped = SHAPE.fullmatch(record or "")
    shaped or refuse("--record is an owner-words id like o123 or a console id like C123")
    ident = record
    if shaped.group(1) == "o":
        both, answer = owner_row(top, ident)
        prefix = r"(?i)\s*approved?\b"
    else:
        both, answer = console_line(ident)
        prefix = r"\s*(ANSWERED|APPROVES)\b"
    names_goal(both, slug) or refuse("record %s does not name this goal" % ident)
    shown = [p for p in matching if not names_file(both, p)]
    shown and refuse("record %s does not name %s" % (ident, ", ".join(shown)))
    any(names_file(both, p) for p in orig) or refuse("record %s names none of the finding's own files" % ident)
    if shaped.group(1) == "C" and "APPROVES" in answer:  # the exact token path: APPROVES <slug> <file>, one per file
        short = [p for p in matching if not re.search(r"(?<![\w-])APPROVES\s+%s\s+%s(?![\w-]|\.\w)" % (re.escape(slug), re.escape(p)), answer)]
        short and refuse("record %s has no APPROVES token for this goal and %s" % (ident, ", ".join(short)))
    approves(answer, prefix, slug, orig + matching) or refuse("record %s does not approve (it must start approve or ANSWERED and hold no word of refusal)" % ident)
    return ident
