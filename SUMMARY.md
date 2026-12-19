STATUS: FINAL

# R12 pre-intake judge: D8

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, in a detached worktree. Started 16:45 UTC.

## Input
- Finders: `find/D8-k1` (4 findings), `find/D8-k2` (2) and `find/D8-k3` (3), so 9 findings.
- Verifiers: `verify/D8-L1`, `-L2` and `-L3`. Votes: 8 confirm and 1 refute per lens. The refutes were D8-k3-1 (L1, L3) and D8-k3-3 (L2).
- Already-judged dimensions: `judge/D15` has 0 issues, so there are no cross-dimension duplicates. Within D8 there are no duplicates, and no two survivors share an owning seam and a fix, so nothing was grouped.
- Security or privacy findings dropped: 0.

## Rulings: 7 real, 2 void, 0 duplicate. 7 issues in issues.jsonl.
| id | ruling | judge measurement |
|---|---|---|
| D8-k1-1 | real, severity medium | matrix.py re-run: state_raises 2 -> 0, attrs_raise 2 -> 0, measurement_non_numeric 2 -> 0 under the guard; the other 23 cells read 0 |
| D8-k1-2 | real, severity lowered to low | not re-run; all three verifiers reproduced 24 -> 0 |
| D8-k1-3 | real, severity medium | reason_flat_weather.py re-run: breeze_flat_preheat 172 -> 0, scale_delta 28 -> 0; null calm arms 0/0 |
| D8-k1-4 | real, low (hygiene) | not re-run; all three verifiers reproduced 27 -> 0 |
| D8-k2-1 | real, low | not re-run; all three verifiers reproduced en 1 -> 0, sv 1 -> 1 |
| D8-k2-2 | real, low | not re-run; all three verifiers reproduced 84 -> 0, same-title null 84 |
| D8-k3-1 | **void** | roster.py re-run reproduces 2+2 -> 0+0, but the state it measures cannot occur. All four entities are built on the ordinary install, so they first register with the feature off. The power meter and capacity tariff can be set only in options steps (config_flow.py:1623, :1845); the prefill carries neither; nothing writes disabled_by. Home Assistant reads the default only at first registration, so on a real install the fix changes 0 -> 0. The behaviour matches README:693-699. |
| D8-k3-2 | real, low | roster.py re-run: option_gated_enabled_dead 1 -> 0, enabled_default 64 -> 63 under --perturb-debug |
| D8-k3-3 | **void** | m5_graduation.py re-run: graduated_matrix_scripts 0 -> 0 under the stated perturbation. The metric that moves (3 -> 0) is in a round-3 audit script that gates nothing. No surviving mutation was shown, and L2's mutation was killed by tests/entities.py. |

All judge readings are deterministic counts. load1 ranged from 0.6 to 1.6, and thread_factor was 1.000 where the harness printed it.

## Corrections to verifier readings
- D8-k1-1: Home Assistant 2026.12.2 (`/opt/hpo/venv-ha`, `helpers/update_coordinator.py:235-243`) does catch and log per listener, so the finder's mechanism holds on that version. The no-try loop the verifiers cite (2025.2.0, 2025.12.0, and `tests/hastub`) holds on older versions. `hacs.json` declares 2025.6.0 as the floor. The issue states both. The solve-gate latch at `coordinator.py:6275` comes from verifier L3's stub probe; the judge checked it by reading the code (begin_solve, then the update outside the `try`) and did not re-execute it.

## Not done
- Leave-one-out applies only to D8-k1-3, the one aggregate (146 with the largest cell dropped, from the finder and verified). The other findings are single-site counts.
