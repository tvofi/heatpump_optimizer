"""Aggregate R12-pre D0 slice 3's race / decomp_oracle / loop outputs (not a harness).

Usage (from the export root): python3 dev/audit/rounds/r12pre/D0/k3/stats.py
Prints per-price gap counts, relative gaps, leave-one-out, the flat null, M7/M8 tallies.
"""
import json, os, statistics, collections, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PRICES = ("summer_typical", "summer_negative", "shoulder", "flat")
EPS = 1e-4


def rows(p):
    p = os.path.join(HERE, p)
    if not os.path.exists(p):
        return []
    out = {}
    for line in open(p):
        r = json.loads(line)
        out[r["cell"]] = r
    return list(out.values())


def race():
    rs = rows("race_out/cells.jsonl")
    ok = [r for r in rs if "error" not in r]
    print(f"RACE examined={len(rs)} ok={len(ok)} errors={len(rs)-len(ok)}")
    by = collections.defaultdict(list)
    for r in ok:
        p = r["cell"].split("/")[-1] if r["cell"].startswith("coord/") else r["cell"].split("/")[0]
        ship = [c for c in r.get("calls", []) if c.get("ships")]
        prod = ship[0]["prod"] if ship else None
        g = r.get("cell_gap", 0.0) or 0.0
        rel = g / abs(prod) if prod else 0.0
        s0 = any(c.get("step0_differs") for c in ship)
        by[p].append((r["cell"], g, rel, s0, prod, ship[0].get("best_arm") if ship else None))
    for p in PRICES:
        v = by[p]
        gaps = [x for x in v if x[1] > EPS]
        g1 = [x for x in v if x[2] > 0.01]
        rels = sorted([x[2] for x in v], reverse=True)
        mean = statistics.mean(rels) if rels else 0
        loo = statistics.mean(rels[1:]) if len(rels) > 1 else 0
        arms = collections.Counter(x[5] for x in gaps)
        print(f"  {p}: n={len(v)} gap>{EPS}={len(gaps)} rel>1%={len(g1)} step0_differs={sum(x[3] for x in gaps)} "
              f"mean_rel={mean:.5f} drop_max_mean_rel={loo:.5f} max_rel={rels[0] if rels else 0:.4f} arms={dict(arms)}")
        for x in sorted(v, key=lambda x: -x[2])[:5]:
            print(f"     {x[0]} gap={x[1]:.4f} rel={x[2]:.4f} step0={x[3]} arm={x[5]}")
    # per-plant breakdown of relative gaps
    pl = collections.defaultdict(list)
    for p in PRICES:
        for x in by[p]:
            if not x[0].startswith("coord/"):
                pl[(x[0].split("/")[4], p == "flat")].append(x[2])
    for k in sorted(pl):
        v = pl[k]
        print(f"  plant={k[0]} flat={k[1]} n={len(v)} rel>0.1%={sum(1 for a in v if a > 1e-3)} mean_rel={statistics.mean(v):.5f}")


def decomp():
    rs = rows("decomp_out/cells.jsonl")
    ok = [r for r in rs if "error" not in r]
    print(f"DECOMP examined={len(rs)} ok={len(ok)} errors={len(rs)-len(ok)}")
    errs = collections.Counter(r["error"][:90] for r in rs if "error" in r)
    for e, n in errs.most_common(5):
        print("   err", n, e)
    co = [r for r in ok if r.get("co_optimize_calls")]
    pos = [r for r in co if r.get("decomp_delta", 0) > 1e-6]
    print(f"  M7a co_optimize_cells={len(co)} decomp_positive={len(pos)} max={max([r['decomp_delta'] for r in co] or [0]):.5f}")
    for r in sorted(pos, key=lambda r: -r["decomp_delta"])[:8]:
        print(f"     {r['cell']} delta={r['decomp_delta']:.4f} prod={r['prod_objective']:.3f} extra={r.get('iter_extra_adopted')}")
    mv = [r for r in ok if r.get("credit_plan_l1_kwh", 0) > 1e-3]
    dump = [r for r in ok if r.get("tail_kwh_nocredit", 0) < r.get("tail_kwh_credit", 0) - 1e-3]
    rev = [r for r in ok if r.get("tail_kwh_nocredit", 0) > r.get("tail_kwh_credit", 0) + 1e-3]
    br = [r for r in ok if r.get("tail_breach_nocredit", 0) > r.get("tail_breach_credit", 0) + 1e-3]
    print(f"  M7b plan_moved={len(mv)} tail_dump={len(dump)} tail_reversed={len(rev)} tail_breach_worse={len(br)}")
    for p in PRICES + ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate"):
        v = [r for r in ok if r["cell"].split("/")[0] == p and "regret" in r]
        both = [r for r in v if r.get("real_breach_below_Kh", 1) <= 1e-3 and r.get("same_breach_below_Kh", 1) <= 1e-3]
        rb = [r for r in v if r.get("real_breach_below_Kh", 0) > 1e-3]
        reg = sorted([r["regret"] for r in both], reverse=True)
        share = [r["regret"] / r["C_real"] for r in both if r.get("C_real", 0) > 0.5]
        print(f"  M8 {p}: n={len(v)} both_hold={len(both)} prod_breach_on_plant={len(rb)} "
              f"regret_mean={statistics.mean(reg) if reg else 0:.3f} drop_max={statistics.mean(reg[1:]) if len(reg)>1 else 0:.3f} "
              f"max={reg[0] if reg else 0:.3f} share_mean={statistics.mean(share) if share else 0:.4f} "
              f"gap_K={statistics.mean([r.get('model_gap_end_room_K',0) for r in v]) if v else 0:.3f}")


def loop():
    for f in sorted(os.listdir(os.path.join(HERE, "loop_out"))) if os.path.isdir(os.path.join(HERE, "loop_out")) else []:
        rs = rows("loop_out/" + f)
        print(f"LOOP {f} n={len(rs)}")
        for r in rs:
            print("   ", json.dumps({k: v for k, v in r.items() if not isinstance(v, (list, dict))})[:400])


if __name__ == "__main__":
    race(); decomp(); loop()
