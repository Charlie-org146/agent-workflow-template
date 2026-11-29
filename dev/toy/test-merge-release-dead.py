#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-release/scripts/autorelease.py skills/workflow-release/scripts/merge.py skills/workflow-release/scripts/merge_steps.py
"""Guard (v110-spec-in-2, console C33): after done line 5 a merge makes no release, so the merge-time release functions have no live
caller: autorelease.protected, autorelease.push_release_commit, autorelease.create_release, merge_steps.advance, merge.start and
merge.forget. This fails as soon as any gets a caller again, other than the dead chain itself (advance calls start and forget; start calls
push_release_commit). usage: test-merge-release-dead.py [ROOT]  ROOT defaults to this repo; the toy also runs on a broken scratch copy."""
import ast
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEAD = {"protected", "push_release_commit", "create_release", "advance", "start", "forget"}
CHAIN = {("start", "advance"), ("forget", "advance"), ("advance", "advance"), ("push_release_commit", "start")}  # (callee, the dead caller it may have)
OWNERS = {"ar", "autorelease", "merge", "merge_steps", "_s", "ms"}  # a caller elsewhere must name the release module
QUALIFIED = {"protected": {"ar", "autorelease"}, "start": {"_s", "merge"}, "forget": {"_s", "merge"}}  # other modules define these names too
bad = 0


def check(ok, text):
    global bad
    print(("PASS: " if ok else "FAIL: ") + text)
    bad += not ok


def callers(root):
    """(callee, enclosing function or '', file:line) for every call to a dead function in the repo's python."""
    found = []
    for top in ("skills", "dev", "scripts"):
        for base, _, files in os.walk(os.path.join(root, top)):
            if "__pycache__" in os.path.relpath(base, root).split(os.sep) or "worktrees" in os.path.relpath(base, root).split(os.sep):
                continue
            for name in files:
                if not name.endswith(".py"):
                    continue
                path = os.path.join(base, name)
                try:
                    tree = ast.parse(open(path, encoding="utf-8").read())
                except (SyntaxError, UnicodeDecodeError):
                    continue
                scope = []

                def visit(node):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        scope.append(node.name)
                    if isinstance(node, ast.Call):
                        f = node.func
                        callee, owner = (f.attr, f.value.id if isinstance(f.value, ast.Name) else None) if isinstance(f, ast.Attribute) else (getattr(f, "id", None), None)
                        mine = os.path.relpath(path, root).startswith(os.path.join("skills", "workflow-release", "scripts"))  # other skills define advance, start and the like
                        if callee in DEAD and (mine or owner in OWNERS) and (callee not in QUALIFIED or owner in QUALIFIED[callee] or (owner is None and os.path.basename(path) in ("merge.py", "autorelease.py"))):
                            found.append((callee, scope[-1] if scope else "", "%s:%d" % (os.path.relpath(path, root), node.lineno)))
                    for child in ast.iter_child_nodes(node):
                        visit(child)
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        scope.pop()

                visit(tree)
    return found


def live(root):
    return [c for c in callers(root) if (c[0], c[1]) not in CHAIN]


root = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..", ".."))
now = live(root)
check(not now, "no merge-time release function has a live caller: %s" % (now or "none"))
with tempfile.TemporaryDirectory() as tmp:  # negative control: a scratch copy where main() calls advance again
    src = os.path.join(root, "skills", "workflow-release", "scripts")
    dst = os.path.join(tmp, "skills", "workflow-release", "scripts")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
    with open(os.path.join(dst, "merge.py"), "a", encoding="utf-8") as handle:
        handle.write("\n\ndef revived(state):\n    return advance(state)\n")
    broke = live(tmp)
    check(any(c[0] == "advance" and c[1] == "revived" for c in broke), "negative control: a new call to advance is found: %s" % broke[:2])
print("ALL PASS" if not bad else "%d FAILED" % bad)
sys.exit(1 if bad else 0)
