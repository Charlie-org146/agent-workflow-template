#!/usr/bin/env python3
"""RED-BRANCH STUB (v120-goal-records): every function is the slip, a no-op. It carries none of the fix's behaviour, so the new toy fails on its claims,
not on a missing module. It lives only on the -red branch."""
import os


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
