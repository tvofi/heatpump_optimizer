"""The division step, second version (spike): names, prices, plan, receipts and the closing check.

    python3 shards.py --self-test        the review's attacks (its attack.py) in the new receipt form; every one must be CAUGHT

block name   SCRIPT::TITLE#k   k = position among equal titles of that script (1, 2, ...), so two equal titles are two blocks
receipt      {"tree": sha, "shard": k, "of": n, "blocks": [{"name", "checks", "end"}]}; "end" is written after the block's last statement
closing      refuses: a missing, doubled or unknown block (by COUNT), a missing shard, another tree, no end mark, and fewer check
             lines than main's whole run recorded for that block unless the block's own text changed
"""
import collections, heapq, math, statistics as st, sys
KEEP = 5


def block_names(script, titles):
    n = collections.Counter(); out = []
    for t in titles:
        n[t] += 1; out.append(f"{script}::{t}#{n[t]}")
    return out


def good(v):
    """Usable seconds: finite, positive numbers. Anything else is as if it had never been written."""
    return [x for x in v if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x > 0] if isinstance(v, list) else []


def price(blocks, times, committed=None):
    times = times if isinstance(times, dict) else {}
    known = {}
    for b in blocks:
        v = good(times.get(b)) or good([(committed or {}).get(b)])
        # a script that grew moves its blocks after two main runs, not three; one slow run still moves nothing
        if v: known[b] = max(st.median(v[-KEEP:]), min(v[-2:]))
    q = lambda v: sorted(v)[max(0, math.ceil(.75 * len(v)) - 1)] if v else 60.0
    by = collections.defaultdict(list)
    for b, s in known.items(): by[b.split("::")[0]].append(s)
    return {b: known.get(b, q(by.get(b.split("::")[0]) or list(known.values()))) for b in blocks}


def divide(blocks, times, n=2, committed=None):
    p = price(blocks, times, committed)
    h = [(0.0, k) for k in range(1, n + 1)]; out = {k: [] for k in range(1, n + 1)}
    for b in sorted(blocks, key=lambda b: (-p[b], b)):
        w, k = heapq.heappop(h); out[k].append(b); heapq.heappush(h, (w + p[b], k))
    return out


def closing(tree, blocks, receipts, floor, edited=()):
    """Faults of the receipts against the blocks the closing job lists from the tree itself. floor: {block: check lines on main}."""
    f = []
    if not blocks: f.append("the tree lists no block")
    dup = [b for b, c in collections.Counter(blocks).items() if c > 1]
    if dup: f.append(f"block names are not unique: {dup[0]}")
    ns = {r["of"] for r in receipts}
    if len(ns) != 1 or sorted(r["shard"] for r in receipts) != list(range(1, max(ns, default=0) + 1)): f.append("shard receipts are not 1..N once each")
    f += [f"shard {r['shard']}: receipt of tree {r['tree'][:12]}" for r in receipts if r["tree"] != tree]
    ran = [x for r in receipts for x in r["blocks"]]
    have, want = collections.Counter(x["name"] for x in ran), collections.Counter(blocks)
    f += [f"never ran: {b}" for b in sorted((want - have))]
    f += [f"ran too often or not of this tree: {b}" for b in sorted((have - want))]
    for x in ran:
        if x.get("end") is not True: f.append(f"no end mark: {x['name']}")
        lo = floor.get(x["name"])
        if x["name"] not in edited and lo is not None and x["checks"] < lo: f.append(f"{x['checks']} checks, main has {lo}: {x['name']}")
        if lo is None and x["checks"] == 0: f.append(f"a new block without a check: {x['name']}")
    return f


def self_test():
    T0 = "a" * 40; bad = 0
    B = block_names("a.py", [str(i) for i in range(6)]); T = {b: [60.] * 5 for b in B}; F = {b: 40 for b in B}
    def rec(plan, tree=T0, **ch):
        return [{"tree": tree, "shard": k, "of": len(plan), "blocks": [dict({"name": b, "checks": 40, "end": True}, **ch.get(b, {})) for b in v]} for k, v in plan.items()]
    def show(n, faults, want):
        nonlocal bad; hit = bool(faults) == want; bad += not hit
        print(("ok   " if hit else "WRONG"), "red  " if faults else "green", n, faults[:1])
    R = rec(divide(B, T, 3))
    show("null control", closing(T0, B, R, F), False)
    show("a block that stops after 1 of 40 checks, rc 0", closing(T0, B, rec(divide(B, T, 3), **{B[0]: {"checks": 1}}), F), True)
    show("the same with no end mark, all its checks printed", closing(T0, B, rec(divide(B, T, 3), **{B[0]: {"end": None}}), F), True)
    show("fewer checks in a block this head edits (null control)", closing(T0, B, rec(divide(B, T, 3), **{B[0]: {"checks": 39}}), F, edited=[B[0]]), False)
    D = block_names("a.py", ["0", "1", "0"]); FD = {b: 40 for b in D}
    show("two sections with one title, both run (null control)", closing(T0, D, rec(divide(D, T, 2)), FD), False)
    show("two sections with one title, one of them left out", closing(T0, D, rec(divide(D[:2], T, 2)), FD), True)
    show("a receipt of another commit's tree, same block names", closing(T0, B, rec(divide(B, T, 3), tree="b" * 40), F), True)
    show("no block listed and no shard started", closing(T0, [], [], F), True)
    show("no shard started", closing(T0, B, [], F), True)
    show("a lost shard", closing(T0, B, R[:2], F), True)
    show("an empty shard, all blocks elsewhere (null control)", closing(T0, B, rec({1: B, 2: []}), F), False)
    show("a block run twice", closing(T0, B, rec({1: B, 2: B[:1]}), F), True)
    nan = float("nan")
    for n, t in (("empty table", {}), ("zero", {b: [0.] * 5 for b in B}), ("NaN", {**T, B[0]: [nan] * 5}), ("negative", {**T, B[0]: [-900.] * 5}), ("text", {**T, B[0]: ["x"] * 5}), ("not a table", "x")):
        x = divide(B, t, 3, committed={b: 60. for b in B}); lens = sorted(len(v) for v in x.values())
        show(f"times ref: {n} -> plan {lens}", closing(T0, B, rec(x), F) or ([] if lens == [2, 2, 2] else ["unbalanced"]), False)
    G = {**T, B[0]: [60.] * 5 + [660., 660.]}; S = {**T, B[0]: [60.] * 4 + [900.]}
    show("a block that grew by ten minutes counts after two main runs", [] if price(B, G)[B[0]] == 660 else ["late"], False)
    show("one slow run moves nothing", [] if divide(B, S, 3) == divide(B, T, 3) else ["moved"], False)
    print("self-test", "FAILED" if bad else "PASSED"); return bad


if __name__ == "__main__": sys.exit(1 if self_test() else 0)
