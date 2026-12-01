Fix review: merge ebcf9e0d1a15299d997ed2492b03b2299c37fe9e

bus-nonce: 631066fedd244a12b2b936bdc86cdf28
pending-ci: gate

## Scope

Round 4, a delta review over the reviewed head `58c20e89d3a6e3977105df097120fab3e88efa63`. `git diff 58c20e89d3 ebcf9e0d1a` is one commit, `ebcf9e0d1a`, touching only `tests/features_surface.py` (-151 lines) and `tests/closures.json` (the script's `seconds`, 35.0 -> 4.2). There is no production delta, so the scope does not widen. From the fourth round a re-cut is owed (fix-review.md); this round is the previous block's repair applied exactly, so the PR has no open review finding left to re-cut against. I say so here so the orchestrator can weigh it.

## Previous findings

- The block `metric-gamed: features_freeze copy rule` is resolved. The delta deletes every `_sf_dsp_*`/`_SF_DSP_*`/`_sf_spread_prices` binding, together with the `_DspNS`, `_sf_dsp_om`, `_dsp_dl`/`_dsp_pa`, `_DspPlanner`, `_DspOpt`/`_DspCfg` and `_DspTM`/`_DspTP`/`_DspTS` imports that only they used. That is the repair the previous verdict named. No name from the deleted set is left in the file at head (grep: 0 hits each). The module-level monkeypatches of `optimizer._dhw_build`, `_relaxed_plans`, `_multi_start_minimize` and `_commit_runs` go with the block. The file has no `.optimize(` call left. Its one remaining optimizer use, `_cr_opt._lbfgsb_restart` (head line 2240), calls none of the formerly patched names, so the earlier leak was not holding any later check up.
- The note `figure-stale` is resolved: the body now states `ALL 125 FEATURE CHECKS (surface) PASSED`, which I measured at this head.
- The note `carry-misrouted` is resolved: the body's `_sw_*` dismissal now names roster R11-ARBITER-PLANT (its carry 2).
- The instrument finding on `features_freeze.py`'s name-keyed copy rule was dismissed to the orchestrator for routing. This head does not move it.

## Evidence

- Head measured: `ebcf9e0d1a15299d997ed2492b03b2299c37fe9e` (ev/HEAD.txt). It equals the PR's `head.sha` as read from the API and the SHA the body names. The body says "three commits on `6c4a0c70`", and `git rev-list --count 6c4a0c70..ebcf9e0d1a` returns 3.
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 125 FEATURE CHECKS (surface) PASSED` at both `58c20e89` and `ebcf9e0d`, so the check count is unchanged by the deletion (ev/features_surface_head.out, ev/features_surface_reviewed_head.out). Wall time locally was 7.2 s at `58c20e89` and 5.1 s at the head, on a loaded machine. The direction matches the `closures.json` re-record, but I did not re-derive its 35.0 -> 4.2 recording; CI's `tests / closures` grades it.
- Step 1, mutation, on this delta: the delta deletes test code and writes no production line, so it draws no mutant. The control that stands in for it is the deletion itself: with the block gone, all 125 checks still pass, so no check read it.
- Step 14: the freeze's `HOLDS` is now earned by deletion rather than renaming. `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` at this head (ev/features_freeze_head.out).
- `git merge-tree --write-tree origin/main ebcf9e0d1a` exits 0. The driver printed `LEDGER-MERGE: resolved tests/closures.json`, so there is no conflict (ev/merge_tree.*).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json` and `RELEASE_NOTES.md` are untouched three-dot.
- The delta's commit messages carry no Claude or Co-Authored-By trailer.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head printed `ALL 2829 ENTITY CHECKS PASSED` (ev/entities_head.out). It ran because the delta touches `tests/closures.json`.
- CI: from 15:05 to 15:33 UTC, every run of `merge_train.py classify ebcf9e0d1a15299d997ed2492b03b2299c37fe9e --pr 3933` printed `WAIT ebcf9e0d1a15299d997ed2492b03b2299c37fe9e pending: gate red: none` (ev/classify.log). At 15:34 UTC, `tests / closures`, `tests / coverage` and `tests / mutation` were still running. No required check had concluded red at that point, apart from `budget-raise-gate`, which classify does not count as a gate red (the owner's review clears it), so no owed red is answered here. I am returning this verdict with `pending-ci: gate`. The relay posts it only once CI at this head is GREEN.
- The review packet's refusal, `introduced-red: unreadable: ... instrument-self-tests ... in_progress`, was read while those checks were still running. `governance / instrument-self-tests` has since finished and is not red.
