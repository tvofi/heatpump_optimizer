"""The derived reading with the rule of handoff-wip/r13-derived-done fef53619c5 for a `done` that records no commit: it reads open unless a carry is
marked implemented. From a full clone's root: q3.py <design folder>. Differs from the note's `derived` arm in that one rule."""
import sys, os, statistics as st, re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.abspath(sys.argv[1])); import one_date as o, extract as x
base = o.state
def state(roster, legacy, reading):
    if reading == "derived":
        R = o.lib()
        for g in roster["groups"]:
            r = g.get("resume") or {}
            if r.get("stage") in R.DONE_STAGES and not R.SHA_RE.match(str(r.get("commit") or "")) and not any("[implemented: " in str(c) for c in g.get("carry") or []):
                r["stage"] = "carries-open"
    return base(roster, legacy, reading)
o.state = state; o.READINGS = ("derived",)
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as e: rows = [r for z in e.map(x.one, x.ROUNDS) for r in z]
    for n in (10, 11, 12):
        P = [{**r["derived"], "close": r["close"]} for r in rows if r["round"] == n and r["full_window"]]
        for k, Q in (o.parts(P).items() if n < 12 else [("open", P)]):
            ok = [p for p in Q if not o.reasons(p)]
            print(n, k, "dated", len(ok), "of", len(Q), "| held at 1.65", "" if n == 12 else f"{sum(o.early(p) <= o.left(p) <= 1.65 * o.likely(p) for p in ok)}", "| D1 miss h", "" if n == 12 or not ok else round(o.miss(o.likely, ok)), "| open at the last point", Q[-1]["open"], "| carry fires", sum(p["carries72"] > 0 for p in Q))
