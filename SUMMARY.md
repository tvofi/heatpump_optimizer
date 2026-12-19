STATUS: FINAL

# R12 pre-intake verifier, D2, lens 3 of 3 (V3: reach and class)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Input: `r12pre/find/D2-k1`, `-k2`, `-k3` `findings.jsonl`.
Findings in input: 25. Security/privacy findings dropped: 0.

Verdict counts: confirm=25

Method: each finding's harness, perturbation and null control re-run from a detached worktree at the baseline with BLAS threads pinned to 1; lens 3 adds reach in a real Home Assistant config, severity by consequence (COMMON.md item 7), seam enumeration and class. `void` = harness does not move under its own perturbation; `refute` goes to the judge.

| id | verdict | severity (finder -> V3) | class |
|---|---|---|---|
| D2-k1-1 | confirm | low -> low | bug |
| D2-k1-2 | confirm | medium -> low | bug |
| D2-k1-3 | confirm | low -> low | bug |
| D2-k1-4 | confirm | low -> low | bug |
| D2-k2-1 | confirm | medium -> medium | bug |
| D2-k2-2 | confirm | low -> low | bug |
| D2-k2-3 | confirm | high -> high | bug |
| D2-k2-4 | confirm | medium -> medium | bug |
| D2-k2-5 | confirm | medium -> medium | bug |
| D2-k2-6 | confirm | low -> low | bug |
| D2-k3-1 | confirm | high -> medium | bug |
| D2-k3-2 | confirm | medium -> medium | bug |
| D2-k3-3 | confirm | medium -> medium | bug |
| D2-k3-4 | confirm | medium -> medium | bug |
| D2-k3-5 | confirm | high -> medium | bug |
| D2-k3-6 | confirm | medium -> medium | bug |
| D2-k3-7 | confirm | medium -> medium | bug |
| D2-k3-8 | confirm | medium -> high | bug |
| D2-k3-9 | confirm | low -> low | bug |
| D2-k3-10 | confirm | medium -> medium | bug |
| D2-k3-11 | confirm | medium -> medium | bug |
| D2-k3-12 | confirm | medium -> medium | bug |
| D2-k3-13 | confirm | medium -> medium | bug |
| D2-k3-14 | confirm | high -> high | bug |
| D2-k3-15 | confirm | low -> medium | bug |

Per-finding readings, reach, seams and reasons: `verdicts.jsonl`.

## Method notes for the judge

- D2-k2-1: the stated perturbation A (floor `partload_factor` at 1) switches the derate off, the same arm as the d=0 null, so it does not tell the two apart. Perturbation B (floor `dhw_charge_kw`) does: sim_dhw goes from 56 to 0 while pub_dhw stays at 56. The confirm rests on B.
- D2-k3-12: the harness header names `at_clamp` as the number that moves under the perturbation, but it stays at 0. `gains_err` moves in the stated direction. The mechanism is wider than the stated cause, the asymmetric clip: the gains profile is an unrestoring random walk that the clip only bounds.
- D2-k3-1: the full 50-cell baseline reproduced. The perturbation and the null were run on 2 cells only.
- D2-k3-2: re-run on 4 of the 39 cells. The full-grid median was not re-taken.
- D2-k1-4: the path is reached only by replaying a plan at constant full power, which no published plan produces. Severity stays low.
- D2-k3-13: the three combi cells all resolve `combi_tank_active=False`, so they run one path three times. An active combi store skips this learner (coordinator.py:6709).
- Every metric is a count, an energy or a deterministic ratio, so load does not affect it. thread_factor read 1.000 throughout. load1 ranged from 0.86 to 6.0 across the runs.
