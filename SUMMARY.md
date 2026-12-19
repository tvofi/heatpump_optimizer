STATUS: FINAL

# R12 pre-intake judge: D12 (generalization)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree, `PYTHONPATH=tests/hastub`.
Inputs: `r12pre/find/D12-k1` (1 finding), `-k2` (3), `-k3` (3); `r12pre/verify/D12-L1`, `-L2`, `-L3` (7 confirm each, 0 refute, 0 void); already-judged dimensions D1, D4, D5, D8, D10, D13, D15, D16, D17.

| id | ruling | judge reading (baseline -> perturbed / null) | issue |
|---|---|---|---|
| D12-k1-1 | real, weakened(low), bug | phantom_rows 10 -> 0 / 0 | Sensor advisor lists lower-floor and hot-water probes on plants lacking them |
| D12-k2-1 | duplicate of D17 "Options Quick setup ignores answers changed toward no or cleared" | qs_clear_stale 2 -> 0; D17 harness ignored 4 -> 1, its wood-probe case is this finding | none |
| D12-k2-2 | real, verified(low), hygiene | lever_claims 3 -> 2 / ref 0 | Displace command and ecl110_* attributes published with no heat-curve surface |
| D12-k2-3 | real, verified(medium), bug | nowrite_adopted_cycles 3 -> 0, savings 33.154 -> 32.272 / write arm unchanged | smart_write with no valve write entity plans and counts an unactuated valve hold |
| D12-k3-1 | real, verified(medium), bug | absorbed_kw 4.000 -> -0.217 / 0.000, -0.283, 0.000 | Unseen DHW charge on a counter-metered pump is booked as space heat |
| D12-k3-2 | real, verified(medium), bug | switch_only cold/mild 2/4 -> 0/0 / 0 | Switch-only plant under auto modulation plans switched-on steps below p_min |
| D12-k3-3 | real, verified(low), hygiene; grouped with D12-k2-2 | fabricated_fields 6 -> 0 / 0 | (as D12-k2-2) |

Issues to file: 5 (`issues.jsonl`). Duplicates: 1. Void: 0. Security/privacy dropped: 0.
Every finding's harness, perturbation and null control was re-run by the judge (thread_factor 1.000-1.010, load1 0.4-1.8); every reading matched the finders' and verifiers'.

Not a duplicate: D12-k2-2 against D16 "heat_curve.publish answers True on a failed send" — the D16 perturbation (False on a failed arm) leaves the no-arm case answering True.
