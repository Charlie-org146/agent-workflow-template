"""This machine's structured SNAPSHOT and the check-in's Machine lines drawn from every machine's (machine-coordination), moved whole
out of machines.py for room; machines.py imports both names back, so every caller and every patch of a machines.py name works as before."""
import datetime
import os
import time


def fields(root, run, cfg, at):
    """What another machine's hourly email judges this goal by (G2): its worker, ETA in active minutes (eta_extend included), its
    hold_at and held_at, the time of its last word and the active minutes it spent. A snapshot without them is read as unreadable."""
    import auto
    import board_status as bs
    import live_board as lb
    import machines as m
    seen, last = auto.eta_seen(root, run), m.graph.last_spoke(run)
    return {"worker": lb.worker_of(run), "eta": auto.eta_minutes(seen), "hold_at": run.get("hold_at") or "", "held_at": run.get("held_at") or "",
            "last": m.graph.iso(last) if last else "", "spent": bs.active_minutes(seen, at, cfg)}


def snapshot(root=None, cfg=None):
    """This machine's SNAPSHOT: its Machine line and its goals, as data."""
    import board_status
    import machines as m
    root = root or m.sh("rev-parse", "--show-toplevel") or os.getcwd()
    cfg = cfg if cfg is not None else m.read_json(os.path.join(root, ".loop", "config.json"))
    folder = os.path.join(os.path.abspath(m.sh("rev-parse", "--git-common-dir", cwd=root) or ".git"), "loop", "runs")
    runs = []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        run = m.read_json(os.path.join(folder, name)) if name.endswith(".json") else {}
        if run.get("slug") and not m.graph.foreign(run):
            runs.append(run)
    at = datetime.datetime.now(datetime.timezone.utc)
    goals = [dict({"slug": run["slug"], "status": run.get("status"), "step": run.get("step"), "moved_to": run.get("moved_to", "")}, **fields(root, run, cfg, at))
             for run in m.graph.with_held(runs, os.path.dirname(folder))]
    import console_rules
    on = console_rules.active(root, cfg or {})
    return {"machine": m.me(), "at": time.time(), "line": board_status.machine_line(cfg), "goals": goals, "rules": console_rules.lines(root) if on else []}


def lines(root, cfg, own):
    """The check-in's Machine lines: its own, then one per peer's published SNAPSHOT."""
    import machines as m
    out = [own]
    if not m.shared(root):
        return out
    mine = m.snapshot(root, cfg)
    old = m.read_ref(m.SNAP + m.me(), root)[1]
    m.write_ref(m.SNAP + m.me(), mine, old, root)
    for ref in (m.sh("ls-remote", "origin", m.SNAP + "*", cwd=root) or "").splitlines():
        name = ref.split()[-1][len(m.SNAP):]
        peer = m.read_ref(m.SNAP + name, root)[0] if name != m.me() else None
        if peer:
            live = [g["slug"] for g in peer.get("goals", []) if g.get("status") in ("running", "waiting", "failed", "stopped", "queued")]
            when = time.strftime("%H:%M", time.localtime(float(peer.get("at") or 0)))
            out.append("Machine %s (%s): %s; %d goal%s%s" % (name, when, str(peer.get("line", "")).replace("Machine: ", "", 1),
                                                           len(live), "" if len(live) == 1 else "s", ": " + ", ".join(live) if live else ""))
            rules = peer.get("rules")
            out += ["Machine: %s rules %s" % (name, "".join(c if c.isprintable() else " " for c in str(rule))[:200]) for rule in (rules[:6] if isinstance(rules, list) else [])]
    return out
