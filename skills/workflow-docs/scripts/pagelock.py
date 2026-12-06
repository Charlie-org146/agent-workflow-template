#!/usr/bin/env python3
"""RED-BRANCH STUB (v120-goal-records): no page lock at all, the slip. It carries none of the fix's behaviour, so the new toy fails on its claims,
not on a missing module. It lives only on the -red branch."""
import contextlib
import os

LIMIT = 900


def lock_path(path):
    return path + ".writer", os.path.basename(path)


@contextlib.contextmanager
def held(path):
    yield
