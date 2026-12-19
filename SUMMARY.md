STATUS: FINAL

# R12 pre-intake verifier, D0 (price optimality), lens 3 of 3 (V3 reach and class)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree per finding. The input was every finding on r12pre/find/D0-k1, -k2 and -k3: three findings, one per slice. Security or privacy findings dropped: 0.
Every finder harness was re-run as its header states. The numbers below are objective values, which load does not change. load1 ran 1.0 to 4.2 because the box was shared, and thread_factor was 1.000.

| id | verdict | severity (V3) | class (V3) |
|---|---|---|---|
| D0-k1-1 | confirm | medium | bug |
| D0-k2-1 | confirm | medium | bug |
| D0-k3-1 | refute (to the judge) | low | hygiene |

## D0-k1-1: no high constant-level start in the space start sets
- **Harness:** reproduced to 1e-6. Base J readings: 106.856303, 131.359434, 71.945885; flat 108.459112 and 76.363639.
- **Perturbation (startset.patch):**
  - twozone-dhw-24h winter_moderate: 106.856303 -> 106.021341 (0.781 %)
  - winter_extreme: 131.359434 -> 130.876645 (0.368 %)
  - coord_two_zone winter_moderate: 71.945885 -> 71.610675 (0.466 %)
- **Null control:** both flat cells read 0.000 %.
- **Reach:** the coordinator path `async_run_optimization` reaches this. The stub inlines only `_await_optimize`. Two-zone is a config-flow option.
- **MPC warm seed:** seeding base production with its own previous plan ships 106.856303 again, so re-planning does not recover the gap.
- **Seam rule is incomplete:** the grep misses the inline warm-start set `[*extra_starts, guess]` at optimizer.py:5256. That set feeds `_multi_start_minimize` through `_relaxed_plans` for the space re-solves.
- **Fix caveat, reproduced:** on thermal_model.py/winter_narrow/wood-coil, J + dhw_breach_cost goes 1411.99 -> 1417.44, which is worse. The fix as written breaks hot-water parity there.

## D0-k2-1: space-only ladder misses a basin (two-zone, no DHW, manual valve)
- **Closed loop:** 1.2529 % (Jr 84.9319 -> 83.8678; bill 58.589 -> 52.668 SEK; room deficit 0 -> 0).
- **One-shot:** 0.7250 %.
- **Perturbation:** RACE_SEEDS_OFF=1 gives 0.0 in the closed loop, so the finding is not void.
- **Null control:** flat prices give 0.356 % closed loop and 0.0016 % one-shot.
- **Seam, checked with v3_seam.py:** adding the extra starts only to `_optimize_space_only` calls reproduces the full gap. So `_space_only_starts` is the right seam.
- **The proposed 0.8x rung recovers little of the closed-loop gap:** production Jr goes 84.9319 -> 84.8655, which is 6 % of the objective gap and 0.55 of 5.92 SEK. The finder's "-> 0.6656 %" was measured against a challenger that had also changed.
- **Reach:** a real config reaches this, with `mixing_valve_mode` set to manual or smart_read. `smart_write` shows no gap, because it runs the hold-schedule pass at optimizer.py:4963.
- **The money comes from one cell:** this cell is the top 1 of 12 parity-held closed loops (range -0.653..1.253 %, mean without the top cell -0.049 %).
- **Seam rule:** the rule lists cells, not code seams. It also skips `_dhw_space_starts`, which has the same 1.0/0.35/0.20 ladder, and it does not apply its own flat-arm clause.

## D0-k3-1: _terminal_cost docstring "breaches the comfort floor at the tail"
- **Harness:** reproduced. Unperturbed 0/40. weak_floor moves it 0/40 -> 1/40 (max 0.0000 -> 0.0659 K-steps). learned_min gives 0/40. The credit arm reads 0. Not void.
- **Why refute: the universe is narrow.** Every cell uses `tests/profiles.house()`, which sets min 17 against target 21, and 34/40 cells are shoulder weather.
- **Valid configurations breach without the credit.** These are configs a real install can set, and the credit-in plan holds 0 in each:
  - shipped DEFAULT_MIN_TEMP 19 with comfort_weight 1.0, 24h winter_cold: 0 -> 0.059 K-steps
  - comfort_weight 0.1, which the slider allows: 0 -> 0.93
  - 6h horizon, min 20.5: 0 -> 0.187
  - morning floor step inside the tail, at the default weight 5.0: 0 -> 0.028
- **What survives:** at most an overstatement in the wording, shared with docs/how-it-works.md:208-211, which the finding omits. The proposed fix ("the floor is held by the comfort penalty") would put a false statement in the code.
- **Harness for the refute:** harness/D0-k3-1/v3_terminal.py. Place it at dev/audit/rounds/r12pre/D0/k3/v3/ next to the finder's d0s3_lib.py and run it from the tree root with PYTHONPATH=tests/hastub. Its outputs are own2.txt and own3.txt.

Per-finding readings, attacks and metric definitions are in verdicts.jsonl. The verifier's own probe harnesses are under harness/.
