# D3 late-box verifier (seat D3-w2v), audit round 11

Box D3L2. 19 keys from the late finder boxes D3-g46, D3-g46-h, D3-g47, D3-g47-h, all thermal_model.py, all gate
verdict RED-AS-NULL on stripped trees with red nulls. Votes: {"verify": 6, "weaken": 13}. Class I1 on every key (no mint).

Machine (MACHINE.txt):
```
nproc 4
model name	: Intel(R) Xeon(R) Processor @ 2.10GHz
               total        used        free      shared  buff/cache   available
Mem:           16087        1092       13171          12        2127       14994
Swap:              0           0           0
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda        252G   13G   57G  18% /
load1 0.51
2026-11-30T20:36:05Z
```

## Method

- **V1 reproduce.** Every probe of every late box that carries `probe_<key>.py` re-run as its header says
  (`PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 <probe>`) from the root of the baseline tree with main's
  D3 evidence and the four wave dirs overlaid; one at a time (`harness/run_v1.py`, output `out/v1/`). Every probe
  exits 0, every null prints 0, every stated value is reproduced exactly (counts and floats).
- **V2 independent.** `harness/v2.py` writes each key's one-line mutant (from `s1/state/results/complete/<key>.json`,
  refusing a moved line) ON DISK into a private copy of `custom_components/` and runs `harness/v2_worker.py` against
  the clean copy and the mutant copy: the verifier's own seeded inputs (random.Random(20261130), 4000-6000 rows per
  function) plus constructed boundary cases (exact `available == 0.0` ties, stores that cannot back their loss,
  `e == 1e-9` ulp ties, `floor_temp == flow_set`, `dhw_setpoint == inlet_temp`). Metric: differing rows, split
  in-domain / out-of-domain by the production callers' input ranges. Null: clean copy vs itself, 0 in all five families.
- **V3 reach and class.** Production references outside the definition and the guards each caller applies (read);
  `harness/v3_reach_span.py` drives `_valve_two_zone_delivery` with the on-disk 2906 mutant at a warm-weather tie
  (outdoor >= target makes `flow_setpoint` return the target exactly). No finding entry carries a seam_rule. Class I1.
- **Gate.** `harness/gatecmp.py`: every committed mutant gate record against its own box's null and the green null
  (`judge-retake/gates/null.json`). Result: on all 27 box records the failing set is exactly the box null's
  (closure.py selftest, entities.py, harness_headers.py) with identical `N of M ... FAILED` lines; no record shows a
  script beyond the null or a higher count. A kill by those three scripts is masked; Phase B re-takes every gate on
  the green-null tree.
- **At head.** `harness/at_head.py` in a worktree of 39c91a61a1: the site found by its exact text inside the same
  function, the one line applied, `tests/guard_pins.py` and `tests/finite_boundary.py` run (2 of the 30 scripts
  `closure.py select --files custom_components/heatpump_optimizer/thermal_model.py` names; the full closure per key
  was not run). Main's mutation ledger (`tests/mutation_ledger/killed_by/`) names one of these anchors:
  c4e25319de746716's `_valve_two_zone_delivery CLAMP_DROP 11808d14#3`, killed by tests/guard_pins.py.

## Votes

| id | site | boxes | vote | V2 differing (in domain) | reachable | at head: site / killed by pins |
|---|---|---|---|---|---|---|
| D3-wave-2288dfa73cab6c1a | thermal_model.py:2587 CMP_BOUND | D3-g46 | **verify** medium | 20/6020 (20 in domain) | yes | moved / none |
| D3-wave-b341873adae0cf3c | thermal_model.py:2587 GUARD_OFF | D3-g46 | **verify** medium | 20/6020 (20 in domain) | yes | moved / none |
| D3-wave-c4e25319de746716 | thermal_model.py:2593 CLAMP_DROP | D3-g46 | **weaken** low | 703/6020 (0 in domain) | no | moved / tests/guard_pins.py |
| D3-wave-db984e8d4acfa08b | thermal_model.py:2594 GUARD_OFF | D3-g46 | **verify** medium | 881/6020 (881 in domain) | yes | moved / tests/guard_pins.py |
| D3-wave-884d2aba2bbd5409 | thermal_model.py:2598 GUARD_OFF | D3-g46 | **verify** medium | 359/6020 (359 in domain) | yes | moved / none |
| D3-wave-a087d5efb15533ce | thermal_model.py:2598 CMP_BOUND | D3-g46-h | **weaken** low | 4/6020 (4 in domain) | no | moved / none |
| D3-wave-09412cb43997a47f | thermal_model.py:2851 CLAMP_DROP | D3-g47 | **weaken** low | 384/4032 (0 in domain) | no | moved / none |
| D3-wave-4c3cfbe1e4ad2a14 | thermal_model.py:2851 CLAMP_DROP | D3-g47 | **weaken** low | 490/4032 (0 in domain) | no | moved / none |
| D3-wave-5b6489f7860d73b1 | thermal_model.py:2852 CLAMP_DROP | D3-g47,D3-g47-h | **weaken** low | 469/4032 (0 in domain) | no | moved / none |
| D3-wave-1111a3e5d9c44e3f | thermal_model.py:2854 CMP_BOUND | D3-g47,D3-g47-h | **weaken** low | 6/4032 (6 in domain) | no | moved / none |
| D3-wave-67a0550ee998a213 | thermal_model.py:2854 GUARD_OFF | D3-g47,D3-g47-h | **weaken** low | 1490/4032 (583 in domain) | no | moved / none |
| D3-wave-75b300b2bc47485f | thermal_model.py:2856 CLAMP_DROP | D3-g47,D3-g47-h | **weaken** low | 843/4032 (0 in domain) | no | moved / none |
| D3-wave-6fa8436f09ad7e06 | thermal_model.py:2906 CLAMP_DROP | D3-g47,D3-g47-h | **verify** medium | 734/8006 (3 in domain) | yes | moved / none |
| D3-wave-968644425a4f97f8 | thermal_model.py:2946 CLAMP_DROP | D3-g46,D3-g46-h | **verify** medium | 1327/8006 (3 in domain) | yes | moved / none |
| D3-wave-449caa49315447b2 | thermal_model.py:2998 GUARD_OFF | D3-g46 | **weaken** low | 934/4006 (0 in domain) | no | moved / none |
| D3-wave-41063896cdb5ea71 | thermal_model.py:3004 CLAMP_DROP | D3-g47 | **weaken** low | 586/4006 (3 in domain) | no | moved / none |
| D3-wave-b27ac4781778a34a | thermal_model.py:3073 CMP_BOUND | D3-g47 | **weaken** low | 247/4000 (0 in domain) | no | moved / none |
| D3-wave-bed063118e10d683 | thermal_model.py:3073 CMP_BOUND | D3-g47 | **weaken** low | 167/4000 (0 in domain) | no | moved / none |
| D3-wave-721aca562f60ab2c | thermal_model.py:3080 GUARD_OFF | D3-g47 | **weaken** low | 264/4000 (0 in domain) | no | moved / none |

Per-key attacks, reach notes and numbers: `verify.json` (= REPORT.json).
