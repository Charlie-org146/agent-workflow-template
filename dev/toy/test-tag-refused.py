#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-release/scripts/release.py
"""A release whose next version already exists as a tag is refused (v110-spec-in-2, done line 6).

This guards existing behaviour (release.py cmd_cut). A toy repo holds VERSION 1.0.0; the gates in front of the tag test
(docs audit, criteria, verify steps, deliver-first debt, release hold, the review table) are stubbed to pass, so only the
tag test can refuse. cut --bump patch is refused with 'tag v1.0.1 already exists' for a LOCAL tag and for an ORIGIN-ONLY
tag, and is not refused for that reason with no tag (the control). RELEASE_PY=PATH tests another copy of release.py (a
copy with the refusal removed must make this toy FAIL, which shows the check can fail)."""
import argparse
import os
import subprocess
import sys
import tempfile
import types

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, "..", ".."))
scripts = os.path.join(root, "skills", "workflow-release", "scripts")
sys.path.insert(0, scripts)
sys.path.insert(1, os.path.join(root, "skills", "workflow-delivery", "scripts"))
if os.environ.get("RELEASE_PY"):
    import importlib.util
    spec = importlib.util.spec_from_file_location("release", os.environ["RELEASE_PY"])
    release = importlib.util.module_from_spec(spec)
    sys.modules["release"] = release
    spec.loader.exec_module(release)
else:
    import release  # noqa: E402
import autorelease  # noqa: E402
import release_docs  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def attempt(clone):
    """cmd_cut's outcome: the SystemExit text, or the name of the error that stopped it after the tag test."""
    args = argparse.Namespace(slug="toy", bump="patch", user=True, auto=False)
    try:
        release.cmd_cut(args)
    except SystemExit as stop:
        return str(stop)
    except Exception as bad:  # noqa: BLE001 - past the tag test the stubs end the run in some other way
        return "ERROR " + type(bad).__name__
    return "RAN"


def main():
    temp = tempfile.mkdtemp(prefix="tag-refused-")
    origin, clone = os.path.join(temp, "origin.git"), os.path.join(temp, "clone")
    git("init", "-q", "--bare", "-b", "main", origin, cwd=temp)
    git("clone", "-q", origin, clone, cwd=temp)
    git("config", "user.email", "t@example.com", cwd=clone)
    git("config", "user.name", "t", cwd=clone)
    git("checkout", "-q", "-b", "loop/toy", cwd=clone)
    open(os.path.join(clone, "VERSION"), "w").write("1.0.0\n")
    git("add", "VERSION", cwd=clone)
    git("commit", "-q", "-m", "first", cwd=clone)
    git("push", "-q", "origin", "loop/toy", cwd=clone)
    git("push", "-q", "origin", "loop/toy:main", cwd=clone)

    state = {"slug": "toy", "branch": "loop/toy", "status": "done", "release": "ask", "worktree": clone}
    release.load = lambda slug: dict(state)
    release.finished = lambda s: None
    release.toplevel = lambda s: clone
    release.read_config = lambda top: {}
    release.base_of = lambda top, cfg: "main"
    release.docs_trouble = lambda *a, **k: []
    release.criteria_trouble = lambda top, cfg: ([], [])
    release.save = lambda *a, **k: None
    autorelease.release_hold = lambda *a, **k: ""
    autorelease.LOADED["gaps"] = types.SimpleNamespace(Refused=type("Refused", (Exception,), {}), cut_gate=lambda *a, **k: 0)  # the gap list gate is not under test here
    release_docs.verify_steps = lambda *a, **k: ["1"]
    release_docs.debt = lambda *a, **k: ""
    fake = types.ModuleType("review")
    fake.left_text = lambda left: "LEFT 0 rows"
    sys.modules["review"] = fake

    got = attempt(clone)
    check("already exists" not in got, "with no tag for v1.0.1 the cut is not refused for an existing tag (control: %s)" % got[:60])

    git("tag", "v1.0.1", cwd=clone)
    got = attempt(clone)
    check("already exists" not in got and release.bump(release.base_version("1.0.0", clone), "patch") == "1.0.2", "a LOCAL tag v1.0.1 is never taken: cut --bump patch picks the free v1.0.2 (%s)" % got[:50])

    git("push", "-q", "origin", "v1.0.1", cwd=clone)
    git("tag", "-d", "v1.0.1", cwd=clone)
    got = attempt(clone)
    check("already exists" not in got and release.bump(release.base_version("1.0.0", clone), "patch") == "1.0.2", "an ORIGIN-ONLY tag v1.0.1 is never taken: cut --bump patch picks the free v1.0.2 (%s)" % got[:50])

    # RLS-1 race: a tag that appears after the pick (the pick still saw VERSION only) is refused by the exists check
    real_base = release.base_version
    release.base_version = lambda version, cwd=None: version
    got = attempt(clone)
    release.base_version = real_base
    check("tag v1.0.1 already exists" in got, "a tag that appears during the release (a race: the pick missed v1.0.1) still refuses cut with 'tag v1.0.1 already exists'")

    # D1 (review, v110-spec-in-2): origin that cannot be read must refuse, never pass as "no tag" (ls-remote exit 128, not 2)
    git("remote", "set-url", "origin", os.path.join(temp, "no-such-origin.git"), cwd=clone)
    got = attempt(clone)
    check("could not read origin's tags" in got, "an unreadable origin refuses cut --bump patch with 'could not read origin's tags' instead of passing as no tag (%s)" % got[:70])
    git("remote", "set-url", "origin", origin, cwd=clone)
    git("remote", "remove", "origin", cwd=clone)
    got = attempt(clone)
    check("already exists" not in got and "could not read" not in got, "a repo with no origin at all is not refused for tags (%s)" % got[:70])

    if failed:
        sys.exit(1)
    print("PASS: a release never takes a version that already exists as a tag (local tag and origin-only tag), a race still refuses it, and an unreadable origin refuses too")


main()
