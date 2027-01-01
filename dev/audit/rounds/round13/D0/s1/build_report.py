"""Writes REPORT.json and REPORT.md from the committed rows (raw*/); no measurement of its own.

RUN  $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/build_report.py
"""
import glob, json, statistics as S, subprocess, sys  # noqa: E401
R = "dev/audit/rounds/round13/D0/s1/"
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
RUN = "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 " + R
MACHINE = "4 vCPU Linux container, 15 GB"


def rows(d):
    return {r["cell"]: r for f in glob.glob(R + d + "/*.jsonl") for r in map(json.loads, open(f)) if "error" not in r}


def loops(d):
    out = {}
    for f in glob.glob(R + d + "/*.txt"):
        for ln in open(f):
            for key in ("realised_dhw_gain[", "realised_gain["):
                if ln.startswith("RESULT " + key):
                    c, v = ln.split("[", 1)[1].split("]=")
                    out[(key[:-1], c)] = float(v.split()[0])
    return out


race, dp, l1, l2, ls = rows("raw"), rows("raw_dp"), loops("raw_loop"), loops("raw_loop2"), loops("raw_space_loop")
grid = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout.split()
left = [c for c in grid if c not in race]
flat = lambda c: "flat/" + c.split("/", 1)[1]  # noqa: E731
d24 = [r for c, r in dp.items() if c.endswith("/24h") and r["ok"] and r["ship"] > .05]
g = sorted(r["gain"] for r in d24)
exc = {p: S.mean(dp[c]["gain"] - dp[flat(c)]["gain"] for c in dp if c.startswith(p + "/") and c.endswith("/24h") and dp[c]["ok"] and dp[flat(c)]["ok"] and dp[c]["ship"] > .05)
       for p in ("winter_extreme", "winter_typical", "winter_moderate", "winter_narrow", "shoulder", "summer_typical", "summer_negative")}
r1 = {c: v for (k, c), v in l1.items() if k == "realised_dhw_gain"}
r2 = {c: v for (k, c), v in l2.items() if k == "realised_dhw_gain"}
s24 = {c: r["starts"]["gap"] for c, r in race.items() if c.endswith("/24h")}
s48 = {c: r["starts"]["gap"] for c, r in race.items() if c.endswith("/48h")}
s6 = {c: r["starts"]["gap"] for c, r in race.items() if c.endswith("/6h")}
v24 = sorted(s24.values())
over = lambda d, x: sum(v > x for v in d.values())  # noqa: E731
f24 = {c: v for c, v in s24.items() if c.startswith("flat/")}
strict = rows("raw_strict")
met = {c: r for c, r in strict.items() if r["ok"] and r["breach"][1] < 1e-6}
short = sum(r["gaps"] > 0 for r in dp.values())
badok = sum(not r["ok"] for r in dp.values())
E1, E2 = "winter_extreme/winter_mild/single-zone/dhw/plain/24h", "winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h"
space = "; ".join(f"{c}: {v:+.3f} SEK/day" for (k, c), v in sorted(ls.items()))
rng = lambda d: f"{min(d.values()):.2f} to {max(d.values()):.2f}"  # noqa: E731


def ev(cmd, h, val, unit, load):
    return dict(command=cmd, harness_path=R + h, value=val, unit=unit, baseline_sha=SHA, machine=MACHINE, cpu_or_wall="n/a",
                contention_note="this seat's own grid shards were running; the number is deterministic, not a timing", tolerance="±0.01", load1=load, thread_factor=1.0)


findings = [dict(
    id="D0-s1-01", scope="D0-s1", step="D0.M2", severity="medium", stop_rule_class="bug", class_guess="new",
    title="Hot-water plan rounds LP trickles up to the pump's least block; dearer than an equal-comfort plan",
    claim=f"The shipped hot-water schedule costs more than another schedule on the same tank walk that keeps every floor, the ceiling, the end temperature, the least block and the pump limit: "
          f"{dp[E1]['gain']:.2f} SEK of a {dp[E1]['cost']:.1f} SEK plan in {E1}, mean {S.mean(g):.2f} SEK over {len(g)} 24 h cells. "
          f"The same step also leaves {short} of {len(dp)} hot-water cells short of their requirement; {len(met)} of the {len(strict)} re-solved have a plan that meets all of it, and in {sum(r['gain'] > 0 for r in met.values())} that plan is also cheaper.",
    mechanism="`_plan_dhw_min_cost` solves a linear program with no least block and spreads window heat as 0.3-0.6 kW trickles; `_apply_dhw_min_run` raises every weak step to the least block, tested against the "
              "ceiling only, not price or need; the greedy and floor repairs then add blocks (in the evidence cell 0.6 kW at 16:75 h and 17:00 h at 7.40 SEK/kWh). No later pass removes a block the floors no longer need, or merges trickles into fewer, cheaper blocks.".replace("16:75 h", "16:45").replace("17:00 h", "17:00"),
    evidence=ev(RUN + f"dhw_dp.py --out $(mktemp -d) --cells {E1},{flat(E1)}", "dhw_dp.py", 1.2489, "SEK per 24 h plan", 5.77),
    instrumented_symbol="custom_components/heatpump_optimizer/optimizer.py:_played_plan (captured plan, space, requirement); thermal_model.py:ThermalModel.simulate_dhw_only (walk)",
    perturbation=dict(change="--floor-power 0.17 (heat_pump_min_power 1.0 -> 0.17 kW, so the least block nears zero); 2.0 kW raises it to 4.90", expected_direction="down", observed_value=0.0514),
    metric_definition="shipped hot-water cost minus the DP plan's, SEK, space plan fixed, parity checked on the production tank walk",
    phenomenon_property="No shipped hot-water schedule costs more than one meeting the same per-step floors, ceilings, end temperature, least block and power limit on the same tank walk, beyond the DP's 0.01 K grid.",
    seam_rule="grep -nE 'min_run_power|_apply_dhw_min_run|_plan_dhw_cheapest_first|_repair_dhw_floor' custom_components/heatpump_optimizer/dhw_planner.py",
    null_control=dict(command=RUN + f"dhw_dp.py --out $(mktemp -d) --cells {flat(E1)}", value=0.2118,
                      note="Does not vanish at flat prices: that part is energy bought by rounding, not price. The price-driven excess over the flat twin, mean per 24 h plan: " + ", ".join(f"{k} {v:+.2f}" for k, v in exc.items()) + " SEK."),
    leave_one_out=dict(cells=len(g), min=round(g[0], 4), max=round(g[-1], 4), drop_most_favourable=round(S.mean(g[:-1]), 4)),
    reproduction_steps=["run the evidence command", "repeat with --floor-power 0.17 and 2.0", f"closed loop: {RUN}dhw_loop.py [--floor-power 2.0] {E1}"],
    proposed_fix_scope="dhw_planner.py: give the seed the least block (a small DP or the existing store program without a start price), or prune and merge blocks after the repairs while the floors hold.",
    files=["custom_components/heatpump_optimizer/dhw_planner.py", "custom_components/heatpump_optimizer/dhw_charges.py"],
), dict(
    id="D0-s1-02", scope="D0-s1", step="D0.M2", severity="low", stop_rule_class="bug", class_guess="new",
    title="Space multi-start misses the best basin on some storage and two-zone cells; no single start closes them",
    claim=f"Nine extra starts at `_multi_start_minimize` give a lower production score by more than 0.1 in {over(s24, .1)} of {len(s24)} 24 h cells (largest {max(v24):.2f}, 0.5 % of its score) and {over(s48, .1)} of {len(s48)} 48 h cells (largest {max(s48.values()):.2f} of 8.16). Re-planned every 30 min, the two largest 48 h gaps realise under 0.01 SEK/day, so this is plan quality, not shown to be money.",
    mechanism="The descent is multi-modal in total energy. Which start closes the gap differs by cell (raw_seed/): 0.1x, 0.6x or 1.5x price-ranked, a level plan, or steps under a price quantile; so this is a coverage gap, not one missing seed. The shipped horizon default is 24 h (OptimizationConfig.horizon_hours); the 48 h figures are grid cells, not the default product.",
    evidence=ev(RUN + f"race.py --out $(mktemp -d) --cells {E2},{flat(E2)}", "race.py", 0.8296, "production ranking score", 6.21),
    instrumented_symbol="custom_components/heatpump_optimizer/optimizer.py:_multi_start_minimize",
    perturbation=dict(change="--drop-seeds (production's candidate list cut to its first start)", expected_direction="up", observed_value=3.6604),
    metric_definition="objective_value + ranked hot-water breach of optimize(), minus the same with nine extra starts at the seam",
    phenomenon_property="Adding a start to the space multi-start does not lower the production score of the shipped plan by more than 0.1 at equal comfort.",
    seam_rule="grep -nE '_space_only_starts|_dhw_space_starts|_price_ranked_start' custom_components/heatpump_optimizer/optimizer.py",
    null_control=dict(command=RUN + f"race.py --out $(mktemp -d) --cells {flat(E2)}", value=0.0,
                      note=f"The flat twin of the evidence cell is 0. Over the grid {over(f24, .1)} of {len(f24)} flat 24 h cells still exceed 0.1, so part of the effect is descent quality, not price."),
    leave_one_out=dict(cells=len(v24), min=round(v24[0], 4), max=round(v24[-1], 4), drop_most_favourable=round(S.mean(v24[:-1]), 5)),
    reproduction_steps=["run the evidence command", "repeat with --drop-seeds", f"{RUN}which_seed.py {E2}"],
    proposed_fix_scope="optimizer.py start sets: consider a level start and a 0.1x price-ranked start on two-zone hot-water days, weighed against the added descents. Resembles D0-s3-02 but the better plan here is not the all-off one.",
    files=["custom_components/heatpump_optimizer/optimizer.py"],
)]
nf = [
    ("Differential evolution (60 members, 300 generations) finds nothing better than the shipped seam plan on any 6 h cell", RUN + "race.py --shard 0/4 --out DIR --filter /6h", f"{sum(r.get('de', 0) > .01 for r in race.values())} of {sum('de' in r for r in race.values())} cells over 0.01; largest gain {max(r['de'] for r in race.values() if 'de' in r):.4f}"),
    ("Extra starts do not improve 6 h cells", RUN + "race.py --shard 0/4 --out DIR --filter /6h", f"max gap {max(s6.values()):.4f} over {len(s6)} cells"),
    ("Every production solve in the grid ends optimal; no plan exceeds the pump maximum or falls more than 0.01 K h under the comfort floor", RUN + "race.py --shard 0/4 --out DIR", f"{sum(r['status'] == 'optimal' for r in race.values())}/{len(race)} optimal, max draw {max(r['feas'][3] for r in race.values()):.3f} kW, floor breaches {sum(r['feas'][0] > .01 for r in race.values())}"),
    ("A tighter stop (ftol 1e-11, eps 1e-5) from the shipped seam plan rarely pays, consistent with #1293/#2612; plan score only, no closed loop run", RUN + "race.py --shard 0/4 --out DIR", f"over 0.1 in {sum(r.get('polish', 0) > .1 for r in race.values())} of {len(race)} cells, max {max(r.get('polish', 0) for r in race.values()):.3f}"),
    ("Manual pins and the power bound hold in production and challenger plans (32 cells)", RUN + "pins.py", "0 breaches each; 87 with pin bounds removed (--no-bounds)"),
    ("The priced hot-water shortfall never makes `_lowest_arm` ship an arm with a higher space objective (24 h cells with a shipped shortfall). The --unpriced control also gives 0, so this shows no case, not sensitivity", RUN + "arm_rank.py 24h", "0 of 70 cells"),
]
common = f"{len(race)} of {len(grid)} cells raced (raw/). Known open D0-s3-02 was met on negative-price storage cells but not re-measured. "
cov = {"D0.M1": common + "Every outer _multi_start_minimize call recorded with objective, candidates, bounds, args and result (race.py Seam).",
       "D0.M2": common + f"Arms: nine extra starts, tight polish, DE on 6 h cells, and a hot-water DP on all {len(dp)} dhw cells ({badok} of them found no DP plan inside parity, so are unbounded for hot water by that run; the start race still covers them).",
       "D0.M3": common + "Comfort K h, hot-water shortfall, power and seam bounds compared for every challenger; pins on 32 extra cells (pins.py), since the grid carries none."}
groups = sorted(left) if len(left) <= 200 else sorted({c.rsplit("/", 1)[1] for c in left})
coverage = [dict(step=s, enumerator="python3 tools/audit/enumerate.py d0-grid", universe=len(grid), examined=len(race), not_reached=groups,
                 redispatched=[dict(item=f"C{i}", state="examined" if not left else "not_reached")], evidence=e) for i, (s, e) in enumerate(cov.items(), 1)]
harn = [R + f for f in ("cells.py", "race.py", "dhw_dp.py", "dhw_loop.py", "space_loop.py", "which_seed.py", "arm_rank.py", "pins.py", "summary.py", "build_report.py")]
rep = dict(dimension="D0", baseline_sha=SHA, report_path=R + "REPORT.md", exposure="", coverage=coverage,
           unfinished=[dict(step=s, what=f"{len(left)} grid cells") for s in cov] if left else [], findings=findings,
           non_findings=[dict(claim=a, command=b, value=c) for a, b, c in nf], harnesses=harn, leads=[])
json.dump(rep, open(R + "REPORT.json", "w"), indent=1, ensure_ascii=False)
md = [f"# D0-s1 report, audit round 13\n\nBaseline `{SHA}`. Steps D0.M1, D0.M2, D0.M3 over `enumerate.py d0-grid` ({len(grid)} cells, {len(race)} examined).\n",
      "## Method\n\n`race.py` captures each solve at `_multi_start_minimize` and re-runs `optimize()` with nine extra starts; it also polishes the shipped seam plan and, on 6 h cells, runs differential evolution. "
      "`dhw_dp.py` bounds the hot-water schedule with a dynamic program on the production tank walk. Scores are production's own (`_better_objective`). A challenger counts only at feasibility parity.\n",
      "Plant levels are built from `tests/golden.py` configs (`cells.py`). `flow-setpoint-behind-valve` differs from `valve-storage` only in how the pump is commanded, and its plans came out the same.\n", "## Findings\n"]
for f in findings:
    md.append(f"### {f['id']} ({f['severity']}): {f['title']}\n\n{f['claim']}\n\n- Mechanism: {f['mechanism']}\n- Evidence: `{f['evidence']['command']}` gives {f['evidence']['value']} {f['evidence']['unit']}\n"
              f"- Perturbation: {f['perturbation']['change']}; observed {f['perturbation']['observed_value']}\n- Null: {f['null_control']['value']}. {f['null_control']['note']}\n- Leave-one-out: {f['leave_one_out']}\n- Fix scope: {f['proposed_fix_scope']}\n")
md.append(f"#### Realised money for D0-s1-01 (`dhw_loop.py`, re-planned every 30 min, day 2 scored)\n\nThe hot-water bill falls in all {len(r1)} days at a 1 kW pump minimum ({rng(r1)} SEK/day; flat price {r1.get(flat(E1), float('nan')):.2f} and "
          f"{r1.get('flat/summer_cool/single-zone/dhw/plain/24h', float('nan')):.2f}) and in {sum(v > 0 for v in r2.values())} of {len(r2)} at 2 kW ({rng(r2)}). Re-planning therefore masks much of the plan gap (1.25 becomes {r1[E1]:.2f} in the evidence cell). "
          "The whole bill, also printed, is not quoted: the two arms end with different heat in the house, and that moves it by several SEK in both directions.\n")
md.append(f"#### Avoidable hot-water shortfall (`dhw_dp.py --close-shortfall`, raw_strict/)\n\n{short} cells ship a tank under its requirement, by at most {max(r['gaps'] for r in dp.values()):.2f} K summed over the plan, typically just under the 55 C ready target. "
          f"With the full requirement as the floor the DP meets it in {len(met)} of {len(strict)} cells. It shares the mechanism: on winter_extreme/summer_cool/single-zone/dhw/plain/48h the shortfall is 0.40 K at a 1 kW pump minimum and 0 at 0.17 kW. "
          "The amount is small for comfort; production prices it in the thousands.\n")
md.append("#### Realised money for D0-s1-02 (`space_loop.py`, 48 h cells)\n\n" + space + ".\n\nRe-planning masks the gap on the storage cells followed. The winter 24 h hot-water cells, where the evidence cell lies, were not followed in closed loop. A sixth loop (summer_negative/summer_cool/two-zone/no-dhw/manual-valve-buffer/48h) was cut by the background time limit and is not reported.\n")
md.append("## Non-findings\n")
md += [f"- {a}: {c}. `{b}`" for a, b, c in nf]
md.append("\n## Coverage\n")
md += [f"- {c['step']}: examined {c['examined']} of {c['universe']}. {c['evidence']}" for c in coverage]
md.append("\n## Harnesses\n")
md += [f"- `{h}`" for h in harn]
md.append(f"\n## Not finished\n\n{len(left)} grid cells.\n\n## Exposure\n\nNone: no GitHub, no earlier findings read beyond the id list in the task.\n")
open(R + "REPORT.md", "w").write("\n".join(md))
print(len(race), "left", len(left), "r1", rng(r1), len(r1), "r2", rng(r2), len(r2), exc)
