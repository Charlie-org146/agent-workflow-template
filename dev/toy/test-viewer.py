#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-docs/scripts/viewer.py skills/workflow-docs/scripts/docs.py skills/workflow-docs/scripts/pageformat.py skills/workflow-docs/scripts/render.py skills/workflow-docs/scripts/spec.py skills/workflow-docs/scripts/spec_data.tsv skills/workflow-delivery/scripts/private.py .loop/regression.tsv .loop/config.json docs/wiki
"""docs-viewer: Viewer.md and Viewer.html are generated from the spec pages, spec_data.tsv, the regression rows and the
picture files. A stale or hand-typed page fails the docs check; a changed requirement shows in the next write; text is only
cut, never reworded; no link or repository name is copied; a planted private name in a requirement is found in both files.
Everything runs on a temp git copy (temp HOME, a made-up private name), never on the live tree."""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
SCR = "skills/workflow-docs/scripts"
HOOK = " + viewer.problems(root)"
TOKEN = "zzplantedname"
fails = []


def say(name, ok, why=""):
    print(("PASS: " if ok else "FAIL: ") + name + ("" if ok else " (%s)" % why))
    ok or fails.append(name)


def read(path):
    return open(path, encoding="utf-8", newline="").read()


def put(path, text):
    open(path, "w", encoding="utf-8", newline="").write(text)


def fixture(tmp):
    root = os.path.join(tmp, "repo")
    for rel in ("skills/workflow-docs", "docs/wiki", ".loop"):
        shutil.copytree(os.path.join(TOP, rel), os.path.join(root, rel), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
               PYTHONDONTWRITEBYTECODE="1", LOOP_PRIVATE_NAMES=os.path.join(tmp, "names"))
    put(os.path.join(tmp, "names"), TOKEN + "\n")
    for cmd in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "x"]):
        subprocess.run(["git"] + cmd, cwd=root, env=env, capture_output=True)
    return root, env


def viewer(root, env, cmd, **extra):
    return subprocess.run([sys.executable, os.path.join(root, SCR, "viewer.py"), cmd], cwd=root, env=dict(env, **extra), capture_output=True, text=True)


def docs(root, env, script=None):
    run = subprocess.run([sys.executable, script or os.path.join(root, SCR, "docs.py"), "check"], cwd=root, env=env, capture_output=True, text=True)
    return run.returncode, run.stdout + run.stderr


def spec_edit(root, page, old, new):
    path = os.path.join(root, "docs/wiki", page)
    text = read(path)
    assert old in text, old
    put(path, text.replace(old, new, 1))


def mod_problems(root):
    sys.path.insert(0, os.path.join(root, SCR))
    sys.modules.pop("viewer", None)
    import viewer as m
    return m.problems(root)


def oracle(root):
    """Independent expected counts (built, credited, missing, total) from the regression rows and spec_data.tsv; never imports viewer."""
    ids, old = set(), {}
    for l in read(os.path.join(root, SCR, "spec_data.tsv")).split("\n"):
        c = l.split("\t")
        if c[0] == "id" and len(c) > 2:
            ids.add(c[1])
        elif c[0] == "old" and len(c) > 3:
            old[c[1]] = c[2].split(",")
    toks = []
    path = os.path.join(root, ".loop/regression.tsv")
    for l in (read(path).split("\n") if os.path.exists(path) else []):
        c = l.split("\t")
        if l.startswith("#") or not l.strip() or len(c) < 5 or not re.match(r"\d{4}-\d\d-\d\d", c[4]):
            continue
        toks += [t for t in re.split(r"[,\s]+", c[3]) if t]
    direct = {t for t in toks if t in ids}
    via = {t for tok in toks for t in old.get(tok, []) if t in ids and t not in direct}
    return len(direct), len(via), len(ids) - len(direct) - len(via), len(ids)


def totals_ok(root, which):
    a, b, c, n = oracle(root)
    want = "Built: %d. Credited through an old ID: %d. Missing: %d. Total: %d." % (a, b, c, n)
    md_t = [l for l in read(os.path.join(root, "docs/wiki/Viewer.md")).split("\n") if l.startswith("Built: ")]
    ht_t = [l for l in read(os.path.join(root, "docs/wiki/Viewer.html")).split("\n") if l.startswith("<p>Built: ")]
    got = {"built": 0, "credited": 1, "missing": 2}[which]
    pick = lambda line: int(re.search(r"(?:Built|Credited through an old ID|Missing): (\d+)", line.replace("Credited", "X")).group(1)) if False else None
    return md_t == [want] and ht_t == ["<p>%s</p>" % want], want, md_t


def main():
    tmp = tempfile.mkdtemp(prefix="viewer-toy-")
    root, env = fixture(tmp)
    md, ht = (os.path.join(root, "docs/wiki", n) for n in ("Viewer.md", "Viewer.html"))
    say("write", viewer(root, env, "write").returncode == 0 and os.path.exists(md) and os.path.exists(ht))
    first = (read(md), read(ht))
    viewer(root, env, "write", LANG="C", PYTHONHASHSEED="7")
    say("same-bytes-again", (read(md), read(ht)) == first and viewer(root, env, "check").returncode == 0)
    say("marker-first-line", first[0].split("\n")[0] == "<!-- workflow-docs -->" and "generated, do not edit" in first[0].split("\n")[1])
    for st in ("built", "credited", "missing"):
        ok_, want_, got_ = totals_ok(root, st)
        say("totals-line-%s-count-matches-oracle" % st, ok_, "%s vs %s" % (want_, got_))
    say("page-defines-three-states", all(t in first[0] for t in ("**built**", "**credited through an old ID**", "**missing**", "this requirement is not tested directly")))
    # (a) the real docs check, with and without the hook, on a stale page
    put(md, first[0].replace("| missing |", "| built |", 1))
    with_hook = docs(root, env)
    cut = read(os.path.join(root, SCR, "docs.py"))
    assert HOOK in cut
    nohook = os.path.join(root, SCR, "docs_nohook.py")
    put(nohook, cut.replace(HOOK, "", 1))
    without = docs(root, env, nohook)
    os.remove(nohook)
    say("stale-fails-docs-check", "STALE Viewer" in with_hook[1] and with_hook[0] != 0)
    say("stale-passes-without-hook", "STALE Viewer" not in without[1])
    for name, text in (("md-trailing-blank", first[0] + "\n"), ("md-crlf", first[0].replace("\n", "\r\n"))):
        put(md, text)
        say(name, "STALE Viewer" in docs(root, env)[1])
    put(md, first[0])
    put(ht, first[1].replace("<table>", "<table class=\"x\">", 1))
    say("html-stale-fails", "STALE Viewer" in docs(root, env)[1])
    put(ht, first[1])
    os.remove(md)
    say("missing-fails", "no docs/wiki/Viewer.md" in docs(root, env)[1])
    put(md, first[0])
    out = docs(root, env)
    say("fresh-page-and-html-raise-no-finding", not [l for l in out[1].split("\n") if "Viewer" in l], out[1][-200:])
    put(md, first[0] + "a hand-typed line\n")
    say("hand-typed-fails", viewer(root, env, "check").returncode == 2)
    put(md, first[0])
    # (d) a changed requirement shows in the next write
    spec_edit(root, "spec-BOARD.md", "No state on the board is older than", "No state on the board is NEWER than")
    stale = viewer(root, env, "check")
    viewer(root, env, "write")
    say("changed-text-shows", stale.returncode == 2 and "NEWER than" in read(md))
    # (e) prefix, count, malformed, missing page
    spec = {}
    for name in sorted(os.listdir(os.path.join(root, "docs/wiki"))):
        if name.startswith("spec-") and name.endswith(".md"):
            for line in read(os.path.join(root, "docs/wiki", name)).split("\n"):
                m = re.match(r"^- \*\*([A-Z]+-\d+)\*\* \(([^)]*)\) (.*)$", line)
                if m:
                    spec[m.group(1)] = (m.group(2), m.group(3))
    rows = {}
    for line in read(md).split("\n"):
        m = re.match(r"^\| ([A-Z]+-\d+) \| (.*?) \| (built|missing) \|", line)
        if m:
            rows[m.group(1)] = m.group(2).replace("\\|", "|")
    rows = {}
    for line in read(md).split("\n"):
        m = re.match(r"^\| ([A-Z]+-\d+) \| (.*?) \| (built|missing|credited through [^|]+?) \|", line)
        if m:
            rows[m.group(1)] = m.group(2).replace("\\|", "|")
    ok = set(rows) == set(spec) and len(spec) > 150
    for rid, cell in rows.items():
        shown = re.sub(r"^\([^)]*\) ", "", cell)
        shown = shown[:-3] if shown.endswith("...") else shown
        ok = ok and spec[rid][1].startswith(shown) and cell.startswith("(%s) " % spec[rid][0])
    say("text-is-prefix-and-every-id-shown", ok, "%d shown, %d in the spec" % (len(rows), len(spec)))
    # the html carries the same model as the md: headings, titles, and every (ID, status, flowchart) row
    import html as htmlmod
    pairs, titles = set(), []
    for name in sorted(os.listdir(os.path.join(root, "docs/wiki"))):
        if name.startswith("spec-") and name.endswith(".md"):
            lines = read(os.path.join(root, "docs/wiki", name)).split("\n")
            pm = next(re.match(r"^Principle: (\d+) (.+)$", l) for l in lines[:6] if re.match(r"^Principle: (\d+) (.+)$", l))
            pairs.add((int(pm.group(1)), pm.group(2)))
            titles.append(lines[0].lstrip("# ").split(":")[0])
    want = ["%d. %s" % pr for pr in sorted(pairs)]
    say("md-and-html-headings-are-the-principles-in-order",
        re.findall(r"^## (.+)$", read(md), re.M) == want and [htmlmod.unescape(h) for h in re.findall(r"<h2>(.*?)</h2>", read(ht))] == want)
    say("md-and-html-have-every-feature-title",
        sorted(re.findall(r"^### (.+)$", read(md), re.M)) == sorted(titles) and sorted(htmlmod.unescape(h) for h in re.findall(r"<h3>(.*?)</h3>", read(ht))) == sorted(titles))
    mdrows = {m.group(1): (m.group(3), sorted(re.findall(r"\(flows/([^)]+)\.svg\)", m.group(4)))) for m in
              (re.match(r"^\| ([A-Z]+-\d+) \| (.*?) \| (built|missing) \| (.*) \|$", l) for l in read(md).split("\n")) if m}
    htrows = {m.group(1): (m.group(3), sorted(re.findall(r'href="flows/([^"]+)\.svg"', m.group(4)))) for m in
              (re.match(r"^<tr><td>([A-Z]+-\d+)</td><td>(.*?)</td><td>(built|missing)</td><td>(.*)</td></tr>$", l) for l in read(ht).split("\n")) if m}
    mdrows = {m.group(1): (m.group(3), sorted(re.findall(r"\(flows/([^)]+)\.svg\)", m.group(4)))) for m in
              (re.match(r"^\| ([A-Z]+-\d+) \| (.*?) \| (built|missing|credited through [^|]+?) \| (.*) \|$", l) for l in read(md).split("\n")) if m}
    htrows = {m.group(1): (m.group(3), sorted(re.findall(r'href="flows/([^"]+)\.svg"', m.group(4)))) for m in
              (re.match(r"^<tr><td>([A-Z]+-\d+)</td><td>(.*?)</td><td>(built|missing|credited through [^<]+?)</td><td>(.*)</td></tr>$", l) for l in read(ht).split("\n")) if m}
    texts_md = {m.group(1): m.group(2).replace("\\|", "|") for m in (re.match(r"^\| ([A-Z]+-\d+) \| (.*?) \| (built|missing) \|", l) for l in read(md).split("\n")) if m}
    texts_md = {m.group(1): m.group(2).replace("\\|", "|") for m in (re.match(r"^\| ([A-Z]+-\d+) \| (.*?) \| (built|missing|credited through [^|]+?) \|", l) for l in read(md).split("\n")) if m}
    texts_ht = {m.group(1): htmlmod.unescape(m.group(2)) for m in (re.match(r"^<tr><td>([A-Z]+-\d+)</td><td>(.*?)</td>", l) for l in read(ht).split("\n")) if m}
    say("md-and-html-requirement-text-agrees", texts_md == texts_ht and len(texts_md) == len(spec))
    olds = {}
    for l in read(os.path.join(root, SCR, "spec_data.tsv")).split("\n"):
        c = l.split("\t")
        if c[0] == "old" and len(c) > 3:
            for t in c[2].split(","):
                olds.setdefault(t, set()).add(c[1])
    stems = [f[:-4] for f in os.listdir(os.path.join(root, "docs/wiki/flows")) if f.endswith(".svg")]
    expected = {rid: sorted(f for f in stems if f == rid or f in olds.get(rid, ())) for rid in spec}
    say("every-requirement-links-exactly-its-flowcharts", {r: v[1] for r, v in mdrows.items()} == expected)
    say("md-and-html-rows-agree", mdrows == htrows and len(htrows) == len(spec), "%d md, %d html" % (len(mdrows), len(htrows)))
    say("page-states-how-built-is-decided", "seen red" in read(md) and "seen red" in read(ht))
    before = read(md)
    spec_edit(root, "spec-BOARD.md", "- **BOARD-2** (New) ", "- **BOARD-2** New ")
    bad = viewer(root, env, "write")
    say("malformed-bullet-refused-nothing-written", bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and read(md) == before)
    spec_edit(root, "spec-BOARD.md", "- **BOARD-2** New ", "- **BOARD-2** (New) ")
    os.rename(os.path.join(root, "docs/wiki/spec-BOARD.md"), os.path.join(root, "docs/wiki/spec-BOARD.md.gone"))
    say("id-rows-must-match-pages", viewer(root, env, "write").returncode == 2)
    os.rename(os.path.join(root, "docs/wiki/spec-BOARD.md.gone"), os.path.join(root, "docs/wiki/spec-BOARD.md"))
    # (f) built or missing
    reg = os.path.join(root, ".loop/regression.tsv")
    regtext = read(reg)
    viewer(root, env, "write")
    base = read(md)
    state = lambda text, rid: re.search(r"^\| %s \|.*\| (built|missing) \|" % rid, text, re.M).group(1)
    state = lambda text, rid: re.search(r"^\| %s \|.*\| (built|missing|credited through [^|]+?) \| [^|]*\|$" % rid, text, re.M).group(1)
    state_or_none = lambda text, rid: (lambda m: m.group(1) if m else None)(re.search(r"^\| %s \|.*\| (built|missing|credited through [^|]+?) \| [^|]*\|$" % rid, text, re.M))
    target = next(r for r in rows if state(base, r) == "missing" and "SIZE" not in r)
    row = lambda goal, red: "x-row\tland\ttrue\t%s\t%s\tGiven a, when b, then c.\tcriterion\t\n" % (goal, red)
    put(reg, regtext + row(target, "") + row("lane-control:7", "2026-01-01"))
    viewer(root, env, "write")
    say("no-seen-red-and-slug-tokens-credit-nothing", read(md) == base)
    put(reg, regtext + row(target, "2026-01-01"))
    viewer(root, env, "write")
    say("seen-red-row-builds", state(read(md), target) == "built")
    old = next(l.split("\t") for l in read(os.path.join(root, SCR, "spec_data.tsv")).split("\n") if l.startswith("old\tCBS-1\t"))
    targets = old[2].split(",")
    own = {"CBS-1"} | set(targets)
    clean = "".join(l for l in regtext.splitlines(True) if not own & set(re.split(r"[,\s]+", l.split("\t")[3] if l.count("\t") > 3 else "")))
    put(reg, clean)
    viewer(root, env, "write")
    before_old = [state(read(md), t) for t in targets]
    put(reg, clean + row("CBS-1", "2026-01-01"))
    viewer(root, env, "write")
    say("old-id-row-credits-new-id", set(before_old) == {"missing"} and all(state(read(md), t) == "credited through CBS-1" for t in targets) and not any(state(read(md), t) == "built" for t in targets), str(before_old))
    say("old-id-mapped-to-two-requirements-both-credited-never-built", len(targets) >= 2 and all(state_or_none(read(md), t) == "credited through CBS-1" for t in targets), str(targets))
    os.remove(reg)
    viewer(root, env, "write")
    say("no-regression-file-all-missing", "| built |" not in read(md))
    say("no-regression-file-no-credited-cell", "| credited through " not in read(md) and "<td>credited through" not in read(ht))
    n_ = len(spec)
    say("no-regression-file-totals-exact", ("Built: 0. Credited through an old ID: 0. Missing: %d. Total: %d." % (n_, n_)) in read(md).split("\n"))
    put(reg, b"\xff\xfe\x00bad".decode("latin-1"))
    open(reg, "wb").write(b"\xff\xfe\x00bad\n")
    bad = viewer(root, env, "write")
    say("unreadable-regression-refused", bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout)
    put(reg, regtext)
    # old-key rows: shapes, the retired target, a real ID that is also an old key
    dp = os.path.join(root, SCR, "spec_data.tsv")
    dtext = read(dp)
    say("live-retired-row-writes-fine", "\nold\tGRD-2\tretired\t" in dtext and viewer(root, env, "write").returncode == 0)
    for label, key, tgt in (("url-key", "http://x.test/a", "CBS-1"), ("path-key", "a/b", "CBS-1"), ("wrong-shape-key", "lower-1", "CBS-1"), ("bad-second-target", "ZZOLD-1", "CBS-1,bad/x")):
        for named in (True, False):
            put(dp, dtext + "old\t%s\t%s\tplanted\n" % (key, tgt))
            put(reg, regtext + ("x-row\tland\ttrue\t%s\t2026-01-01\tGiven a, when b, then c.\tcriterion\t\n" % key if named else ""))
            before = (read(md), read(ht))
            bad = viewer(root, env, "write")
            say("old-key-refused:%s:%s" % (label, "named" if named else "unnamed"), bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and (read(md), read(ht)) == before, bad.stdout[-120:])
    put(dp, dtext + "old\tZZOLD-1\tCBS-1,retired\tplanted\n")
    say("target-with-retired-element-passes", viewer(root, env, "write").returncode == 0)
    # a token that is a real ID and also an old key: own requirement built, mapped targets credited naming the token
    put(dp, dtext + "old\t%s\t%s\tplanted\n" % (targets[0], targets[1]))
    put(reg, clean + row(targets[0], "2026-01-01"))
    viewer(root, env, "write")
    say("real-id-and-old-key-token", state_or_none(read(md), targets[0]) == "built" and state_or_none(read(md), targets[1]) == "credited through " + targets[0], str([state_or_none(read(md), t) for t in targets[:2]]))
    put(dp, dtext)
    put(reg, regtext)
    viewer(root, env, "write")
    # (g) links and names
    viewer(root, env, "write")
    text = read(md)
    links = re.findall(r"\]\(([^)]+)\)", text)
    say("links-exist-and-some-flowchart", len(links) > 0 and all(os.path.exists(os.path.join(root, "docs/wiki", l)) for l in links) and any(l.startswith("flows/") for l in links))
    say("no-url-in-either-file", "http" not in text and "http" not in read(ht))
    spec_edit(root, "spec-BOARD.md", "One board, a private GitHub Project", "One board, see https://example.test/x, a private GitHub Project")
    before = read(md)
    bad = viewer(root, env, "write")
    say("url-in-spec-text-refused", bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and read(md) == before)
    spec_edit(root, "spec-BOARD.md", "see https://example.test/x, ", "")
    # (h) a planted private name is found in both files
    spec_edit(root, "spec-BOARD.md", "One board, a private GitHub Project", "One board %s, a private GitHub Project" % TOKEN)
    viewer(root, env, "write")
    spec_ = importlib.util.spec_from_file_location("private", os.path.join(TOP, "skills/workflow-delivery/scripts/private.py"))
    private = importlib.util.module_from_spec(spec_)
    os.environ["LOOP_PRIVATE_NAMES"] = env["LOOP_PRIVATE_NAMES"]
    spec_.loader.exec_module(private)
    state_, found, _ = private.patterns()
    say("planted-name-in-both-files", state_ == "on" and all(any(p.search(read(f)) for _, p in found) for f in (md, ht)))
    spec_edit(root, "spec-BOARD.md", "One board %s, a private" % TOKEN, "One board, a private")
    viewer(root, env, "write")
    say("clean-files-have-no-private-name", not any(p.search(read(f)) for f in (md, ht) for _, p in found))
    # (i) html and table escaping
    spec_edit(root, "spec-BOARD.md", "Every item is a card", "Every item a|b & c < d card")
    viewer(root, env, "write")
    say("escaping", "a\\|b" in read(md) and "item a|b &amp; c &lt; d card" in read(ht) and "<script" not in read(ht))
    spec_edit(root, "spec-BOARD.md", "Every item a|b & c < d card", "Every <b>item</b> is a card")
    bad = viewer(root, env, "write")
    say("raw-tag-in-text-refused", bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout)
    spec_edit(root, "spec-BOARD.md", "Every <b>item</b> is a card", "Every item is a card")
    viewer(root, env, "write")
    # level-3 picture link
    pics = os.path.join(root, "docs/wiki/pictures")
    os.makedirs(pics)
    put(os.path.join(pics, "board-and-check-in.svg"), "<svg/>")
    viewer(root, env, "write")
    say("feature-picture-links", "(pictures/board-and-check-in.svg)" in read(md))
    say("html-carries-the-picture-links", 'href="pictures/board-and-check-in.svg"' in read(ht))
    # input gaps: each refuses with a VIEWER_INPUT line and nothing written
    data_path = os.path.join(root, SCR, "spec_data.tsv")
    data_text = read(data_path)
    before = (read(md), read(ht))
    put(data_path, "".join(l for l in data_text.splitlines(True) if not l.startswith("page\tspec-BOARD.md\t")))
    bad = viewer(root, env, "write")
    say("page-row-missing-refused", bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and (read(md), read(ht)) == before)
    put(data_path, data_text)
    spec_edit(root, "spec-BOARD.md", "Principle: 8 ", "Principle: 7 ")
    say("principle-number-disagrees-refused", viewer(root, env, "write").returncode == 2)
    spec_edit(root, "spec-BOARD.md", "Principle: 7 ", "Principle: 8 ")
    spec_edit(root, "spec-BOARD.md", "Principle: 8 Autonomous", "Principle: 8 Zed Autonomous")
    before = (read(md), read(ht))
    bad = viewer(root, env, "write")
    say("two-names-under-one-number-refused", bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and (read(md), read(ht)) == before)
    spec_edit(root, "spec-BOARD.md", "Principle: 8 Zed Autonomous", "Principle: 8 Autonomous")
    cfg = os.path.join(root, ".loop/config.json")
    cfg_text = read(cfg)
    put(cfg, "[1]")
    odd = viewer(root, env, "check")
    say("non-object-config-json-no-traceback", "Traceback" not in odd.stderr and odd.returncode == 0)
    put(cfg, cfg_text)
    put(os.path.join(root, "docs/wiki/principle-1-www.svg"), "<svg/>")
    say("picture-name-ending-www-is-not-falsely-refused", viewer(root, env, "write").returncode == 0)
    os.remove(os.path.join(root, "docs/wiki/principle-1-www.svg"))
    viewer(root, env, "write")
    spec_path = os.path.join(root, "docs/wiki/spec-BOARD.md")
    spec_text = read(spec_path)
    open(spec_path, "wb").write(spec_text.encode("utf-8") + b"\xff\xfe")
    say("undecodable-spec-page-refused", viewer(root, env, "check").returncode == 2 and viewer(root, env, "write").returncode == 2)
    put(spec_path, spec_text)
    os.rename(data_path, data_path + ".gone")
    stale_data = viewer(root, env, "check")
    say("spec-data-gone-with-page-present-refused", stale_data.returncode == 2 and "VIEWER_INPUT" in stale_data.stdout)
    os.rename(data_path + ".gone", data_path)
    os.rename(os.path.join(root, "docs/wiki/flows"), os.path.join(root, "docs/wiki/flows.gone"))
    os.rename(os.path.join(root, "docs/wiki"), os.path.join(root, "wiki.gone"))
    say("missing-wiki-folder-no-traceback", "Traceback" not in viewer(root, env, "check").stderr)
    os.rename(os.path.join(root, "wiki.gone"), os.path.join(root, "docs/wiki"))
    os.rename(os.path.join(root, "docs/wiki/flows.gone"), os.path.join(root, "docs/wiki/flows"))
    os.remove(ht)
    say("missing-html-fails", "Viewer.html" in " ".join(d for _, _, d in mod_problems(root)))
    viewer(root, env, "write")
    # a planted principle picture and an old-ID flow both link
    put(os.path.join(root, "docs/wiki/principle-08-autonomous-and-human-friendly.svg"), "<svg/>")
    put(os.path.join(root, "docs/wiki/flows/CBS-1.svg"), "<svg/>")
    viewer(root, env, "write")
    say("html-carries-the-principle-picture-link", 'href="principle-08-autonomous-and-human-friendly.svg"' in read(ht))
    put(os.path.join(root, "docs/wiki/principle-08-autonomous-fastish.svg"), "<svg/>")
    viewer(root, env, "write")
    say("near-miss-picture-stays-unlinked", "principle-08-autonomous-fastish.svg)" not in read(md).replace("Unlinked", "") .split("Unlinked pictures")[0] and "principle-08-autonomous-fastish.svg" in read(md).split("Unlinked pictures")[1])
    os.remove(os.path.join(root, "docs/wiki/principle-08-autonomous-fastish.svg"))
    viewer(root, env, "write")
    say("principle-picture-and-old-id-flow-link", "(principle-08-autonomous-and-human-friendly.svg)" in read(md) and "(flows/CBS-1.svg)" in read(md))
    # picture file names get the same refusal as flow names, and show up where the private scan reads them
    for bad_name in ("principle-01-github.com-x.svg", "principle-01-x y).svg"):
        put(os.path.join(root, "docs/wiki", bad_name), "<svg/>")
        before = (read(md), read(ht))
        bad = viewer(root, env, "write")
        say("picture-name-refused:" + bad_name.split("-", 2)[2][:10], bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and (read(md), read(ht)) == before)
        os.remove(os.path.join(root, "docs/wiki", bad_name))
    named = "principle-01-%s.svg" % TOKEN
    put(os.path.join(root, "docs/wiki", named), "<svg/>")
    viewer(root, env, "write")
    say("private-name-in-picture-file-name-is-on-the-page", all(any(pt.search(read(f)) for _, pt in found) for f in (md, ht)))
    os.remove(os.path.join(root, "docs/wiki", named))
    viewer(root, env, "write")
    # flow file names get the same refusal; bare hosts, handles and paths in text are refused; the cut is at most 160
    for flow_name in ("x y).svg", "github.com-x.svg", "example.test-x.svg"):
        fp = os.path.join(root, "docs/wiki/flows", flow_name)
        put(fp, "<svg/>")
        before = (read(md), read(ht))
        bad = viewer(root, env, "write")
        say("flow-name-refused:" + flow_name[:8], bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and (read(md), read(ht)) == before)
        os.remove(fp)
    for planted in ("see example.com now", "ask @someone now", "at /" + "Users/foo/bar now", "host gitlab.com/x/y", "via ssh://host/a now", "mail a@b.xyz now", "clone my-org/my-repo.git now", "cd ~/projects now"):
        spec_edit(root, "spec-BOARD.md", "One board, a private GitHub Project", "One board " + planted.replace("now", "") + ", a private GitHub Project")
        before = (read(md), read(ht))
        bad = viewer(root, env, "write")
        say("text-refused:" + planted[:12], bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and (read(md), read(ht)) == before)
        spec_edit(root, "spec-BOARD.md", "One board " + planted.replace("now", "") + ", a private GitHub Project", "One board, a private GitHub Project")
    viewer(root, env, "write")
    wikidir = os.path.join(root, "docs/wiki")
    eight = [n for n in sorted(os.listdir(wikidir)) if n.startswith("spec-") and n.endswith(".md") and "\nPrinciple: 8 Autonomous" in read(os.path.join(wikidir, n))]
    for line_old, line_new, label, pages_ in (("# Board and check-in:", "# Board github.com and check-in:", "title", ["spec-BOARD.md"]), ("Principle: 8 Autonomous", "Principle: 8 Autonomous github.com", "principle-name", eight)):
        for pg in pages_:
            spec_edit(root, pg, line_old, line_new)
        before = (read(md), read(ht))
        bad = viewer(root, env, "write")
        say("bad-" + label + "-refused", len(pages_) > 0 and bad.returncode == 2 and "VIEWER_INPUT" in bad.stdout and "two names" not in bad.stdout and (read(md), read(ht)) == before)
        for pg in pages_:
            spec_edit(root, pg, line_new, line_old)
    viewer(root, env, "write")
    say("some-shown-text-is-near-the-160-cut", any(len(re.sub(r"^\([^)]*\) ", "", c)) > 140 for c in rows.values()))
    say("no-shown-text-over-160-characters", all(len(re.sub(r"^\([^)]*\) ", "", c)) <= 163 for c in rows.values()))
    # fixture repos without spec_data.tsv get no Viewer finding
    bare = os.path.join(tmp, "bare")
    os.makedirs(bare)
    sys.path.insert(0, os.path.join(TOP, SCR))
    import viewer as mod
    say("no-spec-data-no-finding", mod.problems(bare) == [])
    empty = os.path.join(tmp, "empty")
    os.makedirs(os.path.join(empty, "skills/workflow-docs/scripts"))
    os.makedirs(os.path.join(empty, "docs/wiki"))
    shutil.copy(os.path.join(root, SCR, "spec_data.tsv"), os.path.join(empty, "skills/workflow-docs/scripts/spec_data.tsv"))
    sys.modules.pop("viewer", None)
    sys.path.insert(0, os.path.join(root, SCR))
    import viewer as live
    say("no-spec-pages-no-finding", live.problems(empty) == [] and live.refresh(empty) is True and not os.path.exists(os.path.join(empty, "docs/wiki/Viewer.md")))
    shutil.rmtree(tmp, ignore_errors=True)
    print("ALL PASS" if not fails else "FAILED: " + ", ".join(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
