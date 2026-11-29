#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-release/scripts/autorelease.py .github/workflows/release.yml .loop/config.json
"""A merge to main no longer creates a tag or a GitHub release (v110-spec-in-2, done line 5).

A toy origin and a fake gh that logs every call. finish() (with merge_queue off and on) must leave the base commit where
it was, push no tag and call gh for no release or pull request, and print the RELEASE off block with a runnable cut
command for the goal. A goal already cut with a release_url keeps its ALREADY released return. release.yml must trigger
only on workflow_call (main's promotion calls it) and nothing else may call or dispatch it; auto_merge stays true.
AUTORELEASE=PATH tests another copy of autorelease.py (a red run uses the one before this goal)."""
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, "..", ".."))
scripts = os.path.join(root, "skills", "workflow-release", "scripts")
sys.path.insert(0, scripts)
sys.path.insert(1, os.path.join(root, "skills", "workflow-delivery", "scripts"))
if os.environ.get("AUTORELEASE"):
    import importlib.util
    spec = importlib.util.spec_from_file_location("autorelease", os.environ["AUTORELEASE"])
    ar = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ar)
else:
    import autorelease as ar  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def on_keys(text):
    """The keys of the top-level `on:` block of a workflow file, read without PyYAML (which maps `on` to True)."""
    keys, inside = [], False
    for line in text.split("\n"):
        if re.match(r"""^["']?on["']?\s*:\s*(\S.*)?$""", line):
            inside = True
            rest = re.match(r"""^["']?on["']?\s*:\s*(.*)$""", line).group(1).strip()
            if rest:  # on: push, or on: [push, pull_request]
                keys += [k.strip(" \"'") for k in rest.strip("[]").split(",") if k.strip()]
                inside = False
            continue
        if inside:
            if line and not line.startswith((" ", "\t")):
                break
            m = re.match(r"^  ([A-Za-z_]+):", line)
            if m:
                keys.append(m.group(1))
    return keys


def run_finish(clone, cfg, state):
    out = io.StringIO()
    err = None
    with contextlib.redirect_stdout(out):
        try:
            ar.finish(clone, cfg, state)
        except SystemExit as stop:  # fail() raises it; a red run may stop here
            err = str(stop)
        except Exception as bad:  # noqa: BLE001
            err = "%s: %s" % (type(bad).__name__, bad)
    return out.getvalue(), err


def main():
    temp = tempfile.mkdtemp(prefix="rel-off-")
    origin, clone, bindir, log = (os.path.join(temp, n) for n in ("origin.git", "clone", "bin", "gh.log"))
    os.makedirs(bindir)
    git("init", "-q", "--bare", "-b", "main", origin, cwd=temp)
    git("clone", "-q", origin, clone, cwd=temp)
    git("config", "user.email", "t@example.com", cwd=clone)
    git("config", "user.name", "t", cwd=clone)
    open(os.path.join(clone, "VERSION"), "w").write("1.0.0\n")
    os.makedirs(os.path.join(clone, ".loop"))
    open(os.path.join(clone, ".loop", "config.json"), "w").write('{"base": "main", "auto_merge": true}\n')
    git("add", "VERSION", ".loop/config.json", cwd=clone)
    git("commit", "-q", "-m", "first", cwd=clone)
    git("push", "-q", "origin", "main", cwd=clone)
    with open(os.path.join(bindir, "gh"), "w") as fake:
        fake.write('#!/bin/sh\necho "$@" >> "%s"\nexit 0\n' % log)
    os.chmod(os.path.join(bindir, "gh"), 0o755)
    os.environ["PATH"] = bindir + os.pathsep + os.environ["PATH"]
    base_before = git("rev-parse", "origin/main", cwd=clone)

    def gh_calls():
        return open(log).read() if os.path.exists(log) else ""

    def tags():
        return git("ls-remote", "--tags", "origin", cwd=clone) + git("tag", "-l", cwd=clone)

    for label, cfg in (("merge_queue off", {"base": "main"}), ("merge_queue on", {"base": "main", "merge_queue": True})):
        open(log, "w").close()
        git("fetch", "-q", "origin", cwd=clone)
        base_before = git("rev-parse", "origin/main", cwd=clone)
        state = {"slug": "toy", "pr": "https://example.com/pull/7", "release_part": "minor", "release_reason": "a goal",
                 "release": "merged", "status": "done"}
        out, err = run_finish(clone, cfg, state)
        git("fetch", "-q", "origin", cwd=clone)
        check(err is None, "finish() with %s ends without an error (%s)" % (label, err))
        check("RELEASE off: toy merged, no tag" in out, "finish() with %s prints the RELEASE off block for the goal" % label)
        check("release.py cut toy --bump patch" in out and "release.py cut toy --bump minor" in out and "|" not in out,
              "finish() with %s prints a runnable cut command for each bump, with the goal's slug, and no pipe" % label)
        check(git("rev-parse", "origin/main", cwd=clone) == base_before and not git("branch", "-r", cwd=clone).count("release/"),
              "finish() with %s pushes no commit to the base and no release branch" % label)
        check("release create" not in gh_calls() and "pr create" not in gh_calls() and "tag" not in tags(),
              "finish() with %s creates no release, no pull request and no tag" % label)
        check(state.get("release") == "merged" and not state.get("release_url"),
              "finish() with %s leaves the goal merged and not shown as released" % label)
        check(git("show", "origin/main:VERSION", cwd=clone) == "1.0.0" and state.get("release_part") == "minor",
              "finish() with %s ignores a recorded --bump minor: VERSION on the base stays 1.0.0 and the goal still records minor (u3)" % label)

    open(log, "w").close()
    done = {"slug": "toy", "release": "cut", "release_url": "https://example.com/r/1", "release_version": "1.0.1"}
    out, err = run_finish(clone, {"base": "main"}, done)
    check("ALREADY released toy as v1.0.1" in out and gh_calls() == "", "a goal already cut keeps its ALREADY released return")

    open(log, "w").close()
    cut_only = {"slug": "toy", "release": "cut", "pr": "https://example.com/pull/8", "release_part": "patch"}
    out, err = run_finish(clone, {"base": "main"}, cut_only)
    check("release create" not in gh_calls() and "tag" not in tags() and not cut_only.get("release_url"),
          "a goal in state cut with no release_url makes no tag and no release and is not shown as released")

    text = open(os.path.join(root, ".github", "workflows", "release.yml")).read()
    check(on_keys(text) == ["workflow_call"], "release.yml triggers only on workflow_call, main's promotion (got %s)" % on_keys(text))
    check(on_keys('"on":\n  push:\n') == ["push"] and on_keys("on: [push, workflow_call]\n") == ["push", "workflow_call"]
          and on_keys("name: x\non:\n  workflow_call:\njobs:\n") == ["workflow_call"],
          "the on: reader sees a quoted key, a list form and a plain block (a control: it can fail)")
    check('git rev-parse -q --verify "refs/tags/v$major.$minor.$patch"' in text and "REFUSED: tag v$major.$minor.$patch already exists" in text,
          "the manual release.yml refuses a version whose tag already exists (D3, v110-spec-in-2)")
    # D3 (v110-spec-in-2, TD2838): EXECUTE release.yml's version step on fixture repos, a shallow tag-less checkout and an unreadable origin
    # included (the check is real on origin AND local tags, not a grep of the YAML).
    m = re.search(r"- id: version\n(?:        [^\n]*\n)*?        run: \|\n((?:          [^\n]*\n|\n)+)", text)
    script = "".join(x[10:] + "\n" if x.strip() else "\n" for x in m.group(1).split("\n")[:-1]) if m else ""
    script = script.replace("${{ inputs.sha }}", "$GITHUB_SHA")  # main's workflow_call input becomes the toy's env var
    check(bool(script) and "GITHUB_OUTPUT" in script, "the version step's shell is found in release.yml")
    git("config", "user.email", "t@example.com", cwd=clone)
    open(os.path.join(clone, "later.txt"), "w").write("later\n"); git("add", "later.txt", cwd=clone)
    git("commit", "-q", "-m", "later", cwd=clone)
    first = git("rev-list", "--max-parents=0", "HEAD", cwd=clone)
    for t in ("v1.0.0", "v1.0.1"):
        git("tag", t, first, cwd=clone)
    git("push", "-q", "origin", "main", "v1.0.0", "v1.0.1", cwd=clone)
    head_sha = git("rev-parse", "HEAD", cwd=clone)

    def run_step(repo, extra=None):
        outfile = os.path.join(temp, "gh-output-%d" % len(os.listdir(temp)))
        open(outfile, "w").close()
        env = dict(os.environ, GITHUB_SHA=head_sha, GITHUB_REPOSITORY="o/r", GITHUB_OUTPUT=outfile, **(extra or {}))
        done = subprocess.run(["bash", "-c", script], cwd=repo, env=env, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr, open(outfile).read()

    code, said, got = run_step(clone)
    check(code == 0 and "version=1.0.2" in got, "the version step on a full checkout computes v1.0.2 from the highest tag (%s %s)" % (code, said[-120:]))
    shal = os.path.join(temp, "shallow")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--no-tags", "file://" + origin, shal], check=True, capture_output=True)
    check(git("tag", "-l", cwd=shal) == "", "the shallow fixture checkout has no local tags")
    code, said, got = run_step(shal)
    check(code == 0 and "version=1.0.2" in got, "the version step on a shallow checkout with no local tags still computes v1.0.2 from origin's tags (%s %s %s)" % (code, got.strip(), said[-120:]))
    bad = os.path.join(temp, "bad")
    subprocess.run(["git", "clone", "-q", origin, bad], check=True, capture_output=True)
    git("remote", "set-url", "origin", os.path.join(temp, "no-such-origin.git"), cwd=bad)
    code, said, got = run_step(bad)
    check(code != 0 and "could not read origin's tags" in said and "version=" not in got, "the version step refuses when origin's tags cannot be read (%s %s)" % (code, said[-120:]))
    lone = os.path.join(temp, "lone")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--no-tags", "file://" + origin, lone], check=True, capture_output=True)
    git("config", "user.email", "t@example.com", cwd=lone); git("config", "user.name", "t", cwd=lone)
    git("tag", "v1.0.2", cwd=lone)
    git("push", "-q", "origin", "v1.0.2", cwd=lone)
    shal2 = os.path.join(temp, "shallow2")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--no-tags", "file://" + origin, shal2], check=True, capture_output=True)
    code, said, got = run_step(shal2)
    check(code == 0 and "version=1.0.3" in got, "a tag pushed to origin since is counted by a tag-less shallow checkout: v1.0.3 (%s %s)" % (code, got.strip()))
    code, said, got = run_step(shal2, {"GH_TOKEN": "toy-token"})
    check(code == 0 and "version=1.0.3" in got, "with a job token the step still reads origin's tags (the auth header path runs): v1.0.3 (%s %s)" % (code, said[-100:]))
    # a release made between the list and the check (a race): a git shim creates v1.0.3 on origin right after the tag list is read
    real_git = subprocess.run(["bash", "-c", "command -v git"], capture_output=True, text=True).stdout.strip()
    shim = os.path.join(temp, "shim"); os.makedirs(shim)
    open(os.path.join(shim, "git"), "w").write('#!/bin/sh\n"%s" "$@"; rc=$?\ncase " $* " in *" --refs "*) "%s" -C "%s" tag v1.0.3 "%s" 2>/dev/null;; esac\nexit $rc\n' % (real_git, real_git, origin, first))
    os.chmod(os.path.join(shim, "git"), 0o755)
    shal3 = os.path.join(temp, "shallow3")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--no-tags", "file://" + origin, shal3], check=True, capture_output=True)
    code, said, got = run_step(shal3, {"PATH": shim + os.pathsep + os.environ["PATH"]})
    check(code != 0 and "already exists on origin" in said and "version=" not in got, "a tag made on origin since the list was read refuses the next version, on origin (%s %s)" % (code, said[-120:]))
    git("push", "-q", "origin", ":refs/tags/v1.0.3", cwd=clone)
    others = ""
    flows = os.path.join(root, ".github", "workflows")
    for name in sorted(os.listdir(flows)):
        if name != "release.yml":
            others += open(os.path.join(flows, name)).read()
    check("repository_dispatch" not in text and not re.search(r"gh workflow run[^\n]*release", others),
          "no other workflow dispatches release.yml")
    import json
    cfg = json.load(open(os.path.join(root, ".loop", "config.json")))
    check(cfg.get("auto_merge") is True, "auto_merge stays true in .loop/config.json")

    if failed:
        sys.exit(1)
    print("PASS: a merge makes no tag and no release: finish() prints RELEASE off, release.yml is manual, auto_merge stays on")


main()
