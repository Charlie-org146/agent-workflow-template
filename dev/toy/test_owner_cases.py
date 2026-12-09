"""Tests for the owner's test cases (goal v140-test-cases-mine-5), part 1: red first.

Each test names the owner case it carries out by its case ID in a pytest mark
(`case`), and the requirement it proves in a second mark (`proves`). The case
text itself lives only on the spec page, written by the owner; nothing here
copies it. A test marked `case` is a counted owner-case test; a test with no
`case` mark is a check of the checker (T-rows of the plan), never counted.

Part 1 pushes these before cases.py and the two enum files exist, so they fail
first on GitHub. Run: bash dev/toy/test-owner-cases.sh [test name]
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "skills" / "workflow-docs" / "scripts" / "cases.py"

RUNS = "value\tmeaning\nbefore merge\tfixture\ndaily on main\tfixture\n"
CHECKERS = "value\tmeaning\nscript\tfixture\nowner\tfixture\n"
BLOCKING = "value\tmeaning\nyes\tfixture\nno\tfixture\n"
HEAD = "### Tests\n\n| ID | Test | Checked on |\n|---|---|---|\n"


def case_row(req, lines):
    """One Tests row: the case lines joined by <br>, an empty Checked on cell."""
    return "| %s | %s | |\n" % (req, "<br>".join(lines))


def lines_of(when="before merge", by="script", drop=None, blocking="yes", swap=None):
    """The fixture's own five lines in order (made up here, not an owner case): Given, When, Then, Checked by, Blocking.
    drop names a part to leave out; swap names two parts to put in each other's place."""
    got = [("Given", "a fixture"), ("When", when), ("Then", "a fixture result"), ("Checked by", by), ("Blocking", blocking)]
    if drop:
        got = [kv for kv in got if kv[0] != drop]
    if swap:
        names = [name for name, _ in got]
        i, j = names.index(swap[0]), names.index(swap[1])
        got[i], got[j] = got[j], got[i]
    return ["**FEAT-2 case 1** (fixture)"] + ["%s: %s" % kv for kv in got]


def make_root(tmp_path, rows):
    """A throwaway repo root: the three value files and one spec page."""
    (tmp_path / ".loop").mkdir()
    (tmp_path / ".loop" / "case-runs.tsv").write_text(RUNS)
    (tmp_path / ".loop" / "case-checkers.tsv").write_text(CHECKERS)
    (tmp_path / ".loop" / "case-blocking.tsv").write_text(BLOCKING)
    (tmp_path / "docs" / "wiki").mkdir(parents=True)
    (tmp_path / "docs" / "wiki" / "spec-FEAT.md").write_text(HEAD + rows)
    return tmp_path


def case_then(req, num):
    """The Then line of case REQ/NUM as the owner wrote it, read from the requirement's spec page row.

    Part 3 copies the owner's cases onto the pages; until then there is no row and the test fails (the red).
    """
    heading = "**%s case %d**" % (req, num)
    for page in sorted((ROOT / "docs" / "wiki").glob("spec-*.md")):
        for line in page.read_text().splitlines():
            if line.startswith("| %s |" % req) and heading in line:
                for part in line.split("<br>"):
                    if part.strip().startswith("Then:"):
                        return part.split(":", 1)[1].strip().rstrip("|").strip()
    pytest.fail("%s case %d is not on a spec page yet: part 3 copies the owner's cases there" % (req, num))


def quoted(text):
    """The phrases the Then puts in double quotes."""
    return re.findall(r'"([^"]+)"', text)


def check(root):
    """Run `cases.py check ROOT`; a missing cases.py is a failure, not a skip."""
    assert CASES.is_file(), "cases.py does not exist yet: %s" % CASES
    return subprocess.run([sys.executable, "-I", str(CASES), "check", str(root)],
                          capture_output=True, text=True, timeout=120)


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c3")
def test_oc_FEAT_2_c3(tmp_path):
    """FEAT-2 case 3: a case missing one of its five parts (given, when, then, checked by, blocking), or with them in another order, fails the docs check, and names the case."""
    root_ok = tmp_path / "ok"
    root_ok.mkdir()
    ok = check(make_root(root_ok, case_row("FEAT-2", lines_of())))
    assert ok.returncode == 0, "a case with all five parts in order must pass: " + ok.stdout + ok.stderr
    for line in ("Given", "When", "Then", "Checked by", "Blocking"):
        root = tmp_path / ("no-" + line.replace(" ", "-"))
        root.mkdir()
        bad = check(make_root(root, case_row("FEAT-2", lines_of(drop=line))))
        assert bad.returncode == 1, "a case with no %s line must fail: %s" % (line, bad.stdout + bad.stderr)
        assert "FEAT-2 case 1" in bad.stdout + bad.stderr, "the finding must name the case"
    swapped = tmp_path / "swapped"
    swapped.mkdir()
    bad = check(make_root(swapped, case_row("FEAT-2", lines_of(swap=("When", "Then")))))
    assert bad.returncode == 1, "a case with two parts swapped must fail: " + bad.stdout + bad.stderr
    assert "FEAT-2 case 1" in bad.stdout + bad.stderr, "the finding must name the case"


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c4")
def test_oc_FEAT_2_c4(tmp_path):
    """FEAT-2 case 4: only values in the three value files pass (When in case-runs.tsv, Checked by in case-checkers.tsv, Blocking in case-blocking.tsv), written exactly as in the files."""
    for name, kwargs, word in (("runs", {"when": "whenever"}, "whenever"),
                               ("checkers", {"by": "somebody"}, "somebody"),
                               ("blocking", {"blocking": "maybe"}, "maybe")):
        root = tmp_path / name
        root.mkdir()
        bad = check(make_root(root, case_row("FEAT-2", lines_of(**kwargs))))
        assert bad.returncode == 1, "a value not in the file must fail: %s" % (bad.stdout + bad.stderr)
        assert word in bad.stdout + bad.stderr, "the finding must name the value"
        assert "FEAT-2 case 1" in bad.stdout + bad.stderr, "the finding must name the case"
    for when in ("before merge", "daily on main"):
        for by in ("script", "owner"):
            root = tmp_path / (when.replace(" ", "-") + "-" + by)
            root.mkdir()
            ok = check(make_root(root, case_row("FEAT-2", lines_of(when=when, by=by))))
            assert ok.returncode == 0, "%s / %s must pass: %s" % (when, by, ok.stdout + ok.stderr)
    for blocking in ("yes", "no"):
        root = tmp_path / ("blocking-" + blocking)
        root.mkdir()
        ok = check(make_root(root, case_row("FEAT-2", lines_of(blocking=blocking))))
        assert ok.returncode == 0, "Blocking %s must pass: %s" % (blocking, ok.stdout + ok.stderr)


def test_t7_enum_fields(tmp_path):
    """T7 (a check of the checker, not an owner case): both fields are checked against their file."""
    for name, kwargs in (("runs", {"when": "once"}), ("checkers", {"by": "when I check"})):
        root = tmp_path / name
        root.mkdir()
        bad = check(make_root(root, case_row("FEAT-2", lines_of(**kwargs))))
        assert bad.returncode == 1, bad.stdout + bad.stderr
    # an enum file with a value removed makes the same case fail
    root = tmp_path / "removed"
    root.mkdir()
    make_root(root, case_row("FEAT-2", lines_of(when="daily on main")))
    (root / ".loop" / "case-runs.tsv").write_text("value\tmeaning\nbefore merge\tfixture\n")
    gone = check(root)
    assert gone.returncode == 1, gone.stdout + gone.stderr


# ---- part 2: red first. cases.py status, keep, names and the page texts do not exist yet.

WAITS = "waits on the owner, item 97: a real page test that stays red, no proxy, no skip"


GOAL = ROOT / ".loop" / "goals" / "v140-test-cases-mine-5.md"
REQ_LINE = re.compile(r"^- \*\*([A-Z][A-Z0-9]*-\d+)\*\*\s*(.*)$")


def run_cases(*args, env=None):
    """Run `cases.py ARGS...`; a missing cases.py is a failure, not a skip."""
    assert CASES.is_file(), "cases.py does not exist yet: %s" % CASES
    return subprocess.run([sys.executable, "-I", str(CASES), *map(str, args)],
                          capture_output=True, text=True, timeout=120, env=env)


def page_reqs(page, root=ROOT):
    """{requirement ID: its statement} from the `- **ID** (tags) statement` lines of a spec page."""
    path = Path(root) / "docs" / "wiki" / page
    assert path.is_file(), "no such page: %s" % page
    found = {}
    for line in path.read_text().splitlines():
        m = REQ_LINE.match(line)
        if m:
            found[m.group(1)] = re.sub(r"^\([^)]*\)\s*", "", m.group(2)).strip()
    return found


def done_line(n):
    """The text after `reads:` of numbered done line N in the goal file, read by script, never retyped."""
    for line in GOAL.read_text().splitlines():
        m = re.match(r"^%d\. \S+ on \S+ reads: (.*)$" % n, line)
        if m:
            return m.group(1).strip()
    pytest.fail("done line %d has no `reads:` text in the goal file" % n)


def case_ids_on_pages():
    """Every `FEAT-2.c1`-style ID of a case heading on the real spec pages."""
    ids = set()
    for page in (ROOT / "docs" / "wiki").glob("spec-*.md"):
        ids.update("%s.c%s" % m for m in re.findall(r"\*\*([A-Z][A-Z0-9]*-\d+) case (\d+)\*\*", page.read_text()))
    return ids


def case_ids_marked():
    """Every case ID a test of this file carries out, from its `case` marks."""
    return set(re.findall(r'mark\.case\("([^"]+)"\)', Path(__file__).read_text()))


def make_tests_root(tmp_path, source):
    """A throwaway root: the fixture case on FEAT-2 and one test file, FEAT-2 case 1 as the owner's case."""
    root = make_root(tmp_path, case_row("FEAT-2", lines_of()))
    (root / "dev" / "toy").mkdir(parents=True)
    (root / "dev" / "toy" / "test_owner_cases.py").write_text(source)
    return root


MARKED = ('import pytest\n\n\n@pytest.mark.proves("FEAT-2")\n@pytest.mark.case("FEAT-2.c1")\n'
          'def test_oc_FEAT_2_c1():\n    pass\n')


def status_says(tmp_path, req, num, with_case, rows="", runs="", tag="Reviewed"):
    """Item 97 (C4930, C4954): the throwaway root of a Given, `cases.py status` run on it, and an assert that the report holds the line "REQ: phrase"
    for each phrase the case's Then quotes. The page holds REQ as one requirement line in the form the real pages use, "- **ID** (TAG) statement",
    TAG being Reviewed or a tagged form such as "Reviewed, Sensed"; its script case only when with_case, and a test file that carries out no case."""
    phrases = quoted(case_then(req, num))
    assert phrases, "WAITS: the Then of %s case %d quotes no phrase yet; %s" % (req, num, WAITS)
    head = "### Functional requirements\n\n- **%s** (%s) a fixture statement\n\n" % (req, tag)
    lines = ["**%s case 1** (fixture)" % req, "Given: a fixture", "When: before merge", "Then: a fixture result", "Checked by: script"]
    root = make_root(tmp_path, case_row(req, lines) if with_case else "")
    page = root / "docs" / "wiki" / "spec-FEAT.md"
    page.write_text(head + page.read_text())
    (root / "dev" / "toy").mkdir(parents=True)
    (root / "dev" / "toy" / "test_owner_cases.py").write_text("def test_other():\n    pass\n")
    (root / ".loop" / "regression.tsv").write_text(rows)
    (root / ".loop" / "regression-runs.tsv").write_text(runs)
    done = run_cases("status", root)
    assert done.returncode == 0, "cases.py status failed: " + done.stdout + done.stderr
    for phrase in phrases:
        assert "%s: %s" % (req, phrase) in done.stdout.splitlines(), "%s must show %r in the case status report; got: %s" % (req, phrase, done.stdout)


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c1")
def test_oc_FEAT_2_c1(tmp_path):
    """FEAT-2 case 1: a Reviewed requirement with no case shows as "not checked" in the case status report."""
    status_says(tmp_path, "FEAT-2", 1, with_case=False)


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c2")
def test_oc_FEAT_2_c2(tmp_path):
    """FEAT-2 case 2: a pull request from the loop that adds, changes or deletes a case line is refused, naming the case."""
    before = tmp_path / "before"
    after = tmp_path / "after"
    before.mkdir()
    after.mkdir()
    make_root(before, case_row("FEAT-2", lines_of()))
    make_root(after, case_row("FEAT-2", lines_of(when="daily on main")))
    same = run_cases("keep", before, before)
    assert same.returncode == 0, same.stdout + same.stderr
    changed = run_cases("keep", after, before)
    assert changed.returncode == 1, "a changed case must be refused: " + changed.stdout + changed.stderr
    assert "FEAT-2 case 1" in changed.stdout + changed.stderr, "the finding must name the case"
    empty = tmp_path / "empty"
    empty.mkdir()
    make_root(empty, "")
    added = run_cases("keep", before, empty)
    assert added.returncode == 1, "an added case must be refused: " + added.stdout + added.stderr
    assert "FEAT-2 case 1" in added.stdout + added.stderr, "the finding must name the case"
    gone = tmp_path / "gone"
    gone.mkdir()
    make_root(gone, "")
    deleted = run_cases("keep", gone, before)
    assert deleted.returncode == 1, "a deleted case must be refused: " + deleted.stdout + deleted.stderr
    assert "FEAT-2 case 1" in deleted.stdout + deleted.stderr, "the finding must name the case"
    repo = tmp_path / "repo"
    (repo / "docs" / "wiki").mkdir(parents=True)
    page = repo / "docs" / "wiki" / "spec-FEAT.md"

    def numbered(num, when):
        return case_row("FEAT-2", lines_of(when=when)).replace("case 1", "case %d" % num)

    def git(*args):
        who = ["-c", "user.name=t", "-c", "user.email=t" + chr(64) + "t.invalid", "-c", "commit.gpgsign=false"]
        done = subprocess.run(["git", *who, *args], cwd=repo, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        return done.stdout.strip()

    git("init", "-q")
    page.write_text(HEAD + numbered(1, "before merge") + numbered(3, "before merge"))
    git("add", "-A")
    git("commit", "-qm", "base")
    base = git("rev-parse", "HEAD")
    page.write_text(HEAD + numbered(1, "daily on main") + numbered(2, "before merge"))
    git("add", "-A")
    git("commit", "-qm", "head")
    out = subprocess.run([sys.executable, "-I", str(CASES), "guard", base, "HEAD"], cwd=repo, capture_output=True, text=True)
    assert out.returncode == 1, out.stdout + out.stderr
    for want in ("FEAT-2 case 1", "FEAT-2 case 2", "FEAT-2 case 3"):
        assert want in out.stdout, "the guard must name %s: %s" % (want, out.stdout)


def shows_not_enforced(num, targets):
    """The FEAT-6 page test: each target requirement's lines on spec-FEAT.md carry the phrase the Then quotes."""
    phrases = quoted(case_then("FEAT-6", num))
    assert phrases, "the Then quotes the phrase the page must show; " + WAITS
    assert targets, "the Given needs such a requirement on the page; " + WAITS
    lines = (ROOT / "docs" / "wiki" / "spec-FEAT.md").read_text().splitlines()
    for req in targets:
        text = " ".join(ln for ln in lines if ("**%s**" % req) in ln)
        assert all(p in text for p in phrases), "%s must show %s on its page; %s" % (req, phrases, WAITS)


@pytest.mark.proves("FEAT-6")
@pytest.mark.case("FEAT-6.c1")
def test_oc_FEAT_6_c1(tmp_path):
    """FEAT-6 case 1: a Reviewed requirement with a script case that no row carries out shows as "not enforced" in the case status report."""
    status_says(tmp_path, "FEAT-6", 1, with_case=True, tag="Reviewed, Sensed")


@pytest.mark.proves("FEAT-6")
@pytest.mark.case("FEAT-6.c2")
def test_oc_FEAT_6_c2(tmp_path):
    """FEAT-6 case 2: a Reviewed requirement whose only passing row names no case shows as "not enforced" in the case status report."""
    row = "\t".join(("plain", "land", "true", "FEAT-6", "2026-01-01", "a fixture row that names no case", "criterion", ""))
    status_says(tmp_path, "FEAT-6", 2, with_case=False, rows=row + "\n", runs="plain\tPASS\t2026-12-01\t\n")


@pytest.mark.proves("TEST-2")
@pytest.mark.case("TEST-2.c1")
def test_oc_TEST_2_c1(tmp_path):
    """TEST-2 case 1: a test with a proves mark and no case mark is neither run nor counted, and is named."""
    stray = MARKED + '\n\n@pytest.mark.proves("FEAT-2")\ndef test_stray():\n    pass\n'
    (tmp_path / "ok").mkdir()
    ok = run_cases("names", make_tests_root(tmp_path / "ok", MARKED))
    assert ok.returncode == 0, ok.stdout + ok.stderr
    (tmp_path / "bad").mkdir()
    root = make_tests_root(tmp_path / "bad", stray)
    (root / ".loop" / "regression.tsv").write_text("oc-FEAT-2-c1\ta\tb\tc\td\t[FEAT-2.c1] the marked test\n")
    status = run_cases("status", root)
    assert status.returncode == 0, status.stdout + status.stderr
    assert "test_stray" not in status.stdout and "test-owner-cases.sh stray" not in status.stdout, "delivery must not run it: " + status.stdout
    rows = run_cases("rows", root, env=dict(os.environ, LOOP_CASES_ONLY="1"))
    assert "stray" not in rows.stdout, "no row may name it: " + rows.stdout
    bad = run_cases("names", root)
    assert bad.returncode == 1, bad.stdout + bad.stderr
    assert "test_stray" in bad.stdout + bad.stderr, "the finding must name the test"


@pytest.mark.proves("TEST-2")
@pytest.mark.case("TEST-2.c2")
def test_oc_TEST_2_c2(tmp_path):
    """TEST-2 case 2: a case mark that points at no real case is refused, naming the test."""
    pointing = MARKED.replace("FEAT-2.c1", "FEAT-2.c9")
    (tmp_path / "bad").mkdir()
    bad = run_cases("names", make_tests_root(tmp_path / "bad", pointing))
    assert bad.returncode == 1, bad.stdout + bad.stderr
    assert "FEAT-2.c9" in bad.stdout + bad.stderr, "the finding must name the mark"
    assert "test_oc_FEAT_2_c1" in bad.stdout + bad.stderr, "the finding must name the test"


@pytest.mark.proves("TEST-2")
@pytest.mark.case("TEST-2.c3")
def test_oc_TEST_2_c3(tmp_path):
    """TEST-2 case 3: one command runs a case's test, the same on a machine and on GitHub."""
    (tmp_path / "r").mkdir()
    out = run_cases("status", make_tests_root(tmp_path / "r", MARKED))
    assert out.returncode == 0, out.stdout + out.stderr
    assert "bash dev/toy/test-owner-cases.sh oc_FEAT_2_c1" in out.stdout, out.stdout


def test_t1_feat_2_text(tmp_path):
    """T1 (a check of the checker): FEAT-2's statement on spec-FEAT.md is the owner's C1 wording, pinned by sha256; red shown on the old statement in a temp copy (console C5034)."""
    import hashlib
    # done line 1 superseded by the owner's C1 (C4966); goal.py cannot re-freeze a done line (goal.py:158)
    pinned = "97d66dd716daf84128ca9e171ffd8b1fa2b8ecccfc0afcdfd531e37b354bd3ad"
    sha = lambda text: hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert sha(page_reqs("spec-FEAT.md").get("FEAT-2") or "") == pinned, "FEAT-2's statement is not the owner's C1 wording"
    old = "- **FEAT-2** (Changed) Each requirement is one flat statement with one success metric, with a target and today's value. Its test cases are mine, each given, when, then, with when it runs from case-runs.tsv and who checks it from case-checkers.tsv; the loop never adds or changes one. One with none shows as not checked. A changeable number is a setting it names."
    page = (ROOT / "docs" / "wiki" / "spec-FEAT.md").read_text().split("\n")
    at = [i for i, line in enumerate(page) if line.startswith("- **FEAT-2** ")]
    assert len(at) == 1, "FEAT-2 must be on its page once"
    page[at[0]] = old
    (tmp_path / "docs" / "wiki").mkdir(parents=True)
    (tmp_path / "docs" / "wiki" / "spec-FEAT.md").write_text("\n".join(page))
    assert sha(page_reqs("spec-FEAT.md", tmp_path).get("FEAT-2") or "") != pinned, "the old statement must not match the pin"


def test_t3_feat_6_text():
    """T3 (a check of the checker): FEAT-6's statement on spec-FEAT.md equals done line 3."""
    assert page_reqs("spec-FEAT.md").get("FEAT-6") == done_line(3)


def test_t4_test_2_text():
    """T4 (a check of the checker): TEST-2's statement on spec-TEST.md equals done line 4."""
    assert page_reqs("spec-TEST.md").get("TEST-2") == done_line(4)


def test_t7_not_checked(tmp_path):
    """T7 (a check of the checker): a requirement with no case is marked not checked, one with a case is not."""
    root = make_root(tmp_path, case_row("FEAT-2", lines_of()))
    page = root / "docs" / "wiki" / "spec-FEAT.md"
    page.write_text("### Functional requirements\n\n- **FEAT-9** (New) a fixture requirement with no case\n"
                    "- **FEAT-2** (New) a fixture requirement with a case\n\n" + page.read_text())
    out = run_cases("status", root)
    assert out.returncode == 0, out.stdout + out.stderr
    lines = out.stdout.splitlines()
    assert any("FEAT-9" in ln and "not checked" in ln for ln in lines), out.stdout
    assert not any("FEAT-2 " in ln + " " and "not checked" in ln for ln in lines), out.stdout


def test_t7_cases_only(tmp_path):
    """T7 (a check of the checker): under LOOP_CASES_ONLY=1 a regression row naming no case is dropped.

    The part of T7 that runs regression.py on a fixture waits for part 4, where LOOP_CASES_ONLY lands.
    """
    root = make_root(tmp_path, case_row("FEAT-2", lines_of()))
    rows = ["named\ta\tb\tc\td\t[FEAT-2.c1] a fixture row", "unnamed\ta\tb\tc\td\ta fixture row with no case"]
    (root / ".loop" / "regression.tsv").write_text("\n".join(rows) + "\n")
    plain = {k: v for k, v in os.environ.items() if k != "LOOP_CASES_ONLY"}
    every = run_cases("rows", root, env=plain)
    assert every.returncode == 0, every.stdout + every.stderr
    assert "named" in every.stdout and "unnamed" in every.stdout, every.stdout
    only = run_cases("rows", root, env=dict(plain, LOOP_CASES_ONLY="1"))
    assert only.returncode == 0, only.stdout + only.stderr
    assert "unnamed" not in only.stdout and "named" in only.stdout, only.stdout


def regression_repo(tmp_path):
    """A fixture repo for regression.py run (BD7b1's), and what a run needs: (root, the file each row's command appends its id to, env).

    It holds only its .loop files, its page and one commit; regression.py is run by this repo's full path, so it finds
    cases.py beside its own skill folder. No wait: no slot, no memory floor, and LOOP_MEMLINE_GAP=0 (memline.steady sleeps one
    gap, 60 s by default, before it takes its second memory reading: memline.py 134-150 and 25-29).
    """
    repo, out = tmp_path / "repo", tmp_path / "out"
    repo.mkdir()
    out.mkdir()
    ran = out / "ran.txt"
    root = make_root(repo, case_row("FEAT-2", lines_of()))
    rows = []
    for key, text in (("named", "[FEAT-2.c1] a fixture row"), ("unnamed", "a fixture row with no case")):
        command = "echo %s >> %s" % (key, shlex.quote(str(ran)))
        rows.append("\t".join((key, "land", command, "", "2026-01-01", text, "criterion", "")))
    (root / ".loop" / "regression.tsv").write_text("\n".join(rows) + "\n")
    (root / ".loop" / "config.json").write_text('{"min_free_memory_gb": 0}\n')
    git = ["git", "-c", "user.name=fixture", "-c", "user.email=fixture" + chr(64) + "example.invalid"]
    for step in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "fixture"]):
        made = subprocess.run(git + step, cwd=root, capture_output=True, text=True, timeout=60)
        assert made.returncode == 0, "OTHER: fixture git %s failed: %s" % (step[0], made.stdout + made.stderr)
    env = dict(os.environ, LOOP_CASES_ONLY="1", LOOP_LANE_LIMIT="0", LOOP_MEMORY_WAIT_SECONDS="30", LOOP_MEMLINE_GAP="0",
               LOOP_LANES_DIR=str(tmp_path / "lanes"))
    return root, ran, env


def run_regression(root, env, *args):
    """`regression.py run ARGS...` by this repo's full path, cwd the fixture, with a timeout."""
    script = ROOT / "skills" / "workflow-regression" / "scripts" / "regression.py"
    return subprocess.run([sys.executable, str(script), "run", *args], cwd=root, env=env,
                          capture_output=True, text=True, timeout=180)


def test_t7_regression_cases_only(tmp_path):
    """T7, regression leg (a check of the checker): under LOOP_CASES_ONLY=1, `regression.py run land` runs only rows naming a before-merge case."""
    root, ran, env = regression_repo(tmp_path)
    done = run_regression(root, env, "land", "--timeout", "60")
    shown = "exit %d\n%s%s" % (done.returncode, done.stdout, done.stderr)
    assert done.returncode == 0 and "RESULT" in done.stdout, "OTHER: the run did not complete: " + shown
    got = ran.read_text().split() if ran.is_file() else []
    assert "named" in got, "OTHER: the named row did not run: ran=%r; %s" % (got, shown)
    assert "unnamed" not in got, "UNNAMED RAN: a row naming no case ran under LOOP_CASES_ONLY=1: ran=%r; %s" % (got, shown)


def lines_for(req, **kw):
    """lines_of() for case 1 of another requirement."""
    return ["**%s case 1** (fixture)" % req] + lines_of(**kw)[1:]


def goal_rows(tmp_path):
    """T9's fixture: FEAT-2's script case and FEAT-4's owner-checked case, and four regression rows, each with its own goal."""
    root = make_root(tmp_path, case_row("FEAT-2", lines_of()) + case_row("FEAT-4", lines_for("FEAT-4", by="owner")))
    rows = []
    for key, goal, case in (("good", "FEAT-2", "FEAT-2.c1"), ("madeup", "FEAT-9", "FEAT-9.c7"),
                            ("othergoal", "FEAT-6", "FEAT-2.c1"), ("byhand", "FEAT-4", "FEAT-4.c1")):
        rows.append("\t".join((key, "land", "true", goal, "2026-01-01", "[%s] a fixture row" % case, "criterion", "")))
    (root / ".loop" / "regression.tsv").write_text("\n".join(rows) + "\n")
    return root


def test_t9_rows_name_real_cases(tmp_path):
    """T9 (a check of the checker): a row names a script case of its own goal; a made-up case, another goal's case and an owner-checked case are findings."""
    out = check(goal_rows(tmp_path))
    text = out.stdout + out.stderr
    missed = [key for key in ("madeup", "othergoal", "byhand") if not re.search(r"\b%s\b" % key, text)]
    assert not missed, "NOT FLAGGED: no finding names %s: %s" % (missed, text)
    assert not re.search(r"\bgood\b", text), "NOT FLAGGED: the good row is named in a finding: " + text


def test_t9_only_real_cases_count(tmp_path, monkeypatch):
    """T9 (a check of the checker): only a row naming a script case of its own goal counts toward its requirement."""
    root = goal_rows(tmp_path)
    monkeypatch.chdir(root)
    scripts = str(ROOT / "skills" / "workflow-docs" / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import criteria
    import sections
    linked, _ = criteria.test_rows(str(root))
    counted = sorted(key for keys in linked.values() for key in keys)
    assert linked.get("FEAT-2") == ["good"] and counted == ["good"], "COUNTED: only good counts, to FEAT-2: %r" % linked
    tests = criteria.tsv(str(root), "regression.tsv")
    runs = {row[0]: "PASS" for row in tests}
    for req in ("FEAT-9", "FEAT-6", "FEAT-4"):
        got = sections.confidence("[%s a fixture](u)" % req, tests, runs)
        assert got == sections.UNDATA, "COUNTED: %s shows %s, and no row counts toward it" % (req, got)
    assert sections.confidence("[FEAT-2 a fixture](u)", tests, runs) == "100% (1 of 1)", "COUNTED: FEAT-2 counts good alone"


def test_t7_tree_says_nothing_ran(tmp_path):
    """T7 (a check of the checker): the tree shard under LOOP_CASES_ONLY=1, with no whole-tree row among those selected, says so and exits 0."""
    root, ran, env = regression_repo(tmp_path)
    done = run_regression(root, env, "land", "--tree", "--timeout", "60")
    shown = "exit %d\n%s%s" % (done.returncode, done.stdout, done.stderr)
    line = "TREE: no whole-tree row among the 1 selected; nothing to run here"
    assert line in done.stdout, "TREE NOT SAID: the output lacks %r: %s" % (line, shown)
    assert done.returncode == 0, "TREE NOT SAID: the exit is not 0: " + shown


def test_follows_adoption_toy():
    """A check of the checker: the follows-adoption toy passes (older regression rows no longer run on a pull request, so this is how a pull request sees it)."""
    toy = ROOT / "dev" / "toy" / "test-follows-adoption.py"
    done = subprocess.run([sys.executable, str(toy)], cwd=ROOT, capture_output=True, text=True, timeout=300)
    last = (done.stdout.strip().splitlines() or [""])[-1]
    assert last == "ALL PASS", "TOY FAILED: last line %r, exit %d: %s" % (last, done.returncode, done.stdout + done.stderr)


# ---- part 3: red first.
FOUR = {"FEAT-2", "FEAT-4", "FEAT-6", "TEST-2", "GOAL-2", "TEST-6", "RLS-5"}  # the requirements with cases of the owner's on their pages (the name is from part 3; console C5001 added the last three)
WIKI = ROOT / "docs" / "wiki"


def owned():
    path = ROOT / ".github" / "CODEOWNERS"
    assert path.is_file(), "no code owners file yet"
    rows = [ln.split() for ln in path.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    return {r[0].lstrip("/") for r in rows if chr(64) + "jcl2018" in r[1:]}


def main_rules():
    import json
    out = subprocess.run(["gh", "api", "repos/{owner}/{repo}/rules/branches/main"],
                         capture_output=True, text=True)
    assert out.returncode == 0, "needs gh and a token: " + out.stderr
    return [x.get("parameters", {}) for x in json.loads(out.stdout) if x.get("type") == "pull_request"]


def bypass_verdict(rulesets):
    """(ok, message): ok only when there is a ruleset, each has the key bypass_actors, and every list is empty (no actor at all can bypass). No id or login in a message."""
    if not rulesets:
        return False, "no ruleset covers main"
    if any("bypass_actors" not in r for r in rulesets):
        return False, "waits for app setup Part 2: cannot read who may bypass the rule"
    for r in rulesets:
        for actor in r["bypass_actors"]:
            return False, "a bypass actor can skip the rule: %s %s" % (actor.get("actor_type"), actor.get("bypass_mode"))
    return True, "no actor can bypass the rule"


def bypass_selfcheck():
    """The six fixed inputs of bypass_verdict (C4921): the logic is checked before it is used on GitHub's answer."""
    waits = "waits for app setup Part 2: cannot read who may bypass the rule"
    user = {"actor_type": "User", "bypass_mode": "always"}
    cases = (("a", [{"bypass_actors": []}], lambda v: v == (True, "no actor can bypass the rule")),
             ("b", [{}], lambda v: v == (False, waits)),
             ("c", [{"bypass_actors": [{"actor_type": "RepositoryRole", "bypass_mode": "always"}]}],
              lambda v: v[0] is False and v[1].startswith("a bypass actor can skip the rule")),
             ("d", [{"bypass_actors": [{"actor_type": "Team", "bypass_mode": "pull_request"}]}], lambda v: v[0] is False),
             ("e", [{"bypass_actors": []}, {"bypass_actors": [user]}], lambda v: v[0] is False),
             ("f", [], lambda v: v == (False, "no ruleset covers main")))
    for name, given, right in cases:
        assert right(bypass_verdict(given)), "bypass logic wrong: " + name


def main_rulesets():
    """The rulesets behind main's rules, each as GET rulesets/ID returns it (with bypass_actors)."""
    import json
    out = subprocess.run(["gh", "api", "repos/{owner}/{repo}/rules/branches/main"], capture_output=True, text=True)
    assert out.returncode == 0, "needs gh and a token: " + out.stderr
    found = []
    for one in sorted({x["ruleset_id"] for x in json.loads(out.stdout) if x.get("ruleset_id") is not None}):
        got = subprocess.run(["gh", "api", "repos/{owner}/{repo}/rulesets/%s" % one], capture_output=True, text=True)
        assert got.returncode == 0, "needs gh and a token: " + got.stderr
        found.append(json.loads(got.stdout))
    return found


def spec_tests_rows(page):
    sec = page.read_text().partition("### Tests")[2].split("\n### ")[0]
    return [ln for ln in sec.splitlines() if ln.startswith("|") and not ln.startswith(("| ID", "|---"))]


def test_t8_proves_only(tmp_path):
    src = MARKED + '\n\n@pytest.mark.proves("FEAT-2")\ndef test_only_proves():\n    pass\n'
    out = run_cases("names", make_tests_root(tmp_path, src))
    assert out.returncode == 1 and "test_only_proves" in out.stdout, out.stdout + out.stderr


def test_t9_unmarked_is_machinery(tmp_path):
    out = run_cases("names", make_tests_root(tmp_path, MARKED + "\n\ndef test_t_plain():\n    pass\n"))
    assert out.returncode == 0 and "test_t_plain" not in out.stdout, out.stdout + out.stderr


def test_t2_feat_4_text():
    text = page_reqs("spec-FEAT.md").get("FEAT-4")
    assert text == done_line(2) and len(text.split()) <= 60, text


def test_t5_tables():
    page = (WIKI / "spec-FEAT.md").read_text()
    where = page.partition("### Where it runs")[2].split("\n### ")[0]
    assert "**Who writes what**" in where and "**Run moments and who checks**" in where, "no tables yet"
    out = run_cases("table", ROOT)
    assert out.returncode == 0 and out.stdout.strip() in where, out.stdout + out.stderr


def test_t6_codeowners():
    need = {".github/CODEOWNERS", ".loop/case-runs.tsv", ".loop/case-checkers.tsv",
            "skills/workflow-docs/scripts/spec_data.tsv"}
    have = owned()
    assert need <= have, "not owned yet: %s" % sorted(need - have)
    assert any(p.startswith("docs/wiki/spec-") for p in have), "spec pages not owned"
    keys = [w.name for w in (ROOT / ".github" / "workflows").glob("*.yml")
            if re.search(r"(private|app)[_-]?key", w.read_text(), re.I)]
    assert not keys, "app key in %s" % keys


def test_t8_set_aside_pages():
    old = [r for p in sorted(WIKI.glob("spec-*.md")) for r in spec_tests_rows(p) if r.split("|")[1].strip() not in FOUR]
    assert not old, "%d old Tests rows remain" % len(old)
    lines = (ROOT / ".loop" / "retired.tsv").read_text().splitlines()
    kept = [ln.split("\t") for ln in lines if ln.startswith("case\t")]
    assert kept and all(len(k) == 5 and k[4] for k in kept), "no readable case lines"


def test_t8_set_aside_rows():
    """T8, rows half (console C5076): every regression row that names no owner case and is not a promote row has a row line in .loop/retired.tsv, and the row list every event reads leaves it out; red until S6b-2b"""
    promote = ("promote-ok", "promote-red", "promote-skips", "promote-not-main", "promote-sha-mismatch", "promote-openissue")  # the six promote rows (console C5007): reworded, not set aside
    rows = [ln.split("\t") for ln in (ROOT / ".loop" / "regression.tsv").read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    kept = {r[0] for r in rows if re.search(r"\[[A-Z][A-Z0-9]*-\d+\.c\d+\]", "\t".join(r))}
    lines = (ROOT / ".loop" / "retired.tsv").read_text().splitlines()
    done = {ln.split("\t")[1] for ln in lines if ln.startswith("row\t") and ln.count("\t") >= 1}
    owed = [r[0] for r in rows if r[0] not in kept and r[0] not in promote and r[0] not in done]
    assert not owed, "%d regression rows name no owner case and have no row line in retired.tsv" % len(owed)
    bad = [ln.split("\t")[:2] for ln in lines if ln.startswith("row\t") and (len(ln.split("\t")) != 5 or not ln.split("\t")[4])]
    assert not bad, "%d row lines in retired.tsv are not 5 fields with the last filled: %s" % (len(bad), bad[:3])
    scripts = str(ROOT / "skills" / "workflow-regression" / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import regression_rows
    listed = set(regression_rows.live_rows(str(ROOT)))
    assert not (listed & done), "%d set-aside rows are still in the row list every event reads" % len(listed & done)


def test_t9_cases_and_rows():
    text = "\n".join(p.read_text() for p in WIKI.glob("spec-*.md"))
    script = re.findall(r"\*\*([A-Z][A-Z0-9]*-\d+) case (\d+)\*\*[^\n]*Checked by: script", text)
    have = {c.split(".")[0] for c in case_ids_on_pages()}
    assert FOUR <= have, "no case yet for %s" % sorted(FOUR - have)
    rows = (ROOT / ".loop" / "regression.tsv").read_text()
    assert not [s for s in script if "[%s.c%s]" % s not in rows], "a script case has no row"


@pytest.mark.proves("FEAT-4")
@pytest.mark.case("FEAT-4.c1")
@pytest.mark.daily
def test_oc_FEAT_4_c1():
    then = case_then("FEAT-4", 1)
    assert any(p.get("require_code_owner_review") and p.get("required_approving_review_count", 0) >= 1 for p in main_rules()), "off; Then: " + then
    assert any(p.startswith("docs/wiki/spec-") for p in owned()), "spec pages not the owner's; Then: " + then
    bypass_selfcheck()
    ok, message = bypass_verdict(main_rulesets())
    assert ok, message + "; Then: " + then


@pytest.mark.proves("FEAT-4")
@pytest.mark.case("FEAT-4.c2")
@pytest.mark.daily
def test_oc_FEAT_4_c2():
    then = case_then("FEAT-4", 2)
    assert any(p.get("required_approving_review_count", 0) >= 1 and (p.get("require_last_push_approval") or p.get("dismiss_stale_reviews_on_push"))
               for p in main_rules()), "off; Then: " + then
    bypass_selfcheck()
    ok, message = bypass_verdict(main_rulesets())
    assert ok, message + "; Then: " + then


@pytest.mark.proves("FEAT-4")
@pytest.mark.case("FEAT-4.c3")
def test_oc_FEAT_4_c3():
    import json
    app = os.environ.get("LOOP_APP_LOGIN", "")
    assert app, "waits for app setup Part 2: LOOP_APP_LOGIN is not set"
    path = os.environ.get("GITHUB_EVENT_PATH", "")
    event = json.loads(Path(path).read_text()) if path and Path(path).is_file() else {}
    pull = event.get("pull_request") if isinstance(event, dict) else None
    assert isinstance(pull, dict), "no pull request event: case 3 is checked on a pull request"
    author = (pull.get("user") or {}).get("login", "")
    assert author == app, "author is not the app; Then: " + case_then("FEAT-4", 3)


@pytest.mark.proves("FEAT-4")
@pytest.mark.case("FEAT-4.c4")
@pytest.mark.daily
def test_oc_FEAT_4_c4():
    then = case_then("FEAT-4", 4)
    assert {".loop/case-runs.tsv", ".loop/case-checkers.tsv", ".loop/case-blocking.tsv"} <= owned(), "not the owner's; Then: " + then
    assert any(p.get("require_code_owner_review") and p.get("required_approving_review_count", 0) >= 1 for p in main_rules()), "off; Then: " + then
    bypass_selfcheck()
    ok, message = bypass_verdict(main_rulesets())
    assert ok, message + "; Then: " + then


# ---- part 4d step 1: red first. FEAT-4's daily cases run in their own workflow, and the confidence figure reads them (C4897, C4898).
REGRESSION_YML_SHA = "8937e7bbee1f03147e6091faaeba53826d472c7a896f089492b87c91f8043d70"  # sha256 of regression.yml after S6b-7b; re-pinned for console C5138 set-aside picker and push off (was 724ad0b4, console C5107)


def daily_overlay():
    """sections.daily_overlay, imported by path (as dev/toy/test-follows-adoption.py does), or None when sections has no such function."""
    scripts = str(ROOT / "skills" / "workflow-docs" / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import sections
    return getattr(sections, "daily_overlay", None)


def test_daily_job():
    """4d (a check of the checker): regression.yml is as it was, and a workflow of its own runs the daily cases once a day, read only."""
    import hashlib
    old = ROOT / ".github" / "workflows" / "regression.yml"
    assert old.is_file(), "DAILY JOB: no regression.yml"
    assert hashlib.sha256(old.read_bytes()).hexdigest() == REGRESSION_YML_SHA, "DAILY JOB: regression.yml changed"
    new = ROOT / ".github" / "workflows" / "owner-cases-daily.yml"
    assert new.is_file(), "DAILY JOB: no owner-cases-daily.yml"
    text = new.read_text()
    for need in ('cron: "0 8 * * *"', "workflow_dispatch", "results-owner-cases-daily"):
        assert need in text, "DAILY JOB: owner-cases-daily.yml lacks %s" % need
    assert ": write" not in text, "DAILY JOB: owner-cases-daily.yml grants write"


def test_daily_overlay():
    """4d (a check of the checker): a daily run's line replaces the full run's result for a covered row only."""
    import datetime
    overlay = daily_overlay()
    assert overlay is not None, "DAILY OVERLAY: no sections.daily_overlay"
    now = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc)
    got = overlay({"a": "PASS", "c": "FAIL"}, [("c", "PASS"), ("b", "FAIL"), ("a", "FAIL")], now - datetime.timedelta(hours=1), now, {"b", "c"})
    assert got == {"a": "PASS", "b": "FAIL", "c": "PASS"}, "DAILY OVERLAY: got %r" % (got,)


def test_daily_stale():
    """4d (a check of the checker): a daily run older than a day, or none read, leaves no covered row with a result."""
    import datetime
    overlay = daily_overlay()
    assert overlay is not None, "DAILY STALE: no sections.daily_overlay"
    now = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc)
    lines = [("c", "PASS"), ("b", "FAIL"), ("a", "FAIL")]
    old = overlay({"a": "PASS", "c": "FAIL"}, lines, now - datetime.timedelta(hours=49), now, {"b", "c"})
    assert old == {"a": "PASS"}, "DAILY STALE: a run 49 hours old gave %r" % (old,)
    none = overlay({"a": "PASS", "c": "FAIL"}, None, now - datetime.timedelta(hours=1), now, {"b", "c"})
    assert none == {"a": "PASS"}, "DAILY STALE: no daily run gave %r" % (none,)


def daily_toy(root):
    """A toy root with one daily-on-main case (FEAT-2 case 1), one covered row t6row naming it, and a git repo with an origin remote."""
    make_root(root, case_row("FEAT-2", lines_of(when="daily on main")))
    (root / ".loop" / "regression.tsv").write_text("t6row\tcovered\ttrue\tFEAT-2\t\t[FEAT-2.c1] a fixture row\tcriterion\t\n")
    git_in(root, "init", "-q")
    git_in(root, "remote", "add", "origin", "https://github.com/example-org/toy.git")
    return root


def test_daily_reader_error(tmp_path):
    """C5016 (a check of the checker): when the daily reader cannot read (gh exits 1 on every call), the case status shows READER ERROR with the error, never "no result".

    The fake gh is the test's own, on PATH. Red first: today the status turns any reader error into "no result".
    """
    root = daily_toy(fresh(tmp_path, "toy"))
    bindir = fresh(tmp_path, "errbin")
    (bindir / "gh").write_text("#!%s\nimport sys\nsys.stderr.write('gh: the fixture reader is broken\\n')\nsys.exit(1)\n" % sys.executable)
    (bindir / "gh").chmod(0o755)
    env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ["PATH"])
    done = run_cases("status", root, env=env)
    assert done.returncode == 0, "cases.py status must still exit 0: " + done.stdout + done.stderr
    block, inside = [], False
    for line in done.stdout.splitlines():
        inside = line.startswith("FEAT-2 case 1") or (inside and line.startswith(" "))
        if inside:
            block.append(line)
    mine = [line for line in block if "daily on main: t6row READER ERROR:" in line]
    assert mine and mine[0].split("READER ERROR:", 1)[1].strip(), "the case must show a READER ERROR line with its text: " + done.stdout
    assert not any("no result" in line for line in mine), "a reader error must not read as no result: " + mine[0]


def test_daily_source(tmp_path, monkeypatch):
    """C5007 (a check of the checker): the answer of the daily reader (sections._daily, through gh on PATH) decides the covered row's result.

    Called from the toy root, twice, with a run made an hour ago whose download says PASS the first time and FAIL the second: t6row is PASS, then FAIL, whatever
    the results given in. Both sides shown in one test; guards the BD9e-b switch (console C5017). No owner case drives FEAT-6's "passes on main" (FEAT-6 cases 1 and 2
    are about "not enforced"), so no owner case is attached to this test.
    """
    import datetime
    scripts = str(ROOT / "skills" / "workflow-docs" / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import sections
    root = daily_toy(fresh(tmp_path, "toy"))
    made = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    listing = [{"words": ["owner-cases-daily.yml"], "runs": [{"databaseId": 4242, "conclusion": "success", "createdAt": made}]}]
    old = os.getcwd()
    got = []
    try:
        os.chdir(root)
        for state in ("PASS", "FAIL"):
            env = fake_gh(fresh(tmp_path, "fake" + state), listing, {"owner-cases-results.tsv": "# started 1\nt6row\t%s\n" % state})
            monkeypatch.setenv("PATH", env["PATH"])
            got.append(sections._daily("example-org/toy", {"t6row": "FAIL"}).get("t6row"))
    finally:
        os.chdir(old)
    assert got == ["PASS", "FAIL"], "the daily answer must decide t6row: got %r" % (got,)


# ---- BD9a: the owner's six new cases (console C4996), red first. Each test builds a toy, clause by clause to its Given. The words a test asserts for the
# code of BD9b to BD9d are my reading of the case's Then; the code that makes them pass may need those words changed with the owner's Then in view.
OWNER_RUN = ["bash", "dev/toy/test-owner-cases.sh", "-m", "case and not daily"]  # the command the quick-checks step "owner cases (before merge, every PR)" runs


def fresh(tmp_path, name):
    """A new empty folder under tmp_path."""
    root = tmp_path / name
    root.mkdir()
    return root


def toy_runner(root, rows, source):
    """A toy repo root that runs like this one: the value files and one page of ROWS, this runner and cases.py copied, and one toy test file."""
    make_root(root, rows)
    (root / "dev" / "toy").mkdir(parents=True)
    shutil.copy(ROOT / "dev" / "toy" / "test-owner-cases.sh", root / "dev" / "toy" / "test-owner-cases.sh")
    (root / "dev" / "toy" / "test_owner_cases.py").write_text(source)
    shutil.copytree(CASES.parent, root / "skills" / "workflow-docs" / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    return root


def toy_source(body, header=""):
    """One toy test, test_oc_FEAT_2_c1, carrying out case FEAT-2.c1 (the fixture case) with BODY as its lines."""
    return header + 'import pytest\n\n\n@pytest.mark.proves("FEAT-2")\n@pytest.mark.case("FEAT-2.c1")\ndef test_oc_FEAT_2_c1():\n' + body


def run_owner_cases(root):
    """The owner-cases command of the quick-checks step, run in the toy root."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST")}
    return subprocess.run(OWNER_RUN, cwd=root, capture_output=True, text=True, timeout=300, env=env)


def run_plugin_off(root):
    """The same toy run once more with the plugin left out: the toy's own copy of test-owner-cases.sh without "-p case_runner" (the real script is not touched)."""
    script = root / "dev" / "toy" / "test-owner-cases.sh"
    text = script.read_text()
    assert " -p case_runner" in text, "the runner no longer loads the plugin with -p case_runner"
    script.write_text(text.replace(" -p case_runner", ""))
    return run_owner_cases(root)


def names_case(text, req, num):
    """True when TEXT names case REQ/NUM as `REQ case N`, `REQ.cN` or by its toy test's name."""
    return any(word in text for word in ("%s case %d" % (req, num), "%s.c%d" % (req, num), "oc_%s_c%d" % (req.replace("-", "_"), num)))


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c5")
def test_oc_FEAT_2_c5(tmp_path):
    """FEAT-2 case 5: a case marked "Blocking: no" whose test fails; when the quick checks run, they pass and list the test case as a non-blocking failure.

    My reading of the Then: the owner-cases command exits 0 and its output says "non-blocking" and names the case. BD9b sets the real wording.
    Tightened after green; proven against a plugin-off toy (console C5011): the line "NON-BLOCKING FAIL: FEAT-2 case 1" is found, and with the plugin left out it is not.
    """
    root = toy_runner(fresh(tmp_path, "toy"), case_row("FEAT-2", lines_of(blocking="no")), toy_source('    assert False, "the toy case fails on its own assertion"\n'))
    done = run_owner_cases(root)
    text = done.stdout + done.stderr
    assert done.returncode == 0, "a failing case marked Blocking: no must not fail the run: exit %d: %s" % (done.returncode, text)
    assert "non-blocking" in text.lower() and names_case(text, "FEAT-2", 1), "the run must list the case as a non-blocking failure: " + text
    assert "NON-BLOCKING FAIL: FEAT-2 case 1" in text, "the run must print the plugin's line for the case: " + text
    off = run_plugin_off(root)
    assert "NON-BLOCKING FAIL: FEAT-2 case 1" not in off.stdout + off.stderr, "the plugin-off toy must not print the plugin's line: " + off.stdout + off.stderr


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c6")
def test_oc_FEAT_2_c6(tmp_path):
    """FEAT-2 case 6: a case marked "Blocking: no" whose test cannot run (it crashes before its check, or cannot be loaded); when the quick checks run, they fail and name the test case.

    Two toys: one test that raises before its check, one test file that cannot be imported. My reading: exit not 0, and the output names the case. A collection
    error names the file, not the case, so the import toy is expected red on the naming assert until the run names the case from the tables.
    Tightened after green; proven against a plugin-off toy (console C5011): the raise toy prints "BLOCKING: FEAT-2 case 1" and "crashed", the import toy prints
    "BLOCKING: cannot load" and names FEAT-2 case 1, and with the plugin left out neither line is found.
    """
    toys = (("raises", "", '    raise RuntimeError("the toy case raises before its check")\n'),
            ("import", "import no_such_module_for_the_toy_case\n", "    assert True\n"))
    for name, header, body in toys:
        root = toy_runner(fresh(tmp_path, name), case_row("FEAT-2", lines_of(blocking="no")), toy_source(body, header))
        done = run_owner_cases(root)
        text = done.stdout + done.stderr
        assert done.returncode != 0, "%s toy: a case that cannot run must fail the run even when it is Blocking: no: %s" % (name, text)
        assert names_case(text, "FEAT-2", 1), "%s toy: the run must name the case: %s" % (name, text)
        lines = ("BLOCKING: FEAT-2 case 1", "crashed") if name == "raises" else ("BLOCKING: cannot load", "FEAT-2 case 1")
        assert all(word in text for word in lines), "%s toy: the run must print the plugin's line %r: %s" % (name, lines, text)
        off = run_plugin_off(root)
        assert lines[0] not in off.stdout + off.stderr, "%s toy: the plugin-off toy must not print %r: %s" % (name, lines[0], off.stdout + off.stderr)


def main_rule_list():
    """Every rule that applies to main, as gh gives it: [{type, parameters}], by the same token route as main_rules."""
    out = subprocess.run(["gh", "api", "repos/{owner}/{repo}/rules/branches/main"], capture_output=True, text=True)
    assert out.returncode == 0, "needs gh and a token: " + out.stderr
    return json.loads(out.stdout)


@pytest.mark.proves("GOAL-2")
@pytest.mark.case("GOAL-2.c1")
@pytest.mark.daily
def test_oc_GOAL_2_c1():
    """GOAL-2 case 1: main's merge rules on GitHub; when they are read, the only required check is quick-checks, and merges go through the merge queue."""
    then = case_then("GOAL-2", 1)
    rules = main_rule_list()
    checks = sorted(c.get("context") for r in rules if r.get("type") == "required_status_checks"
                    for c in (r.get("parameters") or {}).get("required_status_checks", []))
    assert checks == ["quick-checks"], "the required checks are %r, not only quick-checks; Then: %s" % (checks, then)
    assert any(r.get("type") == "merge_queue" for r in rules), "no merge queue rule on main; Then: " + then


@pytest.mark.proves("GOAL-2")
@pytest.mark.case("GOAL-2.c2")
def test_oc_GOAL_2_c2(tmp_path):
    """GOAL-2 case 2: a case whose When is "daily on main"; when quick-checks runs on a pull request, that case's test is not run.

    Selection follows the When value in the tables, not a pytest mark: the toy test carries no daily mark. The other side (C4996 (1)): the same toy with
    the case's When set to "before merge" is selected and run. A test that is run writes ran.txt beside itself.
    """
    body = '    from pathlib import Path\n    Path(__file__).with_name("ran.txt").write_text("ran")\n'
    for when, runs in (("daily on main", False), ("before merge", True)):
        root = toy_runner(fresh(tmp_path, when.replace(" ", "-")), case_row("FEAT-2", lines_of(when=when)), toy_source(body))
        done = run_owner_cases(root)
        ran = (root / "dev" / "toy" / "ran.txt").is_file()
        assert ran == runs, "a case whose When is %r: its test %s, and must%s: %s" % (when, "ran" if ran else "did not run", "" if runs else " not", done.stdout + done.stderr)
        if runs:
            assert done.returncode == 0, "the before merge toy must pass: " + done.stdout + done.stderr


FAKE_GH = '''#!%s
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
answers = json.load(open(os.path.join(here, "answers.json")))
if args[:2] == ["run", "download"]:
    out = args[args.index("-D") + 1]
    for name, text in answers["download"].items():
        os.makedirs(os.path.join(out, "results"), exist_ok=True)
        open(os.path.join(out, "results", name), "w").write(text)
    sys.exit(0)
for rule in answers["list"]:
    if all(word in args for word in rule["words"]):
        print(json.dumps(rule["runs"]))
        sys.exit(0)
print("[]")
'''


def fake_gh(tmp_path, listing, download=None):
    """A small gh of the test's own on PATH (dev/toy/fakegh answers no run list): `run list` gives the first LISTING entry whose words are all in the arguments,
    `run download` writes DOWNLOAD's files. Returns the environment to run with."""
    bindir = fresh(tmp_path, "bin")
    gh = bindir / "gh"
    gh.write_text(FAKE_GH % sys.executable)
    gh.chmod(0o755)
    (bindir / "answers.json").write_text(json.dumps({"list": listing, "download": download or {}}))
    return dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ["PATH"], GH_REPO="example-org/toy")


def git_in(repo, *args):
    who = ["-c", "user.name=t", "-c", "user.email=t" + chr(64) + "t.invalid", "-c", "commit.gpgsign=false"]
    done = subprocess.run(["git", *who, *args], cwd=repo, capture_output=True, text=True)
    assert done.returncode == 0, "OTHER: fixture git %s failed: %s" % (args[0], done.stderr)
    return done.stdout.strip()


@pytest.mark.proves("TEST-6")
@pytest.mark.case("TEST-6.c1")
def test_oc_TEST_6_c1(tmp_path):
    """TEST-6 case 1: a daily case whose latest daily run on main is more than 48 hours old; when the case status report is shown, that case has no result.

    My reading: the report is `cases.py status`, and the result is read as sections._daily reads it (gh run list and gh run download of owner-cases-daily.yml,
    through a gh of this test's own). A 49-hour-old run shows no result for the case; a 47-hour-old run shows it (C4996 (1)). The status report shows no
    daily result at all today, so the 47-hour side is red until BD9d.
    """
    import datetime
    for hours, shown in ((49, False), (47, True)):
        root = fresh(tmp_path, "h%d" % hours)
        make_root(root, case_row("FEAT-2", lines_of(when="daily on main")))
        (root / ".loop" / "regression.tsv").write_text("t6row\tcovered\ttrue\tFEAT-2\t\t[FEAT-2.c1] a fixture row\tcriterion\t\n")
        git_in(root, "init", "-q")
        git_in(root, "remote", "add", "origin", "https://github.com/example-org/toy.git")
        made = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        listing = [{"words": ["owner-cases-daily.yml"], "runs": [{"databaseId": 4242, "conclusion": "success", "createdAt": made}]}]
        env = fake_gh(fresh(tmp_path, "fake%d" % hours), listing, {"owner-cases-results.tsv": "# started 1\nt6row\tPASS\n"})
        done = run_cases("status", root, env=env)
        assert done.returncode == 0, "cases.py status failed: " + done.stdout + done.stderr
        block, inside = [], False
        for line in done.stdout.splitlines():
            inside = line.startswith("FEAT-2 case 1") or (inside and line.startswith(" "))
            if inside:
                block.append(line)
        has = any("PASS" in line for line in block)
        assert has == shown, "a daily run %d hours old: the case %s a result, and must%s: %s" % (hours, "shows" if has else "shows no", "" if shown else " not show one", done.stdout)


PROMOTE = ROOT / "skills" / "workflow-release" / "scripts" / "promote.py"


@pytest.mark.proves("RLS-5")
@pytest.mark.case("RLS-5.c1")
def test_oc_RLS_5_c1(tmp_path):
    """RLS-5 case 1: a main commit whose merge-queue run failed a blocking case, or has no run; when its promotion is tried, it is refused and names the failed or missing run.

    The toy is a repo with the real regression.yml in one commit that origin/main holds. A gh of this test's own gives the full run and the push run of
    quick-checks as green, and (a) a failed merge-queue quick-checks run, or (b) none. My reading of the refusal: exit 2, REFUSED, merge queue named, and for (a) the failed
    run's id, for (b) the word missing. promote.py reads no merge-queue run today, so it prints PROMOTE_OK and both sides are red until BD9c.
    """
    green = lambda number: [{"databaseId": number, "headSha": "", "status": "completed", "conclusion": "success", "attempt": 1,
                             "createdAt": "2026-12-09T00:00:00Z", "workflowName": "w"}]
    for name, queue in (("failed", "failure"), ("none", None)):
        repo = fresh(tmp_path, name)
        (repo / ".github" / "workflows").mkdir(parents=True)
        shutil.copy(ROOT / ".github" / "workflows" / "regression.yml", repo / ".github" / "workflows" / "regression.yml")
        git_in(repo, "init", "-q", "-b", "main")
        git_in(repo, "add", "-A")
        git_in(repo, "commit", "-qm", "main commit")
        sha = git_in(repo, "rev-parse", "HEAD")
        git_in(repo, "update-ref", "refs/remotes/origin/main", sha)
        runs = lambda number, conclusion: [dict(r, headSha=sha, conclusion=conclusion) for r in green(number)]
        listing = [{"words": ["merge_group"], "runs": runs(4242, queue) if queue else []},
                   {"words": ["regression.yml"], "runs": runs(1, "success")},
                   {"words": ["quick-checks.yml"], "runs": runs(2, "success")}]
        env = fake_gh(fresh(tmp_path, "fake-" + name), listing)
        done = subprocess.run([sys.executable, str(PROMOTE), "gate", sha, "--skips-result", "RESULT 1 passed @ " + sha],
                              cwd=repo, env=env, capture_output=True, text=True, timeout=120)
        text = done.stdout + done.stderr
        assert done.returncode == 2 and "REFUSED" in text, "the %s toy: the promotion must be refused: exit %d: %s" % (name, done.returncode, text)
        assert re.search(r"(?i)merge[ _-]?(queue|group)", text), "the %s toy: the refusal must name the merge-queue run: %s" % (name, text)
        assert ("4242" in text) if queue else ("missing" in text.lower()), "the %s toy: the refusal must name the %s run: %s" % (name, "failed" if queue else "missing", text)


def test_promote_gate_set_aside(tmp_path):
    """A check of the checker, not an owner case (step 6 item 4; console C5007, C5121): the promote gate reads only the commit's place on main,
    its merge-queue quick-checks run (owner RLS-5 case 1) and the daily owner cases. A main commit with those green is promoted with no full run,
    no quick-checks push run, no skips RESULT line and a regression.yml that is not the old pinned text. Red until S6b-5b removes those steps."""
    import datetime
    repo = fresh(tmp_path, "setaside")
    (repo / ".github" / "workflows").mkdir(parents=True)
    (repo / ".github" / "workflows" / "regression.yml").write_text("# not the pinned full-run text\n")
    git_in(repo, "init", "-q", "-b", "main")
    git_in(repo, "add", "-A")
    git_in(repo, "commit", "-qm", "main commit")
    sha = git_in(repo, "rev-parse", "HEAD")
    git_in(repo, "update-ref", "refs/remotes/origin/main", sha)
    hour = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    green = lambda number, made: [{"databaseId": number, "headSha": sha, "status": "completed", "conclusion": "success", "attempt": 1,
                                   "createdAt": made, "workflowName": "w"}]
    listing = [{"words": ["merge_group"], "runs": green(4242, "2026-12-09T00:00:00Z")},
               {"words": ["owner-cases-daily.yml"], "runs": green(4343, hour)}]
    env = fake_gh(fresh(tmp_path, "fake"), listing)
    done = subprocess.run([sys.executable, str(PROMOTE), "gate", sha], cwd=repo, env=env, capture_output=True, text=True, timeout=120)
    text = done.stdout + done.stderr
    assert done.returncode == 0 and "PROMOTE_OK" in text, "a main commit with a green merge-queue run and a fresh green daily run must be promoted with no full run, no push run, no skips line and no pin: exit %d: %s" % (done.returncode, text)


def test_full_workflow_set_aside(tmp_path):
    """A check of the checker, not an owner case (step 6; console C5138): the full regression workflow's own row picker, as regression.yml carries it,
    never picks a row set aside by a .loop/retired.tsv row line, on a level target or on a target naming that row. Red until S6b-7b."""
    text = (ROOT / ".github" / "workflows" / "regression.yml").read_text()
    script = text.split("python3 - $L <<'PY'\n", 1)[1].split("\n          def gh(", 1)[0]
    pick = "\n".join(line[10:] for line in script.split("\n"))
    pick += '\nprint(" ".join(sorted(r[0] for r in rows(".loop/regression.tsv") if len(r) > 2 and wanted(r))))\n'
    repo = fresh(tmp_path, "fullaside")
    (repo / ".loop").mkdir()
    head = "# id\tlevel\tcommand\tgoal\tseen_red\tdescription\tcategory\tlink\n"
    (repo / ".loop" / "regression.tsv").write_text(head + "".join("%s\tland\techo %s\t-\t2026-01-01\tA row.\tcriterion\t\n" % (n, n) for n in ("kept", "gone")))
    (repo / ".loop" / "retired.tsv").write_text("row\tgone\t-\t-\tset aside by this test\n")
    (repo / "pick.py").write_text(pick)
    got = {}
    for target in ("land", "gone"):
        done = subprocess.run([sys.executable, "-I", "pick.py"], cwd=repo, env=dict(os.environ, REGRESSION_TARGET=target), capture_output=True, text=True, timeout=60)
        got[target] = (done.returncode, done.stdout.strip().splitlines()[-1:], done.stderr.strip()[-300:])
    assert got["land"][:2] == (0, ["kept"]), "the land target must pick only the row not set aside: %r" % (got["land"],)
    assert "gone" not in " ".join(got["gone"][1]), "a target naming a set-aside row must not pick it: %r" % (got["gone"],)
