#!/usr/bin/env bash
# Tests for `health.py status`, the Rules page and its approval hold. usage: bash dev/toy/test-rulebook.sh CASE
set -eu
here=$(cd "$(dirname "$0")/../.." && pwd -P)
exec python3 -B - "$here" "${1:-}" <<'PY'
import hashlib, os, re, shutil, subprocess, sys, tempfile, time

ROOT, CASE = sys.argv[1], sys.argv[2]
TMP = os.path.realpath(tempfile.mkdtemp(prefix="rulebook-"))
AT = chr(64)
HOMEPATH, TILDE, EMAIL = "/" + "Users" + "/someone/notes", "~" + "/notes", "someone" + AT + "example.invalid"
NAME = "zzqx-made-up-name"
BEGIN, END = "<!-- rules:begin -->", "<!-- rules:end -->"
APPROVAL = "- Approved by the owner "
COLS = "id words date enforcement home moves retired test check".split()
SECTIONS = ["Problem", "Where it runs", "Functional requirements", "Non-functional requirements", "Non-goals",
            "Success metrics", "Tests", "Settings", "Reference", "Revisions"]

for key in [k for k in os.environ if k.startswith(("GIT_", "LOOP_"))]:
    del os.environ[key]
os.environ.update(HOME=TMP + "/home", USERPROFILE=TMP + "/home", XDG_CONFIG_HOME=TMP + "/home/.config", GIT_CONFIG_GLOBAL="/dev/null",
                  GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="toy", GIT_COMMITTER_NAME="toy",
                  GIT_AUTHOR_EMAIL="toy" + AT + "example.invalid", GIT_COMMITTER_EMAIL="toy" + AT + "example.invalid",
                  LOOP_PRIVATE_NAMES=TMP + "/names", PYTHONDONTWRITEBYTECODE="1")

SPEC = """<!-- workflow-docs -->
# Demo

### Functional requirements

- **DEMO-1** (New) The first thing holds.
  - *What changed:* nothing.
- **DEMO-2** (New) The second thing holds.

### Tests

| ID | Test |
|---|---|
| DEMO-1 | the first thing is tried. |
| DEMO-2 | the second thing is tried. |
"""
PAGE = """<!-- workflow-docs -->
# Rules

### Functional requirements

- **RULE-1** (New) One line per rule.
- **RULE-2** (New) Each item is marked.

### Tests

| ID | Test |
|---|---|
| RULE-1 | `own-page`: a line with no date fails. |
| RULE-2 | an older pass is not checked. |

## Status

<!-- rules:begin -->
<!-- rules:end -->
"""
ROWS = [("own-a", ""), ("own-b", ""), ("own-c", ""), ("own-page", ""), ("own-spec", "DEMO-1")]


def need(ok, what, out=""):
    if not ok:
        print("FAIL %s: %s" % (CASE, what))
        print(out)
        sys.exit(1)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def sh(cwd, *args):
    done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=280)
    return done.returncode, done.stdout + done.stderr


def git(repo, *args):
    code, out = sh(repo, "git", *args)
    need(code == 0, "git " + " ".join(args), out)
    return out.strip()


def commit(repo, message="toy"):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", message)


def new(name):
    repo = os.path.join(TMP, name)
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "main")
    write(repo + "/README.md", "toy\n")
    commit(repo)
    return repo


def rule(id="R1", words="Keep it small", date="2026-01-02", enforcement="hand", home="DEMO", moves="", retired="",
         test="", check="a size test would show it"):
    return "\t".join([id, words, date, enforcement, home, moves, retired, test, check])


def rules(repo, *lines):
    write(repo + "/.loop/rules.tsv", "\t".join(COLS) + "\n" + "".join(x + "\n" for x in lines))


def demo(name, *lines, branch=""):
    """A repo with one spec page, a Rules page and five rows; `branch` leaves the base with no rules file."""
    repo = new(name)
    write(repo + "/docs/wiki/spec-DEMO.md", SPEC)
    write(repo + "/docs/wiki/Rules.md", PAGE)
    table = "".join("%s\tland\ttrue\t%s\t\tGiven a toy, when it runs, then it passes\tcriterion\t\n" % r for r in ROWS)
    write(repo + "/.loop/regression.tsv", "# id\tlevel\tcommand\tgoal\tseen_red\tdescription\tcategory\tlink\n" + table)
    commit(repo)
    if branch:
        git(repo, "checkout", "-q", "-b", branch)
    rules(repo, *lines)
    commit(repo)
    return repo


def status(repo, *args):
    return sh(repo, sys.executable, ROOT + "/skills/workflow-health/scripts/health.py", "status", *args)


def ran(repo, fresh=True, **rows):
    """Write this branch's lane record: own_a="PASS", or ("PASS", {"flaky": "yes"})."""
    sys.path.insert(0, ROOT + "/skills/workflow-regression/scripts")
    import lanes
    results = []
    for key, value in rows.items():
        state, extra = value if isinstance(value, tuple) else (value, {})
        results.append(dict({"id": key.replace("_", "-"), "state": state, "seconds": 1, "clean": "yes", "flaky": ""}, **extra))
    lanes.save(lanes.record_path(repo), repo, "toy", results, git(repo, "rev-parse", "HEAD"), "2026-01-01T00:00:00Z", fresh)


def cells(line):
    return [x.strip() for x in re.split(r"(?<!\\)\|", line)[1:-1]]


def tables(repo):
    """Run --write; ({item: active cells}, {item: retired cells})."""
    code, out = status(repo, "--write")
    need(code == 0, "status --write", out)
    block = read(repo + "/docs/wiki/Rules.md").split(BEGIN, 1)[1].split(END, 1)[0]
    found = [cells(x) for x in block.split("\n") if x.startswith("| ")]
    return ({c[0]: c for c in found if len(c) == 9 and c[0] != "item"},
            {c[0]: c for c in found if len(c) == 6 and c[0] != "item"})


def marked(repo, key, want, why, evidence=""):
    row = tables(repo)[0][key]
    need(row[6] == want, "%s: %s should be %s, is %s" % (why, key, want, row[6]), str(row))
    need(evidence in row[7], "%s: evidence of %s should hold %r" % (why, key, evidence), str(row))


def fails(repo, phrase, why, *args):
    code, out = status(repo, *args)
    need(code == 1 and phrase in out, "%s should fail naming %r (exit %d)" % (why, phrase, code), out)


def case_file():
    repo = demo("file", rule(), rule("R2"))
    code, out = status(repo)
    need(code == 0, "a good file passes", out)
    page = read(repo + "/docs/wiki/Rules.md")
    for field in ("id", "words", "date", "enforcement", "home"):
        rules(repo, rule(**{field: ""}), rule("R2"))
        fails(repo, "rules.tsv:2: empty " + field, "an empty " + field)
    for bad, phrase in ((rule(date="2026-13-01"), "bad date"), (rule(enforcement="robot"), "bad enforcement"),
                        (rule(home="NOPE"), "bad home"), (rule("R01"), "bad ID"), (rule(check=""), "empty check"),
                        (rule() + "\textra", "10 columns"), (rule(words="see " + HOMEPATH), "hold a home folder path"),
                        (rule(words="mail " + EMAIL), "hold an email address"),
                        (rule(retired="2026-02-01 enforced by DEMO-9"), "DEMO-9 is no requirement")):
        rules(repo, bad, rule("R2"))
        fails(repo, phrase, phrase, "--write")
        need(read(repo + "/docs/wiki/Rules.md") == page, "a failing file writes nothing (%s)" % phrase)
    rules(repo, rule(), rule("R1"))
    fails(repo, "rules.tsv:3: R1 is already on line 2", "a repeated ID")
    rules(repo, rule())
    fails(repo, "R2 was removed", "a removed ID")
    rules(repo, rule(words="Keep it tiny"), rule("R2"))
    fails(repo, "R1 changed its words or date", "a reworded ID")


def case_marks():
    two = rule(test="own-a, own-b", check="")
    repo = demo("marks", two, branch="work")
    ran(repo, own_a="PASS", own_b="PASS")
    marked(repo, "R1", "met", "two current clean passes")
    for state in ("FAIL", "KNOWN"):
        ran(repo, own_a=state, own_b="PASS")
        marked(repo, "R1", "not met", state + " beside a pass")
    runs = repo + "/.loop/regression-runs.tsv"
    write(runs, "own-a\tFAIL\t2026-01-01\trun\t\tabcdef012\n")
    ran(repo, own_b="PASS")
    marked(repo, "R1", "not checked", "a tracked FAIL with no lane result, beside a pass", "tracked")
    ran(repo, own_a="PASS")
    marked(repo, "R1", "met", "its own current pass answers a tracked FAIL", "tracked")
    write(runs, "own-a\tPASS\t2026-01-01\trun\t\tabcdef012\n")
    ran(repo)
    marked(repo, "R1", "not checked", "a pass only in the tracked table", "tracked")
    os.remove(runs)
    marked(repo, "R1", "not checked", "no record")
    for label, value in (("skipped", "SKIPPED"), ("flaky", ("PASS", {"flaky": "yes"})), ("unclean", ("PASS", {"clean": "no"}))):
        ran(repo, own_a=value)
        marked(repo, "R1", "not checked", label)
    ran(repo, own_a="PASS")
    for label, changed in (
            ("enforcement move", rule(enforcement="script", moves="2026-02-01 enforcement hand>script", test="own-a, own-b", check="")),
            ("home move", rule(home="no feature yet", moves="2026-02-01 home DEMO>no feature yet", test="own-a, own-b", check="")),
            ("words", rule(words="Keep it tiny", test="own-a, own-b", check="")),
            ("date", rule(date="2026-01-03", test="own-a, own-b", check="")),
            ("test column", rule(test="own-a", check=""))):
        rules(repo, changed)
        marked(repo, "R1", "not checked", "a pass recorded before the rule's %s changed" % label, "stale")
    rules(repo, rule())
    marked(repo, "R1", "not checked", "no row of its own")
    rules(repo, two)
    ran(repo, own_spec="PASS", own_page="PASS", own_a="PASS")
    marked(repo, "R1", "met", "met through the rule's test column")
    marked(repo, "RULE-1", "met", "met through a Tests cell")
    marked(repo, "DEMO-1", "met", "met through a goal-column row")
    for label, text in (("edited", SPEC.replace("nothing.", "everything.")), ("deleted", SPEC.replace("  - *What changed:* nothing.\n", ""))):
        write(repo + "/docs/wiki/spec-DEMO.md", text)
        marked(repo, "DEMO-1", "not checked", "a continuation line was " + label, "stale")
    write(repo + "/docs/wiki/spec-DEMO.md", SPEC)
    table = read(repo + "/.loop/regression.tsv")
    write(repo + "/.loop/regression.tsv", table.replace("own-c\tland\ttrue\t\t", "own-c\tland\ttrue\t\t2026-01-01"))
    rules(repo, rule(test="own-c", check=""))
    ran(repo)
    marked(repo, "R1", "not checked", "a seen-failing date is no result")
    for label, lines in (("a Tests cell", [rule(test="own-page")]), ("a goal column", [rule(test="own-spec")]),
                         ("another rule", [rule(test="own-a"), rule("R2", test="own-a")])):
        rules(repo, *lines)
        fails(repo, "owned by more than one item", "a row already owned through " + label)


def case_hints():
    repo = demo("hints", rule(test="own-a", check=""), rule("R2"), rule("R3", test="own-c", check=""))
    ran(repo, own_a="FAIL")
    active = tables(repo)[0]
    need(active["R1"][8].startswith("suggestion: run own-a"), "a not met item has a suggestion", str(active["R1"]))
    for key, text in (("DEMO-1", "the first thing is tried."), ("DEMO-2", "the second thing is tried."),
                      ("RULE-2", "an older pass is not checked."), ("R2", "a size test would show it"), ("R3", "rows own-c")):
        need(active[key][6] == "not checked" and text in active[key][8], "%s names the check %r" % (key, text), str(active[key]))
    need("name its row in the rule's test column" in active["R2"][8], "an untested rule says where to add its row", str(active["R2"]))
    for row in active.values():
        need(row[6] == "met" or row[8], "an empty last column", str(row))
        need("goal column" not in row[8], "a hint suggests a goal column", str(row))
    rules(repo, rule(check=""))
    fails(repo, "empty check", "a rule with neither test nor check")


def case_moves():
    repo = demo("moves", rule(), rule("R2"))
    move = "2026-02-01 enforcement hand>script"
    one = rule(enforcement="script", moves=move)
    rules(repo, one, rule("R2"))
    commit(repo)
    need(tables(repo)[0]["R1"][5] == move, "a move shows with its date")
    git(repo, "checkout", "-q", "docs/wiki/Rules.md")
    for bad, phrase in ((rule(enforcement="script"), "dropped a recorded move"),
                        (rule(enforcement="tool", moves=move + "; 2026-03-01 enforcement hand>tool"), "starts from hand")):
        rules(repo, bad, rule("R2"))
        fails(repo, phrase, phrase)
    rules(repo, one, rule("R2", enforcement="script"))
    fails(repo, "R2 changed its enforcement with no later dated move", "a change with no move")
    gone = rule("R2", retired="2026-03-01 enforced by DEMO-1")
    rules(repo, one, gone)
    ran(repo, own_spec="PASS")
    active, retired = tables(repo)
    need("R2" not in active and "R2" in retired, "a retired rule leaves the active table and stays on the page")
    need(retired["R2"][3] == "2026-03-01 enforced by DEMO-1" and retired["R2"][5] == "met",
         "it shows its requirement's mark", str(retired["R2"]))
    commit(repo)
    rules(repo, one, rule("R2"))
    fails(repo, "R2 dropped or changed its retirement", "a dropped retirement")
    rules(repo, rule(words="[redacted] stays small", enforcement="script", moves=move + "; 2026-04-01 words redacted"), gone)
    code, out = status(repo)
    need(code == 0, "a recorded redaction passes", out)
    rules(repo, rule(words="Keep it tiny", enforcement="script", moves=move), gone)
    fails(repo, "R1 changed its words or date", "an unrecorded rewording")
    straight = demo("straight", rule())
    rules(straight, rule(enforcement="tool"))
    commit(straight, "straight to the base")
    fails(straight, "R1 changed its enforcement with no later dated move", "a change committed straight to the base")


def case_output():
    repo = demo("output", rule(test="own-a", check=""), rule("R2"))
    ran(repo, own_a="FAIL")
    code, out = status(repo)
    need(code == 0, "status exits 0 whatever the marks", out)
    need("DEMO: not met R1 (3 of 4 not checked)" in out, "one line per feature names only not met items", out)
    need("RULE: not met none (2 of 2 not checked)" in out, "a feature with nothing failing says none", out)
    need(git(repo, "status", "--porcelain") == "", "status alone changes no file")
    tables(repo)
    text = read(repo + "/docs/wiki/Rules.md")
    need("| computed at |" in text and git(repo, "rev-parse", "HEAD") in text, "the page names its commit", text)
    need(TMP not in text, "an absolute path was written", text)
    git(repo, "checkout", "-q", "docs/wiki/Rules.md")
    for bad in (HOMEPATH, TILDE, EMAIL, NAME):
        write(repo + "/docs/wiki/spec-DEMO.md", SPEC.replace("second thing is tried", "second thing is tried by " + bad))
        code, out = status(repo, "--write")
        need(code == 1 and "not written" in out, "a refused cell exits 1", out)
        need(read(repo + "/docs/wiki/Rules.md") == PAGE, "a refused cell writes nothing")
    write(repo + "/docs/wiki/spec-DEMO.md", SPEC)
    os.environ.pop("LOOP_PRIVATE_NAMES")
    code, out = status(repo, "--write")
    need(code == 1 and read(repo + "/docs/wiki/Rules.md") == PAGE, "no name list writes nothing", out)
    os.environ["LOOP_PRIVATE_NAMES"] = TMP + "/names"
    for label, text in (("no markers", PAGE.replace(BEGIN + "\n" + END + "\n", "")), ("no page", None)):
        if text is None:
            os.remove(repo + "/docs/wiki/Rules.md")
        else:
            write(repo + "/docs/wiki/Rules.md", text)
        code, out = status(repo, "--write")
        need(code == 1 and "DEMO: not met" in out and "if this page is meant for rules" in out, label, out)
        need(text is None and not os.path.exists(repo + "/docs/wiki/Rules.md") or
             text is not None and read(repo + "/docs/wiki/Rules.md") == text, label + " writes nothing")
    empty = new("empty")
    code, out = status(empty, "--write")
    need(code == 0 and "nothing to check" in out, "no rules and no requirements", out)


def case_same():
    repo = demo("same", rule(test="own-a", check=""), rule("R2", retired="2026-02-01"))
    ran(repo, own_a="PASS")
    pages = []
    for _ in range(2):
        start = time.time()
        tables(repo)
        need(time.time() - start < 60, "a status --write passed 1 minute")
        pages.append(read(repo + "/docs/wiki/Rules.md"))
    need(pages[0] == pages[1], "the same inputs gave different bytes")


def hold_step():
    """The approval step's script, taken from the workflow file."""
    lines = read(ROOT + "/.github/workflows/quick-checks.yml").split("\n")
    at = next((i for i, x in enumerate(lines) if x.strip() == "- name: Rules page approval hold"), None)
    need(at is not None, "quick-checks.yml has no 'Rules page approval hold' step")
    need(lines[at + 1].strip() == "run: |", "the step's run block", lines[at + 1])
    indent, body = len(lines[at + 2]) - len(lines[at + 2].lstrip()), []
    for line in lines[at + 2:]:
        if line.strip() and len(line) - len(line.lstrip()) < indent:
            break
        body.append(line[indent:])
    return "\n".join(body) + "\n"


def held(text):
    """Run the step on a folder holding this page (or none); (exit, output)."""
    folder = tempfile.mkdtemp(dir=TMP)
    os.makedirs(folder + "/skills/workflow-delivery/scripts")
    shutil.copy(ROOT + "/skills/workflow-delivery/scripts/private.py", folder + "/skills/workflow-delivery/scripts/")
    if text is not None:
        write(folder + "/docs/wiki/Rules.md", text)
    write(folder + "/step.sh", hold_step())
    keep = os.environ.pop("LOOP_PRIVATE_NAMES", None)
    try:
        return sh(folder, "bash", "-e", folder + "/step.sh")
    finally:
        if keep:
            os.environ["LOOP_PRIVATE_NAMES"] = keep


def text_hash(text):
    lines = text.split("\n")
    lines = lines[:lines.index(BEGIN) + 1] + lines[lines.index(END):]
    return hashlib.sha256("\n".join(x for x in lines if not x.startswith(APPROVAL)).encode()).hexdigest()


def approve(text):
    """A copy with the draft words gone and a matching approval line."""
    text = "\n".join(x for x in text.replace(" · draft, not yet approved", "").split("\n") if not x.startswith(APPROVAL))
    text = text.replace("## Status\n", APPROVAL + "DATE\n\n## Status\n")
    return text.replace(APPROVAL + "DATE", APPROVAL + "2026-01-01, record toy-1, text " + text_hash(text))


def refused(page):
    """Every way an approved page must stop passing."""
    good = approve(page)
    code, out = held(good)
    need(code == 0, "an approved page passes with no name list", out)
    line = next(x for x in good.split("\n") if x.startswith(APPROVAL))
    before = good.replace("## Status\n", "More text.\n\n## Status\n")
    for label, text in (
            ("the draft words", approve(page.replace("## Status\n", "draft, not yet approved\n\n## Status\n"))),
            ("no approval line", good.replace(line + "\n", "")),
            ("changed text", before),
            ("a home path", approve(page.replace("## Status\n", "See %s.\n\n## Status\n" % HOMEPATH))),
            ("an email address", approve(page.replace("## Status\n", "Ask %s.\n\n## Status\n" % EMAIL))),
            ("a second marker pair", good + BEGIN + "\n" + END + "\n"),
            ("an unclosed begin marker", good.replace(END + "\n", "")),
            ("text inside the block", good.replace(BEGIN + "\n", BEGIN + "\nA new rule of mine.\n")),
            ("a second approval line", good.replace(line, line + "\n" + line)),
            ("a cut-short approval line", good.replace(line, line[:-8]))):
        code, out = held(text)
        need(code != 0, "the step should fail on " + label, out)


def case_hold():
    for label, text in (("no page", None), ("no marker", "# Rules\n\ndraft, not yet approved\n")):
        code, out = held(text)
        need(code == 0, label + " passes", out)
    code, out = held(PAGE.replace("## Status\n", "draft, not yet approved\n\n## Status\n"))
    need(code != 0, "a marked draft fails", out)
    refused(PAGE)
    table = "| computed at |\n|---|\n| abc |\n\n| item | words | date | retired | moves | mark |\n" + "|---|" + "---|" * 5 + "\n| R1 | a \\| b | d | r |  |  |\n"
    code, out = held(approve(PAGE).replace(BEGIN + "\n", BEGIN + "\n" + table))
    need(code == 0, "generated table lines pass", out)


def case_page():
    text = read(ROOT + "/docs/wiki/Rules.md")
    lines = text.split("\n")
    need(lines[0] == "<!-- workflow-docs -->", "the first line", lines[0])
    need([x[4:] for x in lines if x.startswith("### ")] == SECTIONS, "the ten sections in order")
    need("Principle: 2 Sensed" in lines, "the principle line")
    reqs = re.findall(r"^- \*\*(RULE-\d)\*\* (.*)$", text, re.M)
    need([k for k, _ in reqs] == ["RULE-%d" % n for n in range(1, 7)], "RULE-1 to RULE-6", str(reqs))
    need(all(len(words.split()) <= 60 for _, words in reqs), "a requirement over 60 words")
    for title in ("Functional requirements", "Non-functional requirements"):
        part = text.split("\n### %s\n" % title, 1)[1].split("\n### ", 1)[0]
        need(len(re.findall(r"^- \*\*RULE-", part, re.M)) <= 5, "over 5 requirements under " + title)
    code, out = sh(ROOT, sys.executable, ROOT + "/skills/workflow-docs/scripts/docs.py", "check")
    need(out.strip() and not re.search(r"^\S+ (Rules\b|\S*Rules\.md)", out, re.M), "docs.py reports the page", out)
    refused(text)
    code, out = held(text)
    need(code == 0, "the page is not approved by the owner yet (draft, approval line or hash)", out)


def case_adopter():
    for name, page, generated in (("marked", PAGE, True), ("plain", "<!-- workflow-docs -->\n# Rules\n\nOur own team rules live on this page.\n", False)):
        repo = new(name)
        write(repo + "/.loop/docs.tsv", "Notes\tREADME.md\n")
        write(repo + "/docs/wiki/Notes.md", "<!-- workflow-docs -->\n# Notes\n\nThis page describes the toy readme in more than ten words.\n")
        write(repo + "/docs/wiki/Rules.md", page)
        commit(repo)
        code, out = sh(repo, sys.executable, "-B", "-c",
                       "import sys; sys.path.insert(0, sys.argv[1]); import docs, pageformat\n"
                       "found = docs.problems(sys.argv[2], None)\n"
                       "print('GENERATED', 'Rules' in pageformat.GENERATED)\n"
                       "print('UNMAPPED', any(x[:2] == ('UNMAPPED', 'Rules') for x in found))\n",
                       ROOT + "/skills/workflow-docs/scripts", repo)
        need(code == 0, "docs.problems", out)
        need("GENERATED %s" % generated in out, "%s page: publish takes it only when marked" % name, out)
        need("UNMAPPED %s" % (not generated) in out, "%s page: UNMAPPED" % name, out)


def case_real():
    code, out = status(ROOT)
    need(code == 0, "the check passes on this repo's rules file", out)
    if sh(ROOT, "git", "cat-file", "-e", "origin/main:.loop/rules.tsv")[0] == 0:
        need("history not compared" not in out, "the base has the file, so the history is compared", out)
    plain = demo("plain", rule(), branch="work")
    code, out = status(plain)
    need(code == 0 and "history not compared" in out, "a base with no rules file", out)
    for name, source in (("full", demo("source", rule())), ("none", new("bare"))):
        commit(source, "a second commit")
        copy = os.path.join(TMP, "shallow-" + name)
        git(TMP, "clone", "-q", "--depth", "1", "file://" + source, copy)
        fails(copy, "a shallow clone", "a shallow clone (%s)" % name)


def case_frontdoor():
    """A marked Rules page stays off the front door; the same page without its markers does not."""
    repo = new("front")
    shutil.copytree(ROOT + "/docs/wiki", repo + "/docs/wiki")
    for rel in ("README.md", ".loop/config.json", ".loop/docs.tsv", "skills/workflow-health/references/commands.md"):
        write(repo + "/" + rel, read(ROOT + "/" + rel))
    marked = "<!-- workflow-docs -->\n# Rules\n\n- **RULE-1** (New) One line per rule.\n\n%s\n%s\n" % (BEGIN, END)
    for label, text, named in (("marked", marked, False), ("unmarked", marked.replace(BEGIN + "\n" + END + "\n", ""), True)):
        write(repo + "/docs/wiki/Rules.md", text)
        code, out = sh(repo, sys.executable, "-B", "-c",
                       "import sys; sys.path.insert(0, sys.argv[1]); import docs, render\n"
                       "for x in render.front(sys.argv[2], docs.feature_pages(sys.argv[2])): print(*x)\n",
                       ROOT + "/skills/workflow-docs/scripts", repo)
        need(code == 0, "render.front", out)
        found = any("DOC-23" in x and "RULE-1" in x for x in out.split("\n"))
        need(found == named, "a %s Rules page: DOC-23 naming RULE-1 should be %s" % (label, named), out)


def case_package():
    code, out = sh(ROOT, sys.executable, ROOT + "/dev/package.py", "--root", ROOT, "--out", TMP + "/package.zip", "--timeout", "240")
    need(code == 0, "the package check", out)
    need(os.path.exists(ROOT + "/skills/workflow-health/scripts/rulebook.py"), "rulebook.py is in it")
    need(os.path.getsize(ROOT + "/skills/workflow-docs/scripts/docs.py") < 20480, "docs.py is over the limit")
    rows = {x.split("\t")[0]: x.split("\t") for x in read(ROOT + "/.loop/regression.tsv").split("\n") if x.startswith("rulebook-")}
    for name in "file marks hints moves output same page adopter hold real".split():
        row = rows.get("rulebook-" + name)
        need(row and row[4].strip(), "row rulebook-%s exists with a seen-failing date" % name, str(row))


try:
    run = globals().get("case_" + CASE)
    if run is None:
        print("usage: bash dev/toy/test-rulebook.sh " + "|".join(sorted(k[5:] for k in globals() if k.startswith("case_"))))
        sys.exit(2)
    write(TMP + "/names", NAME + "\n")
    os.makedirs(os.environ["HOME"], exist_ok=True)
    run()
    print("PASS rulebook-" + CASE)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
PY
