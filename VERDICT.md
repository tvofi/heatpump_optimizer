Fix review: merge e4523fb01ef11c4fa62e828865f0caa83367abb3

bus-nonce: 05223ee8be38b4887e568dac023ceb9b

Round 3 of the reviewer seat on #4240. This is a delta review over the reviewed head ee1f4a5ee894e51138e9ff032dee5eaa4f9a22e2 (fix-review.md step 12). From the fourth round a re-cut is owed; this is not the fourth round.

## Prior findings

- **metric-gamed resolved? yes.** At ee1f4a5ee8 the block said the single-zone DHW rows of `tests/stress_budgets.json` were raised for the thermostat 0.20x seed, which won no single-zone cell. The head answers it with the block's second option: it shows a single-zone cell where the seed wins and adds that cell to the race. The single-zone rows and the seed gating are byte-identical to ee1f4a5ee8. The PR's own three-dot diff of `tests/stress_budgets.json` and of `custom_components/heatpump_optimizer/optimizer.py` is the same at both heads (STRESS-ROWS-IDENTICAL-TO-ee1f4a5e; same 36 raises, 0 lowered). `_dhw_space_starts` still carries `ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)` on every zone count, and the 0.35x thermostat seed still runs on two zones only. What changed is the new race cell `away-setback` in `tests/optimality.py`, which is the single-zone golden scenario `away_setback`. I re-ran the prior verdict's own gate20 mutant (ev/mutant_gate20.diff) with `tests/optimality.py` under `cloud-setup.sh --kernels`. It prints `red on SkylakeX Haswell Sandybridge Nehalem`, with `1 of 96 OPTIMALITY CHECKS FAILED` on each kernel. The only failure is `DHW away-setback`, and the gaps are +0.219049, +0.252215, +0.233933 and +0.219118 (ev/optimality_gate20_kernels.log). That matches the comment's "0.219 to 0.252". At the head the same command prints `red on none`, with `ALL 96 OPTIMALITY CHECKS PASSED` on each kernel and `dhw_seed_gap[away-setback] f_prod=90.494591 gap=+0.000000 candidates=6` (ev/optimality_head_kernels.log). So the sixth single-zone start is earned by a pinned plan on every kernel. The race now kills the gate20 mutant, and the single-zone raises price a start that wins a cell. The raises are not how the solver change passes.
- **class-open resolved? yes.** The 9c0110ab block was the flat two-zone first solve 108.632169 against the guess-energy 0.20x seed's 108.459112 on Haswell. Round 2 found it dispositioned and carried. The carry is still live: roster group `R11-D0-GUESS-ENERGY-SEED` is on `handoff/audit-r11-roster` (`dev/programme/rosters/wave-r11-groups.json`) with `after: [R11-D0-SOLVER-BASINS-P2]`, and the body's `## Forward-carry` names it. The race comment now names the group instead of #3785, which settles round 2's comment-stale-carry note. The production delta is nil, so nothing reopens it.

## Raise check

`archscore` reads `Architecture score: dS +0.0000 NULL` (`score.py --diff 9352f485a7` at the head, ev/archscore.txt), which matches the body's Z6. Each raise prices solver CPU per start of `_dhw_space_starts`, not code shape. `_unique_starts` already drops byte-identical starts. No move, share or refactor changes the start count, so payment 8 (code moves) fails for every row below.

Single-zone rows. The sixth start is the thermostat 0.20x seed. Payment 5 (gate20) is red on four kernels, on `away-setback` (above). Payment 6 (gate one of main's five starts off on one zone instead) I re-ran on Haswell with the committed `r11_dhw_start_drop_scan.py` (ev/start_drop_scan_1z_haswell.txt). Each variant ships a worse plan:
- `guess`: golden precip_snow +0.008314.
- `bang`: capacity_tariff +0.071301.
- `half`: race cell flat-48h 166.536939 -> 166.844279, plus capacity_tariff_15min, dhw_cold_tank and shoulder.
- `guess035`: horizon_48h +0.071412 and narrow_band +0.622200.
- `off`: combi cell, direct_flow_carnot +0.151481, flat_prices +0.184535, fuse_guard +0.040719 and start_below_band.

Each matches the body's figure to the digit. I hunted one more payment: truncated-descent screening on one zone. It still pays a partial descent per start. Payment 1 measured that it misses the two-zone basins, and it adds a solver stage rather than improving the code, so it is not a payment.
- Raise flat/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8 failed as above; dS 0)
- Raise heavy_old/shoulder.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise heavy_old/winter.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise light_new/shoulder.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise light_new/winter.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise shoulder/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise summer/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise summer/1z/dhw/fuse-cap.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise summer_negative/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise typical_slab/shoulder.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise typical_slab/winter.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise winter/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise winter_extreme/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise winter_mild/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)

Two-zone rows. The sixth and seventh starts are the thermostat 0.35x and 0.20x seeds. Payment 7 (gate each of the seven starts off on two zones) I re-ran on Haswell (ev/start_drop_scan_2z_haswell.txt): every variant ships a worse plan or turns the race red. `guess`: golden wood_coil +0.019561. `bang`: cells flat 108.632169 -> 108.877598 and priced-stops 88.607258 -> 88.964486. `half`: `1 of 96 OPTIMALITY CHECKS FAILED` (the body's #921 stop-rule check). `guess035`: cell wood-coil-unsensed +0.055895 and golden everything_on +0.378979. `off`: cell wood-coil 102.858791 -> 103.291312. `ref035`: `2 of 96 ... FAILED`, winter_typical +0.758088. `ref020`: `1 of 96 ... FAILED`, winter_moderate 106.856303 -> 107.087218, and tariff_plus_two_zone +0.117447. Payments 1 (truncated screening) and 2 (iterated polish) are the body's P1/P2, not re-run here. The 2z drop scan already shows that no start of the seven is free, so no screening that keeps fewer full descents keeps the plans.
- Raise flat/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff+pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff+pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise summer/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise summer/2z/dhw/pin-off.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise summer_negative/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff+pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff+pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter_extreme/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter_mild/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)

These are outside `stress_budgets.json` and are not budget-file raises, but each derives from the rows above:
- Raise tests/stress.py SOLVE_BUDGET_RATIO 244.07->352.15 and SWEEP_BUDGET_RATIO 52.44->68.54: no-payment-exists. Both re-scale with the dearest scenario (shoulder/tariff+pv+cycle, two-zone) and the whole sweep, so payment 7 governs. The factors are the body's S1-S3 and were not re-derived here.
- Raise tests/replay.py owner cpu_ratio 802.1454->1064.6876 and tests.yml replay timeout-minutes 79->104: no-payment-exists. The owner install is two-zone DHW, so payment 7 governs. CI's replay at this head reads owner `cpu_ratio 844.1903`, inside 1064.6876. The factor 1.3273 is this box's (body), and the budget was not re-derived here.

## Findings

- Note: merge-claim-refused: `git merge-tree --write-tree origin/main <head>` at origin/main cf026a6036 exits 1. Its only conflicting path is `tests/golden/claimed_drift.txt`, with `MERGE-CLAIM: refused tests/golden/claimed_drift.txt`. The reason is that both sides changed claims under different `claims-for:` stamps: base 10.4.3, this branch 10.4.4, incoming 10.4.3, after main's newer stamp. By step 13 a refused claim file is the orchestrator's to hand-resolve, not the author's, so it is not a block. `tests/structure_budgets.json` and `tests/closures.json` resolve by their drivers. At 9352f485a7 the merge was clean (round 2: dc0facbae7, rc 0). Carry: dismissed: orchestrator hand-resolves the claim file at the main merge (claim-files.md)
- Note: body-figure: payment 6's `guess035` bullet names horizon_48h +0.071412 only. The scan also moves narrow_band +0.622200 (worse), which strengthens the payment's failure, so this is paperwork only. Carry: dismissed: strengthens the stated failure, no change owed

## Evidence

- RESULT head: ev/HEAD.txt = e4523fb01ef11c4fa62e828865f0caa83367abb3, the PR's live head read through the REST pulls API. Role contracts are unchanged against main.
- RESULT delta: the delta is `git diff ee1f4a5ee8 e4523fb01e`. Compared with the PR's own three-dot diffs at the two heads, the own diff changes only:
  - `tests/optimality.py`: the away-setback cell and the carry comment.
  - `tests/replay.py`: owner cpu_ratio 802.1454 -> 1064.6876, re-derived over the fourth owner cut, and the cut's `from`.
  - `.github/workflows/tests.yml`: replay timeout 77 -> 104 over main's 79.
  - `tests/features_frozen_budgets.json` (-2) and `tests/structure_budgets.json` (lower, rebased).
  - `tests/closures.json`.
  - New harness `dev/audit/harnesses/r11_dhw_start_drop_scan.py`, classified in closures.json.
  `custom_components/` is byte-identical in the own diff, so no production delta widens the scope. The rest of the delta arrives through main merges.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are absent from the three-dot diff.
- RESULT gate20 mutant (prior block's), four kernels: red on all four, only on `DHW away-setback` (ev/optimality_gate20_kernels.log, ev/mutant_gate20.diff).
- RESULT head, four kernels: `ALL 96 OPTIMALITY CHECKS PASSED` on each, red on none (ev/optimality_head_kernels.log).
- RESULT single-zone drop scan, Haswell: ev/start_drop_scan_1z_haswell.txt (committed instrument, run by this seat; the baseline is the unedited head copy in the same run).
- RESULT two-zone drop scan, Haswell: ev/start_drop_scan_2z_haswell.txt.
- RESULT archscore: `dS +0.0000 NULL` (ev/archscore.txt).
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT D12: the delta adds the single-zone away-setback row to the seed race. The seed set's rows (two-zone x3, single-zone flat-48h and away-setback, combi, priced stops, wood coil sensed and unsensed) are each a race cell, and the null control (`winter_single_no_dhw` byte-identical) is the body's, unmoved by a nil production delta.
- RESULT CI (ev/checks.txt, ev/classify_last.txt): `merge_train.py classify e4523fb01e --pr 4240` read `rc=3 WAIT ... pending: gate red: none` from 05:07 UTC. At 06:01:43 UTC it exited 4: `APPROVAL-OWED e4523fb01ef11c4fa62e828865f0caa83367abb3 36 budget raise(s), first tests/stress_budgets.json: flat/1z/dhw.ratio: 14.33 -> 16.48 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request`. The only red is the raise's approval, which follows this verdict, so the head is judged GREEN. `budget-raise-gate` is that approval red and is answered in the body's `## Red checks`. `tests / replay` is red on `synthetic-dhw-only.json: cycle_cost` (cpu_ratio 2.238 over 2.084, loop_cpu_ratio 0.1547 over 0.1527). It is not in the `owed-reds` set (ev/owed_reds.txt), so it is neither answered nor a block. The owner fixture reads cpu_ratio 844.1903, inside 1064.6876.
- Not re-derived: stress S1-S3 re-scale factors, the replay cut factor 1.3273 (R1, R3), payments 1 and 2 (P1, P2), and the drop scans on kernels other than Haswell.
