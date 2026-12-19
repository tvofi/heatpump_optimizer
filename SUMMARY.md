STATUS: FINAL
# R12 pre-intake, D0 slice 1 of 3 — seat D0-s1 (steps M1 capture, M2 challengers, M3 feasibility parity)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. 4 vCPU cloud box, 1 BLAS thread per process.
All J values below are deterministic: repeat runs read the same value to 1e-6. No wall-clock number is used as evidence.

## Slice and denominator
- Slice rule (FIND.md): `scopes.json` D0 `seats` = [s1, s2, s3]; slice 1 owns index 0 = **s1**, steps M1+M2+M3.
- Cells: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9 --seat D0-s1` prints 3 files x 8 profiles
  (coordinator.py, optimizer.py, thermal_model.py x winter_typical..flat), steps M1+M2+M3.
- Enumerator: `python3 dev/audit/rounds/round12/D0/s1/cells.py` (harness/cells.py on this ref) prints each file's
  solve arms per profile. **universe=144 examined=144** for each of M1, M2 and M3. not_reached: none.

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M1 capture | cells.py | 144 | 144 (185 `_multi_start_minimize` calls, 2053 L-BFGS-B runs) | 0 |
| M2 challengers | cells.py | 144 | 144 (6 challengers per call, 1110 challenger runs) | 0 |
| M3 feasibility parity | cells.py | 144 | 144 (every challenger checked) | 0 |

## Harnesses (under `harness/`; place at `dev/audit/rounds/round12/D0/s1/` in a worktree at the baseline)
- `race.py`: round 11's D0-s1 capture-and-race harness, re-pinned to this baseline. Its challengers are `seeds`, `budget`
  (maxiter x10), `eps-1e-6`, `eps-1e-3`, `global` (differential_evolution + polish) and `warm`. Added here: `SEED_IDX`
  for one-seed attribution. Raw per-cell output is in `harness/out.tgz`.
- `table.py`, `armstat.py`: per-arm gap tables and per-challenger signed deltas. `shipped_table.py`: the shipped-objective
  delta under `--perturb seeds-in-production`.
- `seedattr.py`, `sip_one.py`: attribute a gap to a single structured seed, at the call level and at shipped J.
- `shipj.py`: the shipped J, bill, room minimum, dhw_breach_cost and candidate counts per cell. This is finding 1's harness.
- `highseed.py`: a disproved variant (one price-ranked start above the plan's energy), kept as a non-finding.
- `data/`: the raw RESULT lines of every reading quoted here. `startset.patch`: finding 1's perturbation.

## Findings: 1 (findings.jsonl)
- **D0-k1-1 (medium)**: neither space start set (`_dhw_space_starts`, `_space_only_starts`) contains a high
  constant-level start. With the one-line `startset.patch`, 16 of 126 non-flat cells improve on J and none gets worse.
  The two-zone winter cells improve by 0.37–0.78 % of the production objective. At flat prices the mean is +0.0067 %
  and every two-zone flat cell reads 0.000 %. Caveat: on J + dhw_breach_cost (production's own ranking) one cell is
  worse (wood-coil winter_narrow).

## Non-findings (checked, held)
- **Budget**: 0 of 2053 L-BFGS-B runs stop on maxiter (`race.py` capture, `lbfgsb_hit_maxiter` summed over out/).
  The `budget` challenger (maxiter x10, maxfun 150000) moves 0 of 144 cells.
- **FD step**: `eps-1e-3` is mixed: across the 8 profiles 41 cells better and 35 worse on shipped calls. The non-flat
  mean is +0.10 % and the flat mean −0.04 %. `eps-1e-6` is worse on average: non-flat −0.089 %, flat −0.037 %
  (`armstat.py eps-1e-3|eps-1e-6`). A stop/step retune falls under the #1293 trap and is not a finding without
  closed-loop money.
- **Abnormal L-BFGS-B exits**: 205 of 2053 runs end in a line-search abnormal exit. Their per-cell share does not
  correlate with the realised seeds gap (r = 0.016 over 144 cells).
- **Global outer bound**: differential_evolution on hourly blocks plus polish is worse than production in most cells.
  The non-flat mean is −0.75 % (`armstat.py global`), so production beats this outer bound in the mean.
- **6 h horizons**: space-6h and dhw-6h have gap 0.000 in all 16 cells and on every challenger.
- **M3 feasibility parity**: only 2 of 1110 challenger runs were cheaper but infeasible, both on comfort ceiling.
  Every quoted gap is parity-checked: bounds, pins, comfort floor and ceiling degree-steps, DHW floor degree-steps.
- **Below materiality** (D0.md trap: compare SEK/day with the bill):
  - space-24h shoulder: seeds 1.0–1.9 %, dJ 0.10, J 5.7.
  - space-24h summer_negative: 2.16 %, dJ 0.015, J 0.68.
  - coord_minimal shoulder: 2.1 %, dJ 0.16, J 7.5.
  - coord_all_features shoulder: 2.1 %, dJ 0.23, J 11.2.
  - wood-coil summer_negative: 6.3 %, dJ 0.49, J 7.8.
  Every one of these is under 0.5 objective units a day.
- **Disproved lead**: one extra price-ranked start above the plan's energy, at 1.0/1.5/2.0/3.0 x max(guess, reference)
  energy, in `_dhw_space_starts`. It moves twozone-dhw-24h winter_moderate by 0.000 % and at most 0.20 % on any
  two-zone cell (`highseed.py`, data/). The basin is reached by a constant level, not by a price-ranked block.

## Leads (out of this seat's cells or out of dimension; not findings)
- **L1, decomposition (D0 M7 / seat s3)**: `_solve_space` (optimizer.py:5256) hands a warm-started DHW re-solve the warm
  start as its only start ("the only start"). On wood-coil the shipped plan comes from those 1-candidate calls.
  Adding the DHW start set beside the warm start lowers J:
  - winter_typical +0.575 %, winter_extreme +0.301 %, winter_narrow +0.227 %;
  - flat +0.481 % (warm_base.txt vs warm_all.txt).
  The gain survives flat prices, so it is solver-basin sub-optimality and not price optimality. In winter_narrow
  dhw_breach_cost also rises from 1254.3 to 1316.8. Carry it to the decomposition step.
- **L2, descent vs true objective (D0 M2/M7)**: on coordinator.py/summer_negative/coord_all_features, adding the 13
  structured starts gives a lower descent-objective minimum but a shipped J 4.0 % worse (6.678 -> 6.948,
  shipped_table.py). The multi-start ranks endpoints on the relaxed descent pair (`_descent_pair`), and `_commit_runs`
  judges only the winner plus the relaxed plans. Money is small on that cell (J 6.7).

## Coverage gaps
- None in M1–M3 cells. The "previous cell's plan" and a coarse-grid dynamic program, both named in D0.md M2, were not
  raced. The `warm` and `global` challengers stand in for them.
- No DX0 matter found (count 0).
