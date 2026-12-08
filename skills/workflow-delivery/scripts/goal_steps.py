"""the record and pr commands"""
import hashlib
import json
import os
import re
import subprocess
import sys

import cover
import decisions
import reads
import safety_scan
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")


def git_rc(argv):
    """(returncode, stdout) of one git call, for reads.py."""
    done = _s.run(argv)
    return done.returncode, done.stdout


def git_bytes(argv):
    """(returncode, stdout bytes) of one git call: the diff count reads bytes, never text (no locale codec, no CRLF translation)."""
    done = subprocess.run(argv, cwd=_s.root(), capture_output=True)
    return done.returncode, done.stdout


IDEA_STEP = re.compile(r"^\W*STEP:\s*(done|skipped|pending|failed)\b", re.M | re.I)  # cmd_record's own STEP match
IDEA_BAD = ("@", "://", "<!--", "`", "](", "www.", "mailto:")  # a public goal-issue comment must not ping, link or forge a marker
IDEA_PER_REPLY, IDEA_PER_GOAL, IDEA_NOTE = 3, 12, "not done in this goal; kept for a later one"


def idea_lines(text):
    """The IDEA lines of one review reply: column 0, outside fenced blocks, before the last STEP line, whitespace-normalised, 300 characters."""
    stops = [m.start() for m in IDEA_STEP.finditer(text)]
    out, fence = [], ""
    for line in (text[:stops[-1]] if stops else text).split("\n"):
        run = re.match(r"^(`{3,}|~{3,})", line)
        if fence:
            if run and run.group(1)[0] == fence[0] and len(run.group(1)) >= len(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        if run:
            fence = run.group(1)
            continue
        hit = re.match(r"^IDEA:[ \t]*(\S.*)$", line)
        idea = " ".join(hit.group(1).split())[:300] if hit else ""
        idea and idea != "<text>" and out.append(idea)
    return out


def idea_keys(runs, slug):
    """The idea keys already in this goal's decision ledger. Raises when the ledger can't be read."""
    return {e["key"][7:] for e in decisions.entries(runs, slug) if e.get("kind") == "decision" and str(e.get("key", "")).startswith("choice:idea-")}


def record_ideas(state, slug, text):
    """A review reply's IDEA lines, each written once to the goal's own decision ledger (decisions.add), never as code.
    Local only: no dlf.file_line, no gh call, nothing posted. A goal with no ledger (not one-review) keeps no idea.
    Never raises, never saves; a skipped idea is logged by reason and hash only."""
    log = state.setdefault("log", [])

    def skip(why, idea=""):
        line = ("idea not filed: %s %s" % (why, hashlib.sha256(idea.encode("utf-8")).hexdigest()[:16] if idea else "")).strip()
        log.append(line)
        print(line)

    try:
        every, top, runs = idea_lines(text), _s.root(), _s.state_dir()
        if not every:
            return
        if not state.get("one_review"):
            return skip("no decision ledger (not a one-review goal)")
        try:
            have = idea_keys(runs, slug)
        except (SystemExit, Exception):
            return skip("count unreadable")
        for extra in every[IDEA_PER_REPLY:]:
            skip("more than %d in one reply" % IDEA_PER_REPLY, extra)
        for idea in every[:IDEA_PER_REPLY]:
            key = "idea-" + hashlib.sha256(idea.encode("utf-8")).hexdigest()[:16]
            try:
                if key in have:
                    continue  # filed already: no slot, no second entry
                if any(bad in idea for bad in IDEA_BAD) or re.search(r"#\d", idea):
                    skip("link, mention or marker text", idea)
                elif safety_scan.item_classes(idea):
                    skip("names a safety class", idea)
                elif len(have) >= IDEA_PER_GOAL:
                    skip("the goal already has %d" % IDEA_PER_GOAL, idea)
                else:
                    shown = idea if _s.dlf.safe(top, idea) == idea else "text withheld"  # a private name never reaches the ledger
                    decisions.add(runs, slug, "decision", key="choice:" + key, stop="choice", question=shown, taken=IDEA_NOTE, safety=[], inside=[], files=[])
                    have.add(key)
            except (SystemExit, Exception):
                skip("refused or failed", idea)
    except (SystemExit, Exception):
        skip("refused or failed")


def cmd_record(args):
    slug, step = args.slug, args.step
    state = _s.held(slug)
    _s.fit.start_review().gate(state, _s.root(), step)
    _s.guards.waiting_gate(_s.ME, state)
    _s.add_tokens(state, step, args.tokens, True)
    ran = os.path.join(_s.state_dir(), "%s.%s.ran" % (slug, step))
    if args.in_session:
        args.file = _s.role.session_reply(state, slug, step, args.file, _s.state_dir(), _s.FLOW)
    lane = cover.need(_s.role.need_lane, _s.role.over_caps, _s.state_dir(), slug, args.file, step) if step in ("qa", "ship") else None
    if lane:
        _s.guards.refuse_no_try(state, *lane, _s.save)
    if step in ("qa", "ship"):  # done line 3: the record names the route that was used and why
        data = cover.load(_s.state_dir(), slug)
        route = (data.get("claim") or {}).get("route") or (data.get("route") or {}).get(step) or ""
        if route:
            print(route)
            state.setdefault("log", []).append("%s %s %s" % (_s.now(), step, route))
    reply = os.path.realpath(args.file)
    if reply != os.path.realpath(os.path.join(_s.state_dir(), "%s.%s.txt" % (slug, step))) or not os.path.exists(ran):
        _s.guards.refuse_no_try(state, "%s wasn't run by flow.py" % step, "run flow.py %s %s until it prints NEXT" % (
            slug, step), _s.guards.NOT_RUN_BY_FLOW, _s.save)
    text = _s.read(reply)
    found = re.findall(r"^\W*STEP:\s*(done|skipped|pending|failed)\b[ :.-]*(.*)$", text, re.M | re.I)
    result, why = (found[-1][0].lower(), found[-1][1].strip()) if found else ("", "")
    why = why if why or step not in ("qa", "ship") else _s.role.lane_note(_s.state_dir(), slug, step)
    pending = _s.guards.pending_items(text)
    if result in ("done", "skipped") and (bad := reads.bad_read(git_rc, text, step, state.get("reads_from"))):
        _s.guards.refuse_no_try(state, bad, "end the reply with READ: <git rev-parse HEAD> full, then record again", "READ_LINE", _s.save)
    if result in ("done", "skipped") and state.get("checks_from") and (bad := reads.count_gap(git_bytes, text, _s.base_ref(state), _s.git("rev-parse", "HEAD"))):
        _s.guards.refuse_no_try(state, bad, "end each READ line with `READ-COUNT: <n> of <m>`, m from the pinned diff command, then record again", "READ_COUNT_MISMATCH", _s.save)
    session = args.in_session or state.get("worker") == "session"
    if not result and not pending and session:
        _s.guards.refuse_no_try(state, "the %s reply has no STEP line" % step, "end the reply with the DEPTH line and a "
                             "STEP: done|skipped|pending|failed line, then record again", _s.guards.NO_STEP_LINE, _s.save)
    stamp, cfg = "", _s.config()
    wait = pending or result == "pending"
    auto, ok = wait and (_s.dlf.autoapprove(_s.ME, state, pending, step, cfg, result, why)), result in ("done", "skipped")
    if ok or auto:
        stamp, refusal, ask, skipped = _s.guards.check_record(state, step, text, cfg, result)
        for line in skipped:
            state.setdefault("log", []).append("%s rule %s" % (_s.now(), line))
        if ask:
            _s.guards.hold(state, ask[:600])
            _s.save(state, "%s waits for the owner (no try used): %s" % (step, ask[:200]))
            print("WAITING %s (no try used): %s" % (slug, ask))
            return 0
        if refusal:
            _s.guards.refuse_no_try(state, refusal[0], refusal[1], refusal[2], _s.save)
    os.remove(ran)
    if step == "review":
        record_ideas(state, slug, text)
    if ok or wait:
        _s.guards.clear_refusals(state)
    if ok or auto:
        _s.fit.keep(_s.ME, state, step, text)
    if auto:
        took = _s.dlf.safe(_s.root(), "; ".join(pending) or why or "the step's pending gate")
        state["flow"][step] = "done: auto-approved: " + took[:200] + stamp
        state["step"] = _s.role.after(step)
        state["note"] = {"text": "auto-approved at %s: %s" % (step, took[:240]), "at": _s.now()}
        _s.guards.advance(_s.ME, state)
        _s.save(state, "%s auto-approved: %s" % (step, took[:300]))
        print("AUTO-APPROVED %s %s: %s" % (slug, step, took))
        print(_s.nxt(args, state))
        return 0
    if wait:
        state["flow"][step] = "pending"
        ask = _s.dlf.held_ask(_s.root(), step, pending, why)
        _s.guards.hold(state, ask[:600])
        _s.save(state, "%s pending: %s" % (step, ask[:200]))
        print("WAITING %s: %s" % (slug, ask))
        return 0
    if ok:
        state["flow"][step] = result + (" in session" if args.in_session else "") + (": " + why[:120] if why else "") + stamp
        state["step"] = _s.role.after(step)
        _s.guards.advance(_s.ME, state)
        _s.save(state, "%s %s" % (step, state["flow"][step]))
        print("RECORDED %s %s" % (step, state["flow"][step]))
        tool = os.path.join(_s.SKILLS, "workflow-health", "scripts", "milestone.py")
        if step == "ship" and re.search(r"^\W*FILE\s", text, re.M | re.I) and os.path.exists(tool):
            print(_s.run([sys.executable, tool, "leftovers", reply, "--goal", slug, "--live"]).stdout.strip())
        print(_s.nxt(args, state))
        return 0
    _s.failed_try(state, "%s %s" % (step, "failed: " + why[:200] if result else "gave no STEP line"), step,
               "fix the cause, then run flow.py %s %s again" % (slug, step))
    return 1


def uncommitted(state, slug, ref="HEAD", rerun=False, error="", was=None):
    """TOUCHES_UNCOMMITTED (no try used) unless the goal file at ref carries every recorded touch; nothing recorded passes."""
    touches = _s.guards.touches_of(_s.state_dir(), state)
    if not touches:
        return
    path = ".loop/goals/%s.md" % slug
    code, data = git_bytes(["git", "show", "%s:%s" % (ref, path)])
    found = None if code else re.search(r"^- Touches:(.*)$", data.decode("utf-8", "replace"), re.M)
    carried = {item.strip() for item in found.group(1).split(",")} if found else set()
    missing = [item for item in touches if item not in carried]
    if not missing:
        return
    line = "- Touches: " + ", ".join(touches)
    hand = ("put the line `%s` in %s, changing nothing else, then run `git add %s` and `git commit -m \"Goal: %s touches\" -- %s`, "
            "leaving other edits out, then goal.py pr %s" % (line, path, path, slug, path, slug))
    if error:
        print(error, file=sys.stderr)  # the terminal only: never in the saved text
        hand = "clear the error shown first (this commit runs the same hook; never bypass it), then " + hand
    if code:  # no goal file at ref
        if not os.path.exists(_s.goal_file(slug)):
            hand = "restore it with `git checkout <commit> -- %s`, <commit> from `git log -1 --diff-filter=AMR --format=%%H -- %s`, then %s" % (path, path, hand)
        hand += "; run the review again if pr says REVIEW_STALE (a restored file leaves it stale)"
    fix = "run goal.py pr %s again; it writes and commits `%s`" % (slug, line) if rerun and found else hand
    if was:
        print("The stop held back: %s. Its fix: %s" % was)
    _s.queue("free", slug)
    why = "%s at %s does not carry the recorded touches: %s" % (path, ref, _s.dlf.safe(_s.root(), ", ".join(missing)))
    _s.guards.refuse_no_try(state, why, fix, "TOUCHES_UNCOMMITTED", _s.save)


def checked_held(slug):
    """held, with the touches check first where held would stop: no working goal file, or changed done lines (their finding is pushed)."""
    if os.path.exists(_s.state_path(slug)):
        state = _s.load(slug)
        if not os.path.exists(_s.goal_file(slug)) or _s.done_sha(_s.done_lines(slug)) != state.get("done_sha"):
            uncommitted(state, slug)
    return _s.held(slug)


def last_try(state, cfg):
    return state.get("tries", 0) + 1 >= int(cfg.get("max_tries") or _s.MAX_TRIES)


def moved_stops(state, cfg):
    """queue("moved") ends in a finding push only on the last try, past max_moved, or with no pool (failed_try follows it)."""
    return last_try(state, cfg) and (not _s.pods or state.get("moved", 0) + 1 > int(cfg.get("max_moved") or 5))


def lane_failed(state, slug, cfg, head, line, ids):
    """pr_fail, with the touches check first when it would stop the goal: no off-platform wait, no free rerun, the last try."""
    why = "regression lane failed: " + (", ".join(ids) or (line.splitlines() or [""])[-1][:200])
    free = re.match(r"regression lane failed: (?:(MEMORY_WAIT|LANE_ENV)|LANE_DIED):", why)
    spare = free and state.get("env" if free[1] else "free", 0) < (10 if free[1] else 3)
    if not spare and not _s.fit.off_reply(line) and last_try(state, cfg):
        uncommitted(state, slug, was=(why, "fix the failing rows, commit, then run pr again"))
    return _s.fit.pr_fail(_s.ME, state, head, line, ids)


def cmd_pr(args):
    slug, cfg = args.slug, _s.config()
    state, base = checked_held(slug), cfg["base"]
    _s.fit.budget_stop(slug, state, _s.state_dir(), cfg, save=_s.save)
    _s.guards.waiting_gate(_s.ME, state)
    left = [step for step in _s.FLOW if not str(state.get("flow", {}).get(step, "")).startswith(("done", "skipped"))]
    if left:
        _s.no("the flow hasn't finished: %s. Fix: run flow.py %s %s." % (", ".join(left), slug, left[0]))
    waited = "waiting: pr queue" in (state.get("log") or [""])[-1]
    _s.queue("preflight", _s.ME, state)
    _s.pods and _s.pods.pr_queue("join", _s.ME, state)
    if ahead := _s.queue("turn", slug):
        waited or _s.save(state, "waiting: pr queue, behind " + ahead)
        print("WAITING pr queue: %s first; run pr again" % ahead)
        return 0
    waited and _s.save(state, "pr queue: its turn")
    _s.queue("hold", slug)
    what, detail = _s.role.sync(base)
    if what == "merged":
        state = checked_held(slug)
    round_stop(_s.ME, state, what)
    if what == "conflict":
        why, fix = "merging %s conflicts in: %s" % (base, detail), "merge %s, resolve the conflicts, commit, then pr" % base
        if moved_stops(state, cfg):
            uncommitted(state, slug, was=(why, fix))
        return _s.queue("moved", _s.ME, state, why, fix) or _s.failed_try(state, why, "build", fix) or 1
    if what == "dirty":
        _s.no("the merge was refused: %s. Fix: commit or remove them, then run pr." % detail)
    if what == "merged":
        print("MERGED %s into the branch" % detail)
    _s.guards.sync_touches(_s.goal_file(slug), _s.guards.touches_of(_s.state_dir(), state))
    if _s.git("status", "--porcelain", "--", _s.goal_file(slug)):
        argv = ["git", "commit", "-m", "Goal: %s touches" % slug, "--", _s.goal_file(slug)]
        done = _s.run(argv)
        if done.returncode:
            uncommitted(state, slug, error=done.stderr.strip())
            _s.no("%s: %s" % (" ".join(argv), done.stderr.strip()))
    uncommitted(state, slug, rerun=True)
    head = _s.git("rev-parse", "HEAD")
    owed = _s.fit.owed(_s.root(), _s.read(_s.goal_file(slug)))
    if owed:
        _s.no("no passing defect test, seen failing, for %s. Fix: regression.py add --category defect --link ..., then red." % ", ".join(owed))
    gap = reads.review_gap(git_rc, state, "origin/" + base, "HEAD", cfg)  # before the bump and regen commits
    gap and _s.no(gap)
    _s.role.requirement_gate(_s.ME, slug)
    if _s.git("status", "--porcelain", "--", "."):
        print("NOTE: uncommitted files stay out")
    head = _s.role.bump_version(_s.ME, state, head)
    uncommitted(state, slug, rerun=True)  # regen can push through wiki.py prepare --commit
    head = _s.fit.regen(_s.ME, slug)
    gate, line, ids = cover.lane(_s.role.lane, _s.state_dir(), slug, "pr", _s.role.flow_spec(), cfg)
    print(line)
    if gate == "running":
        return 0
    if gate == "fail":
        if _s.queue("ahead", base):
            why = "lane failed while %s moved" % base
            if moved_stops(state, cfg):
                uncommitted(state, slug, was=(why, "run pr"))
            return _s.queue("moved", _s.ME, state, why, "run pr")
        return lane_failed(state, slug, cfg, head, line, ids)
    tested = _s.git("rev-parse", "HEAD")
    _s.role.record(state, base)
    late_check(state, slug, tested)
    if cover.late(_s.state_dir(), slug, cfg):
        cover.save(_s.state_dir(), slug, dict(cover.load(_s.state_dir(), slug), late=True))  # checked at every record until one is clean
        gate, line, ids = cover.lane(_s.role.lane, _s.state_dir(), slug, "pr", _s.role.flow_spec(), cfg)
        print(line)
        if gate == "running":
            return 0
        if gate == "fail":
            return lane_failed(state, slug, cfg, head, line, ids)
        tested = _s.git("rev-parse", "HEAD")
        _s.role.record(state, base)
        late_check(state, slug, tested)
    state["pr_lane"] = cover.pr_part(_s.state_dir(), slug, state["pr_lane"])
    known = _s.run(["gh", "pr", "view", state["branch"], "--json", "url,state"])
    info = json.loads(known.stdout) if not known.returncode else {}
    body = _s.fit.pr_text(_s.ME, state)
    if left := _s.fit.monitor("pool").pr_closing(_s.root(), body):
        _s.no("the PR leaves %s open. Fix: add Fixes %s to the goal file, not its done lines." % (", ".join(left), left[0]))
    uncommitted(state, slug, state["branch"], rerun=True)
    state["step"] = "pr"
    _s.save(state, "pr")
    url = _s.fit.pr_open(_s.ME, state, base, info, body)
    cover.refresh(_s, state, info, body)
    state.update(pr=url, statuses="ok" if _s.private.pr_result(_s.root(), base, _s.git("rev-parse", "HEAD"), state["branch"], True) else "failed")
    state.update(step="release", status="done")
    _s.save(state, "pull request " + url)
    print("PR " + url)
    print("NEXT: " + ("workflow-release merges it: merge.py %s" % slug if cfg.get("auto_merge") is True and state.get("release") != "ask"
                      else "workflow-release asks cut or leave. The loop never merges."))
    if state.get("one_review"):
        note = _s.fit.outcomes().hand_note(cfg, state)
        note and print(note)
    if state["statuses"] == "failed":
        print("NEXT: no merge until the status posts: private.py statuses --head %s --ok" % head)
    return 5 * (state["statuses"] == "failed")


def late_inputs(root, tested):
    """Late loss (plan): the second bookkeeping commit may touch only the regression tool's no-effect and bookkeeping files (read by a child: no cross-skill import)."""
    rc, keep = cover.sh([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import lanes; print(chr(10).join(lanes.BOOKKEEPING + lanes.NO_EFFECT))",
                         cover.REG], root)
    got, out = cover.sh(["git", "diff", "--name-only", tested, "HEAD"], root)
    if rc or got or not keep:
        return ["(the diff or the no-effect list is unread)"]
    return [n for n in out.split() if not n.startswith(tuple(keep.split("\n")))]


def late_check(state, slug, tested):
    """After a late cover loss (marked in the cover file), a bookkeeping commit may change no tested input; a clean one clears the mark."""
    data = cover.load(_s.state_dir(), slug)
    if not data.get("late"):
        return
    if left := late_inputs(_s.root(), tested):
        _s.guards.refuse_no_try(state, "the bookkeeping commit after the late cover loss changes tested inputs: %s" % ", ".join(left[:5]),
                                "goal.py pr %s runs the whole lane on the new head" % slug, "LATE_INPUTS", _s.save)
    data.pop("late")
    cover.save(_s.state_dir(), slug, data)


def round_stop(g, state, what):
    return _s.dlf.round_stop(g, state, what)


import goal as _s  # noqa: E402
