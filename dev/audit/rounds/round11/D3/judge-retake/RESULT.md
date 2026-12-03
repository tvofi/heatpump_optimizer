# R11-D3-JUDGE-RETAKE: the D3 wave's gate re-take and the sysid x86 probes

Evidence for the two carries of roster group R11-D3-JUDGE-RETAKE (roster
`handoff/audit-r11-roster` at db492eae), both against the D3 wave judge record
`dev/audit/rounds/round11/D3/wave-judge/JUDGE.md` at a826f55f8c.

Box: a cloud container, Linux x86_64, 4 vCPU Intel Xeon @ 2.10GHz, CPython
3.14.7, numpy 2.5.5, scipy 1.18.1, `OPENBLAS_CORETYPE=Haswell` (pinned by
`tools/audit/seat/cloud-setup.sh`), BLAS threads 1, no other seat on it.

Tree: the baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692, unstripped, with
`dev/audit/rounds/round11/D3/` from main a59a1b0d9a copied over it (untracked)
and `s1/wave/D3-g35/` added from `handoff/audit-r11-verify-D3W`. The copied
`s1/state/gates/` was moved aside before the run, so the null and every verdict
below were written by this box alone.

## R11-D3-JUDGE-LINUX: the three sysid exact-float boundary probes

Command, per key, from the tree above:
`PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 dev/audit/rounds/round11/D3/s1/wave/D3-g35/probes/probe_<key>.py`
(probe sha1s: 64f3ef1f 81c55fdc72, d661d68f 5807f79bfc, 4da9d281 4586c6d41a;
`sysid_probe_common.py` 69c3f882de). Output: `sysid/<key>.out`.

Each probe runs every case under the baseline line and under the one-line
mutant in one process; `differing_cases` counts cases whose result tuple
differs. The probe's own null is its other cases, which run the same code on
inputs that land off the boundary and must not differ.

| key | site | judge's host (arm64) | this box (x86_64) | the case that moves |
|---|---|---|---|---|
| 64f3ef1feaaf7bc9 | sysid.py:2223, `0.01 <= ua` -> `0.01 < ua` | hunt_hit 0, differing 0 of 29 | hunt_hit 1 (x=0.01000000000032415), differing 1 of 30 | KEY hunted: completed fit ua=0.01 -> refused "fitted parameters outside plausible bounds" |
| d661d68f54982097 | sysid.py:2223, `tau <= 200.0` -> `tau < 200.0` | key_tapped_tau 200.00000000000887, differing 0 of 30 | key_tapped_tau 200.0, differing 1 of 30 | KEY tau==200: completed fit -> refused "fitted parameters outside plausible bounds" |
| 4da9d281d4714565 | sysid.py:2246, `> 0.10` -> `>= 0.10` | hunt_hit 0, differing 0 of 29 | hunt_hit 1 (x=1.3920022034486481), differing 1 of 30 | KEY hunted: completed fit -> refused "sensor drift collapsed into heat-loss" |

The null holds on all three: on each probe, 29 cases do not differ and 1
does, and that one is the key case on the boundary. All three move, so by the
carry's rule none is void. Each goes to R11-D3-PINS-sysid as a carry. The
precondition the carry states: the boundary is reached only where the fit's
floats land exactly on it, which happens on this x86_64 OpenBLAS-Haswell box
and not on the judge's arm64 macOS host (same CPython, numpy and scipy
versions). A pin that relies on the hit is
per-architecture (`fixer.md` step 15).

## R11-D3-JUDGE-GATE: the null, green

Command (the wave's own instrument, unchanged):
`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D3/s1/fullgate.py null`,
which commits a comment-only marker to `tariff.py` and runs
`GATE_SCOPE=full GOLDEN_MODE=drift GOLDEN_REF=<baseline> GATE_JOBS=1 ./tests/run.sh`.

- First null (`null-overlay-red/null.json`): gate_rc 1, one script red,
  `tests/harness_headers.py` 1 of 115: "every inlined walk matches the
  canonical helper". The cause was this box's own overlay. The
  `s1/wave/D3-g35/probes/<key>/` copies of `sysid_probe_common.py`, added for
  the sysid probes above, sit under the `round*/D*/` corpus that script walks.
  Main carries no `s1/wave/`.
- With `s1/wave/` removed, so the tree is the baseline plus exactly main's
  `D3/`: `harness_headers.py` alone printed `ALL 115 HARNESS HEADER CHECKS
  PASSED`, and the full null re-run (`gates/null.json`, `gates/null.log.gz`)
  printed gate_rc 0, `ALL TEST SCRIPTS PASSED`, wall 3716 s, load1 0.82 to
  0.92.

None of the wave's three null-red scripts (closure.py selftest, entities.py,
harness_headers.py over the stripped docs) is red on this unstripped tree. So
every verdict below compares against a green null, and a mutant that turns any
script red is a kill.

## R11-D3-JUDGE-GATE: the 33 keys

Rule (the carry's): one key per production file and gap kind in JUDGE.json's `verdicts`, the first
verified or weakened one of each (32 strata; `keys.tsv`, derived by `jq` over that file), plus db9b59ec,
a merged key that precedes its stratum's canonical one. Seat A ran `s1/fullgate.py run --src complete
--key <key>` forward; seat B ran `gate/retake.py` backward (`COORD.md`). Each verdict is read from
`gates/<key>.json`, written by the driver from the gate's own exit code and log.

| stratum | key | site | verdict | gate_rc | summary | driver |
|---|---|---|---|---|---|---|
| coordinator.py constant | fafb0d2c15e72efb | coordinator.py:822 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| coordinator.py guard | ab918806fc8b4af6 | coordinator.py:10331 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| coordinator.py boundary | 37e0face2a901e71 | coordinator.py:7419 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| coordinator.py clamp | 473508040d23cc21 | coordinator.py:4528 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| defrost.py constant | 3b9eddc7ba9a7488 | defrost.py:124 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| defrost.py boundary | d1197dfed14a6927 | defrost.py:313 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| defrost.py guard | 3e3fbb5fcbbe9bcc | defrost.py:566 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| defrost.py clamp | 681130c48add1573 | defrost.py:804 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| dhw_planner.py boundary | df4de55e12588fdf | dhw_planner.py:2055 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| dhw_planner.py clamp | 3685cdbd27c1680f | dhw_planner.py:2076 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| dhw_planner.py guard | b25e80c59b31c20d | dhw_planner.py:1184 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| flow_lift.py constant | 2aa0f17a216035ee | flow_lift.py:51 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| grid_fee.py guard | 9297f123a6265555 | grid_fee.py:483 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| grid_fee.py boundary | b5f0a73275608684 | grid_fee.py:360 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| optimizer.py constant | eee37674711fa45f | optimizer.py:2006 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | fullgate.py |
| optimizer.py guard | be95c184bf4746ff | optimizer.py:4211 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| optimizer.py boundary | e53563e772b70dbc | optimizer.py:4229 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| optimizer.py clamp | 7f048d7823b17826 | optimizer.py:4250 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| price_model.py constant | 0ea7620ce058c489 | price_model.py:66 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| price_model.py guard | b9b6cf1d15a84248 | price_model.py:337 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| price_model.py boundary | a5c9796d35117839 | price_model.py:342 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| price_model.py clamp | 3a064c11321daba7 | price_model.py:417 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| sysid.py constant | 88732fcb7c604858 | sysid.py:549 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| sysid.py guard | 0d5a6ef5041b90f9 | sysid.py:1606 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| sysid.py clamp | 80cb9a8152f72e57 | sysid.py:2411 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| sysid.py boundary | 822c0c6477ed703e | sysid.py:1708 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| tariff.py boundary | 246043395831f540 | tariff.py:128 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| tariff.py guard | de935c38786265e7 | tariff.py:437 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| thermal_model.py clamp | 43b54266f12bfb21 | thermal_model.py:4453 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| thermal_model.py guard | dfe094233a9164e0 | thermal_model.py:4455 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| tariff.py clamp | 5f094dbca9a593e9 | tariff.py:750 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| thermal_model.py boundary | 3d4899a05eb126c3 | thermal_model.py:940 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |
| coordinator.py boundary (merged) | db9b59ec36304943 | coordinator.py:10331 | SURVIVED | 0 | ALL TEST SCRIPTS PASSED | retake.py |

## Positive control: the gate on this box kills a mutant

The null shows the gate stays green with no mutant. It does not show that a
mutant reaching a check turns the gate red here. Control: 8e82d7a0b3617003
(`sysid.py:1549`, `hour >= cfg.start_hour` -> `hour > cfg.start_hour`), which the
D3-s1 gate record on main names KILLED by `tests/features.py` alone
(`s1/state/gates/8e82d7a0b3617003.json` on main). It was run by the same
command on the same box (`control/8e82d7a0b3617003.json`, `.log.gz`): KILLED, gate_rc 1,
`2 TEST SCRIPT(S) FAILED`. The killers were `tests/features.py`, as in the wave,
and `tests/harness_headers.py` (6 of 115: `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`'s
fitted/within10/interval_refused RESULT lines print 0 against headers of 7 to 16).
On the box that took that record, `harness_headers.py` did not fail in this mutant's run at all
(its `failed_scripts` is `features.py` alone), while its null failed five scripts, `harness_headers.py`
among them (4 checks). Why the round-4 arm moved here and not there is not measured; that box ran a
stripped tree (`fullgate.py`'s reset note), and this one an unstripped one.

## Result

- 33 of 33 sampled keys SURVIVED: gate_rc 0, `ALL TEST SCRIPTS PASSED`, against
  a green null on each box. The positive control shows the same gate kills a
  mutant it reaches. Under the carry's rule no key is a non-finding, and no
  stratum is owed a further re-take.
- The wave's survivor claim holds on this sample. The concern behind the carry
  was a mutant killed only by an already-red check reading as a survivor. That
  did not occur on any sampled key: with a green null any red script is a
  kill, and no sampled key turned one red.
- Scope of the claim: the 32 strata of `keys.tsv` plus db9b59ec. It is not a
  measurement of the record's other survivors (verified or weakened in JUDGE.json, less the 32
  sampled). Those rest on the judge's
  record-level comparison (`wave-judge/gatecmp.json`), which this sample does
  not contradict.

## Incidents on this box

- After key 473508040d23cc21's gate, which printed `ALL TEST SCRIPTS PASSED`,
  `fullgate.py`'s `git reset` hit a stale `index.lock`. The lock was created at
  23:47:14Z mid-gate, and no git process held it. No record was written, so the
  key was re-run in full after the lock was removed and the lease released.
  The record above is the re-run.
- A container restart stopped b25e80c59b31c20d's gate partway. The tree was
  restored to the baseline, and the stale lease and a leftover `env_drift`
  worktree were cleared. The key was re-run in full.

## Storage

Each gate's raw `run.sh` output is kept gzipped (`gzip -9 -n`): `gates/<key>.log.gz`,
`gate/null.log.gz` and `control/<key>.log.gz`. Each was checked against the sha1 of
its uncompressed log before the raw file was removed, and `zcat` returns it byte for
byte. The drivers (`s1/fullgate.py`, `gate/retake.py`) write the raw `.log`; the
verdict is read from the `.json` beside it, which is stored as written.
Uncompressed, the logs were 582960 of the branch's 584525 added lines
(`git diff -M -w --numstat`), and `machinery_ratchet.py`'s
`churn_per_kilo_product_lines` refused that.
