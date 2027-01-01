# D9-s3, step M2: can the stress gate see a 2x, and is the baseline dearer than its prior release?

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Exposure: none. Pi figures use F = 5, the assumption in `D9-criteria.md`.

## Method

1. `seam_2x.py` runs every line of `enumerate.py d9-solves` (34) twice, over the gate's own 55 scenarios, and asks the gate's own `work_drift_compare` for a verdict.
2. `blind_plants.py` and `shape_2x.py` do the same on plant shapes the sweep never solves.
3. `family_cpu_2x.py` makes each solve of one scenario family cost twice its CPU and asks every per-solve verdict of the gate.
4. `tools/replay/release_speed.py` compares the baseline with v12.0.0 (the prior release) and v11.3.5 on the replayed real house, alternating on this host, three rounds; `release_dhw_house.py` does it for the DHW-only house.

## Findings

**D9-s3-01 (medium): the gate samples no N-zone, valve-hold or coil plant.** 0 of 55 scenarios has any of these shapes. A 2x of every solve on such a plant is 2.000x the evaluations and simulate steps on 7 of 7 plants measured (five zone plants, two valve-hold plants) and draws no verdict, because no scenario runs it. The gate's rule would flag all seven if it saw them; adding one zone plant to the sweep moves the verdict from 0 to 1. Sixteen of the 34 solve seams never run in the sweep. Five of those sit in `coordinator.py`, `whatif.py` or `optimize_in_process`, outside what a solve sweep can reach. The replayed real house has a DHW wood coil, so its hot-water path is among the unsampled ones.

**D9-s3-02 (low): a 2x confined to one feature passes the CPU channels.** With all 8 capacity-tariff scenarios at 1.92x CPU, no verdict fires: sweep sum 1.34x against 1.414x, median 1.01x, no scenario over its own 3.0x budget. PV and cycling read the same. The whole sweep at 2.02x fires three verdicts and the unchanged tree none. At 4x the tariff family fires. CPU, provisional.

**D9-s3-03 (low): `release_speed.py` cannot measure the DHW-only house.** 48 solves complete, use 0 L-BFGS-B evaluations, and the tool exits with "no solve was seen". `--plant-check` replays only that house, so it always exits 2. The withheld comparison is not flat: v11.3.5 to the baseline is 119590 to 149364 `simulate_dhw_step` calls (+24.9%), and 92.3 to 108.9 reference solves of CPU (provisional). Whether that growth was intended is not established here.

**D9-s3-04 (low): the `summer/1z/space/valve` budget row is stale.** The unmodified baseline costs 4.23x the reference solve against a recorded 1.54x and a 4.62x budget, and went over in 3 of 9 rounds. Kernel CPU per simulate step is 5.3x that of v7.0.0 (range 3.67 to 5.80); the same plant without the valve reads 1.21x. The end-to-end gate run failed on this row alone. The merge that made the kernel dearer was not traced. CPU, provisional.

## Non-findings

`REPORT.json` carries each with its command and value. In short: a doubled whole solve is caught on 55 of 55 scenarios; repeating a call below `_solve` is mostly served by the objective memo, so it is no hidden 2x.

### Baseline against prior releases, on the real house

| against | time over reference | null | evaluations | null | verdict |
|---|---|---|---|---|---|
| v12.0.0 | 1.006 | 1.060 | 1.0000 | 1.0232 | green |
| v11.3.5 | 1.048 | 1.123 | 1.0062 | 1.0543 | green |

Runs of the two comparisons shared the box with each other and with the harnesses above, so the times are provisional. Evaluation counts are exact.

## Limits

- The per-seam 2x repeats a call. Where the memo serves the repeat, it does not model a dearer body; D9-s3-02 is the measurement of that case.
- The first run of `replay_seams.py` is void and was replaced: its wrapper did not pickle, so the replay fell back in-process and stopped solving after the fallback cap. `replay_seams.out` is the corrected run.
- The coil shape was not doubled on a synthetic plant: the `build_case` configuration tried did not activate it. Its evidence is 0 sampled scenarios and 25 executions on the replayed house.
- D9-s1-01 and D9-s1-02 belong to M1 and were not re-measured.
- `tests/stress.py` ran whole once, on a scratch commit that doubles zone solves (never pushed). It shared the box with the release comparison. All 55 scenarios were judged against the baseline and no comparison failed; the single failure is D9-s3-04's row.

## Lead

D9-s1: `install-away.json` spends about 21 s of solve CPU per cycle on this host, about 106 Pi seconds at F = 5, against budget B1's 60 s.
