# windows: skip
# reads: skills/workflow-setup/scripts/seed.py skills/workflow-setup/scripts/hook_text.py skills/workflow-setup/scripts/setup.py skills/workflow-delivery/scripts/private.py
"""hook-chain-local (v110-guard-push-chain-local): the pre-push stub runs a pre-push.local beside it once the scan passes.

Everything happens in a temp folder this script makes and removes: a copy of the checkout's two skills, temp repos and temp bare
remotes (pushed to by path). Every command runs in a new environment of a few keys, one deadline of 600 seconds covers all of
them, and every push runs in a new session whose process group is killed by the child's pid once the push ends. It prints one
PASS or FAIL line per case, then ALL PASS (or one line naming the failed cases) as its last line. It imports nothing from seed.py."""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
START = time.monotonic()
DEADLINE = START + 600
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
# built at run time from short low-entropy parts, so no 16-char high-entropy literal sits in the file
TOKEN = "-".join(("zqxjv", "token", "4817"))
TOKEN2 = "-".join(("wmkdr", "token", "9253"))
CASES = list("abcdefghijk")
results = {}


class Out(Exception):
    pass


# the 94026a662 stubs, as stub() renders them: the template, the body per hook, and the older pre-push headers
STUB94 = """#!/bin/sh
# workflow-loop-hook
P='%(py)s' S='%(priv)s' U='%(setup)s'
fix() { echo "%(name)s hook: $1. Fix: python3 '$U' --git-hooks (to skip once, git's own --no-verify is yours to decide)" >&2; exit 1; }
[ -x "$P" ] || P=$(command -v python3) || fix "python3 is not on PATH, so the private-name scan cannot run"
[ -f "$S" ] || fix "private.py is gone (the skills moved?)"
run() { "$P" "$S" hook "$@"; case $? in 0) ;; 1|2) exit 1;; 142) echo "%(name)s hook: the scan took too long and was killed: a pattern in the private-name list is too slow" >&2; exit 1;; 64) fix "the hook is wired wrong";; *) fix "the scan failed unexpectedly";; esac; }
%(body)s"""
READ94 = 'T=$(mktemp) || fix "no temp file"; trap \'rm -f "$T"\' EXIT; cat > "$T"\n'
BODY94 = {"pre-commit": "run staged\n", "commit-msg": 'run message "$1"\n', "pre-push": READ94 + 'run push < "$T"\n'}
STUB_E291 = STUB94.replace("# workflow-loop-hook\n", "# workflow-loop-hook: %(name)s (python3 '%(setup)s' --git-hooks writes it; --git-hooks --remove takes it out)\n")
STUB_ADCA = STUB94.replace("# workflow-loop-hook\n", "")


def frozen(template, name, py, priv, setup):
    return template % {"name": name, "py": py, "priv": priv, "setup": setup, "body": BODY94[name]}


def left():
    return DEADLINE - time.monotonic()


def kill_group(pid):
    """Kill a child's own process group by the child's pid: never group 0, our own group, -1 or anything user-wide."""
    if pid > 1 and pid != os.getpgrp():
        try:
            os.killpg(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass


def ended(proc):
    """Whether the leader has exited, without reaping it (a reaped pid's group id could be reused)."""
    if hasattr(os, "waitid"):
        try:
            return os.waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None
        except ChildProcessError:
            return True
    return proc.poll() is not None


class Box:
    def __init__(self, tmp):
        self.tmp = tmp
        self.env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": os.path.join(tmp, "home"), "USERPROFILE": os.path.join(tmp, "home"),
                    "LOOP_PRIVATE_NAMES": os.path.join(tmp, "list"), "GIT_CONFIG_GLOBAL": os.path.join(tmp, "gitconfig"),
                    "GIT_CONFIG_NOSYSTEM": "1", "LC_ALL": os.environ.get("LC_ALL") or "C", "TMPDIR": os.path.join(tmp, "tmpdir")}
        for folder in (self.env["HOME"], self.env["TMPDIR"]):
            os.makedirs(folder)
        open(self.env["GIT_CONFIG_GLOBAL"], "w").close()
        with open(self.env["LOOP_PRIVATE_NAMES"], "w") as handle:
            handle.write("# the toy's own list\n%s\n" % TOKEN)
        self.count = 0

    def run(self, cmd, cwd=None, env=None, push=False):
        """(exit code, captured output); every child is its own session, its output goes to a file, its time is what is left."""
        if left() <= 0:
            raise Out("deadline")
        self.count += 1
        path = os.path.join(self.tmp, "out%d" % self.count)
        with open(path, "w") as sink, open(os.devnull) as nothing:
            proc = subprocess.Popen(cmd, cwd=cwd, env=env or self.env, stdin=nothing, stdout=sink, stderr=subprocess.STDOUT,
                                    start_new_session=True)
            limit = time.monotonic() + max(left(), 0)
            while not ended(proc) and time.monotonic() < limit:
                time.sleep(0.02)
            over = not ended(proc)
            if push or over:
                kill_group(proc.pid)  # before the leader is reaped, so the pid cannot have been reused
            proc.wait()
        if over:
            raise Out("deadline")
        with open(path, errors="replace") as handle:
            return proc.returncode, handle.read()

    def git(self, repo, *args, env=None, push=False):
        return self.run(["git", "-C", repo] + list(args), env=env, push=push)

    def repo(self, name):
        """(work repo, bare remote, hooks folder): configs set in both, a first commit, no hooks yet."""
        base = os.path.join(self.tmp, name)
        work, bare = os.path.join(base, "w"), os.path.join(base, "r.git")
        os.makedirs(base)
        for path, args in ((work, ["init", "-q"]), (bare, ["init", "-q", "--bare"])):
            self.run(["git"] + args + [path])
            for key, value in (("user.name", "t"), ("user.email", "t@example.com"), ("maintenance.auto", "false"),
                               ("gc.auto", "0"), ("receive.autogc", "false")):
                self.git(path, "config", key, value)
        self.git(work, "symbolic-ref", "HEAD", "refs/heads/main")
        self.git(work, "remote", "add", "origin", bare)
        self.commit(work, "a.txt", "first\n")
        return work, bare, os.path.join(work, ".git", "hooks")

    def commit(self, work, name, text, branch=None):
        if branch:
            self.git(work, "checkout", "-q", "-B", branch)
        with open(os.path.join(work, name), "w") as handle:
            handle.write(text)
        self.git(work, "add", name)
        return self.git(work, "commit", "-q", "-m", "add " + name)

    def copy_skills(self, name):
        os.makedirs(os.path.join(self.tmp, name))
        for skill in ("workflow-setup", "workflow-delivery"):
            self.run(["cp", "-R", os.path.join(ROOT, "skills", skill), os.path.join(self.tmp, name, skill)])

    def setup(self, work, *args, copy="copy"):
        script = os.path.join(self.tmp, copy, "workflow-setup", "scripts", "setup.py")
        return self.run([sys.executable, "-B", script, "--repo", work, "--git-hooks"] + list(args))[1]


def has_ref(box, bare, ref):
    return box.git(bare, "rev-parse", "--verify", "-q", "refs/heads/" + ref)[0] == 0


def vals(text):
    found = re.search(r"P='([^']*)' S='([^']*)' U='([^']*)'", text)
    return found.groups() if found else ("", "", "")


def read(path):
    with open(path, errors="replace") as handle:
        return handle.read()


def script(path, body, mode=0o755):
    with open(path, "w") as handle:
        handle.write("#!/bin/sh\n" + body)
    os.chmod(path, mode)


def ok(case, passed, reason=""):
    results[case] = (passed, reason)
    print(("PASS: " if passed else "FAIL: ") + case + ("" if passed or not reason else " (%s)" % reason), flush=True)


def case_a(box, work, bare, hooks):
    mark = os.path.join(box.tmp, "seen-a")
    script(os.path.join(hooks, "pre-push.local"), 'echo CHAINMARK\nprintf "%%s\\n" "$@" > %s.args\ncat > %s.in\n' % (mark, mark))
    box.commit(work, "b.txt", "b\n", "ba")
    code, text = box.git(work, "push", "origin", "ba", push=True)
    args = read(mark + ".args").split() if os.path.exists(mark + ".args") else []
    lines = read(mark + ".in").split() if os.path.exists(mark + ".in") else []
    sha = box.git(work, "rev-parse", "ba")[1].strip()
    good = (code == 0 and "CHAINMARK" in text and args == ["origin", bare] and lines[:4] == ["refs/heads/ba", sha, "refs/heads/ba", "0" * 40]
            and has_ref(box, bare, "ba"))
    ok("a", good, "pre-push.local did not run with the arguments and the ref lines" if not good else "")


def case_b(box, work, bare, hooks):
    script(os.path.join(hooks, "pre-push.local"), "exit 1\n")
    box.commit(work, "b.txt", "b\n", "bb")
    code, _ = box.git(work, "push", "origin", "bb", push=True)
    ok("b", code != 0 and not has_ref(box, bare, "bb"), "a failing pre-push.local did not refuse the push")


def case_c(box, work, bare, hooks):
    box.commit(work, "b.txt", "b\n", "bc")
    code, _ = box.git(work, "push", "origin", "bc", push=True)
    ok("c", code == 0 and has_ref(box, bare, "bc") and not os.path.lexists(os.path.join(hooks, "pre-push.local")), "the push did not go")


def case_d(box, work, bare, hooks):
    marker = os.path.join(box.tmp, "seen-d")
    script(os.path.join(hooks, "pre-push.local"), "echo ran > %s\n" % marker)
    box.copy_skills("copy-d")  # its own copy, so taking private.py away does not reach the other cases
    box.setup(work, copy="copy-d")
    os.remove(vals(read(os.path.join(hooks, "pre-push")))[1])
    box.commit(work, "b.txt", "b\n", "bd")
    code, _ = box.git(work, "push", "origin", "bd", push=True)
    ok("d", code != 0 and not os.path.exists(marker) and not has_ref(box, bare, "bd"), "a failed scan did not refuse before pre-push.local")


def case_e(box, work, bare, hooks):
    local = os.path.join(hooks, "pre-push.local")
    script(local, "echo ran\n", 0o644)
    box.commit(work, "b.txt", "b\n", "be1")
    code1, text1 = box.git(work, "push", "origin", "be1", push=True)
    os.remove(local)
    os.symlink(os.path.join(box.tmp, "nothing-here"), local)
    box.commit(work, "c.txt", "c\n", "be2")
    code2, text2 = box.git(work, "push", "origin", "be2", push=True)
    first = code1 != 0 and "pre-push.local" in text1 and "executable" in text1 and "rename" in text1 and not has_ref(box, bare, "be1")
    second = code2 != 0 and "pre-push.local" in text2 and "missing" in text2 and "rename" in text2 and not has_ref(box, bare, "be2")
    ok("e", first and second, "not executable: %s, broken link: %s" % (first, second))


def case_f(box, work, bare, hooks):
    local, stub = os.path.join(hooks, "pre-push.local"), os.path.join(hooks, "pre-push")
    other, other_bare, other_hooks = box.repo("f-other")
    box.setup(other)
    good, why = True, []
    for number, make in enumerate((lambda: shutil.copy(stub, local), lambda: os.symlink(stub, local),
                                   lambda: os.symlink(os.path.join(other_hooks, "pre-push"), local))):
        if os.path.lexists(local):
            os.remove(local)
        make()
        branch = "bf%d" % number
        box.commit(work, "b%d.txt" % number, "b\n", branch)
        code, text = box.git(work, "push", "origin", branch, push=True)
        if not (code != 0 and "pre-push.local" in text and not has_ref(box, bare, branch)):
            good = False
            why.append("loop case %d was not refused" % number)
    os.remove(local)
    script(local, 'unset GIT_DIR GIT_WORK_TREE\ncd "%s" || exit 1\ngit push -q origin HEAD:refs/heads/nested < /dev/null\n' % other)
    box.commit(work, "n.txt", "n\n", "bf3")
    code, _ = box.git(work, "push", "origin", "bf3", push=True)
    if not (code == 0 and has_ref(box, bare, "bf3") and has_ref(box, other_bare, "nested")):
        good = False
        why.append("the nested push in the other repo did not go through")
    ok("f", good, "; ".join(why))


def case_g(box, work, bare, hooks):
    pushed = read(os.path.join(hooks, "pre-push"))
    py, priv, setup = vals(pushed)
    same = all(read(os.path.join(hooks, name)) == frozen(STUB94, name, py, priv, setup) for name in ("pre-commit", "commit-msg"))
    ok("g", "pre-push.local" in pushed and same, "the pre-push text lacks pre-push.local" if "pre-push.local" not in pushed else "a stub changed")


def case_h(box, work, bare, hooks):
    box.setup(work)
    py, priv, setup = vals(read(os.path.join(hooks, "pre-commit")))
    for name in os.listdir(hooks):
        if not name.endswith(".sample"):
            os.remove(os.path.join(hooks, name))
    local = os.path.join(hooks, "pre-push.local")
    script(local, "echo x\n")
    text94 = frozen(STUB94, "pre-push", py, priv, setup)
    with open(os.path.join(hooks, "pre-push"), "w") as handle:
        handle.write(text94)
    os.chmod(os.path.join(hooks, "pre-push"), 0o755)
    out = box.setup(work)
    now = read(os.path.join(hooks, "pre-push"))
    rewritten = "HOOK pre-push: written" in out and any(l.startswith("NOTE") and "pre-push.local" in l for l in out.splitlines())
    rewritten = rewritten and now != text94 and "pre-push.local" in now
    older = True
    for number, template in enumerate((STUB_E291, STUB_ADCA)):
        repo2, _, hooks2 = box.repo("h-old%d" % number)
        box.setup(repo2)
        old = frozen(template, "pre-push", py, priv, setup)
        with open(os.path.join(hooks2, "pre-push"), "w") as handle:
            handle.write(old)
        os.chmod(os.path.join(hooks2, "pre-push"), 0o755)
        foreign = "#!/bin/sh\necho mine\n"
        with open(os.path.join(hooks2, "commit-msg"), "w") as handle:
            handle.write(foreign)
        out2 = box.setup(repo2)
        older = older and read(os.path.join(hooks2, "pre-push")) == old and "HOOK pre-push: written" not in out2
        older = older and read(os.path.join(hooks2, "commit-msg")) == foreign
    ok("h", rewritten and older, "rewrite: %s, older stubs and foreign hook left alone: %s" % (rewritten, older))


def case_i(box, work, bare, hooks):
    box.setup(work)
    py, priv, setup = vals(read(os.path.join(hooks, "pre-commit")))
    text94 = frozen(STUB94, "pre-push", py, priv, setup)
    with open(os.path.join(hooks, "pre-push"), "w") as handle:
        handle.write(text94)
    local = os.path.join(hooks, "pre-push.local")
    script(local, "echo kept\n")
    before = read(local)
    out = box.setup(work, "--remove")
    good = (not os.path.exists(os.path.join(hooks, "pre-push")) and read(local) == before and "HOOK pre-push: removed" in out
            and any(l.startswith("NOTE") and "pre-push.local" in l for l in out.splitlines()))
    ok("i", good, "--remove did not remove the stub and keep pre-push.local with its NOTE")


def case_j(box, work, bare, hooks):
    marker = os.path.join(box.tmp, "seen-j")
    box.commit(work, "leak.txt", "x %s y\n" % TOKEN, "leak")
    box.git(work, "checkout", "-q", "main")
    box.commit(work, "ok.txt", "fine\n", "clean-j")
    box.git(work, "checkout", "-q", "main")
    box.setup(work)
    script(os.path.join(hooks, "pre-push.local"), "echo CHAINMARK-J > %s\necho CHAINMARK-J\n" % marker)
    code1, text1 = box.git(work, "push", "origin", "leak", push=True)
    env = dict(box.env, LOOP_PRIVATE_NAMES=os.path.join(box.tmp, "no-such-list"))
    code2, text2 = box.git(work, "push", "origin", "clean-j", env=env, push=True)
    good = (code1 != 0 and "PRIVATE_NAME" in text1 and "CHAINMARK-J" not in text1 and not has_ref(box, bare, "leak")
            and code2 != 0 and "CHAINMARK-J" not in text2 and not has_ref(box, bare, "clean-j") and not os.path.exists(marker))
    ok("j", good, "a refused scan let pre-push.local run, or a refusal was not seen")


def case_k(box, work, bare, hooks):
    decoy = os.path.join(box.env["HOME"], ".workflow-loop")
    os.makedirs(decoy)
    with open(os.path.join(decoy, "private-names"), "w") as handle:
        handle.write("%s\n" % TOKEN2)
    box.commit(work, "d.txt", "x %s y\n" % TOKEN2, "bk")
    code, _ = box.git(work, "push", "origin", "bk", push=True)
    ok("k", code == 0 and has_ref(box, bare, "bk"), "the push judged by the decoy list, not the toy's own")


def main():
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="hook-chain-"))
    try:
        box = Box(tmp)
        box.copy_skills("copy")
        for case in CASES:
            if left() <= 0:
                break
            try:
                work, bare, hooks = box.repo("case-" + case)
                if case not in "hij":  # h and j set their own hooks up: j commits its token before any hook exists
                    box.setup(work)
                globals()["case_" + case](box, work, bare, hooks)
            except Out as why:
                ok(case, False, str(why))
            except Exception as error:  # a broken case is a FAIL line, never a traceback
                ok(case, False, "%s: %s" % (type(error).__name__, error))
    except Out:
        pass
    except Exception as error:
        print("FAIL: setup (%s: %s)" % (type(error).__name__, error), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for case in CASES:
        if case not in results:
            print("FAIL: %s (deadline)" % case, flush=True)
            results[case] = (False, "deadline")
    failed = [case for case in CASES if not results[case][0]]
    print("ALL PASS" if not failed else "FAILED CASES: " + " ".join(failed), flush=True)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
