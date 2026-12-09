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
