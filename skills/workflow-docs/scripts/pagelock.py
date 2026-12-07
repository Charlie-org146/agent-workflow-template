#!/usr/bin/env python3
"""One writer per page (DOC-2.2): `held(path)` takes a lock file for the page before a write and gives it back on every exit path.

A second writer is refused with the holder's role, pid and time. The same process may nest (a page writer that calls another page writer).
A lock older than LIMIT seconds is named in the refusal and never taken over silently: the refusal says which file to remove. The lock is a file
made with O_EXCL under the git common dir (beside the page when it is not in a repository), keyed by the page's repo-relative path, so every
worktree of one repo means the same page. Standard library only."""
import contextlib
import hashlib
import os
import subprocess
import time

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
LIMIT = 900
HELD = {}


def lock_path(path):
    full = os.path.realpath(path)
    here = os.path.dirname(full)
    top = subprocess.run(["git", "-C", here, "rev-parse", "--show-toplevel", "--git-common-dir"], capture_output=True, text=True)
    lines = top.stdout.splitlines() if top.returncode == 0 else []
    if len(lines) == 2:
        root, common = os.path.realpath(lines[0]), lines[1]
        common = common if os.path.isabs(common) else os.path.join(here, common)
        key = os.path.relpath(full, root).replace(os.sep, "/").lower()
        folder = os.path.join(os.path.realpath(common), "loop", "pagelocks")
        os.makedirs(folder, exist_ok=True)
        return os.path.join(folder, hashlib.sha256(key.encode()).hexdigest()[:24] + ".lock"), key
    return full + ".writer", os.path.basename(full)


def holder():
    return "%s pid %d at %d" % (os.environ.get("LOOP_ROLE") or "writer", os.getpid(), int(time.time()))


@contextlib.contextmanager
def held(path):
    lock, key = lock_path(path)
    if HELD.get(lock):
        HELD[lock] += 1
        try:
            yield
        finally:
            HELD[lock] -= 1
        return
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError as error:  # FileExistsError: another writer; any other error (a Windows delete in flight) is read the same way
        who, age = "an unnamed writer" if isinstance(error, FileExistsError) else "a writer or a lock that cannot be read (%s)" % type(error).__name__, 0
        try:
            who = open(lock, encoding="utf-8").read().strip() or who
            age = int(time.time() - os.path.getmtime(lock))
        except OSError:
            pass
        old = " (stale: older than %d s; if no writer runs, remove %s)" % (LIMIT, lock) if age > LIMIT else " (lock file %s)" % lock
        raise SystemExit("REFUSED: page %s has another writer: %s%s. Fix: wait for it to finish, then run this again (PAGE_WRITER)" % (key, who, old))
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(holder())
    HELD[lock] = 1
    try:
        yield
    finally:
        HELD.pop(lock, None)
        try:
            os.remove(lock)
        except OSError:
            pass
