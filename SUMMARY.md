STATUS: FINAL

R12 pre-intake verifier, D12, lens 1 (V1 reproduce: re-run each harness and its perturbation, null control, attack the method).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees per slice. Inputs: r12pre/find/D12-k1 (1), -k2 (3), -k3 (3) = 7 findings.
Security/privacy findings dropped: 0.

| id | verdict | baseline -> perturbed | null | severity vote |
|---|---|---|---|---|
| D12-k1-1 | confirm | phantom_rows 10 -> 0 (card 18/9/9 -> 0/0/0) | 0 | low (from medium) |
| D12-k2-1 | confirm | qs_clear_stale 2 -> 0 | 0; instrument control 0 -> 116 | medium |
| D12-k2-2 | confirm | lever_claims 3 -> 2 (one-line), 3 -> 0 (config) | ref 0 | low |
| D12-k2-3 | confirm | nowrite_adopted_cycles 3 -> 0; savings 33.154 -> 32.272 | write arm 3, unchanged | medium |
| D12-k3-1 | confirm | absorbed_kw 4.000 -> -0.217 | 0 / 0 / -0.283 | medium |
| D12-k3-2 | confirm | switch_only cold/mild 2/4 -> 0/0 | 0 | low-medium |
| D12-k3-3 | confirm | fabricated_fields 6 -> 0 | 0 | low |

Confirm 7, refute 0, void 0. Every finder reading reproduced exactly; counts are contention-immune (load1 0.57-2.38, thread_factor 1.000).

Notes for the judge:
- D12-k3-3 duplicates the attribute half of D12-k2-2 (climate/HeatPumpActionSensor ecl110_displace, same seam); k2-2's publish-returns-True payload half is distinct.
- D12-k1-1: the DHW half's rationale fails on legacy entries without CONF_DHW_ENABLED (the shape its harness measures): mapping dhw_temp_entity turns DHW on there. Lower-floor half fully holds. buffer_tank_temp_entity shows the same phantom row and is not in the seam list. Harness docstring "Expected 6" is stale (10).
- D12-k3-1: harness house_scale_step is never populated, so the learner consequence is unmeasured; 4 kWh per read gap overstates magnitude.
- D12-k3-2: the finder's seam_rule (k3_A_cells.py, fail_cells=0) does not enumerate the phenomenon.
- D12-k3-3: --perturb=surface is tautological under its own metric; --perturb=gate carries it.
- D12-k2-3: the finder's flat-price control was not re-run by this seat.
