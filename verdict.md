Fix review: blocked 6f7652790259840bcea3311f67a7bfd1f61112f3 correctness: a fit restored armed is seeded with the configured free heat, not the learned one, so with the free-heat learner on it can adopt a heat loss 14 to 18 % too low
pending-ci: gate

Round 2 of #4843, delta review: only `git diff f6b680b606923372ff3dbed150c3043be2e49305 6f7652790259840bcea3311f67a7bfd1f61112f3`, two commits. The last reviewed head is f6b680b6, blocked in `probe/pre-4843-f6b680b6-local`. No cloud test has run on this head.

## The previous block is resolved

One item: a restart chose the armed kind again. The previous reviewer's harness, unchanged, at both ends (`ev/restart_kind_both_ends.txt`):

- RESULT at f6b680b6, a fit armed behind a missed probe restarts as `ceiling_probe`, and a probe on a converged house restarts as `fit` when the accuracy store lands first.
- RESULT at this head, all seven cases keep the kind that was armed. The two controls that were right before are unchanged.
- The two assertions that verdict asked for are in `tests/features_model.py`: the kind after a restart, in both load orders.

## Block

**`_async_load_accuracy` re-seeds the restored fit from a plant that does not yet hold the learned free heat** (`coordinator.py:8176`). The line is new in this delta, and its comment says it waits for "the learned house a restored fit is seeded from". The thermal load publishes the learned heat-loss scale to `_thermal_params`, but it leaves the learned free-heat profile in `_internal_gains_profile`. Only the update cycle publishes that, through `_refresh_model_corrections`, and nothing seeds the fit again afterwards. `night_gains_prior_kw` therefore answers the configured constant, and #1655's learned prior is lost for that night.

It needs `internal_gains_learning_enabled` (off by default) and a restart or an options save between the press and the night.

- RESULT (`ev/gains_seed.py`, `ev/gains_seed.txt`; learned profile 0.9 kW, configured 0.3 kW): the prior is 0.900 at the press and 0.300 after the restart, still 0.300 after the first cycle publishes the profile. The profile itself was restored. Null, learner off: 0.300 and 0.300.
- RESULT what the fit then adopts (`ev/gains_effect.py`, on the suite's own night driver `_z1524_run`; true scale 1.0; adoption bar 0.100). The `heavy_old` house, single-zone and two-zone alike:

| free heat above the configured | armed on the learned prior | armed on the configured prior |
|---|---|---|
| 0 (null) | 1.00 | 1.00 |
| 0.6 kW | 1.00 | 0.91 |
| 0.9 kW | 0.95 | 0.86, over the bar |
| 1.2 kW | 0.91 | 0.82, over the bar |

The other two presets adopt nothing in any case with extra free heat, with either prior.

f6b680b6 behaves the same, and the previous verdict missed it. It is still this pull request's: on main the arm is lost at the restart, so no such fit runs.

To clear it: seed from the plant with the learned corrections applied, and assert `gains_prior_kw` after a restart with the learner on. I tried `replace(_ctx_of(self)._thermal_params, **self._model_corrections(dt_util.now()))` as the plant on that line: the prior restores as 0.900, the null stays 0.300 and `tests/features_model.py` passes 362 of 362 (`ev/gains_seed_with_sketch.txt`). That is a sketch, not a reviewed fix.
Carry: R12-SEAM-learners-admission

## Findings

Note: class-ratchet-owed: `tests/class_ratchet.py` reads N-stale-step-actuation 31 against its record of 30 and exits 1. The body names it and the topic it waits on. I did not check that the topic clears it.
Carry: dismissed: named in the body with its owner topic

## Checked on the delta

- RESULT my mutants of the repair, 5 of 5 killed by `tests/features_model.py` (`ev/mutants.txt`): the stored kind not passed, the second seeding dropped, the wait for the thermal read dropped, the unreadable-kind guard off, the no-flow probe gate off.
- The wait cannot return early or hang: setup starts the thermal load first, the read's future is set in a `finally`, and the loader applies the learned values with no await after its read.
- The refactor of `arm` keeps every refusal. A fit refused for its slab no longer changes `kind` or `probe_missed`.
- RESULT all passed at this head: `tests/features_model.py` 362, `tests/features_actuation.py` 212, `tests/finite_boundary.py` 140, `tests/structure.py` against main 1f27f2b0.
- `tests/entities.py` had not finished here after 17 minutes, so I have no result for it. Two of the failures it had printed are on the handover's `updated-for` commit, which this shallow clone cannot see. The other FAIL lines look like the detectors' own planted cases; I did not check each one. The body reports 3278 checks passing; the cloud test decides.
- The delta touches no version file, golden, claim or policy file. It merges into main 1f27f2b0 without a conflict.
- Three other open pull requests have their heads in this one's history: #4842, #4853 and #4857, from `batch/r12-w1b`. Of their added production lines, all of #4853's and #4857's are in this tree and all but 4 of 550 of #4842's (`ev/ancestors.txt`). Those 4 are the hybrid cost and capacity reads, which d45e14d0 moved onto the entry config.
- Not run: the finder's #4456 harness, which the body says is not in the tree; `tests/features.py`, `tests/golden.py`, `tests/stress.py`, the mutation table and the gate. The new ledger pins were read as a file list, not re-driven.
