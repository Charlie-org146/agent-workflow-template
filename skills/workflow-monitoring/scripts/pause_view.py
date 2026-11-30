#!/usr/bin/env python3
"""The derived view of a paused goal (v110-gate-hygiene, done line 4, option B): a goal the operation holds reads "paused since <time>".
The run file's status is NOT changed at the pause: no status value is safe for every reader today (waiting shows as "Your move"), so a later
goal owns "a paused status value every reader handles". Readers call paused(state) or line(state); nothing here writes."""


def paused(state):
    """True when the operation holds the goal (hold_at or held_at stamped, by sessions.py report --hold) and it has not failed or stopped (a done goal whose pull request waits for the go is held too)."""
    return bool(state.get("hold_at") or state.get("held_at")) and state.get("status") not in ("failed", "stopped")


def line(state):
    """"PAUSED <slug> since <time>", or "" when the goal is not paused."""
    return ("PAUSED %s since %s" % (state.get("slug", "?"), state.get("hold_at") or state.get("held_at"))) if paused(state) else ""


if __name__ == "__main__":
    print(__doc__)
