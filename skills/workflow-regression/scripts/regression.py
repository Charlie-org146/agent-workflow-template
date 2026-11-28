#!/usr/bin/env python3
"""Keep a repo's regression tests visible and enforced.

usage: regression.py <command> [options]

  add ID --level L --command C [--goal SLUG:N] [--describe TEXT] [--category C --link L]
      add or replace a row. L is land, nightly, draft or covered; TEXT says what it checks;
      C is criterion (default), workflow (a flow run on a toy repo) or defect (L is the issue URL or finding:SLUG)
  sync [--write]                list done lines and criteria with no row, rows with no description or never seen red; --write drafts
  criteria                      run each criterion's row; print an UNMET line for each missing, draft or failing
  red ID --break CMD            copy HEAD, break it with CMD, and record that the test fails there
  red ID --owed --runner R [--live]
      machine R owes the proof: a to-do issue on its milestone; the goal goes on
  red ID --off-platform --runner R --commit SHA
      a row this platform skips (exit 77) was seen failing on runner R at SHA: record it (runs.py)
  run [land|nightly|ID] [--timeout S] [--live] [--reuse [--tier goal]] [--kind requirement|workflow|defect]
      run rows (of one kind), keep one issue per failing row; --tier goal plans a goal lane (--tree: its
      whole-tree rows only); a plain run nightly records its time (SUITE_TIME)
  workflow [--visibility V]
      a public repo: write regression.yml (schedule in regression_cron) and regression-pr.yml (the rows a change
      reaches: 8 shards by recorded time, a tree job); a private repo: nothing (runs on the Mac)
  reads ROW                     suggest a # reads: header for ROW's script
  level, levels, relevel        row levels (L0-L2) and risk tags (levels_cli.py; <command> -h)

Rows: .loop/regression.tsv (id, level, command, goal, seen_red, description, category, link). Each run records status, date and run in
.loop/regression-runs.tsv (runs.py). Known failures: .loop/regression-known.tsv (id, reason); they never
block, a row never seen failing does. Issues dry-run unless --live; a token in the environment writes nothing. Only git, gh and your tests run.
"""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import actions, completion, lanes, lanes_cli, level_words, runs, slots, tiers  # noqa: E401,E402
import levels_cli, levels_gate, levels_read, levels_write  # noqa: E401,E402
from completion import split  # noqa: E402,F401
from runs import chosen, clean, criteria_ids, criterion_rows, done_lines, lines_of, today  # noqa: E402,F401
from lanes import merged  # noqa: E402,F401

# A prompt from git or gh must fail, not block.
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
if not sys.stdin or not sys.stdin.isatty():
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)

LEVELS = ("land", "nightly", "draft", "covered")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,60}$")
FIELDS = ("id", "level", "command", "goal", "seen_red", "description", "category", "link")
SEEN = re.compile(r"\d{4}-\d{2}-\d{2}$")
HEADER = "# " + "\t".join(FIELDS) + "\n"
CRON = "17 */4 * * *"
def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def git(*args, cwd=None):
    done = run(["git"] + list(args), cwd=cwd)
    if done.returncode:
        sys.exit("REFUSED: git %s: %s" % (" ".join(args), done.stderr.strip()[:300]))
    return done.stdout.strip()


def top():
    return git("rev-parse", "--show-toplevel")


def path_of(root, name):
    return os.path.join(root, ".loop", name)


def cells_of(root, name):
    try:
        with open(path_of(root, name)) as handle:
            return [line.rstrip("\n").split("\t") + [""] * 8 for line in handle if line.strip() and line[0] != "#"]
    except OSError:
        return []


def read_rows(root):
    rows = {cells[0]: dict(zip(FIELDS, cells)) for cells in cells_of(root, "regression.tsv")}
    for row in rows.values():
        row["category"] = row["category"] or "criterion"
    return rows


def edit_rows(root, change, options=None):
    """Re-read the rows, apply this change and write under the table's lock; the levels record moves with them."""
    levels_write.edit(root, read_rows, change, lambda rows: (
        HEADER, ["\t".join(r[n] for n in FIELDS) for r in rows.values()]), options)


def new(**kw):
    return {name: kw.get(name, "") for name in FIELDS}


def draft(key, goal):
    return new(id=key, level="draft", command="echo write a test", goal=goal)


def known(root):
    return {cells[0]: cells[1] for cells in cells_of(root, "regression-known.tsv")}


def cmd_add(args):
    if not ID.match(args.id):
        sys.exit("REFUSED: bad id. Fix: letters, digits, dots, dashes.")
    root = top()
    level_words.need_stage(root, args)
    if args.category == "defect" and not args.link:
        sys.exit("REFUSED: a defect row links to its issue or finding. Fix: add --link URL or finding:SLUG.")

    def change(rows):
        old = rows.get(args.id, {})
        rows[args.id] = new(id=args.id, level=args.level, command=clean(args.command), goal=clean(args.goal),
            category=args.category, link=clean(args.link),
            seen_red=old.get("seen_red", "") if old.get("command") == args.command else "",
            description=clean(args.describe if args.describe is not None else old.get("description", "")))
    edit_rows(root, change, levels_read.add_options(root, args))
    print("ROW %s %s: %s" % (args.id, args.level, args.command))
    return 0


def active(root, slug):
    """A goal still being built: its run record is not done, failed, retired or stopped."""
    common = os.path.join(root, git("rev-parse", "--git-common-dir", cwd=root) or ".git")
    try:
        with open(os.path.join(common, "loop", "runs", slug + ".json")) as handle:
            return json.load(handle).get("status") not in ("done", "failed", "retired", "stopped")
    except (OSError, ValueError, AttributeError):
        return False


def gaps(root):
    rows = read_rows(root)
    covered = {row["goal"] for row in rows.values() if row["goal"]}
    out = []
    for path in sorted(glob.glob(path_of(root, "goals/*.md"))):
        slug = os.path.basename(path)[:-3]
        if not active(root, slug):
            continue
        for number, line in done_lines(path):
            if "%s:%s" % (slug, number) not in covered:
                out.append((slug, number, line))
    return out


def cmd_sync(args):
    root = top()
    levels_gate.check_read(root)
    rows, drafted = read_rows(root), {}
    missing = gaps(root)
    for key in criteria_ids(root):
        found = criterion_rows(rows, key)
        if found and not any(row["level"] in ("land", "nightly") for row in found):
            missing.append((key, "", "criterion has no row the workflow runs (land or nightly)"))
        if not found:
            missing.append((key, "", "criterion has no regression row"))
            if args.write:
                rows[key] = drafted[key] = draft(key, key)
    for slug, number, line in missing:
        if not number:
            print("GAP %s %s" % (slug, line))
            continue
        print("GAP %s:%s %s" % (slug, number, line[:100]))
        if args.write:
            key = "%s-%s" % (slug, number)
            rows[key] = drafted[key] = draft(key, "%s:%s" % (slug, number))
    if drafted:
        edit_rows(root, lambda current: [current.setdefault(k, v) for k, v in drafted.items()])
    drafts = [row["id"] for row in rows.values() if row["level"] == "draft"]
    for key in drafts:
        print(level_words.draft_line(key))
    never = runs.unproven(root, [row for row in rows.values() if row["level"] in ("land", "nightly")], SEEN)
    for key in never:
        print("UNPROVEN %s: never seen failing. Run red." % key)
    bare = [row["id"] for row in rows.values() if row["level"] != "covered" and not row["description"]]
    for key in bare:
        print("NODESC %s: no description. Fix: add --describe." % key)
    odd = [row["id"] for row in rows.values() if row["category"] not in tiers.KINDS.values()
           or (row["category"] == "defect" and not row["link"])]
    for key in odd:
        print("NOCATEGORY %s: a category of criterion, workflow or defect, and a link for a defect. Fix: add --category, --link." % key)
    if missing or drafts or never or bare or odd:
        return 1
    print("SYNC OK: %d rows" % len(rows))
    return 0


def cmd_criteria(_args):
    root = top()
    levels_gate.check_read(root)
    rows = read_rows(root)
    unmet = []
    for key in criteria_ids(root):
        found = criterion_rows(rows, key)
        if not found:
            unmet.append("%s (no regression row)" % key)
        passes = lambda r: subprocess.run(["sh", "-c", r["command"]], cwd=root, capture_output=True, env=actions.row_env()).returncode in (0, runs.SKIP_CODE)
        for row in found:
            why = level_words.cover_unmet(root, row, rows, passes) if row["level"] == "covered" else ""
            if row["level"] == "draft" or why or (row["level"] != "covered" and not passes(row)):
                unmet.append("%s (row %s is a draft or failing%s)" % (key, row["id"], ": " + why if why else ""))
    print("\n".join(unmet))
    return 1 if unmet else 0


def cmd_red(args):
    root = top()
    levels_gate.check_read(root)
    if args.owed:
        return runs.owed_record(root, args, today, read_rows)
    if args.off_platform:
        return runs.off_record(root, args.id, args.runner, args.commit, today, read_rows, edit_rows)
    if not args.break_it:
        sys.exit("REFUSED: red needs --break CMD (or --off-platform --runner R --commit SHA). Fix: pass one.")
    rows = read_rows(root)
    row = rows.get(args.id)
    if not row:
        sys.exit("REFUSED: no row %s. Fix: add it first." % args.id)
    temp = tempfile.mkdtemp(prefix="regression-red-")
    tree = os.path.join(temp, "tree")
    git("worktree", "add", "--detach", "--quiet", tree, "HEAD", cwd=root)
    try:
        shell = dict(shell=True, cwd=tree, capture_output=True, encoding="utf-8", errors="replace")
        broke = subprocess.run(args.break_it, **shell)
        if broke.returncode:
            sys.exit("REFUSED: the break command failed: " + broke.stderr.strip()[:300])
        done = subprocess.run(row["command"], env=actions.row_env(), timeout=args.timeout, **shell)
    finally:
        run(["git", "worktree", "remove", "--force", tree], cwd=root)
        shutil.rmtree(temp, ignore_errors=True)
    if done.returncode == runs.SKIP_CODE:
        print("REFUSED: the row exited %d (cannot run here), which is a skip, not a failure. Fix: run red where the row can run." % runs.SKIP_CODE,
              file=sys.stderr)
        return 1
    if done.returncode == 0:
        print("STILL GREEN %s: the test passed on broken code, so it proves nothing." % args.id)
        return 1
    edit_rows(root, lambda current: current[args.id].update(seen_red=today()) if args.id in current else None)
    print("SEEN RED %s on %s" % (args.id, today()))
    runs.owed_clear(root, args.id, args.live)
    return 0




def cmd_ids(args):
    """QUICK-5: the id list of a pull request's full run: every row except the .loop/regression-skips.tsv rows (the local-only ones)
    and the rows at level draft or covered (cmd_run drops those); the comma list goes to stdout, one NOT RUN or SKIPPED line per
    row left out goes to stderr."""
    root = top()
    skips = set()
    try:
        skips = {line.split("\t")[0] for line in open(os.path.join(root, ".loop", "regression-skips.tsv")) if line[:1] not in ("#", "\n")}
    except OSError:
        pass
    keep = []
    for key, row in read_rows(root).items():
        if key in skips and args.but_skips:
            print("SKIPPED (local only): %s" % key, file=sys.stderr)
        elif row["level"] in ("draft", "covered"):
            print("NOT RUN: %s level %s" % (key, row["level"]), file=sys.stderr)
        else:
            keep.append(key)
    if not keep:
        print("REFUSED: no row is left to run (every row is skipped, draft or covered). Fix: check .loop/regression.tsv and .loop/regression-skips.tsv.", file=sys.stderr)
        return 1
    print(",".join(keep))
    return 0


def cmd_run(args):
    root = top()
    levels_gate.check_read(root)
    rows = read_rows(root)
    level_words.not_run(rows)
    if not rows:
        print("NO ROWS: nothing to run" if args.reuse else "NO ROWS: run add first")
        return 0 if args.reuse else 1
    ids = [i for i in (args.ids or "").split(",") if i]
    args.ids is not None and not ids and sys.exit("REFUSED: --ids names no row. Fix: pass a comma list of row ids.")
    bad = [i for i in ids if i not in rows]
    bad and sys.exit("REFUSED: no row called %s." % ", ".join(bad))
    args.reuse = args.reuse or bool(ids)  # an ids lane (SKP-1.1) reuses and keeps the record, never writes a tracked file
    expected, picked = known(root), []
    for row in tiers.kinds([rows[i] for i in ids] if ids else chosen(rows, tiers.target(root, args)), args.kind):
        if row["level"] in ("draft", "covered"):
            row["level"] == "covered" and print("SKIP %s: covered" % row["id"])
        else:
            picked.append(row)
    head, record, unclean = git("rev-parse", "HEAD"), lanes.record_path(root), lanes.dirty(root)
    todo, reused, why = [row["id"] for row in picked], [], ""
    if args.reuse and picked and args.tier:
        todo, reused, old, why = tiers.plan(root, picked, record)
    elif args.reuse and picked:
        old, why = lanes.load(record, root)
        if old:
            todo, reused, notes, why = lanes.plan(root, picked, old, lines_of(root, "regression.tsv"),
                lines_of(root, "regression-known.tsv"))
            print("\n".join(notes)) if notes else None
        if why:
            print("FULL: " + why)
        elif not todo:
            print("REUSED %d rows from %s (%s)" % (len(reused), old["commit"][:12], old["at"]))
        else:
            ids = ", ".join(todo[:10]) + (", +%d more" % (len(todo) - 10) if len(todo) > 10 else "")
            print("AFFECTED %d of %d rows (%s): %s" % (len(todo), len(picked), ids,
                " ".join(lanes.changed(root, old["commit"]) or [])[:400]))
    i, n = map(int, os.environ.pop("LOOP_PR_SHARD", "0/1").split("/"))
    est = {key: item.get("seconds") or 0 for key, item in (old["rows"] if args.reuse and picked and old else {}).items()}
    path = os.environ.get("LOOP_ROW_TIMES", "")
    if args.tree or n > 1:
        tree = {r["id"] for r in picked if lanes.whole(root, r, {})}
        todo = [k for k in todo if (k in tree) == args.tree and (ids or k not in completion.off_pr(root))]  # an explicit id list names every row it wants (QUICK-5)
    every, seen = todo, merged(path)
    todo.sort(key=lambda k: seen.get(k, [0, ""])[1] != "CUT")  # TD497: cut last time, first now
    if n > 1:
        mine = split(todo, {k: v[0] for k, v in seen.items() if v[0] > 0}, n)
        print("SPLIT %d/%d: %d of %d rows" % (i, n, len(mine[i]), len(todo)))
        todo = [key for key in todo if key in mine[i]]
    heavy = (args.target in ("land", "nightly", "L0", "L1", "L2") or ids) and not (ids and (n > 1 or args.tree))  # a PR shard (numbered or tree) on a runner has no slot state to wait on
    if todo and heavy:
        lanes_cli.wait_memory(root)
    if todo and heavy and (why or not args.reuse or ids):
        slot = slots.acquire(root, os.environ.get("_LOOP_LANE_LABEL") or os.path.basename(root) + " by hand", head, unclean)
    else:
        slots.started()
    limit = (args.budget or runs.budget(root)) if args.reuse and args.budget >= 0 else None
    results, cut = runs.execute(root, picked, todo, est, limit, args.timeout, expected, args.reuse)
    completion.tree_timeouts(results) if args.tree else 0
    late = [r["id"] for r in results if n > 1 and r["state"] in ("FAIL", "KNOWN") and r["rc"] == 124]
    results, cut = [r for r in results if r["id"] not in late], cut + late
    if late:
        print("LEFT %d over the %d s row limit: %s" % (len(late), args.timeout, ", ".join(late)))
    if path:
        rows = merged(path, results, late, args.timeout)
        for key in every:
            row = rows.setdefault(key, [0, ""])
            row[1] = completion.state(row[1], key, cut, todo, results)
        open(path, "w").writelines("%s\t%s\t%s\n" % (k, *v) for k, v in sorted(rows.items()))
    for line in tiers.flaky_apply(record, results, head, not unclean):
        print(line)
    if not args.reuse and results:
        slots.edit(root, "regression-runs.tsv", lambda: runs.write(root, results, today(), head))
    tiers.suite_time(root, args, head, results, today())
    left = sorted(set(lanes.dirty(root)) - set(unclean)) if record and not unclean else []
    if not record:
        print("NOT RECORDED: detached HEAD")
    elif unclean:
        print("NOT RECORDED: uncommitted changes")
    elif left:
        print("NOT RECORDED: the rows left uncommitted files: %s; record dropped" % ", ".join(left[:10]))
        if os.path.exists(record):
            os.remove(record)
    elif results or cut:
        lanes.save(record, root, "regression.py run %s%s" % (args.target, " --reuse" if args.reuse else ""),
                   results + [{"id": key, "state": "LEFT", "seconds": 0} for key in cut],
                   head, datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   fresh=bool(args.reuse and why), base=tiers.BASE)
    cannot = [item["id"] for item in results if item["state"] == "SKIPPED" and not item.get("env")]
    env = [item["id"] for item in results if item.get("env")]
    never = [key for key in runs.unproven(root, picked, SEEN) if key not in [i["id"] for i in results if i.get("notrun")]]
    if cannot:
        slug = (lanes.git(root, "rev-parse", "--abbrev-ref", "HEAD") or "").strip().split("/", 1)[-1]
        runs.notrun_todo(root, slug, cannot, args.live)
    for key in never:
        print("UNPROVEN %s: never seen failing. Fix: python3 %s red %s --break \"<a command that breaks it>\"" % (
            key, os.path.abspath(__file__), key))
    if not args.reuse:
        runs.sync_issues(results, args.live, today())
    failed = [item["id"] for item in results if item["state"] == "FAIL"]
    kept = [old["rows"][key]["status"] for key in reused]
    passed = sum(item["state"] == "PASS" for item in results) + kept.count("PASS")
    skipped = sum(item["state"] == "SKIPPED" for item in results)
    print("RESULT %d passed%s, %d known, %d failed, %d unproven%s" % (
        passed, " (%d reused)" % len(reused) if args.reuse else "",
        sum(item["state"] == "KNOWN" for item in results) + kept.count("KNOWN"), len(failed), len(never),
        ", %d skipped" % skipped if skipped else ""))
    if cannot:
        print("NOTRUNNABLE %d: %s" % (len(cannot), ", ".join(cannot)))
    if env:
        print("ENV %d of %d rows could not start: rerun when memory allows" % (len(env), len(results)))
    return 1 if failed or never else slots.EXIT_ENV if len(env) * 2 > len(results) else 0


def cmd_workflow(args):
    return lanes_cli.workflow(top(), args.visibility, lambda: actions.write(top(), CRON))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command_name", required=True)
    item = sub.add_parser("add")
    item.add_argument("id")
    item.add_argument("--level", choices=LEVELS, default="nightly")
    item.add_argument("--command", required=True)
    item.add_argument("--goal", default="")
    item.add_argument("--describe")
    item.add_argument("--category", choices=tuple(tiers.KINDS.values()), default="criterion")
    item.add_argument("--link", default="")
    item.set_defaults(func=cmd_add)
    item = sub.add_parser("sync")
    item.add_argument("--write", action="store_true")
    item.set_defaults(func=cmd_sync)
    sub.add_parser("criteria").set_defaults(func=cmd_criteria)
    item = sub.add_parser("red")
    item.add_argument("id")
    item.add_argument("--break", dest="break_it")
    item.add_argument("--off-platform", action="store_true", help="a red proven on another runner")
    item.add_argument("--owed", action="store_true")
    item.add_argument("--live", action="store_true")
    item.add_argument("--runner")
    item.add_argument("--commit")
    item.add_argument("--timeout", type=int, default=900)
    item.set_defaults(func=cmd_red)
    item = sub.add_parser("ids")
    item.add_argument("--but-skips", action="store_true")
    item.set_defaults(func=cmd_ids)
    item = sub.add_parser("run")
    item.add_argument("target", nargs="?", default="land")
    item.add_argument("--timeout", type=int, default=900)
    item.add_argument("--reuse", action="store_true", help="reuse the last run; run the rows a change affects")
    item.add_argument("--live", action="store_true")
    item.add_argument("--tier", choices=("goal",), help="a goal lane (tiers.py)")
    item.add_argument("--kind", choices=tuple(tiers.KINDS))
    item.add_argument("--tree", action="store_true")
    item.add_argument("--budget", type=int, default=0, help="seconds a --reuse run may take (-1: no limit)")
    item.add_argument("--ids", help="run exactly these row ids (comma-separated) as one lane")
    item.set_defaults(func=cmd_run)
    item = sub.add_parser("workflow")
    item.add_argument("--visibility", choices=("public", "private"), help="skip the probe")
    item.set_defaults(func=cmd_workflow)
    item = sub.add_parser("reads")
    item.add_argument("id")
    item.set_defaults(func=lambda a: lanes.narrow.suggest(top(), a.id))
    levels_cli.register(sub, top)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
