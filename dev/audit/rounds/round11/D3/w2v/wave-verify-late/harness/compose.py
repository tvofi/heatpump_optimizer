#!/usr/bin/env python3
"""Compose REPORT.json, verify.json and verify.md for verifier seat D3-w2v from out/ (v1, v2, v3, head, gatecmp).
Command: python3 wave-verify-late/harness/compose.py <seat-dir>"""
import json, re, sys, pathlib
S = pathlib.Path(sys.argv[1]); O = S / "out"
keys = [l.split("\t") for l in open(S / "harness/keys.tsv").read().splitlines() if l.strip()]
mach = open(S.parent / "MACHINE.txt").read()
gc = json.load(open(O / "gatecmp.json")); hnull = json.load(open(O / "head/null.json")) if (O / "head/null.json").exists() else {}
SITE = {"2587": "_valve_two_zone_delivery", "2593": "_valve_two_zone_delivery", "2594": "_valve_two_zone_delivery", "2598": "_valve_two_zone_delivery",
        "2851": "mold_safe_room_floor", "2852": "mold_safe_room_floor", "2854": "mold_safe_room_floor", "2856": "mold_safe_room_floor",
        "2906": "wood_share", "2946": "_wood_share_vec", "2998": "dhw_coil_draw_reduction", "3004": "dhw_coil_draw_reduction",
        "3073": "learner_newton_step", "3080": "learner_newton_step"}
REFS = {"_valve_two_zone_delivery": "thermal_model.py:3963 (_simulate_step_two_zone, throttled branch)",
        "mold_safe_room_floor": "coordinator.py:9211 (_mold_floor_series; rh from _indoor_humidity_value filtered to 0<rh<=100 at coordinator.py:9179; frsi from config, selector 0.3..0.98 at config_flow.py:1774, entry_config finite_float; surface_rh_limit the constant MOLD_SURFACE_RH_LIMIT=0.8, const.py:1224)",
        "wood_share": "thermal_model.py:2570 (_valve_two_zone_delivery two-tank branch, floor_temp=min(T_upper,T_slab); flow_set from mixing_valve.flow_setpoint, == target exactly when outdoor >= target)",
        "_wood_share_vec": "thermal_model.py:4685 (batched trajectory, same flow_set/floor_temp law)",
        "dhw_coil_draw_reduction": "dhw_planner.py:926, thermal_model.py:5009 (setpoint selector 40..65 C, inlet 2..25 C +- seasonal 0..8 C; draw rates from the non-negative draw pattern)",
        "learner_newton_step": "coordinator.py:5840, coordinator.py:5947 (residual finite and |residual|<=HOUSE_LOSS_MAX_RESIDUAL, delta_t>=HOUSE_LOSS_MIN_DELTA upstream; base_u, capacity from parameters)"}
# verifier judgement per key: vote, severity, reach note, V2-number note (all numbers below are pulled from out/)
J = {
 "2288dfa73cab6c1a": ("verify", "medium", True, "two-tank, HP and wood off, stores unable to back their own loss: delivered == 0.0 exactly (delivered = wood_draw + hp_draw is a sum of non-negative terms, so `< 0.0` is never true and this mutant equals GUARD_OFF b341873adae0cf3c on every input: identical V2 diff set). The emitters are then credited their full demand (3.24 + 4.16 kW in V2's two_tank_empty_0) from empty stores."),
 "b341873adae0cf3c": ("verify", "medium", True, "same mechanism and same V2 diff set as 2288dfa73cab6c1a (delivered is never negative): one phenomenon, a dedup pair for the judge."),
 "c4e25319de746716": ("weaken", "low", False, "moves only at dt_hours == 0 (ZeroDivisionError) or dt_hours = 1e-9; every V2 differing row has dt <= 1e-9 (0 of the in-domain rows). dt_hours is the solve's step length, never 0 in production."),
 "db984e8d4acfa08b": ("verify", "medium", True, "single tank, drawn > available > 0 (small or cool buffer, HP off or low): the overdraw scaling is skipped and the emitters take more heat than the store holds (V2 single_short_0: 0.356+0.456 kW -> 3.24+4.16 kW); the docstring's own measured failure (a 10 L tank to -8.04 C) is this path."),
 "884d2aba2bbd5409": ("verify", "medium", True, "single tank with available < 0 (store cannot back its own loss, HP off): emitters keep their full demand instead of 0 (V2 empty_avail_neg_0: 0 -> 3.24+4.16 kW); reached on random in-domain rows too."),
 "a087d5efb15533ce": ("weaken", "low", False, "moves only at available == 0.0 exactly (V2: 4 constructed ties, 0 of 6000 random rows; g46's own 34560-input sweep: 0 differing, g46-h's constructed tie: 0 -> 5.233 kW). The tie needs q_buf_loss to equal stored energy / dt to the bit, which the standing-loss law (0.01 kW/K) never produces at a positive draw."),
 "09412cb43997a47f": ("weaken", "low", False, "moves only for frsi < 0.3 (V2: 384 differing rows, 0 in domain); the config selector bounds frsi to 0.3..0.98, only a hand-edited entry passes entry_config's finite_float."),
 "4c3cfbe1e4ad2a14": ("weaken", "low", False, "moves only for frsi > 0.98 (V2: 490 differing rows, 0 in domain); same selector bound."),
 "5b6489f7860d73b1": ("weaken", "low", False, "moves only for rh > 100 (V2: 469 differing rows, 0 in domain); the only production caller drops any reading outside 0 < rh <= 100 (coordinator.py:9179), so the clamp is unreachable there."),
 "1111a3e5d9c44e3f": ("weaken", "low", False, "moves only at e == 1e-9 exactly (V2: 6 constructed ulp-ties, 0 random); rh ~ 4e-9 % is no sensor reading, and the two floors (-100 vs about -191 C) are both far below any comfort cap, so the floor never binds either way."),
 "67a0550ee998a213": ("weaken", "low", False, "moves at rh <= ~4e-9 % including rh == 0 (V2: 1490 differing, 583 in my domain = rh 0 rows); the caller excludes rh == 0, and the mutant's floor (about -192 C) is as non-binding as the baseline's -100 C."),
 "75b300b2bc47485f": ("weaken", "low", False, "moves only for surface_rh_limit < 0.05 (V2: 843 differing rows, 0 in domain); the only caller passes the constant 0.8, so the clamp is unreachable in production."),
 "6fa8436f09ad7e06": ("verify", "medium", True, "REACHED through the production caller on realistic inputs (out/v3/reach_span.out): outdoor 25 C >= target 23 C makes flow_setpoint return 23.0 exactly; an upper zone reading 23.0 gives floor_temp == flow_set, and with a cold wood tank (18 C) under a warm HP tank (40 C) the mutant raises ZeroDivisionError out of _valve_two_zone_delivery; the null arm (zone 22.9) agrees. Finders claimed low; the consequence (a solve step that raises) earns medium."),
 "968644425a4f97f8": ("verify", "medium", True, "the batched twin of 6fa8436f09ad7e06: same tie (floor_temp == flow_set in region 2) gives a NaN share instead of 0.0 (g46-h probe), which then enters the batched trajectory; reach by the same warm-weather tie as 6fa8436f09ad7e06."),
 "449caa49315447b2": ("weaken", "low", False, "moves only for draw_kw < 0 (V2: 934 differing rows, all negative draws; draw == 0.0 and -0.0 do not move, as g46-h's probe also shows); production draw rates come from a non-negative pattern."),
 "41063896cdb5ea71": ("weaken", "low", False, "moves at dhw_setpoint == inlet_temp (ZeroDivisionError) or within 1e-6 of it; the setpoint selector (40..65 C) and the inlet reference (2..25 C plus at most 8 C seasonal) cannot meet."),
 "b27ac4781778a34a": ("weaken", "low", False, "moves only at capacity == 1e-6 exactly; capacity is a zone thermal mass (kWh/K, order 1..10), never 1e-6."),
 "bed063118e10d683": ("weaken", "low", False, "moves only at base_u == 1e-6 exactly; base_u is a heat-loss coefficient (kW/K, order 0.05..0.3), never 1e-6."),
 "721aca562f60ab2c": ("weaken", "low", False, "moves only for a non-finite target (NaN/inf residual, delta_t or capacity); both callers reject a non-finite residual and a delta_t below the minimum first, and base_u/capacity are finite parameters. If reached, a NaN would enter the persisted learner scale: a real consequence with no measured path."),
}
def v1(key):
    out = []
    for p in sorted((O / "v1").glob(f"*__{key}.json")):
        d = json.load(open(p)); res = [l for l in d["stdout"].splitlines() if l.startswith("RESULT")]
        out.append({"box": d["box"], "rc": d["rc"], "results": res, "wall_s": d["wall_s"], "load1": d["load1_start"]})
    return out
votes, md = [], []
for key, line, kind, boxes in keys:
    vote, sev, reach, why = J[key]
    v1r = v1(key); v2 = json.load(open(O / f"v2/{key}.json")); hd = json.load(open(O / f"head/{key}.json")) if (O / f"head/{key}.json").exists() else None
    g = gc[key]; fn = SITE[line]
    agree = None
    if len(v1r) > 1:
        agree = "both boxes' probes move under the mutant and hold their nulls" if key != "a087d5efb15533ce" else "disagree by construction: g46's grid has no exact tie (0 of 34560), g46-h's constructed tie moves"
    value = "; ".join(f"{x['box']}: " + ", ".join(x["results"][:4]) for x in v1r)
    at_head = None
    if hd:
        at_head = {"site": hd.get("site"), "head_line": hd.get("head_line"), "killed_by_pins": hd.get("killed_by"),
                   "command": "PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/guard_pins.py ; python3 tests/finite_boundary.py (in a worktree of 39c91a61a1 with the one line applied; harness/at_head.py)",
                   "scope": "two pin scripts of the 30-script thermal_model.py closure (tests/closure.py select --files custom_components/heatpump_optimizer/thermal_model.py); the other 28 not run per key"}
    rec = {"id": f"D3-wave-{key}", "key": key, "boxes": boxes.split(","), "vote": vote, "severity": sev,
           "value": value,
           "metric_definition": {"finder": "probe RESULT lines: swept inputs differing baseline vs in-memory one-line mutant (g46 grid probes), or the function's value on the boundary input (g46-h, g47, g47-h probes)",
                                 "verifier": "V2: rows of this verifier's own seeded (random.Random(20261130)) plus constructed input set whose returned value differs between the baseline package and a private copy with the one-line mutant written on disk; split in-domain / out-of-domain by the production callers' input ranges"},
           "method": "V1 probe re-run (harness/run_v1.py), V2 on-disk mutant (harness/v2.py, v2_worker.py), V3 production references and caller guards (read) plus reach_span (harness/v3_reach_span.py) for the span keys, gate records compared (harness/gatecmp.py), at-head pins (harness/at_head.py)",
           "attacks": {"contention": f"counts only; probes run one at a time, load1 {v1r[0]['load1']:.2f}, thread_factor 1 (OPENBLAS_NUM_THREADS=1)",
                       "gate_mode": "every box gated GATE_SCOPE=full GOLDEN_MODE=drift; no mutant record fails more than its own box null (gatecmp.json); the box nulls are red on closure.py selftest, entities.py and harness_headers.py, so a kill by those three is masked: Phase B re-takes on the green-null tree",
                       "grid_artefact": "no aggregate claim (counts over a sweep are not averaged); leave-one-out not applicable",
                       "null_control": "probe nulls 0; V2 null (clean copy vs itself, second process) 0 differing in every function family",
                       "real_ha": "pure function of floats; no tests/ha_contract.py DIVERGENT symbol on the path; reach decided by the production callers' input ranges",
                       "severity": why},
           "reproduced": all(x["rc"] == 0 for x in v1r),
           "independent_value": {"n_rows": v2["n_rows"], "n_differing": v2["n_differing"], "n_differing_in_domain": v2["n_differing_in_domain"],
                                 "constructed_moved": [c[0] for c in v2["constructed"] if c[1] != c[2]][:8]},
           "boxes_agree": agree,
           "reachable": reach, "production_refs": REFS[fn],
           "class": "I1", "seam_rule_enumerates": "no seam_rule on the finding entry (none of the four boxes' gate_survivors rows carries one)",
           "gate_record": {b: {"verdict": x["verdict"], "failed": x["failed"], "extra_vs_box_null": x["extra_vs_box_null"], "log_counts": x["log_count_lines"], "same_counts_as_box_null": not x["log_count_lines_differ"], "wall_s": x["wall_s"], "load1": x["load1"]} for b, x in g.items()},
           "at_head": at_head,
           "should_fail": f"production line custom_components/heatpump_optimizer/thermal_model.py:{line} ({fn}, {kind}); the check that should fail: a direct call of {fn} at the boundary input V2 names, asserting the baseline value"}
    votes.append(rec)
    md.append(f"| D3-wave-{key} | thermal_model.py:{line} {kind} | {','.join(rec['boxes'])} | **{vote}** {sev} | {v2['n_differing']}/{v2['n_rows']} ({v2['n_differing_in_domain']} in domain) | {'yes' if reach else 'no'} | {at_head['site'] if at_head else '-'} / {', '.join(at_head['killed_by_pins'] or []) or 'none' if at_head else '-'} |")
doc = {"seat": "D3-w2v", "dimension": "D3", "round": 11, "baseline": "92d38ecb640bd462f2e19c0814d0f0b7df1ee692", "main": "39c91a61a1e0369ca897c03a7934433ffcdc4196", "votes": votes,
       "head_pin_null": hnull}
json.dump(doc, open(S / "REPORT.json", "w"), indent=1)
json.dump(doc, open(S / "verify.json", "w"), indent=1)
cnt = {}
for v in votes: cnt[v["vote"]] = cnt.get(v["vote"], 0) + 1
open(S / "verify.md", "w").write(f"""# D3 late-box verifier (seat D3-w2v), audit round 11

Box D3L2. 19 keys from the late finder boxes D3-g46, D3-g46-h, D3-g47, D3-g47-h, all thermal_model.py, all gate
verdict RED-AS-NULL on stripped trees with red nulls. Votes: {json.dumps(cnt)}. Class I1 on every key (no mint).

Machine (MACHINE.txt):
```
{mach}```

## Method

- **V1 reproduce.** Every probe of every late box that carries `probe_<key>.py` re-run as its header says
  (`PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 <probe>`) from the root of the baseline tree with main's
  D3 evidence and the four wave dirs overlaid; one at a time (`harness/run_v1.py`, output `out/v1/`). Every probe
  exits 0, every null prints 0, every stated value is reproduced exactly (counts and floats).
- **V2 independent.** `harness/v2.py` writes each key's one-line mutant (from `s1/state/results/complete/<key>.json`,
  refusing a moved line) ON DISK into a private copy of `custom_components/` and runs `harness/v2_worker.py` against
  the clean copy and the mutant copy: the verifier's own seeded inputs (random.Random(20261130), 4000-6000 rows per
  function) plus constructed boundary cases (exact `available == 0.0` ties, stores that cannot back their loss,
  `e == 1e-9` ulp ties, `floor_temp == flow_set`, `dhw_setpoint == inlet_temp`). Metric: differing rows, split
  in-domain / out-of-domain by the production callers' input ranges. Null: clean copy vs itself, 0 in all five families.
- **V3 reach and class.** Production references outside the definition and the guards each caller applies (read);
  `harness/v3_reach_span.py` drives `_valve_two_zone_delivery` with the on-disk 2906 mutant at a warm-weather tie
  (outdoor >= target makes `flow_setpoint` return the target exactly). No finding entry carries a seam_rule. Class I1.
- **Gate.** `harness/gatecmp.py`: every committed mutant gate record against its own box's null and the green null
  (`judge-retake/gates/null.json`). Result: on all 27 box records the failing set is exactly the box null's
  (closure.py selftest, entities.py, harness_headers.py) with identical `N of M ... FAILED` lines; no record shows a
  script beyond the null or a higher count. A kill by those three scripts is masked; Phase B re-takes every gate on
  the green-null tree.
- **At head.** `harness/at_head.py` in a worktree of 39c91a61a1: the site found by its exact text inside the same
  function, the one line applied, `tests/guard_pins.py` and `tests/finite_boundary.py` run (2 of the 30 scripts
  `closure.py select --files custom_components/heatpump_optimizer/thermal_model.py` names; the full closure per key
  was not run). Main's mutation ledger (`tests/mutation_ledger/killed_by/`) names one of these anchors:
  c4e25319de746716's `_valve_two_zone_delivery CLAMP_DROP 11808d14#3`, killed by tests/guard_pins.py.

## Votes

| id | site | boxes | vote | V2 differing (in domain) | reachable | at head: site / killed by pins |
|---|---|---|---|---|---|---|
""" + "\n".join(md) + "\n\nPer-key attacks, reach notes and numbers: `verify.json` (= REPORT.json).\n")
print("composed", len(votes), cnt)
