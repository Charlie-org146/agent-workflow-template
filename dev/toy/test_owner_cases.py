"""Tests for the owner's test cases (goal v140-test-cases-mine-5), part 1: red first.

Each test names the owner case it carries out by its case ID in a pytest mark
(`case`), and the requirement it proves in a second mark (`proves`). The case
text itself lives only on the spec page, written by the owner; nothing here
copies it. A test marked `case` is a counted owner-case test; a test with no
`case` mark is a check of the checker (T-rows of the plan), never counted.

Part 1 pushes these before cases.py and the two enum files exist, so they fail
first on GitHub. Run: bash dev/toy/test-owner-cases.sh [test name]
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "skills" / "workflow-docs" / "scripts" / "cases.py"

RUNS = "value\tmeaning\nbefore merge\tfixture\ndaily on main\tfixture\n"
CHECKERS = "value\tmeaning\nscript\tfixture\nowner\tfixture\n"
HEAD = "### Tests\n\n| ID | Test | Checked on |\n|---|---|---|\n"


def case_row(req, lines):
    """One Tests row: the case lines joined by <br>, an empty Checked on cell."""
    return "| %s | %s | |\n" % (req, "<br>".join(lines))


def lines_of(when="before merge", by="script", drop=None):
    """The fixture's own four lines (made up here, not an owner case)."""
    got = {"Given": "a fixture", "When": when, "Then": "a fixture result", "Checked by": by}
    if drop:
        del got[drop]
    return ["**FEAT-2 case 1** (fixture)"] + ["%s: %s" % kv for kv in got.items()]


def make_root(tmp_path, rows):
    """A throwaway repo root: the two enum files and one spec page."""
    (tmp_path / ".loop").mkdir()
    (tmp_path / ".loop" / "case-runs.tsv").write_text(RUNS)
    (tmp_path / ".loop" / "case-checkers.tsv").write_text(CHECKERS)
    (tmp_path / "docs" / "wiki").mkdir(parents=True)
    (tmp_path / "docs" / "wiki" / "spec-FEAT.md").write_text(HEAD + rows)
    return tmp_path


def check(root):
    """Run `cases.py check ROOT`; a missing cases.py is a failure, not a skip."""
    assert CASES.is_file(), "cases.py does not exist yet: %s" % CASES
    return subprocess.run([sys.executable, "-I", str(CASES), "check", str(root)],
                          capture_output=True, text=True, timeout=120)


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c3")
def test_oc_FEAT_2_c3(tmp_path):
    """FEAT-2 case 3: a case with a line missing fails the docs check, and names the case."""
    root_ok = tmp_path / "ok"
    root_ok.mkdir()
    ok = check(make_root(root_ok, case_row("FEAT-2", lines_of())))
    assert ok.returncode == 0, ok.stdout + ok.stderr
    for line in ("Given", "When", "Then"):
        root = tmp_path / ("no-" + line)
        root.mkdir()
        bad = check(make_root(root, case_row("FEAT-2", lines_of(drop=line))))
        assert bad.returncode == 1, "a case with no %s line must fail: %s" % (line, bad.stdout + bad.stderr)
        assert "FEAT-2 case 1" in bad.stdout + bad.stderr, "the finding must name the case"


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c4")
def test_oc_FEAT_2_c4(tmp_path):
    """FEAT-2 case 4: only values in the two enum files pass, written exactly as in the files."""
    for name, kwargs, word in (("runs", {"when": "whenever"}, "whenever"),
                               ("checkers", {"by": "somebody"}, "somebody")):
        root = tmp_path / name
        root.mkdir()
        bad = check(make_root(root, case_row("FEAT-2", lines_of(**kwargs))))
        assert bad.returncode == 1, "a value not in the file must fail: %s" % (bad.stdout + bad.stderr)
        assert word in bad.stdout + bad.stderr, "the finding must name the value"
    for when in ("before merge", "daily on main"):
        for by in ("script", "owner"):
            root = tmp_path / (when.replace(" ", "-") + "-" + by)
            root.mkdir()
            ok = check(make_root(root, case_row("FEAT-2", lines_of(when=when, by=by))))
            assert ok.returncode == 0, "%s / %s must pass: %s" % (when, by, ok.stdout + ok.stderr)


@pytest.mark.proves("FEAT-2")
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


def run_cases(*args):
    """Run `cases.py ARGS...`; a missing cases.py is a failure, not a skip."""
    assert CASES.is_file(), "cases.py does not exist yet: %s" % CASES
    return subprocess.run([sys.executable, "-I", str(CASES), *map(str, args)],
                          capture_output=True, text=True, timeout=120)


def page_row(page, req):
    """The text of requirement REQ's row on the real spec page (its own feature page), or ''."""
    path = ROOT / "docs" / "wiki" / page
    assert path.is_file(), "no such page: %s" % page
    for line in path.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells and cells[0].strip("*` ") == req:
            return line
    return ""


def tests_root(tmp_path, source):
    """A throwaway root: the fixture case on FEAT-2 and one test file, FEAT-2 case 1 as the owner's case."""
    root = make_root(tmp_path, case_row("FEAT-2", lines_of()))
    (root / "dev" / "toy").mkdir(parents=True)
    (root / "dev" / "toy" / "test_owner_cases.py").write_text(source)
    return root


MARKED = ('import pytest\n\n\n@pytest.mark.proves("FEAT-2")\n@pytest.mark.case("FEAT-2.c1")\n'
          'def test_oc_FEAT_2_c1():\n    pass\n')


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c1")
def test_oc_FEAT_2_c1():
    """FEAT-2 case 1 (%s): FEAT-2's own page row says a requirement with no case is not checked.""" % WAITS
    row = page_row("spec-FEAT.md", "FEAT-2")
    assert "case" in row and "not checked" in row.lower(), WAITS


@pytest.mark.proves("FEAT-2")
@pytest.mark.case("FEAT-2.c2")
def test_oc_FEAT_2_c2(tmp_path):
    """FEAT-2 case 2: a pull request from the loop that adds or changes a case is refused, naming the case."""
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


@pytest.mark.proves("FEAT-6")
@pytest.mark.case("FEAT-6.c1")
def test_oc_FEAT_6_c1():
    """FEAT-6 case 1 (%s): FEAT-6's own page row says a requirement with no test is not enforced.""" % WAITS
    row = page_row("spec-FEAT.md", "FEAT-6")
    assert "test" in row and "not enforced" in row.lower(), WAITS


@pytest.mark.proves("FEAT-6")
@pytest.mark.case("FEAT-6.c2")
def test_oc_FEAT_6_c2():
    """FEAT-6 case 2 (%s): FEAT-6's own page row says a test older than its case does not count.""" % WAITS
    row = page_row("spec-FEAT.md", "FEAT-6")
    assert "older" in row.lower() and "count" in row.lower(), WAITS


@pytest.mark.proves("TEST-2")
@pytest.mark.case("TEST-2.c1")
def test_oc_TEST_2_c1(tmp_path):
    """TEST-2 case 1: a test with no case mark is not run as an owner case, and is named."""
    unmarked = MARKED + "\n\ndef test_stray():\n    pass\n"
    (tmp_path / "ok").mkdir()
    ok = run_cases("names", tests_root(tmp_path / "ok", MARKED))
    assert ok.returncode == 0, ok.stdout + ok.stderr
    (tmp_path / "bad").mkdir()
    bad = run_cases("names", tests_root(tmp_path / "bad", unmarked))
    assert bad.returncode == 1, bad.stdout + bad.stderr
    assert "test_stray" in bad.stdout + bad.stderr, "the finding must name the unmarked test"


@pytest.mark.proves("TEST-2")
@pytest.mark.case("TEST-2.c2")
def test_oc_TEST_2_c2(tmp_path):
    """TEST-2 case 2: a case mark that points at no real case is refused, naming the mark."""
    pointing = MARKED.replace("FEAT-2.c1", "FEAT-2.c9")
    (tmp_path / "bad").mkdir()
    bad = run_cases("names", tests_root(tmp_path / "bad", pointing))
    assert bad.returncode == 1, bad.stdout + bad.stderr
    assert "FEAT-2.c9" in bad.stdout + bad.stderr, "the finding must name the mark"


@pytest.mark.proves("TEST-2")
@pytest.mark.case("TEST-2.c3")
def test_oc_TEST_2_c3(tmp_path):
    """TEST-2 case 3: one command runs a case's test, the same on a machine and on GitHub."""
    (tmp_path / "r").mkdir()
    out = run_cases("status", tests_root(tmp_path / "r", MARKED))
    assert out.returncode == 0, out.stdout + out.stderr
    assert "bash dev/toy/test-owner-cases.sh oc_FEAT_2_c1" in out.stdout, out.stdout


@pytest.mark.proves("FEAT-2")
def test_t1_feat_2_text():
    """T1 (a check of the checker): FEAT-2's page text names both value files."""
    row = page_row("spec-FEAT.md", "FEAT-2")
    assert "case-runs.tsv" in row and "case-checkers.tsv" in row


@pytest.mark.proves("FEAT-6")
def test_t3_feat_6_text():
    """T3 (a check of the checker): FEAT-6's page row exists and speaks of cases and enforcement."""
    row = page_row("spec-FEAT.md", "FEAT-6")
    assert "case" in row and "enforced" in row.lower()


@pytest.mark.proves("TEST-2")
def test_t4_test_2_text():
    """T4 (a check of the checker): TEST-2's page row speaks of the case mark and one command."""
    row = page_row("spec-TEST.md", "TEST-2")
    assert "mark" in row.lower() and "command" in row.lower()
