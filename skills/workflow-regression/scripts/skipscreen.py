"""C1975: a row on .loop/regression-skips.tsv starts only when its caller names its id in REGRESSION_RUN_SKIPPED (a comma
list). runs.execute calls hold() first: a row held back is reported SKIPPED "skip list" in the form of a row that exited 77,
and takes no budget or `left` slot."""
import os


def skip_ids(root):
    """The ids of .loop/regression-skips.tsv (comment and blank lines dropped); a missing file is the empty set."""
    try:
        with open(os.path.join(root, ".loop", "regression-skips.tsv")) as handle:
            return {line.split("\t")[0].strip() for line in handle if line[:1] not in ("#", "\n") and line.strip()}
    except OSError:
        return set()


def hold(root, todo, skip_code):
    """(the results of the rows held back, the rows left to run): prints one SKIPPED line per held row."""
    named = {x.strip() for x in os.environ.get("REGRESSION_RUN_SKIPPED", "").split(",") if x.strip()}
    listed = skip_ids(root)
    held = [k for k in todo if k in listed and k not in named]
    results = []
    for key in held:
        print("SKIPPED %s (skip list)" % key, flush=True)
        results.append({"id": key, "state": "SKIPPED", "tail": "skip list", "seconds": 0, "pid": 0, "rc": skip_code,
                        "signal": None, "notrun": False, "env": False})
    return results, [k for k in todo if k not in held]
