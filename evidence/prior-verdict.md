Fix review: blocked 98d90ba99b4f1fff9a66223ba346a8af9c83b504 mutation-vacuous: coordinator.py _watch_lift lift_factor and maplift tag, maplift baseline restore, law_moved save trigger, basis_view in the learning view; sensor.py cop basis attribute; cop_law.py parse_map comment-line skip

bus-nonce: rev4013-1796253625

## Block

This is round 2. The review packet rendered as a first round with no `--reviewed-head`, but the return ref already held a `Fix review: merge` verdict for an earlier head, 1828b97edb (commit e992b7e76a, nonce rev4013-1796232173). `review_carry.py 1828b97edb 98d90ba99b` prints FRESH-REVIEW because 98d90ba99b is not the automatic merge of its parents, so that verdict does not carry and this is a full review. I reviewed head 98d90ba99b4f1fff9a66223ba346a8af9c83b504 from detached worktrees at the head and at the merge base 7c9ffb609d.

The 24 mutants the body names hold: every one I re-applied was killed, and so were my own mutants of the map law, the parser's range and points rules, the batch twin's tank floor and the coordinator's scale admission and anchor write (ev/mutants-model.txt). But several lines this diff adds under `custom_components/` change behaviour that nothing in their closure checks. Each mutant below was applied alone at the head and run against `tests/features_model.py`, `tests/config_flow_steps.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/cycle_lane.py`, `tests/ha_contract.py`, `tests/doc_claims.py` and `tests/debug_collect.py`. All of them pass with every mutant in place (ev/mutants-model.txt, ev/mutants-survivors-wide.txt):

- `coordinator.py` `_watch_lift`: `lift_factor(` -> `flow_lift_factor(`. Under a map, the COP health watch would normalise by the nameplate Carnot lift, not the map's own ratio. The body's "`lift_factor` under a map returns `flow_lift_factor`" mutant tests `ThermalModel.lift_factor`, not this call site.
- `coordinator.py` `_watch_lift`: the baseline tag `"lift" if ... else "maplift"` -> `"lift"`. A map's watch would share the nameplate lift baseline, which is the mixing the diff's own comment says the new tag prevents.
- `coordinator.py` store load: `"maplift": "maplift"` dropped from `tags`. Every map baseline would be discarded at restart, because of the `KeyError` -> `continue`.
- `coordinator.py` store load: `or cop_law.law_moved(...)` dropped from `save`. A law change would no longer write the store at load.
- `coordinator.py` learning view: `**cop_law.basis_view(...)` dropped. `cop_basis` would vanish from the payload.
- `sensor.py` `ModelStatusSensor`: the `basis` entry of the `cop` attribute dropped. `tests/features_model.py` checks `cop_law.basis_view` as a function, but nothing reads the published attribute or the payload key.
- `cop_law.py` `parse_map`: ` and not ln.strip().startswith("#")` dropped. `docs/configuration.md` ("a line starting with `#` is ignored", and its example map opens with a `# outdoor:` line) documents this. With the mutant, the documented example is refused as `cop_map_invalid`, and no check notices.

The production code itself reads correctly to me. The block is the missing checks on these seven sites, which are tests and so block under C5. Each one needs a check that fails with its mutant in place, for example: a map install's watch reads the map ratio under the `maplift` tag and its baseline survives a store round-trip; the learning view and the model-status attribute carry `cop_basis`/`basis` only under a map; `parse_map` accepts the documented example verbatim; and a law change writes the store at load.

`tests/features.py` takes more than 10 min per run here. I ran it once with the two `_watch_lift` mutants applied together, and it still prints `ALL 6461 FEATURE CHECKS PASSED`, rc 0 (ev/mutant-watchlift-features.txt), so those two survive the frozen feature script as well.

## Findings

- Residual: `cop_law._row_values`'s `np.isfinite` refusal is near-equivalent. A `nan` or `inf` token is still refused by the axis-order or range rule, under another error key, so its mutant survives with only the key changed. It is not part of the block. Carry: dismissed: near-equivalent mutant, refused by the range rule under another key

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 98d90ba99b` rc 0, no conflict (ev/merge-tree.txt). `git diff merge-base...origin/main -- dev/governance/roles/` is empty, so this contract is current.
- RESULT version: VERSION, manifest version and RELEASE_NOTES.md are untouched three-dot (ev/version-untouched.txt).
- RESULT features_model: `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head: ALL 24 FEATURE CHECKS (MODEL SEAM) PASSED, rc 0.
- RESULT config_flow_steps: ALL 764 checks PASSED, rc 0, at the head.
- RESULT features: `tests/features.py` at the head: ALL 6461 FEATURE CHECKS PASSED, rc 0.
- RESULT harness: `python3 -I dev/audit/harnesses/r11_cop_map.py` gives `off_digest=f3c188561412 parity=na map_cells=0` at the base and `off_digest=f3c188561412 parity=0 map_cells=135` at the head. `lower_floor tank25=2.0 curve25=2.4`; `derate_map` gives cop(0) 3.2666666666666666 with defrost and 2.6133333333333333 without. All of this matches the body. The harness is the fixer's, and the body names no finder's harness (an outside feature request).
- RESULT env_drift: `tests/env_drift.py --all 7c9ffb609d` rc 0: NO UNCLAIMED DRIFT over 56, NO STALE FIXTURE over 56, CLAIMED config_flow (float-free, five leaves added).
- RESULT structure: `python3 tests/structure.py` rc 0, STRUCTURE RATCHET PASSED. Measured: class_excess_loc 17092, max_class_loc 7642, module_excess_loc 21859, duplication_copies 5. Each equals the raised budget.
- RESULT mutation-ledger: each of the 11 deleted `killed_by` pins names an `old` line that is no longer at the head in that exact text (re-indented into the map branch or merged into `_derate_factor`). These are re-keys for the autofix, not lost kills.
- RESULT save path: `_thermal_learning_payload` is written whole by `QuarantiningStore.async_save`, with no merge. Removing a map therefore drops `cop_law_anchor`, and the scale restarts once, not on every boot.
- RESULT mandate: issue comment 6893738184 on #3394 is by tvofi, scope all, until 2026-12-15T12:00Z.
- RESULT CI: `merge_train.py classify 98d90ba99b --pr 4013`, polled about every 70 s from 23:27Z, printed `WAIT ... pending: gate red: none` throughout, with the head's check runs queued. No red is read yet, so `## Red checks` owes nothing at this head.
- Note: figure: the Raise justification's `class_excess_loc 17074 -> 17113`, `module_excess_loc 21809 -> 21865` and `script_runs_per_push 60 -> 62` are from the earlier merge base 6aee1e5b92. Three-dot against 7c9ffb609d, the budget file moves 17053 -> 17092, 21803 -> 21859, and the ci rows 64 -> 66 / 76 -> 78. The deltas (+39, +56, +2) match, so this is paperwork and not a block.
- Budget raise (step 14): I hunted for a payment the raise missed and found none I could show improves the code. The duplicated Carnot spelling is justified by `tests/stress.py`'s measured 1.05x allowance, which I did not re-measure.
