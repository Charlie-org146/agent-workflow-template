#!/usr/bin/env python3
"""A task file's approval (DLF-1.3 at a task's start): which pages the owner approved, which ledger rows say so, and what
those pages list for each goal.

A task file `.loop/tasks/<task>.md` holds, besides Goals and Release, no page text, no safety item (those come from the hashed page copy), only:
  - Page: <label> | <sha256 of the page copy's bytes> | <ledger record> [| adds: <goal slugs>]
  - Lines <goal>: <the goal's approved done lines, a JSON list>
The page copy itself is kept OUTSIDE the repo: the Mac-local config `<git-common-dir>/loop/config.local.json` maps each page's sha256
to its path under "task_page_copies". A checkout without the copy opens nothing (typed starts). The committed lines must equal the
copy's lines, so a task file edited by hand no longer matches.
A page whose line has `adds:` is an amendment: only the goals it names are taken from it, never any other.
A ledger row covers a page only when its ids hold, as exact comma-split tokens, the task's name (`task-19`) and `sha256:<prefix>`
of that page (an amendment needs the sha token and each added goal's slug, since it is approved as a draft, not as the task).
No row that only names the task, and no slug alone, covers anything. The page's bytes are hashed as kept: a copy with
other line endings or any change mismatches and refuses; nothing is normalised. Standard library only."""
import hashlib
import importlib.util
import os
import re
import sys
import time

LIMIT_SECONDS, LIMIT_BYTES, LIMIT_LINES = 5.0, 200000, 60  # P3: the per-gate re-check is bounded, in code
HEAD = re.compile(r"^\*\*(?:\d+\. .*?\*\* \(`([a-z0-9-]+)`\)|Goal `([a-z0-9-]+)`, done lines:\*\*)", re.M)


class Refused(Exception):
    pass


def gate_module():
    """levels_gate from the sibling skill, or None when this install has none."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-regression", "scripts", "levels_gate.py")
    if not os.path.isfile(path):
        return None
    sys.path.insert(0, os.path.dirname(path))  # levels_gate imports its siblings
    try:
        spec = importlib.util.spec_from_file_location("levels_gate_for_task", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(os.path.dirname(path))
    return mod


def ledger(top):
    """levels_gate.ledger(top): {record: [ids]}, None when the machine keeps no ledger, {} when it can't be read. It is the one
    way a row is read here; row text is never copied anywhere."""
    mod = gate_module()
    return mod.ledger(top) if mod else None


def copies(top):
    """{sha256: path} of the page copies this machine keeps outside the repo, from its local config; {} when it has none."""
    import json
    mod = gate_module()
    try:
        path = os.path.join(mod.common_dir(top) or "", "loop", "config.local.json")
        held = json.load(open(path, encoding="utf-8")).get("task_page_copies")
        return held if isinstance(held, dict) else {}
    except (OSError, ValueError, AttributeError):
        return {}


def tasks_of(top, slug):
    """Every task file whose Goals line lists the goal."""
    folder, found = os.path.join(top, ".loop", "tasks"), []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".md"):
            text = open(os.path.join(folder, name), encoding="utf-8").read()
            got = re.search(r"^- +goals *: *(.*)$", text, re.M | re.I)
            if got and slug in re.split(r"[ ,|]+", got.group(1)):
                found.append(name[:-3])
    return found


def sections(text):
    """{goal: [numbered done lines]} of a page: a heading names the goal, its `N. ` lines follow until a blank line."""
    out, marks = {}, list(HEAD.finditer(text))
    names = [m.group(1) or m.group(2) for m in marks]
    len(set(names)) == len(names) or raise_("a goal heading appears twice on one page, so its lines are not the ones the owner read")
    for i, mark in enumerate(marks):
        body = text[mark.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        lines = []
        for line in body.split("\n"):
            if re.match(r"\d+\. ", line):
                lines.append(line.strip())  # goal.py's frozen lines are stripped too; nothing else is normalised
            elif lines and not line.strip():
                break
        out[mark.group(1) or mark.group(2)] = lines[:LIMIT_LINES]
    return out


def split_items(body):
    out = []
    for m in re.finditer(r"^- +Safety items? *: *(.*)$", body, re.M | re.I):
        for part in filter(None, (p.strip() for p in m.group(1).split(","))):
            name, _, files = part.partition(":")
            out.append({"class": name.strip(), "files": [files.strip()] if files.strip() else []})
    return out


def page_items(text):
    """{goal: items} from the hashed page text: `- Safety item: <class>[:<file or folder/>]` lines (or one `- Safety items:` line
    with a comma list) BEFORE the first goal heading list for every goal that page approves; one inside a goal's section lists for
    that goal only. Items are read only from the hashed page, never from the task file."""
    marks = list(HEAD.finditer(text))
    wide = split_items(text[:marks[0].start()] if marks else text)
    return {(m.group(1) or m.group(2)): wide + split_items(text[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)])
            for i, m in enumerate(marks)}


def approved_lines(text):
    """{goal: [lines]} of a task file's `Lines <goal>: [...]` lines, as committed."""
    import json
    out = {}
    for m in re.finditer(r"^- +Lines +([a-z0-9-]+) *: *(.*)$", text, re.M):
        try:
            out[m.group(1)] = [str(x) for x in json.loads(m.group(2))]
        except ValueError:
            out[m.group(1)] = None
    return out


def one_page(top, task, part, rows, started, committed=None, held=None):
    """(goal, lines, record) for each goal one Page line approves, or Refused."""
    len(part) >= 3 or raise_("a Page line of %s is torn" % task)
    name, sha, rid = part[:3]
    added = [s.strip() for s in part[3][len("adds:"):].split(",")] if len(part) > 3 and part[3].startswith("adds:") else []
    where = (held or {}).get(sha)
    where or raise_("this machine keeps no copy of page %s, so a start on it is typed" % name)
    try:
        raw = open(where, "rb").read(LIMIT_BYTES + 1)
    except OSError:
        raise Refused("page copy %s can't be read" % name)
    len(raw) > LIMIT_BYTES and raise_("page copy %s is over the %d-byte limit" % (name, LIMIT_BYTES))
    hashlib.sha256(raw).hexdigest() == sha or raise_("page copy %s does not match its recorded sha256 (a changed or re-encoded copy opens nothing)" % name)
    ids = rows.get(rid)
    ids or raise_("record %s is not a row of the ledger" % rid)
    ids = [token.strip() for token in ids]
    why = console_why(top, rid, ids)
    why and raise_("record %s is a console record (%s), which opens no start" % (rid, why))
    [t for t in ids if t.startswith("sha256:") and len(t) >= 15 and sha.startswith(t[7:])] or raise_("record %s carries no sha256 token for %s" % (rid, name))
    if added:
        all(a in ids for a in added) or raise_("record %s does not name %s" % (rid, ", ".join(added)))
    else:
        task in ids or raise_("record %s does not name %s" % (rid, task))
    time.monotonic() - started > LIMIT_SECONDS and raise_("the re-check ran past its %d-second limit" % LIMIT_SECONDS)
    text = raw.decode("utf-8")
    items = page_items(text)
    got = [(goal, lines, rid, items.get(goal, [])) for goal, lines in sections(text).items() if not added or goal in added]
    for goal, lines, _, _ in got:
        (committed or {}).get(goal) == lines or raise_("the task file's approved lines for %s are not the page copy's" % goal)
    return got


def read(top, task, started=None):
    """The task's goals' approved done lines and listed safety items, or Refused with the reason."""
    started = started or time.monotonic()
    path = os.path.join(top, ".loop", "tasks", task + ".md")
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        raise Refused("task file %s can't be read" % task)
    pages = [[part.strip() for part in m.group(1).split("|")] for m in re.finditer(r"^- +Page *: *(.*)$", text, re.M)]
    pages or raise_("task file %s lists no page" % task)
    rows = ledger(top)
    rows is None and raise_("this machine keeps no ledger, so no record can be checked")
    rows or raise_("the ledger can't be read, so no record can be checked")
    goals, adds, bad, base, held = {}, {}, [], False, copies(top)
    items = {}
    for part in sorted(pages, key=lambda part: len(part) > 3 and part[3].startswith("adds:")):  # base pages first
        try:
            got = one_page(top, task, part, rows, started, approved_lines(text), held)
            clash = [goal for goal, _, _, _ in got if goal in goals]
            clash and raise_("goal %s is already approved by another page of %s: an amendment may not name a goal a base page lists" % (clash[0], task))
            for goal, lines, rid, listed in got:
                goals[goal], adds[goal], items[goal] = lines, rid, listed
        except Refused as why:  # a page that fails removes only the goals it lists; the others keep the pages they rest on
            bad.append(str(why))
        else:
            base = base or not (len(part) > 3 and part[3].startswith("adds:"))
    if not base:  # an amendment never opens a task by itself: it counts only beside a base page that matched
        goals, items = {}, {}
        bad.append("no base page of %s matched, so an amendment alone opens nothing" % task)
    return {"goals": goals, "by": adds, "items": items, "bad": bad}


def raise_(why):
    raise Refused(why)


CONSOLE_WRITERS = ("console", "owner-console")
C_NUMBER = re.compile(r"C\d+$")


def console_why(top, rid, ids):
    """Why a ledger record is a console record and so opens no start (done line 7, TD2975), or "". Any one of three: its writer
    names the console session, its id has the console's form (C and digits), or it cites a C-number among its ids."""
    if C_NUMBER.match(rid):
        return "its id has the console's form"
    if any(C_NUMBER.match(token.strip()) for token in ids):
        return "it cites a console C-number"
    mod = gate_module()
    try:
        with open(os.path.join(mod.common_dir(top) or "", "loop", "owner-words.tsv"), encoding="utf-8") as handle:
            for line in handle:
                row = line.rstrip("\n").split("\t")
                if row[0] == rid and len(row) > 2 and any(row[2].strip() == w or row[2].strip().startswith(w + ":") for w in CONSOLE_WRITERS):
                    return "its writer is the console"
    except (OSError, UnicodeError, AttributeError):
        pass
    return ""


BRIEF_STARTS = False  # the one switch of the question-free start (C1511, C1517): this goal ships it False; only a later owner-started goal changes this line
REF, SELF = "refs/remotes/origin/main", "skills/workflow-delivery/scripts/task_record.py"
START_ANSWER = re.compile(r'"(\\[ntr]|\s)*(approve|reject)(\\[ntr]|\s)+start\b', re.I)  # a copy of workflow-monitoring auto.START_ANSWER; a toy asserts they are equal
WRITER = re.compile(r"operation|operation-(mac|pc)")  # what `sessions.py owner-words --from owner` writes (never operation-top or a delegated value)


def names_bound(tree, name):
    """How many places bind `name` anywhere in the module (any store or del, argument, import, def, class, global, except, match capture)."""
    import ast
    count = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == name and isinstance(node.ctx, (ast.Store, ast.Del)):
            count += 1
        elif isinstance(node, ast.arg) and node.arg == name:
            count += 1
        elif isinstance(node, ast.alias) and (node.asname or node.name).split(".")[0] == name:
            count += 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            count += 1
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and name in node.names:
            count += 1
        elif isinstance(node, ast.ExceptHandler) and node.name == name:
            count += 1
        elif getattr(node, "name", None) == name and type(node).__name__ in ("MatchAs", "MatchStar"):
            count += 1
        elif type(node).__name__ == "MatchMapping" and node.rest == name:
            count += 1
    return count


def brief_starts_on(top):
    """The ONE place the question-free start is decided: True only when the committed text of REF (origin/main), never this checkout or a
    config, binds BRIEF_STARTS exactly once, at module level, to True. Every failure is OFF."""
    import ast
    import subprocess
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env["GIT_TERMINAL_PROMPT"] = "0"  # no prompt ever blocks (DEL-10)
    try:
        got = subprocess.run(["git", "-C", top, "--no-replace-objects", "show", REF + ":" + SELF], capture_output=True, timeout=60, env=env)
        if got.returncode:
            return False
        tree = ast.parse(got.stdout.decode("utf-8"))
    except (OSError, subprocess.SubprocessError, UnicodeError, SyntaxError, ValueError, RecursionError):
        return False
    first = [n for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "BRIEF_STARTS"]
    return len(first) == 1 and names_bound(tree, "BRIEF_STARTS") == 1 and isinstance(first[0].value, ast.Constant) and first[0].value.value is True


def brief_of(top, task):
    """None when the task file has no `Brief:` line; else {label, sha, rid, n, milestone, body} from its one `Brief:` line and the
    briefs copy kept by sha (one read, hashed and parsed from the same bytes), or Refused."""
    import task_lists
    try:
        text = open(os.path.join(top, ".loop", "tasks", task + ".md"), encoding="utf-8").read()
    except OSError:
        raise Refused("task file %s can't be read" % task)
    found = re.findall(r"^- +Brief *: *(.*)$", text, re.M)
    if not found:
        return None
    len(found) == 1 or raise_("task file %s has %d Brief lines" % (task, len(found)))
    part = [x.strip() for x in found[0].split("|")]
    len(part) == 4 and re.fullmatch(r"[1-9][0-9]*", part[3]) or raise_("the Brief line of %s is torn" % task)
    label, sha, rid, n = part
    where = copies(top).get(sha)
    where or raise_("this machine keeps no copy of brief %s" % label)
    (not os.path.islink(where)) or raise_("brief copy %s is a symlink" % label)
    try:
        raw = open(where, "rb").read(LIMIT_BYTES + 1)
        len(raw) > LIMIT_BYTES and raise_("brief copy %s is over the %d-byte limit" % (label, LIMIT_BYTES))
        hashlib.sha256(raw).hexdigest() == sha or raise_("brief copy %s does not match its recorded sha256" % label)
        sha.startswith("910836ef") and raise_("the superseded briefs copy (910836ef) is never used")
        milestone, body = task_lists.brief_section(raw.decode("utf-8"), n)
    except (OSError, UnicodeError, task_lists.Refused) as why:
        raise Refused(str(why))
    return {"label": label, "sha": sha, "rid": rid, "n": n, "milestone": milestone, "body": body}


def owner_row(top, rid, token, sha):
    """Refused unless record `rid` is ONE row of owner-words.tsv (five fields, not a start answer) written by `operation` or
    `operation-mac|pc` (a `--from owner` row), no console record, whose ids hold `token` and a `sha256:` token of 16 or more hex digits
    prefixing `sha`. New code, failing closed on a missing helper, an unreadable ledger or any parse error."""
    mod = gate_module()
    mod is None and raise_("no ledger helper on this machine")
    try:
        with open(os.path.join(mod.common_dir(top) or "", "loop", "owner-words.tsv"), encoding="utf-8") as handle:
            rows = [line.rstrip("\n").split("\t") for line in handle if line.strip()]
    except (OSError, UnicodeError, AttributeError):
        raise Refused("the ledger can't be read")
    rows = [r for r in rows if len(r) == 5 and not START_ANSWER.match(r[3])]
    mine = [r for r in rows if r[0] == rid]
    len(mine) == 1 or raise_("record %s is not exactly one owner row" % rid)
    row = mine[0]
    WRITER.fullmatch(row[2].strip()) or raise_("record %s was not written as the owner's own words (writer %s)" % (rid, row[2].strip()[:20]))
    ids = [x.strip() for x in row[4].split(",")]
    why = console_why(top, rid, ids)
    why and raise_("record %s is a console record (%s)" % (rid, why))
    token in ids or raise_("record %s does not name %s" % (rid, token))
    [t for t in ids if re.fullmatch(r"sha256:[0-9a-fA-F]{16,64}", t) and sha.lower().startswith(t[7:].lower())] or raise_("record %s carries no sha256 token (16+ hex) for the brief" % rid)


def brief_covers(top, slug, task, lists):
    """The Brief route: ("covered", record, []) or ("none", why). OFF unless brief_starts_on(); never calls read()."""
    import task_lists
    if not brief_starts_on(top):
        return "none", "the question-free start is off (BRIEF_STARTS is not True on origin/main)"
    try:
        brief = brief_of(top, task)
        brief or raise_("task file %s has no Brief line" % task)
        owner_row(top, brief["rid"], "task-" + brief["n"], brief["sha"])
        gin, gnot, sha = lists or task_lists.goal_lists(top, slug)
        task_lists.state_sha(top, slug) == sha or raise_("the goal's lists differ from the frozen ones, or none were frozen")
        bin_, bnot = task_lists.brief_items(brief["body"])
        left = task_lists.beyond(gin, gnot, bin_, bnot)
        left and raise_("%s is beyond task %s's brief (%s)" % (left[0][1], brief["n"], left[0][0]))
    except (Refused, task_lists.Refused) as why:
        return "none", str(why)
    return "covered", brief["rid"], []


def covers(top, slug, frozen, lists=None):
    """("covered", record) when exactly one task file lists the goal, its pages check out, the page has the goal and its done
    lines equal the frozen ones byte for byte; ("differs", record, page_lines) when only the lines differ; ("none", why)
    otherwise, in which case the typed start keeps working. A task file with a `Brief:` and no `Page:` line takes the Brief route
    (off in this goal; `lists` is a test hook for the goal's current lists)."""
    tasks = tasks_of(top, slug)
    if len(tasks) != 1:
        return "none", "no task file lists %s" % slug if not tasks else "%s is on %d task files" % (slug, len(tasks))
    try:
        has_page = re.search(r"^- +Page *:", open(os.path.join(top, ".loop", "tasks", tasks[0] + ".md"), encoding="utf-8").read(), re.M)
    except OSError:
        has_page = True
    if not has_page:
        return brief_covers(top, slug, tasks[0], lists)
    try:
        got = read(top, tasks[0])
    except Refused as why:
        return "none", str(why)
    if slug not in got["goals"]:
        return "none", "; ".join(got["bad"]) or "the approved page has no section for %s" % slug
    if not frozen or list(got["goals"][slug]) != list(frozen):
        return "differs", got["by"][slug], got["goals"][slug]
    return "covered", got["by"][slug], got["items"].get(slug, [])
