#!/usr/bin/env python3
"""Mark the owner's rules and the feature requirements met, not met or not checked. Runs no rule and no test.

usage: health.py status [--write]   check .loop/rules.tsv, print one line per feature; --write also writes the table
"""
import datetime
import glob
import os
import re
import subprocess
import tempfile

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)

RULES = ".loop/rules.tsv"
COLS = ("id", "words", "date", "enforcement", "home", "moves", "retired", "test", "check")
KINDS = ("hand", "script", "tool")
NONE = "no feature yet"
BEGIN, END = "<!-- rules:begin -->", "<!-- rules:end -->"
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
REQID = r"[A-Z]{2,5}-\d+(?:\.\d+)?"
MOVE = re.compile(r"(\d{4}-\d{2}-\d{2}) (enforcement|home) (.+?)>(.+)")
REDACTED = re.compile(r"\d{4}-\d{2}-\d{2} words redacted")
RETIRED = re.compile(r"(\d{4}-\d{2}-\d{2})(?: enforced by (%s))?" % REQID)


def mod(skill, name):
    import defects
    return defects.mod(skill, name)


def git(root, *args):
    """git's output, or None when it fails or takes over 2 minutes."""
    try:
        done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root, capture_output=True, text=True,
                              errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return None


def public(text):
    """What a public pattern finds in text: a home path or an email address."""
    private = mod("workflow-delivery", "private")
    if private.HOME_DIR.search(text) or private.LOCAL_PATH.search(text) or "~/" in text:
        return "a home folder path"
    return "an email address" if EMAIL.search(text) else ""


def scan(root, text):
    return mod("workflow-delivery", "private").scan(root, None, texts={"rules": text})


def wiki_rel(root):
    import defects
    return os.path.relpath(defects.wiki(root), root).replace(os.sep, "/")


def blocks(text):
    """{requirement ID: its line and indented continuation lines}."""
    out, held, lines = {}, mod("workflow-docs", "spec").REQ, (text or "").split("\n")
    for at, line in enumerate(lines):
        found = held.match(line.rstrip("\r"))
        if found:
            end = at + 1
            while end < len(lines) and lines[end][:1] in (" ", "\t") and lines[end].strip():
                end += 1
            for key in found.group(1).split(", "):
                out[key] = "\n".join(x.rstrip() for x in lines[at:end])
    return out


def tests_of(text):
    """{ID: the text cells of its lines in the page's Tests table}."""
    out = {}
    part = re.split(r"^### Tests\s*$", text, maxsplit=1, flags=re.M)
    for line in (part[1].split("\n### ", 1)[0] if len(part) > 1 else "").split("\n"):
        found = re.match(r"\| (%s) \| (.*?) \|\s*$" % REQID, line)
        if found:
            out.setdefault(found.group(1), []).append(found.group(2))
    return out


def requirements(root):
    """{ID: {key, page, block, tests}} from every spec page and the Rules page."""
    folder, out = wiki_rel(root), {}
    for path in sorted(glob.glob(os.path.join(root, folder, "spec-*.md"))) + [os.path.join(root, folder, "Rules.md")]:
        text = (read(path) or "").split("\n" + BEGIN, 1)[0]
        cells = tests_of(text)
        for key, block in blocks(text).items():
            out[key] = {"key": key, "page": "%s/%s" % (folder, os.path.basename(path)), "block": block,
                        "tests": cells.get(key, [])}
    return out


def parse(text):
    """[(line number, cells)] of every rule line, the header left out."""
    lines = enumerate((text or "").split("\n"), 1)
    return [(n, line.rstrip("\r").split("\t")) for n, line in lines if n > 1 and line.strip()]


def as_rule(cells):
    return dict(zip(COLS, list(cells) + [""] * (len(COLS) - len(cells))))


def split(text, mark):
    return [x for x in text.split(mark) if x]


def day(text):
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", text)) and bool(datetime.date.fromisoformat(text))
    except ValueError:
        return False


def line_trouble(root, rule, reqs, homes):
    """Why one rule line is bad."""
    bad = ["empty %s" % k for k in ("id", "words", "date", "enforcement", "home") if not rule[k].strip()]
    if not rule["test"].strip() and not rule["check"].strip():
        bad.append("empty check (required while test is empty)")
    if rule["id"] and not re.fullmatch(r"R[1-9]\d*", rule["id"]):
        bad.append("bad ID (R and a number with no leading zero)")
    if rule["date"] and not day(rule["date"]):
        bad.append("bad date")
    if rule["enforcement"] and rule["enforcement"] not in KINDS:
        bad.append("bad enforcement (hand, script or tool)")
    if rule["home"] and rule["home"] != NONE and rule["home"] not in homes:
        bad.append("bad home (a spec prefix with a page, or %s)" % NONE)
    if "<!--" in rule["words"]:
        bad.append("words hold a comment opener")
    for column in ("words", "check"):
        if public(rule[column]):
            bad.append("%s hold %s" % (column, public(rule[column])))
    if scan(root, rule["words"] + "\n" + rule["check"])["state"] == "hit":
        bad.append("words or check match the private-name list")
    last = {}
    for move in split(rule["moves"], "; "):
        found = MOVE.fullmatch(move)
        if REDACTED.fullmatch(move):
            if "[redacted]" not in rule["words"]:
                bad.append("a redaction move with no [redacted] in the words")
        elif not found or not day(found.group(1)):
            bad.append("bad move")
        else:
            _, field, old, new = found.groups()
            if field == "enforcement" and (old not in KINDS or new not in KINDS):
                bad.append("bad move value")
            if last.get(field, old) != old:
                bad.append("a %s move starts from %s, not the previous %s" % (field, old, last[field]))
            last[field] = new
    bad += ["the last %s move ends at %s, the line says %s" % (f, v, rule[f]) for f, v in last.items() if v != rule[f]]
    if rule["retired"]:
        found = RETIRED.fullmatch(rule["retired"])
        target = found and found.group(2)
        if not found or not day(found.group(1)):
            bad.append("bad retired value")
        elif target and (target not in reqs or target.split("-")[0] != rule["home"]):
            bad.append("%s is no requirement on the home feature page" % target)
    return bad


def owners(rules, reqs, rows):
    """{row ID: the items that own it}, through all three links."""
    out = {}
    for rule in rules:
        for name in split(rule["test"], ", "):
            out.setdefault(name, set()).add(rule["id"])
    for key, item in reqs.items():
        if key.startswith("RULE-"):
            # the rows named in backticks at the start of a Tests cell
            for cell in item["tests"]:
                head = re.match(r"(?:`[\w.-]+`(?:, )?)*", cell).group(0)
                for name in re.findall(r"`([^`]+)`", head):
                    out.setdefault(name, set()).add(key)
    for row in rows:
        if row["goal"] in reqs:
            out.setdefault(row["id"], set()).add(row["goal"])
    return out


def compare(old, new):
    """Why the current rules lose or rewrite something an earlier committed version held."""
    bad, now = [], {r["id"]: r for r in new}
    for cells in old:
        was = as_rule(cells)
        key, rule = was["id"], now.get(was["id"])
        if rule is None:
            bad.append("%s was removed" % key)
            continue
        have, had = split(rule["moves"], "; "), split(was["moves"], "; ")
        rest = iter(have)
        if not all(move in rest for move in had):
            bad.append("%s dropped a recorded move" % key)
        redacted = any(REDACTED.fullmatch(m) and m not in had for m in have)
        if rule["date"] != was["date"] or (rule["words"] != was["words"] and not redacted):
            bad.append("%s changed its words or date" % key)
        if was["retired"] and rule["retired"] != was["retired"]:
            bad.append("%s dropped or changed its retirement" % key)
        for field in ("enforcement", "home"):
            if rule[field] == was[field]:
                continue
            added = [m for m in map(MOVE.fullmatch, [x for x in have if x not in had]) if m and m.group(2) == field]
            since = max([was["date"]] + [m.group(1) for m in map(MOVE.fullmatch, had) if m and m.group(2) == field])
            if not added or added[0].group(3) != was[field] or added[0].group(1) < since:
                bad.append("%s changed its %s with no later dated move" % (key, field))
    return bad


def history(root, rules, present):
    """(problems, note)."""
    import defects
    name = (defects.config_of(root) or {}).get("base") or "main"
    ref = next((r for r in ("refs/remotes/origin/" + name, "refs/heads/" + name)
                if git(root, "rev-parse", "--verify", "--quiet", r + "^{commit}")), "")
    cannot = "the history cannot be compared: "
    if (git(root, "rev-parse", "--is-shallow-repository") or "").strip() != "false":
        return [cannot + "a shallow clone"], ""
    if not ref:
        return [cannot + "the base branch %s cannot be read" % name], ""
    on_base = (git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or "").strip() == name
    end = "HEAD" if on_base else (git(root, "merge-base", "HEAD", ref) or "").strip()
    listed = git(root, "rev-list", "--first-parent", "--full-history", end, "--", RULES) if end else None
    if listed is None:
        return [cannot + "no readable history shared with %s" % name], ""
    versions = []
    for sha in listed.split():
        spot = "%s:%s" % (sha, RULES)
        if git(root, "cat-file", "-e", spot) is None:
            continue
        text = git(root, "show", spot)
        if text is None:
            return [cannot + "commit %s cannot be read" % sha[:9]], ""
        versions.append(text)
    if not versions:
        if git(root, "cat-file", "-e", "%s:%s" % (ref, RULES)) is not None:
            return [cannot + "%s has the file and the merge base does not: merge it first" % name], ""
        return [], "rules: history not compared: the base has no %s" % RULES
    if not present:
        return ["the rules file is gone"], ""
    bad = []
    for text in versions:
        bad += [x for x in compare([c for _, c in parse(text)], rules) if x not in bad]
    return bad, ""


def check(root, reqs, rows):
    """(rules, problems, note, present)."""
    text = read(os.path.join(root, RULES))
    present = text is not None
    homes = {key.split("-")[0] for key in reqs}
    rules, bad, seen = [], [], {}
    if present and text.split("\n", 1)[0].rstrip("\r") != "\t".join(COLS):
        bad.append("%s:1: bad header (the columns are %s)" % (RULES, ", ".join(COLS)))
    known = {row["id"] for row in rows}
    for number, cells in parse(text):
        rule = as_rule(cells)
        why = ["%d columns, not %d" % (len(cells), len(COLS))] if len(cells) != len(COLS) else []
        if rule["id"] in seen:
            why.append("%s is already on line %d" % (rule["id"], seen[rule["id"]]))
        seen.setdefault(rule["id"], number)
        why += line_trouble(root, rule, reqs, homes)
        why += ["test row %s is not in .loop/regression.tsv" % x for x in split(rule["test"], ", ") if x not in known]
        bad += ["%s:%d: %s" % (RULES, number, x) for x in why]
        rules.append(rule)
    bad += ["row %s is owned by more than one item: %s" % (name, ", ".join(sorted(keys)))
            for name, keys in sorted(owners(rules, reqs, rows).items()) if len(keys) > 1]
    past, note = history(root, rules, present)
    return rules, bad + ["%s: %s" % (RULES, why) for why in past], note, present


# --- marks ---

class Results:
    """This branch's lane record and the tracked run table."""

    def __init__(self, root):
        self.root, self.cache = root, {}
        lanes = mod("workflow-regression", "lanes")
        record, why = lanes.load(lanes.record_path(root), root)
        self.lane = record["rows"] if record else {}
        self.broken = why.startswith("record unreadable")
        table = (read(os.path.join(root, ".loop", "regression-runs.tsv")) or "").split("\n")
        cells = [line.split("\t") + [""] * 6 for line in table if line.strip() and not line.startswith("#")]
        self.tracked = {c[0]: (c[1], c[2], c[5]) for c in cells}

    def git(self, *args):
        if args not in self.cache:
            self.cache[args] = git(self.root, *args)
        return self.cache[args]

    def same(self, item, commit):
        """The item reads the same at that commit as the item given."""
        if "words" in item:
            old = self.git("show", "%s:%s" % (commit, RULES))
            old = next((as_rule(c) for _, c in parse(old) if c[0] == item["id"]), None)
            return bool(old) and all(old[k] == item[k] for k in ("words", "date", "enforcement", "home", "test"))
        return blocks(self.git("show", "%s:%s" % (commit, item["page"]))).get(item["key"]) == item["block"]


def mark(item, names, results):
    evidence, failing, good, held, commit_first = [], [], False, False, False
    for name in names:
        row, kept = results.lane.get(name), results.tracked.get(name)
        current = bool(row) and results.same(item, row["commit"])
        clean = current and row["status"] == "PASS" and row.get("clean") == "yes" and not row.get("flaky")
        if row:
            when = (results.git("show", "-s", "--format=%cs", row["commit"]) or "").strip()
            notes = ["stale"] * (not current) + ["unclean"] * (row.get("clean") != "yes") + ["flaky"] * bool(row.get("flaky"))
            evidence.append(" ".join([name, row["status"], when, row["commit"][:9]] + notes))
            dirty = row.get("clean") != "yes" if current else not results.same(item, "HEAD")
            commit_first = commit_first or dirty
        if kept and (not row or kept[0] == "FAIL"):
            evidence.append(" ".join(x for x in (name, kept[0], kept[1], kept[2][:9], "tracked") if x))
        if not row and not kept:
            evidence.append(name + " not run")
        if current and row["status"] in ("FAIL", "KNOWN"):
            failing.append(name)
        good = good or clean
        held = held or bool(kept and kept[0] == "FAIL" and not clean)
    if failing:
        return "not met", evidence, "suggestion: run %s, read its failure, fix the code or the row" % ", ".join(failing)
    if good and not held:
        return "met", evidence, ""
    if "words" in item:
        shows = item["check"] or "rows " + item["test"]
        none = "add that test and name its row in the rule's test column"
    else:
        shows = item["tests"][0] if item["tests"] else "no Tests-table line on its page"
        none = "name its row in the page's Tests table" if item["key"].startswith("RULE-") else "write that test"
    step = "run " + ", ".join(names) if names else none
    if commit_first:
        step = "commit the change, then " + step
    if results.broken:
        step = "repair this branch's lane record under loop/tests in the git folder, then " + step
    return "not checked", evidence, "check: %s; next: %s" % (shows, step)


def order(key):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", key)]


def judge(root, rules, reqs, rows):
    """[{key, feature, mark, evidence, hint, rule}] for every requirement and every rule."""
    results, held, out, olds = Results(root), owners(rules, reqs, rows), [], {}
    for _, cells in (mod("workflow-docs", "spec").load(root) or {}).get("old", []):
        for new in cells[2].split(","):
            olds.setdefault(new, []).append(cells[1])
    for key in sorted(reqs, key=order):
        state, evidence, hint = mark(reqs[key], sorted(n for n, keys in held.items() if key in keys), results)
        evidence += ["%s is under %s, not its own" % (r["id"], r["goal"]) for r in rows if r["goal"] in olds.get(key, [])]
        out.append({"key": key, "feature": key.split("-")[0], "mark": state, "evidence": evidence, "hint": hint})
    marks = {x["key"]: x["mark"] for x in out}
    for rule in sorted(rules, key=lambda r: order(r["id"])):
        item = {"key": rule["id"], "feature": rule["home"], "rule": rule}
        if rule["retired"]:
            item["mark"] = marks.get(RETIRED.fullmatch(rule["retired"]).group(2), "")
        else:
            item["mark"], item["evidence"], item["hint"] = mark(rule, split(rule["test"], ", "), results)
        out.append(item)
    return out


def live(item):
    return not item.get("rule", {}).get("retired")


def feature_lines(items):
    mine = [x for x in items if live(x)]
    out = []
    for name in sorted({x["feature"] for x in mine}, key=lambda n: (n == NONE, n)):
        marks = [(x["key"], x["mark"]) for x in mine if x["feature"] == name]
        bad = ", ".join(k for k, m in marks if m == "not met") or "none"
        unseen = sum(m == "not checked" for _, m in marks)
        out.append("%s: not met %s (%d of %d not checked)" % (name, bad, unseen, len(marks)))
    return out


# --- the page ---

def table(head, rows):
    cells = [[" ".join(str(c).split()).replace("|", "\\|") for c in row] for row in rows]
    return ["| %s |" % " | ".join(head), "|" + "---|" * len(head)] + ["| %s |" % " | ".join(row) for row in cells]


def block_of(commit, items):
    """(the generated lines, the item rows, each starting with its ID)."""
    active, retired = [], []
    for x in items:
        r = x.get("rule", {})
        words = [r.get(k, "") for k in ("words", "date")]
        if live(x):
            active.append([x["key"], x["feature"], *words, r.get("enforcement", ""), r.get("moves", ""), x["mark"],
                           "; ".join(x["evidence"]), x["hint"]])
        else:
            retired.append([x["key"], *words, r["retired"], r["moves"], x["mark"]])
    head = "item, feature, words, date, enforcement, moves, mark, evidence, suggestion or check".split(", ")
    out = table(["computed at"], [[commit]]) + [""] + table(head, active) + [""]
    return out + table("item, words, date, retired, moves, mark".split(", "), retired), active + retired


def write_page(root, items):
    """Replace the block between the markers; write nothing on any refusal. Returns an exit code."""
    rel = wiki_rel(root) + "/Rules.md"
    path = os.path.join(root, rel)
    text = read(path)
    lines = (text or "").split("\n")
    if lines.count(BEGIN) != 1 or lines.count(END) != 1 or lines.index(BEGIN) > lines.index(END):
        print("if this page is meant for rules, add to %s: <!-- workflow-docs --> first, then the lines %s and %s"
              % (rel, BEGIN, END))
        return 1
    block, rows = block_of((git(root, "rev-parse", "HEAD") or "").strip(), items)
    for row in rows:
        found = public("\n".join(str(c) for c in row))
        if found:
            print("%s not written: a cell of %s holds %s" % (rel, row[0], found))
            return 1
    result = scan(root, "\n".join(block))
    if result["state"] != "clean":
        print("%s not written: %s %s" % (rel, result["note"], "; ".join(result["hits"][:8])))
        return 1
    new = "\n".join(lines[:lines.index(BEGIN) + 1] + block + lines[lines.index(END):])
    if new != text:
        handle, temp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".part")
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as out:
            out.write(new)
        os.chmod(temp, 0o644)
        os.replace(temp, path)
    return 0


def status(root, write=False):
    """health.py status: exit 1 when the rules file fails or the page cannot be written, else 0."""
    import defects
    reqs, rows = requirements(root), defects.table(root)
    rules, bad, note, present = check(root, reqs, rows)
    if bad:
        print("\n".join(bad))
        return 1
    if not present:
        print("rules: no %s, so no rules" % RULES)
    if note:
        print(note)
    if not rules and not reqs:
        print("nothing to check")
        return 0
    items = judge(root, rules, reqs, rows)
    print("\n".join(feature_lines(items)))
    return write_page(root, items) if write else 0


if __name__ == "__main__":
    print(__doc__.strip())
