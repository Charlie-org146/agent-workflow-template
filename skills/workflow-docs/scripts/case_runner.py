"""The owner-case runner's pytest plugin (goal v140-test-cases-mine-5, FEAT-2 cases 5 and 6).

dev/toy/test-owner-cases.sh loads it with `-p case_runner`, the folder of this file on PYTHONPATH. It reads the Blocking value of each case from the spec
pages (cases.read_cases on the root the run starts in) and maps each test to its case by its `case` mark ("FEAT-2.c1"). It reads no network and runs no command.

  Blocking: no, the test fails its own assertion   no failure: it is listed as "NON-BLOCKING FAIL: ID case N (test id): the assertion's first line"
  Blocking: no, any other exception, or an error   "BLOCKING: ID case N (test id): crashed: the error's first line", and the run fails
    in its setup or teardown
  a test file that cannot be collected             "BLOCKING: cannot load FILE: it carries ID case N" for each case mark in its text; the run fails
  everything else (Blocking: yes, no case mark, an unknown case): as pytest does without this plugin.
A run with no Blocking: no case is unchanged.
"""
import re
from pathlib import Path

import cases  # the sibling script; no pytest import here, since dev/package.py --static allows a skill script only the standard library and its siblings

STATE = {"blocking": {}, "daily": set(), "lines": [], "roots": []}
MARK = re.compile(r'mark\.case\("([A-Z][A-Z0-9]*-\d+)\.c(\d+)"\)')


def pytest_configure(config):
    here = Path(str(config.invocation_params.dir))
    found = {"%s.c%d" % (c["req"], c["num"]): c["got"].get("Blocking", "") for c in cases.read_cases(str(here))}
    daily = {"%s.c%d" % (c["req"], c["num"]) for c in cases.read_cases(str(here)) if c["got"].get("When") == "daily on main"}
    STATE.update(blocking=found, daily=daily, lines=[], roots=[here, Path(str(config.rootpath))])


def pytest_collection_modifyitems(config, items):
    """GOAL-2 case 2: when the mark expression holds "not daily" (the pull request run), a test whose case has When "daily on main" is deselected, mark or no mark."""
    if "not daily" not in str(getattr(config.option, "markexpr", "") or ""):
        return
    out = [i for i in items if (i.get_closest_marker("case") or None) and i.get_closest_marker("case").args[:1] and i.get_closest_marker("case").args[0] in STATE["daily"]]
    if out:
        items[:] = [i for i in items if i not in out]
        config.hook.pytest_deselected(items=out)


def first(text):
    """The first line of TEXT."""
    return (str(text).strip().splitlines() or [""])[0]


def said(line):
    if line not in STATE["lines"]:
        STATE["lines"].append(line)


def label(case_id):
    req, _, num = case_id.partition(".c")
    return "%s case %s" % (req, num)


def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    mark = item.get_closest_marker("case")
    case_id = mark.args[0] if mark and mark.args else ""
    if STATE["blocking"].get(case_id) != "no" or not rep.failed or call.excinfo is None:
        return
    err = call.excinfo.value
    if rep.when == "call" and isinstance(err, AssertionError):
        said("NON-BLOCKING FAIL: %s (%s): %s" % (label(case_id), item.nodeid, first(err) or first(call.excinfo.exconly())))
        rep.outcome, rep.wasxfail = "skipped", "non-blocking: " + first(err)
    else:
        said("BLOCKING: %s (%s): crashed: %s" % (label(case_id), item.nodeid, first(call.excinfo.exconly())))


# What @pytest.hookimpl(hookwrapper=True) sets on a function: the marker pluggy reads when the plugin is registered.
pytest_runtest_makereport.pytest_impl = {"hookwrapper": True}


def pytest_collectreport(report):
    if not report.failed:
        return
    for root in STATE["roots"]:
        try:
            text = (root / str(report.nodeid)).read_text(errors="replace")
        except OSError:
            continue
        for req, num in MARK.findall(text):
            said("BLOCKING: cannot load %s: it carries %s case %s" % (report.nodeid, req, num))
        return


def pytest_terminal_summary(terminalreporter):
    for line in STATE["lines"]:
        terminalreporter.write_line(line)
