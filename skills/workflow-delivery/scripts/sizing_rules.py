"""Moved verbatim out of sizing.py so that script stays under package.py's 20 KB cap (v110-main-checks-green); sizing.py imports every name back."""



ORDER = ("small", "medium", "large")


BAD_LEVELS = "SIZING_BAD_LEVELS"


ABSENT = object()  # a row with no `levels` key; `null` is not absent


SIZE_LEVELS = {"small": ("L0", "L1"), "medium": ("L0", "L1"), "large": ("L0", "L1", "L2")}  # when a row has no `levels`


FIXED = ("build-gate", "full-test-run", "leak-readers", "safety-classes")


FIXED_OK = {"full-test-run": ("full", "github")}  # the forms a fixed check may use; every other fixed check accepts only "full" (QUICK-3)


VARIABLE = ("plan-review", "red-team", "review")


def _f(passes, covers, run=""):
    return {"passes": passes, "covers": covers, "run": run, "markers": []}


FORMS = {
    "build-gate": {"full": _f(1, "the build gate passes")},
    "full-test-run": {"full": _f(1, "the full test run passes", "python3 skills/workflow-regression/scripts/regression.py run"),
                      "github": _f(1, "the rows the pull request runs pass on GitHub for the exact head (main's full run proves every other row before the promotion), and the local-only rows pass here",
                                   "python3 skills/workflow-regression/scripts/regression.py run --ids <the local-only rows>")},
    "leak-readers": {"full": _f(2, "two leak readers before any push")},
    "safety-classes": {"full": _f(1, "safety classes ask the owner")},
    "plan-review": {"one-round": _f(1, "one round of plan review"), "full": _f(3, "CEO, design, engineering review")},
    "red-team": {"one-pass-no-rerun": _f(1, "one pass, no rerun"), "full": _f(2, "red team and a rerun")},
    "review": {"normal": _f(1, "one review pass"), "full": _f(2, "review and adversarial")},
}


def levels_of(size, given):
    """The test levels a size runs: its row's list (L0, L1, L2; L0 and L1 always), else the second default."""
    if given is ABSENT:
        return list(SIZE_LEVELS[size]), ""
    show = 'write "levels": ["L0","L1"] (with "L2" if wanted), or remove the key for the default'
    if not isinstance(given, list) or not all(isinstance(x, str) for x in given):
        return None, "%s size %s: levels is not a list; %s" % (BAD_LEVELS, size, show)
    odd = [x for x in given if x not in ("L0", "L1", "L2")]
    gone = [x for x in ("L0", "L1") if x not in given]
    if odd or gone:
        return None, "%s size %s %s; %s" % (BAD_LEVELS, size, "names %s, which is not L0, L1 or L2" % ", ".join(odd)
                                            if odd else "leaves out " + " and ".join(gone), show)
    return list(given), ""


def validate(raw):
    try:
        return _validate(raw)
    except (AttributeError, TypeError):
        return None, "checks_by_size is malformed"


def _validate(raw):
    forms = {c: {f: dict(d) for f, d in fs.items()} for c, fs in FORMS.items()}
    for c, fs in (raw.get("forms") or {}).items():
        for f, d in (fs or {}).items():
            have = FORMS.get(c, {}).get(f)
            if not have or not isinstance(d, dict):
                return None, "form %s of %s is not a shipped form" % (f, c)
            if d.get("passes", have["passes"]) != have["passes"]:
                return None, "form %s of %s changes its pass count" % (f, c)
            forms[c][f].update({k: d[k] for k in ("covers", "run", "markers") if k in d})
    table = {"forms": forms, "levels": {}}
    for size in ORDER:
        row = raw.get(size)
        if not isinstance(row, dict):
            return None, "row %s is missing" % size
        row = dict(row)  # `levels` is read from a copy and is not a check
        table["levels"][size], why = levels_of(size, row.pop("levels") if "levels" in row else ABSENT)
        if why:
            return None, why
        bad = [c for c in FIXED if row.get(c) not in FIXED_OK.get(c, ("full",))] or [c for c in VARIABLE if c not in row]
        if bad:
            return None, "row %s drops or lightens %s (fixed checks must be full)" % (size, bad[0])
        if any(f not in forms.get(c, {}) for c, f in row.items()):
            return None, "row %s names a check or form that is not shipped" % size
        table[size] = row
    return table, ""
