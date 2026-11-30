"""The watch loop's progress lines: what changed since the last pass, and who waits on the owner."""


def tell(runs, seen, told):
    for state in runs():
        now_is = (state.get("status"), state.get("step"), state.get("pr"))
        if seen.get(state["slug"]) != now_is:
            seen[state["slug"]] = now_is
            print("%s %s step=%s pr=%s" % (state["slug"], now_is[0], now_is[1] or "-", now_is[2] or "-"), flush=True)
        ask = state.get("waiting")
        if state.get("status") == "waiting" and ask and state["slug"] not in told:
            told.add(state["slug"])
            print("WAITS ON YOU %s: %s Type: %s" % (state["slug"], ask.get("ask"), " or ".join(ask.get("words", []))),
                  flush=True)
