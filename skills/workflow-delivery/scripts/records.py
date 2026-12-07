#!/usr/bin/env python3
"""RED-BRANCH STUB (v120-goal-records): every function is the slip, a no-op. It carries none of the fix's behaviour, so the new toy fails on its claims,
not on a missing module. It lives only on the -red-2 branch."""
import os

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")


def show(top, rel):
    return None


def done_numbers(top, slug):
    return []


def carries(plan, number):
    return False


def plan_record(top, slug):
    return None


def review_ok(top, slug):
    return False


def review_record(top, slug):
    return None


def rotate(reply, step, top, slug, on):
    os.replace(reply, reply + ".last")


def pr_lines(top, slug):
    return ""


def gate(state, step, result):
    return None


def eta_edited(seen):
    return None


def eta_drift(run):
    return None
