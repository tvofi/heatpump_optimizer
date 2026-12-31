"""The division step, as a spike: blocks over shards by measured times, and the check that each block ran exactly once.

    python3 divide.py --self-test
    python3 divide.py --backtest ci.yml.json jobs     the self-test job's steps on main, each run divided by the runs before it

times: {block: [last runs' seconds, each divided by that run's own host factor]}. price = the median of the last KEEP; a block nobody timed is
priced at the upper quartile of its own script's blocks, else of all. Longest first, to the shard that is least full; ties by name, so the same
input gives the same plan on any machine. shards = the total over TARGET, rounded up, within [lo, hi]."""
import collections, heapq, json, math, os, statistics as st, sys
KEEP, TARGET = 5, 900.0


def price(blocks, times):
    known = {b: st.median(times[b][-KEEP:]) for b in blocks if times.get(b)}
    q = lambda v: sorted(v)[max(0, math.ceil(.75 * len(v)) - 1)] if v else 60.0
    by = collections.defaultdict(list)
    for b, s in known.items(): by[b.split("::")[0]].append(s)
    return {b: known.get(b, q(by.get(b.split("::")[0]) or list(known.values()))) for b in blocks}


def divide(blocks, times, lo=1, hi=4, lanes=1, n=None):
    p = price(blocks, times)
    n = n or max(lo, min(hi, math.ceil(sum(p.values()) / lanes / TARGET)))
    h = [(0.0, k) for k in range(1, n + 1)]; out = {k: [] for k in range(1, n + 1)}
    for b in sorted(blocks, key=lambda b: (-p[b], b)):
        w, k = heapq.heappop(h); out[k].append(b); heapq.heappush(h, (w + p[b], k))
    return out


def once(tree_blocks, receipts):
    """The faults of a set of shard receipts [(shard, n, [blocks run])] against the blocks the closing job lists from the tree itself."""
    f, seen = [], collections.Counter(b for _, _, bs in receipts for b in bs)
    ns = {n for _, n, _ in receipts}
    if len(ns) != 1 or sorted(k for k, _, _ in receipts) != list(range(1, max(ns, default=0) + 1)): f.append("shard receipts are not 1..N once each")
    f += [f"never ran: {b}" for b in sorted(set(tree_blocks) - set(seen))]
    f += [f"ran {c} times: {b}" for b, c in sorted(seen.items()) if c != 1]
    f += [f"not a block of this tree: {b}" for b in sorted(set(seen) - set(tree_blocks))]
    return f


def self_test():
    B = [f"a.py::{i}" for i in range(12)] + ["b.py"]
    T = {b: [60.0] * 5 for b in B}; T["b.py"] = [300.0] * 5
    d = divide(B, T, n=3); W = lambda d, p: max(sum(p[b] for b in v) for v in d.values())
    r = [(k, 3, v) for k, v in d.items()]
    ok = {"every block once (null control)": once(B, r) == []}
    r2 = [(k, 3, [b for b in v if b != "a.py::7"]) for k, v in d.items()]
    ok["a planted missing block is named"] = once(B, r2) == ["never ran: a.py::7"]
    ok["a block run twice is refused"] = any("2 times" in x for x in once(B, r + []) or once(B, [(1, 3, d[1] + d[2][:1])] + r[1:]))
    ok["a lost shard is refused"] = "shard receipts are not 1..N once each" in once(B, r[:2])
    ok["a block from another tree is refused"] = any("not a block" in x for x in once(B[:-1], r))
    G = dict(T); G["a.py::0"] = [60, 60, 400, 400, 400]
    g = divide(B, G, n=3); old = W(d, price(B, G)); new = W(g, price(B, G))
    ok[f"a block that grows moves others away by itself ({old:.0f} -> {new:.0f} s)"] = new < old
    S = dict(T); S["a.py::0"] = [60, 60, 60, 60, 900]
    ok["one slow run moves nothing"] = divide(B, S, n=3) == d
    N = B + ["a.py::new"]; ok["a block without a time runs, at its script's upper quartile"] = price(N, T)["a.py::new"] == 60 and once(N, [(k, 3, v) for k, v in divide(N, T, n=3).items()]) == []
    ok["same input, same plan"] = divide(list(reversed(B)), T, n=3) == d
    ok["the count follows the total"] = [len(divide(B, {b: [s] for b in B})) for s in (10, 200, 900)] == [1, 3, 4]
    for k, v in ok.items(): print("ok  " if v else "FAIL", k)
    return 0 if all(ok.values()) else 1


def backtest(runs, jobs):
    from datetime import datetime
    ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    R = sorted((r["created_at"], r["id"]) for r in json.load(open(runs)) if r["event"] == "push")
    hist, res = collections.defaultdict(list), collections.defaultdict(list); fixed = {}
    for _, i in R:
        f = f"{jobs}/{i}-1.json"
        if not os.path.exists(f): continue
        for j in json.load(open(f)):
            if j["name"] != "governance / instrument-self-tests" or j["conclusion"] not in ("success", "failure"): continue
            x = {n: ts(b) - ts(a) for n, a, b, c in j["steps"] if a and b and c != "skipped" and n.startswith(("Show", "Refuse"))}
            if len(x) < 90: continue
            host = sum(x.values()) / 4000.0
            for n in (3, 4):
                if len(res["runs"]) >= 5 * 2:
                    act = lambda d: max(sum(x.get(b, 0) for b in v) for v in d.values())
                    ideal = act(divide(list(x), {b: [s] for b, s in x.items()}, n=n))
                    fixed.setdefault(n, divide(list(x), hist, n=n)); known = {b for v in fixed[n].values() for b in v}
                    fx = act({k: v + ([b for b in x if b not in known] if k == 1 else []) for k, v in fixed[n].items()})
                    res[n].append((act(divide(list(x), hist, n=n)) / ideal, fx / ideal, ideal / 60, sum(x.values()) / 60))
                res["runs"].append(i)
            for b, s in x.items(): hist[b].append(s / host)
    for n in (3, 4):
        v = res[n]; md = lambda k: st.median(a[k] for a in v); p9 = lambda k: sorted(a[k] for a in v)[int(.9 * len(v))]
        print(f"{n} shards, {len(v)} runs: longest shard over the best possible: by the last {KEEP} runs p50 {md(0):.2f} p90 {p9(0):.2f}; a table fixed on the first day p50 {md(1):.2f} p90 {p9(1):.2f}; best shard {md(2):.0f} min of {md(3):.0f} min of work")


if __name__ == "__main__":
    sys.exit(self_test() if sys.argv[1] == "--self-test" else backtest(*sys.argv[2:4]))
