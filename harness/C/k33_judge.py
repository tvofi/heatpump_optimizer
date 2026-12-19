"""Verifier C, D9-k3-3 judge.  cwd = clean tree root, PYTHONPATH=tests/hastub.
  python3 k33_judge.py synth                 -> stress.solve_cpu_median/over_verdict on synthetic ratios, and record-table arithmetic
  python3 k33_judge.py BASE.json HEAD.json   -> every stress CPU/count channel over the scenarios both captures hold:
     work_over_verdict (evals, simulate), kernel_cost_over_verdict, scenario_verdict (ratio vs record x3),
     per-scenario ceiling (solve_ms > live_solve_budget_ratio*unit), sweep budget (sum solve/sum ref > SWEEP_BUDGET_RATIO,
     the non-captured scenarios filled from BASE), solve_cpu_median, calls_over_verdict on calls_population members.
"""
import os, sys, json
root = os.getcwd()
for p in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(root, p))
args = sys.argv[1:]; sys.argv = [sys.argv[0]]
import stress
table = json.load(open("tests/stress_budgets.json"))
combos = stress.sweep_combinations(); labels = [c["label"] for c in combos]
if args[0] == "synth":
    n = len(labels)
    for k in (0, 8, 26, 27, 28, 36, 54):
        inj = set(labels[:k])
        base = {l: {"solve_cpu_ms": 100.0, "evals": 1000, "simulate": 1000} for l in labels}
        obs = {l: (200.0 if l in inj else 100.0) for l in labels}
        m, nj = stress.solve_cpu_median(obs, {l: 1000 for l in labels}, {l: 1000 for l in labels}, base, labels)
        print(f"SYNTH k={k}/{n} at exactly 2.00x, rest 1.00x: median={m:.3f} judged={nj} red={stress.solve_cpu_over_verdict(m)}")
    # with +/-10% noise on the uninjected, worst case: 8 injected at 3.0x
    obs = {l: (300.0 if i < 8 else 100.0 * (1.1 if i % 2 else 0.9)) for i, l in enumerate(labels)}
    base = {l: {"solve_cpu_ms": 100.0, "evals": 1000, "simulate": 1000} for l in labels}
    m, _ = stress.solve_cpu_median(obs, {l: 1000 for l in labels}, {l: 1000 for l in labels}, base, labels)
    print(f"SYNTH k=8 at 3.00x, rest 0.9/1.1x: median={m:.3f} red={stress.solve_cpu_over_verdict(m)}")
    rat = {l: float(table[l]["ratio"]) for l in labels}
    tar = [c["label"] for c in combos if c.get("tariff")]
    tot = sum(rat.values()); st = sum(rat[l] for l in tar)
    live = stress.live_solve_budget_ratio()
    print(f"RECORD mean_ratio={tot/len(rat):.2f} tariff_share_of_sweep_cpu={st/tot:.4f} SWEEP_BUDGET_RATIO={stress.SWEEP_BUDGET_RATIO}")
    for f in (1.6, 2.0, 2.2):
        print(f"RECORD tariff x{f}: sweep_ratio~{(tot+(f-1)*st)/len(rat):.2f} ceiling_hits(>{live:.1f})="
              f"{[l for l in tar if rat[l]*f > live]} scenario_budget_hits={[l for l in tar if stress.scenario_verdict(l, rat[l]*f, table)[0]]}")
    print(f"RECORD tariff factor that trips sweep budget: {1+(stress.SWEEP_BUDGET_RATIO*len(rat)-tot)/st:.3f}; "
          f"that trips the ceiling on the dearest tariff scenario: {live/max(rat[l] for l in tar):.3f}")
    sys.exit()
A, B = (json.load(open(p)) for p in args[:2])
ra, rb = A["rows"], B["rows"]; common = [l for l in labels if l in ra and l in rb]
live = stress.live_solve_budget_ratio(); fired = {k: [] for k in ("work", "kernel", "scenario_budget", "ceiling", "sweep_budget", "median", "calls")}
for l in common:
    a, b = ra[l], rb[l]
    if stress.work_over_verdict(b["evals"], a["evals"]) or stress.work_over_verdict(b["simulate"], a["simulate"]): fired["work"].append(l)
    vouched = max(b["evals"]/a["evals"], b["simulate"]/a["simulate"] if a["simulate"] else 1.0)
    if stress.kernel_cost_over_verdict(b["kernel_ms"], a["kernel_ms"], vouched): fired["kernel"].append(l)
    ratio = b["solve_cpu_ms"]/b["unit_ms"]
    v = stress.scenario_verdict(l, ratio, table)
    if v and v[0]: fired["scenario_budget"].append(l)
    if b["solve_cpu_ms"] > live*b["unit_ms"]: fired["ceiling"].append(l)
    print(f"{l:30s} cpu_ratio_head/base={b['solve_cpu_ms']/a['solve_cpu_ms']:.3f} unit_ratio base={a['solve_cpu_ms']/a['unit_ms']:.1f} head={ratio:.1f} rec={table[l]['ratio']} "
          f"evals={b['evals']/a['evals']:.4f} sim={b['simulate']/max(a['simulate'],1):.4f} kernel={b['kernel_ms']/max(a['kernel_ms'],1e-9):.3f} same_obj={stress.same_basin(b['objective'],a['objective'])}")
full = {l: rb.get(l, ra.get(l)) for l in labels if l in ra or l in rb}
sw_b = sum(r["solve_cpu_ms"] for r in full.values())/sum(r["sample_ms"] for r in full.values())
sw_a = sum(r["solve_cpu_ms"] for r in ra.values())/sum(r["sample_ms"] for r in ra.values())
if len(full) == len(labels) and sw_b > stress.SWEEP_BUDGET_RATIO: fired["sweep_budget"].append("sweep")
covered = [l for l in labels if l in full and stress.same_basin(full[l]["objective"], ra[l]["objective"])] if len(ra) == len(labels) else common
m, nj = stress.solve_cpu_median({l: full[l]["solve_cpu_ms"] for l in covered}, {l: full[l]["evals"] for l in covered},
    {l: full[l]["simulate"] for l in covered}, {l: {"solve_cpu_ms": ra[l]["solve_cpu_ms"], "evals": ra[l]["evals"], "simulate": ra[l]["simulate"]} for l in covered}, covered)
if m and stress.solve_cpu_over_verdict(m): fired["median"].append("median")
for l, h in B["calls"].items():
    b0 = A["calls"].get(l)
    if not b0: continue
    vouched = max(h["evals"]/b0["evals"], h["simulate"]/b0["simulate"] if b0["simulate"] else 1.0)
    tot_h, tot_b = sum(h["calls"].values()), sum(b0["calls"].values())
    v = stress.calls_over_verdict(h["calls"], b0["calls"], vouched)
    print(f"CALLS {l:28s} {tot_h}/{tot_b}={tot_h/tot_b:.4f} vouched={vouched:.4f} red={bool(v)}")
    if v: fired["calls"].append(l)
print(f"RESULT sweep_ratio base={sw_a:.2f} head={sw_b:.2f} budget={stress.SWEEP_BUDGET_RATIO} (scenarios in head-fill: {len(full)}/{len(labels)})")
print(f"RESULT median={m} judged={nj}  live_ceiling={live:.2f}")
print("RESULT fired", {k: len(v) for k, v in fired.items()}, {k: v for k, v in fired.items() if v})
print("RESULT load1 base", A["load1"], "head", B["load1"], "thread_factor", A["thread_factor"], B["thread_factor"])
