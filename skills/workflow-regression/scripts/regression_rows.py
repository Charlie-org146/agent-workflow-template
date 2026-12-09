"""Moved verbatim out of regression.py so that script stays under package.py's 20 KB cap (v110-main-checks-green); regression.py imports every name back."""
from runs import chosen, clean, criteria_ids, criterion_rows, done_lines, lines_of, today  # noqa: E402,F401
import actions, completion, lanes, lanes_cli, level_words, runs, slots, tiers  # noqa: E401,E402
import glob
import json
import levels_cli, levels_gate, levels_read, levels_write  # noqa: E401,E402
import os
import subprocess
import sys
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)


FIELDS = ("id", "level", "command", "goal", "seen_red", "description", "category", "link")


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


def live_rows(root):
    """read_rows minus the rows set aside by retired.tsv row lines (console C5076, C5085): the list every event runs from; the writer keeps read_rows."""
    rows = read_rows(root)
    try:
        with open(path_of(root, "retired.tsv"), encoding="utf-8") as handle:
            aside = {line.split("\t")[1] for line in handle if line.startswith("row\t") and line.count("\t") >= 1}
    except OSError:
        return rows
    return {key: row for key, row in rows.items() if key not in aside}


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
