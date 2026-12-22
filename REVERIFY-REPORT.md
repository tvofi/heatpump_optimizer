# Round 12 Intake Re-verification: `R12V-D9-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: `STILL_OPEN=5`, `FIXED=0`, `HARNESS_BROKEN=0`

## Results

| Issue | Severity | Finding | Status | Key Measurement (at `3b7bae2f98`) | Perturbation / Control |
|---|---|---|---|---|---|
| #4590 | medium | D9-k1-1 | STILL_OPEN | `duty_on msm_entries=6` (9/10; `p6.shoulder=2`), `duty_off=1-2`; `duty_on_over_off_median=4.77405`, `cells_over_b1=10` (provisional, `ref_ms=87.9158`); `--mode clamp`: `msm_entries=6` (7/10), `over_off_median=3.04363`, `cells_over_b1=9` | `--perturb drop_unpriced`: `duty_on msm_entries` `6->4` (9/9) and `2->1` (`p6.shoulder`), CPU down 10/10, `duty_off` unchanged (`1-2`), `cells_over_b1=8` |
| #4591 | medium | D9-k3-1 | STILL_OPEN | `clean`: `2704/2218/2837/2477/2349` B/cycle (`limit 16384`, `lane_fails 0`); `leak:8192`: `11082/11146/10951/10642/10707` (`limit 16384`, `lane_fails 0`) | `leak:32768`: `34945/34898/35536/35259/35545` (`limit 16384`, `lane_fails 5`) |
| #4592 | low | D9-k3-2 | STILL_OPEN | `clean`: `loop_calls=2881/2893/3043/2892/3043`, `lane_fails 0`; `loopfuncs.py`: `total_pkg_calls_outside_solve 220115 coordinator.py 73454 share 0.334` | `outside2x:const.finite_float`: `loop_calls` bit-identical (`2881/2893/3043/2892/3043`), `lane_fails 0` (`const.py` `8655->17310`); `outside2x:coordinator._comparable_ts`: `3517/3529/3727/3528/3727`, `lane_fails 2` |
| #4593 | low | D9-k3-4 | STILL_OPEN | `base` (20/20): `warm/cold evals min=0.9548 median=1.0645 max=1.2010`, pooled `14952/14184=1.0541` (`19/20` cells >1), simulate pooled `1.0243` | null wrapper: cold bit-identical, warm `0/20` moved; warm candidate x2: cold bit-identical (`1.0000`), warm pooled evals `1.0741`, `20/20` moved (`1.0392-1.1674`) |
| #4594 | medium | D9-k3-5 | STILL_OPEN | slope `null=358.0` (late `77.5`, `3.89 MiB/yr`) vs `leak=2478.3` (late `2122.3`, `106.38 MiB/yr`, delta `+2120.3` / `+2044.8` B/solve); probe `leak2k` `pass/pass/pass` (`[1.11,1.11,1.11]` MiB, delta `0.003 MiB`, 1 optimize call/process, min detectable `188744 B`); `cycle_lane` `null=1793` / `leak=2787` ok (`5/0` optimize calls) | probe `pos1m`: `rss_attrib+traced` 3/3 (`[2.11,2.11,2.11]` MiB, delta `1.003 MiB`); `cycle_lane noreplay`: `null=109268` FAIL / `leak=111191` FAIL (`5` traced optimize calls) |

## Notes

- Harnesses were extracted from `r12pre/find/D9-k1:harness/` (`$H_K1`) and `r12pre/find/D9-k3:harnesses/` (`$H_K3`) into temporary directories outside the baseline worktree.
- `tests/cycle_lane.py` and `tests/stress.py` have zero diff between `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` and `3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
- `#4590` `msm_entries` are exact; CPU and `ref_solves` timings are provisional on a shared 4-vCPU host (`thread_factor` 1.00001-1.00004, `swapins=0`).
- `#4592` `loopfuncs.py` JSON output was redirected to a temporary file; call counts and byte metrics are contention-immune.
- `#4593` and `#4594` were executed in sub-batches (per-arm for `warm.py`; `--slope`, `--cycle`, and probe helper for `retain.py`) to fit within the 10-minute command timeout under shared-host load.
- `prework/r12/4594` was consulted strictly as a lead and not as the baseline reading.
