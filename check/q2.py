"""Second set: the reading round 13 will use, new batches against the not-checked rule, forward widths. From a full clone's root: q2.py <design folder>."""
import sys, json, re, subprocess, statistics as st; from collections import Counter
sys.path.insert(0, sys.argv[1]); import one_date as o
T = o.load(); left = o.left
print("## derived reading, as designed, 1.65 in sample")
for n in (10, 11):
    for k, P in o.parts(T["derived"][n]).items():
        ok = [p for p in P if not o.reasons(p)]; h = [o.early(p) <= left(p) <= 1.65 * o.likely(p) for p in ok]
        print(n, k, "dated", len(ok), "of", len(P), "held", sum(h), "| closed after D2 by h, median", [round(st.median(x)) for x in [[left(p) - 1.65 * o.likely(p) for p in ok if left(p) > 1.65 * o.likely(p)]] if x], "| carry fires", sum(p["carries72"] > 0 for p in P), "| E held", sum(o.early(p) <= left(p) for p in P if o.early(p)), "of", sum(bool(o.early(p)) for p in P))
print("round 12 carry fires, derived", sum(p["carries72"] > 0 for p in T["derived"][12]), "written", sum(p["carries72"] > 0 for p in T["written"][12]), "of", len(T["written"][12]))
print("## forward test at the same factor for the range and the roster-free range, round 11 middle")
r10 = [p for p in T["written"][10] if not o.reasons(p)]; k = o.quant([left(p) / o.likely(p) for p in r10], .8); q = [left(p) for p in r10]; lo, hi = o.quant(q, .1), o.quant(q, .9)
for part, P in o.parts(T["written"][11]).items():
    ok = [p for p in P if not o.reasons(p)]
    print(part, "range at", round(k, 2), round(o.share(lambda p: o.early(p) <= left(p) <= k * o.likely(p), ok), 2), "width d", round(st.median(k * o.likely(p) - o.early(p) for p in ok) / 24, 1), "| roster-free", round(o.share(lambda p: lo <= left(p) <= hi, ok), 2), "width d", round((hi - lo) / 24, 1))
print("## dated points at which a batch had joined the open list within the last 6, 24 and 72 h (a new batch has no check)")
R = o.lib(); REF = {10: "refs/tags/archive/handoff/audit-r10-roster", 11: "origin/handoff/audit-r11-roster", 12: "origin/handoff/audit-r12-roster"}
def names(n, c, cache={}):
    if c not in cache: cache[c] = o.state(json.loads(o.git(".", "show", f"{c}:{o.path(n)}")), {}, "written")["todo"]
    return cache[c]
for n, ref in REF.items():
    H = o.history(".", ref, n); at = lambda t: ([x for x in H if x[0] <= t] or H[:1])[-1][1]
    ok = [p for p in T["written"][n] if not o.reasons(p)]
    print(n, "dated", len(ok), {h: sum(bool(names(n, at(p["t"])) - names(n, at(p["t"] - h * 3600))) for p in ok) for h in (6, 24, 72)}, "median open", st.median(p["open"] for p in ok))
print("## done without a commit: kinds")
for n, ref in REF.items():
    G = json.loads(o.git(".", "show", f"{o.history('.', ref, n)[-1][1]}:{o.path(n)}"))["groups"]
    x = [g for g in G if (g.get("resume") or {}).get("stage") in ("done", "rca-done") and not re.fullmatch("[0-9a-f]{7,40}", str(g["resume"].get("commit") or ""))]
    print(n, len(x), dict(Counter(str(g.get("kind")) for g in x)), "commit field:", dict(Counter("empty" if not g["resume"].get("commit") else "other text" for g in x)), "with files", sum(bool(g.get("files")) for g in x), "unmarked carries on", sum(bool(R.pending_carries(g, {})) for g in x))
