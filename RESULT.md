COMPLETE, NOT ALL GREEN: all 8 points committed; 4 combi houses miss hot water when driven, and structure.py and one card check are red as on the base. No plan got worse by more than 0.1 %.

# brc-last-five

Code: `handoff-wip/r12-brc-last-five` at b4297b96abca88d9cc337b4df94ca590129fb8e2, on 6b919c7866. No pull request.

## Needs a decision

1. **The combi houses miss hot water.** With the fixtures answering `combi_store`, `tests/setup_outcomes.py --curated-only` drives them and fails 4 of 30: internal_coil 1.1 h, tank_in_tank 1.1 h, hybrid 0.87 h, external_station 1.08 h. The refused houses (6) pass. The self-test stays at 2 of 87 arms red (4 before), both on the hybrid house. No threshold and no fixture number was tuned.
   - The test's house model is part of it: `tests/house_plant.py` (Plant.__init__) sizes a combi store from `buffer_tank_volume` only and leaves out `dhw_tank_volume`.
   - Adding that volume in a probe (`ev/probe3.py`) gives hybrid 0.87 to 0.27 h, uniform 0.78 to 0.13, without the second source 1.1 to 0.77. Not zero, so the rest is unexplained: plant or planner.
   - Hybrid variants (`ev/probe.py`): layered 0.87, uniform 0.78, as the entry migration translates the old box 1.5, separate tanks 0.0.
   Carry: r12-cloud-brc-hotwater

## The points

1. Settled bend (eba4b396f8). The report's pin hunk did not fit this base, so the pin was written anew in guard_pins. `repro/settled_bend.py` at evidence 1: drift upstairs -0.056 to -0.059 K/h before, 0.0 after. The pin fails with the source unpatched (1 of 1096).
   - The 18 scenarios and 25 random houses: 0 of 43 move, bit for bit. None of them carries emitter evidence, so they do not exercise the change.
   - Six houses that do (`ev/bent.py`: radiators over floor heating, evidence 1) all differ; objective, then predicted cost:

| house | objective | predicted cost |
|---|---|---|
| shoulder, hot water | -0.319 % | 8.507 to 8.837 |
| shoulder, space | -0.015 % | 4.695 to 4.664 |
| winter, hot water | 0.000 % | unchanged |
| winter, space | 0.000 % | unchanged |
| mild winter, hot water | +0.030 % | 24.911 to 24.937 |
| mild winter, space | +0.016 % | 18.982 to 16.860 |

2. `_CERT_BARS` limit 0.0016 (ecf77ada9a).
3. Figure redrawn (5870f5178e). The tank ends the afternoon charge warmer and runs about 0.5 K higher through the evening frame; lowest inside a frame 45.1 to 45.6 C, outside 42.9 unchanged. The corner label overlaps a frame label, before and after.
4. External station (944bcb49dd). Named by variant again, plus one assertion on the station's own mark: a card drawing it as a plain tank fails the vessel check.
5. Combi fixtures (8c8f5622e0): `layered`, and `tank_in_tank` for that house. See above.
6. (from the inbox) `combi_store_direct_slab` deleted from strings.json and six translations (d127029e9f); `git grep` found it nowhere else outside audit records.
7. (from the inbox) rating_max_temp and dhw_step_target_c checked again (42725d039d), at 60, 70 and 70 on a store with no pump outlet limit. Mutants killed: hard cap 70 to 75; the step target's return lowered 0.5.
8. (from the inbox) stress.py's softplus verdict retired, the counts printed (9037914a7f). `_mts_pin_descent_topk` fails with the descent's smooth top-k removed.
9. Three comment sentences split (b4297b96ab): comment_ratchet and doc_claims were red on them.

## Whole runs

| script | rc | last line |
|---|---|---|
| tests/optimality.py | 0 | ALL 116 OPTIMALITY CHECKS PASSED |
| tests/doc_claims.py | 0 | ALL 493 checks PASSED |
| tests/card.mjs | 1 | 1 CARD CHECK(S) FAILED |
| tests/setup_outcomes.py --self-test | 1 | SELF-TEST failed (2/87 arms) |
| tests/setup_outcomes.py --curated-only | 1 | curated=30 refused=6 failed=4 |
| tests/guard_pins.py | 0 | ALL 1096 GUARD PIN CHECKS PASSED |
| tests/features_model.py | 0 | ALL 1187 FEATURE CHECKS (MODEL SEAM) PASSED |
| tests/features_plan.py | 0 | ALL 689 FEATURE CHECKS (PLAN SEAM) PASSED |
| tests/physics_metamorphic.py | 0 | ALL 38 PHYSICS METAMORPHIC ORACLES PASSED |
| tests/structure.py | 1 | module_excess_loc 16696 > 16693 |
| tests/comment_ratchet.py | 0 | comment_ratchet: OK |
| tests/closure.py canonical | 0 | closures.json is in the layout |

- card.mjs: the red check is "dragging a shared target moves the member under the press, not its first". The base 6b919c7866 fails it too.
  Carry: r12-cloud-brc-ckpt2
- structure.py: the base's own +3. `handoff-wip/r12-brc-three-lines` (3754bdc440) pays it, on 948da55b12; it is not joined here.
  Carry: r12-cloud-brc-ckpt2

Not run: the full gate, tests/stress.py whole, tests/mutation_table.py, prepr.sh.
