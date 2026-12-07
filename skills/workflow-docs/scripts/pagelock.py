#!/usr/bin/env python3
"""RED-BRANCH STUB (v120-goal-records): no page lock at all, the slip. It carries none of the fix's behaviour, so the new toy fails on its claims,
not on a missing module. It lives only on the -red-2 branch."""
import contextlib
import os

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
LIMIT = 900


def lock_path(path):
    return path + ".writer", os.path.basename(path)


@contextlib.contextmanager
def held(path):
    yield
