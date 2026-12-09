"""DOC-25: each page kind has its fixed ## headings in order; README and Home match.

KINDS maps a page kind to one regex per heading, each matching a whole heading. A "?" prefix makes a heading optional,
a "+" prefix one or more. A page kind with a heading missing, extra, renamed or out of order fails the docs check;
README and Home share the "front" row.
"""
import os
import re

KINDS = {
    'front': ('What this is', 'System design', '+\\d+\\. .+', 'Requirements by feature'),
    'front-adopted': ('What this is', 'System design', "The template's principles", '+\\d+\\. .+', 'Requirements by feature'),
    'feature': ('Problem', '?Runbook', 'Requirements', 'Non-goals', 'Success metrics', '?Deployments', 'Revisions', 'Tests'),
    'howto': ("What it's for", 'How to reach or run it', 'URLs and deployments', '?Automations and schedules', '?Runbooks', 'Links'),
    'principles': ('+\\d+\\. .+',),
    'tests': ('+(?!Other$).+', 'Other'),
    'roadmap': ('+.+',),
}
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1")  # DEL-10: gh and git never wait on a prompt
LINK = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/(?:wiki/|blob/main/docs/wiki/)|\(docs/wiki/")


def heads(text):
    out, fenced = [], False
    for n, line in enumerate(text.splitlines(), 1):
        fenced = fenced != line.startswith("```")
        if not fenced and line.startswith("## "):
            out.append((n, line[3:].strip()))
    return out


def first_gap(toks, found):
    i = 0
    for t in toks:
        pat, hit = t[1:] if t[0] in "?+" else t, lambda p: i < len(found) and re.fullmatch(p, found[i][1])
        if not hit(pat):
            if t[0] == "?":
                continue
            return (found[i][0], pat, found[i][1]) if i < len(found) else (0, pat, "nothing")
        i += 1
        while t[0] == "+" and hit(pat):
            i += 1
    return (found[i][0], "no more sections", found[i][1]) if i < len(found) else None


def check(page, kind, text):
    gap = first_gap(KINDS[kind], heads(text))
    return [("FORMAT", "%s:%d" % (page, gap[0]), "Sections: DOC-25 the %s sections in order, next '%s' (got %s). Fix: add, rename, remove or move the section" % (kind, gap[1], gap[2]))] if gap else []


def body(text, name):
    out, inside = [], False
    for line in text.splitlines():
        inside = line[3:].strip() == name if line.startswith("## ") else inside
        if inside and line.strip() and not line.startswith(("## ", "![")):
            out.append(LINK.sub(lambda m: "(" * m[0].startswith("("), line.strip()))
    return out


def same(readme, home):
    a, b = [x for _, x in heads(readme)], [x for _, x in heads(home)]
    bad = [("FORMAT", "Home:1", "Sections: DOC-25 README and Home have the same sections in order (README %s, Home %s). Fix: make them match" % (a, b))] * (a != b)
    return bad + [("FORMAT", "Home:%d" % n, "Sections: DOC-25 '%s' is the same on README and Home. Fix: copy it from the README" % x)
                  for n, x in heads(home) if re.match(r"\d+\. ", x) and x in a and body(readme, x) != body(home, x)]


def targets(root, folder, read, block_re, both):
    """DOC-15: each generated block lives on its How-to-use page, under the page's own section, once it carries the markers."""
    out = []
    for name, block in both:
        rel = os.path.join(folder, "How-to-use-%s.md" % ("Setup" if name == "settings" else "Automation"))
        if block_re(name).search(read(os.path.join(root, rel)) or ""):
            out.append((rel, [(name, block.replace("\n## ", "\n### ", 1))]))
    return out


OLD = "Requirement Summary Follows Feature Version Flow".split()
NEW = "Requirement Summary Follows Feature Adoption Confidence".split()
SPLIT = re.compile(r"(?<!\\)\|")
UNSEEN, UNDATA = "not measured: no references recorded yet", "not measured: no data yet"


TAG = re.compile(r"[:] (adopted|adapted|planned|own)\b[^;<]*$")
TAGS = "adopted|adapted|planned|own"


def bullets(cell):
    """DEL-21: a Follows cell as "- source: tag" lines joined by <br>; an old "a; b: adapted" cell is migrated (an untagged source takes the tag to its right)."""
    if cell.lstrip().startswith("- "):
        return cell.strip()
    parts, tag, out = [p.strip() for p in re.split(r";\s+(?![^()]*\))", cell.strip()) if p.strip()], "", []
    for part in reversed(parts):
        found = TAG.search(part)
        tag = found[1] if found else tag
        out.insert(0, "- %s%s" % (part[:found.start()] if found else part, ": " + tag if tag else ""))
    return "<br>".join(out)


def follows(cell):
    """The (source, tag) lines of a bullet Follows cell; tag is "" when a line has none."""
    return [(re.sub(r"[:] (%s)$" % TAGS, "", x[2:]), (re.search(r"[:] (%s)$" % TAGS, x) or [0, ""])[1]) for x in cell.split("<br>") if x.startswith("- ")]


def adoption(cell):
    """The share of a row's Follows lines tagged adopted (adapted, planned and own count 0); None with no lines."""
    tags = [t for _, t in follows(cell)]
    return round(100 * tags.count("adopted") / len(tags)) if tags else None


FULL = {}  # slug -> the latest full run's results, read once per process (docs.py check reads three pages)


def latest_full(slug, ids):
    if (slug, tuple(ids)) not in FULL:
        FULL[(slug, tuple(ids))] = _latest_full(slug, ids)
    return FULL[(slug, tuple(ids))]


def _latest_full(slug, ids):
    """DEL-21: {test id: state} of the latest finished regression run on main whose results cover most tests (a full run, not a row or lane run), read from its results-* artifacts with gh; None when none can be read."""
    import json, subprocess, tempfile
    got = subprocess.run(["gh", "run", "list", "-R", slug, "--workflow", "regression", "--branch", "main", "--limit", "12", "--json", "databaseId,conclusion"], capture_output=True, text=True)
    for run in (json.loads(got.stdout) if got.returncode == 0 and got.stdout.strip() else []):
        if run["conclusion"] not in ("success", "failure"):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["gh", "run", "download", str(run["databaseId"]), "-R", slug, "-p", "results-*", "-D", tmp], capture_output=True, text=True)
            rows = [x.split("\t") for d, _, fs in os.walk(tmp) for f in fs for x in open(os.path.join(d, f), encoding="utf-8").read().splitlines() if x[:1] != "#"]
        results = {x[0]: x[1] for x in rows if len(x) > 1}
        if len(set(results) & set(ids)) * 5 >= len(ids) * 4:
            return _daily(slug, results)
    return None


def daily_overlay(results, lines, ran_at, now, covered):
    """C4897: the results with the covered rows read from the daily run's lines ((row id, state); None: no run read). A line for a row not covered is ignored; a run over 48 hours old, or none, leaves no covered row a result, never a pass."""
    import datetime
    out = {k: v for k, v in results.items() if k not in covered}
    if lines is not None and now - ran_at <= datetime.timedelta(hours=48):
        out.update({k: v for k, v in lines if k in covered})
    return out


def _daily(slug, results):
    """The latest completed owner-cases-daily run on main, laid over `results` by daily_overlay for the covered rows."""
    import datetime, json, subprocess, tempfile
    import cases
    try:
        with open(os.path.join(cases.where(), ".loop", "regression.tsv"), encoding="utf-8") as table:
            covered = {c[0] for c in (x.split("\t") for x in table) if c[1:2] == ["covered"]}
    except OSError:
        covered = set()
    now, lines, ran_at = datetime.datetime.now(datetime.timezone.utc), None, None
    got = subprocess.run(["gh", "run", "list", "-R", slug, "--workflow", "owner-cases-daily.yml", "--branch", "main", "--limit", "1", "--json", "databaseId,conclusion,createdAt"], capture_output=True, text=True)
    last = (json.loads(got.stdout) if got.returncode == 0 and got.stdout.strip() else [])[:1]
    if last and last[0]["conclusion"] in ("success", "failure"):
        ran_at = datetime.datetime.strptime(last[0]["createdAt"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["gh", "run", "download", str(last[0]["databaseId"]), "-R", slug, "-p", "results-*", "-D", tmp], capture_output=True, text=True)
            lines = [(x[0], x[1]) for d, _, fs in os.walk(tmp) for f in fs for x in (y.split("\t") for y in open(os.path.join(d, f), encoding="utf-8").read().splitlines() if y[:1] != "#") if len(x) > 1]
    return daily_overlay(results, lines, ran_at or now, now, covered)


def confidence(row, tests, runs):
    """DEL-21: the share of the requirement's tests (rows of .loop/regression.tsv naming it or an ID it absorbs) that PASS on the latest run; not measured with none."""
    ids = re.findall(r"\b[A-Z]{2,5}-\d+\b", (re.match(r"\[([^\]]*)\]", row) or [0, ""])[1])
    import cases
    ran = [runs.get(t[0]) for t in tests if len(t) > 3 and t[3] in ids and (cases.counts(t) or not cases.on())]
    ran = [r for r in ran if r in ("PASS", "FAIL")]
    return "%d%% (%d of %d)" % (round(100 * ran.count("PASS") / len(ran)), ran.count("PASS"), len(ran)) if ran else UNDATA


def tables(text, tests=(), runs=None, keep=False):
    """DOC-25, DEL-21: each principle table in the new columns; Follows as a tagged bullet list, Adoption computed from it, Confidence from the tests (keep: an existing figure is kept), one score line under it."""
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        head = [c.strip() for c in SPLIT.split(lines[i].strip()[1:-1])] if lines[i].startswith("| Requirement | Summary") else []
        if head not in (OLD, NEW):
            out.append(lines[i]); i += 1; continue
        out += ["| " + " | ".join(NEW) + " |", lines[i + 1]]; rows = []; i += 2
        while i < len(lines) and lines[i].startswith("|"):
            c = [x.strip() for x in SPLIT.split(lines[i].strip()[1:-1])]
            rows.append([c[0] + " (" + c[5] + ")"] + c[1:4] + ["", ""] if head == OLD else c); i += 1
        scores = []
        for c in rows:
            c[2] = bullets(c[2])
            scores.append(adoption(c[2]))
            c[4] = UNSEEN if scores[-1] is None else "%d%%" % scores[-1]
            was = c[5] if keep and re.match(r"\d+% \(\d+ of \d+\)$|not measured", c[5]) else ""
            c[5] = was or confidence(c[0], tests, runs or {})
            out.append("| " + " | ".join(c) + " |")
        while i < len(lines) and (lines[i] == "" or lines[i].startswith("Adoption: ")):
            i += 1
        seen = [s for s in scores if s is not None]
        out += ["", "Adoption: %s." % ("%d%% (the average of this principle's rows)" % round(sum(seen) / len(seen)) if seen else UNSEEN), ""]
    return "\n".join(out)


def what(page):
    """The What this is section, written from DEL-19's text on the Delivery page; None when the page has no DEL-19."""
    found = re.search(r"^- DEL-19: .*\n((?:  - .*\n?)*)", page or "", re.M)
    return found and found[1] and "## What this is\n\n" + " ".join(re.sub(r"\s*\[[A-Z]{3}-\d+\]$", "", b[4:]) for b in found[1].splitlines()) + "\n"


def relink(text, slug):
    """Links to this repository's own pages and files name its owner now, whoever owned it when the page was written."""
    return re.sub(r"https://github\.com/[\w.-]+/%s/" % re.escape(slug.split("/")[1]), "https://github.com/%s/" % slug, text) if slug.count("/") == 1 else text


def fresh(text, folder, read, slug="", keep=False):
    """README, Home or Principles with its generated parts current (What this is: only its first paragraph; later ones are the owner's); text with no System design section is left alone."""
    tests = [x.split("\t") for x in (read(os.path.join(os.path.dirname(os.path.dirname(folder)), ".loop", "regression.tsv")) or "").splitlines()[1:]]
    runs = None if keep or slug.count("/") != 1 else latest_full(slug, [t[0] for t in tests])
    text = relink(tables(text, tests, runs or {}, keep or runs is None), slug)
    if "\n## System design" not in text:
        return text
    block = what(read(os.path.join(folder, "Delivery.md")))
    if not block:  # no DEL-19 in this repo: What this is stays as written
        return text
    return re.sub(r"\n## What this is(?:\n\n[^\n]+(?:\n[^\n]+)*)?", lambda _: "\n" + block.rstrip("\n"), text, 1) if "\n## What this is\n" in text else text.replace("\n## System design", "\n" + block + "\n## System design", 1)


def pages(root, folder, listed):
    """The front pages whose generated parts (tables, What this is) the render keeps, if not listed already."""
    have = [rel for rel, _ in listed]
    return [(rel, []) for rel in ("README.md", folder + "/Home.md", folder + "/Principles.md") if rel not in have and os.path.exists(os.path.join(root, rel))]


def run(folder, readme, home, names):
    """DOC-25 findings for the README, Home and every wiki page, by the page's kind."""
    out = [("FORMAT", "%s:%d" % (n, i), "Sections: DOC-25 the principle tables have the columns %s (no Version, no Flow). Fix: run /workflow-docs render" % " | ".join(NEW))
           for n, t in (("README", readme), ("Home", home), ("Principles", open(os.path.join(folder, "Principles.md"), encoding="utf-8").read() if os.path.exists(os.path.join(folder, "Principles.md")) else ""))
           for i, x in enumerate(t.splitlines(), 1) if x.startswith("| Requirement | Summary") and "| Version | Flow |" in x]
    out += check("README", "front-adopted" if "## The template's principles" in readme else "front", readme) + check("Home", "front", home) + same(readme, home)
    for page in sorted(x[:-3] for x in os.listdir(folder) if x.endswith(".md")):
        kind = "howto" if page.startswith("How-to-use-") else {"Principles": "principles", "Tests": "tests", "Roadmap": "roadmap"}.get(page, "feature" if page in names else "")
        out += check(page, kind, open(os.path.join(folder, page + ".md"), encoding="utf-8").read()) if kind else []
    return out


SCAN = "import sys,json;t=json.load(sys.stdin);sys.path.insert(0,sys.argv[1]);import autorelease;s=autorelease.private_check(sys.argv[2],None,t);print(json.dumps(s));sys.exit(1 if s else 0)"
RENDER = "import argparse,sys;sys.path.insert(0,sys.argv[1]);import render;sys.exit(render.render(argparse.Namespace(check=False,keep=True)) or 0)"


def commit_wiki(top, folder, slug, front=""):
    """The wiki step's one commit: the wiki folder, plus `front` (the README) when it equals a clean render of the committed tree with this folder.
    A modified `front` that differs from that render, or has staged changes, stays dirty: it is named on stdout and the exit is 1."""
    import glob, json, shutil, signal, subprocess, sys, tempfile, time
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_TERMINAL_PROMPT"] = "0"
    git = lambda *a, cwd=top, **kw: subprocess.run(["git", *a], cwd=cwd, env=env, capture_output=True, text=True, **kw)
    dirty = lambda path: git("status", "--porcelain", "--", path).stdout.strip()

    def differs():
        top_real = os.path.realpath(top)
        if os.path.isabs(folder) or not os.path.realpath(os.path.join(top, folder)).startswith(top_real + os.sep):
            return None, "the wiki folder %r is not inside the checkout; nothing was committed" % folder
        if git("diff", "--cached", "--quiet", "--", front).returncode:
            return "has staged changes", ""
        for old in glob.glob(os.path.join(tempfile.gettempdir(), "wikifront-*")):
            try:
                if os.path.isdir(old) and not os.path.islink(old) and time.time() - os.lstat(old).st_mtime > 3600:
                    shutil.rmtree(old, ignore_errors=True)  # a run that was killed
            except OSError:
                pass
        tmp, old = tempfile.mkdtemp(prefix="wikifront-"), signal.signal(signal.SIGTERM, lambda *a: sys.exit(143))
        try:
            tar = os.path.join(tmp, ".wiki-front.tar")
            git("archive", "HEAD", "-o", tar, timeout=300)
            subprocess.run(["tar", "-x", "-f", tar, "-C", tmp], env=env, check=True, capture_output=True, timeout=300)
            os.remove(tar)
            wiki = os.path.join(tmp, folder)
            if not os.path.realpath(wiki).startswith(os.path.realpath(tmp) + os.sep):
                return None, "the wiki folder %r reaches outside the committed tree through a symlink; nothing was committed" % folder
            shutil.rmtree(wiki, ignore_errors=True)
            for f in filter(None, git("ls-files", "-co", "--exclude-standard", "-z", "--", folder).stdout.split("\0")):
                src, dst = os.path.join(top, f), os.path.join(tmp, f)
                if os.path.islink(src):
                    return None, "%s is a symlink, which the private-name scan cannot read; nothing was committed" % f
                if os.path.isfile(src):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst)
            texts = {}
            for dirpath, _, files in os.walk(wiki):
                for n in sorted(files):
                    f = os.path.join(dirpath, n)
                    if not os.path.islink(f):
                        texts["wiki:" + os.path.relpath(f, wiki)] = open(f, encoding="utf-8", errors="replace").read()
            rel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-release", "scripts")
            scan = subprocess.run([sys.executable, "-c", SCAN, rel, top], input=json.dumps(texts), env=env, capture_output=True, text=True, timeout=300)
            if scan.returncode:
                stop = json.loads(scan.stdout) if scan.stdout.strip() else None
                return None, "%s. Fix: %s (%s)" % tuple(stop) if stop else "the private-name scan could not run on the copied wiki folder; nothing was committed"
            url = re.sub(r"//[^/@]*@", "//", git("remote", "get-url", "origin").stdout.strip())
            pre = ["-c", "user.name=loop", "-c", "user.email=loop@localhost", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false"]
            for step in (["init", "-q"], ["remote", "add", "origin", url] if "github.com" in url else [], ["add", "-A"], pre + ["commit", "-qm", "x"]):
                step and git(*step, cwd=tmp, timeout=300)
            scripts = os.path.join(tmp, "skills", "workflow-docs", "scripts")
            done = subprocess.run([sys.executable, "-c", RENDER, scripts if os.path.isdir(scripts) else os.path.dirname(os.path.abspath(__file__))],
                                  cwd=tmp, env=env, capture_output=True, text=True, timeout=600)
            if done.returncode:
                return "could not be rendered from the committed tree", ""
            same = open(os.path.join(tmp, front), "rb").read() == open(os.path.join(top, front), "rb").read()
            return ("" if same else "differs from a render of the committed tree"), ""
        except (OSError, subprocess.SubprocessError, ValueError):
            return "could not be rendered from the committed tree", ""
        finally:
            signal.signal(signal.SIGTERM, old)
            shutil.rmtree(tmp, ignore_errors=True)

    why, refused = differs() if front and dirty(front) else ("", "")
    if refused:
        print("WIKI_FRONT_REFUSED: " + refused)
        return 1
    keep = [folder] if dirty(folder) else []
    keep += [front] if front and dirty(front) and not why else []
    if keep:
        staged = git("diff", "--cached", "--name-only", "--", *keep).stdout.strip()
        git("add", "--", *keep)
        done = git("commit", "-m", "Wiki: update pages for " + slug, "--", *keep)
        if done.returncode:
            staged or git("reset", "-q", "--", *keep)
            print("REFUSED: the wiki commit failed: " + (done.stderr or done.stdout).strip()[:300])
            return 1
        print("COMMITTED the wiki pages for %s%s" % (slug, " and %s (equal to a clean render, so an edit that matches it is its own text)" % front if front in keep else ""))
    if why:
        print("WIKI_FRONT_DIRTY: %s %s, so the wiki commit left it. Fix: commit or revert the extra edits (or commit the data they come from), "
              "then run wiki.py prepare %s --commit again (nothing was committed for that file; safe to rerun)" % (front, why, slug))
    return 1 if why else 0
