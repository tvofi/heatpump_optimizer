HACS default-repository review hacs/default#14201 (CHANGES_REQUESTED at v10.4.16) asks two changes; both are built here.

- **The review's first ask: no config or options dialog promotes another project.** The `scenario_savings` step's description in the config flow and the options flow carried `{external_offer}`, which `scenario_offer.external_offer_placeholder` filled with the ha-nuclear-whatif pitch and an install link. The placeholder is gone from the two descriptions in `strings.json` and all six `translations/*.json`. Both flows now pass `{"currency": ...}` alone. Four names used only by the pitch are deleted: `external_offer_placeholder`, `install_url_for`, `EXTERNAL_OFFER_TEXT` and `EXTERNAL_REPO`, along with their six `tests/mutation_ledger/killed_by/scenario_offer.py/` pins. The repair that offers to connect ha-nuclear-whatif once it is installed is unchanged: `async_maybe_offer_external_integration`, `_external_installed`, `ScenarioExternalOfferRepairFlow`, the issue strings, and the decline/accept marks the flows still write, which gate that repair. `README.md` names the integration in a short paragraph of its own after the Scenario savings sentence, with its link.
- **The review's second ask, built: the circulation restore returns the pump's prior state.** `circulation.py` registered `Restorer(..., neutral=1.0)`, armed only before an off write. So Off or unload switched a pump on even if the user had it off before the optimizer first wrote to it. Now every pump write arms `off_restore` with `baseline_of=_reading` (on 1.0, off 0.0). That is `off_restore`'s existing persisted-baseline mechanism, the one the heat curve and the number restore use. The first arm captures the reading and later arms keep it until a restore uses it up.
- **Legacy record.** An earlier release's persisted record (`{"circulation_space": null}`, armed with no baseline) would otherwise be dropped without being written. A pump that release held off across the upgrade would then stay off. `off_restore.Restorer` gains `unread_value`: what an entry with no baseline restores. Circulation sets it to 1.0, the earlier release's hand-back. With `write_unread=True`, a reading that is neither on nor off (`unknown`) arms the same entry, so such a write is still sent and restores on, as before.

Alternatives considered:
- A circulation-only fix that keeps `neutral=1.0` and reads the state at restore time. It lost: by then the reading is the optimizer's own write. `off_restore` already owns capture-before-first-write and persists it across a restart.
- Recapturing the legacy `null` entry's baseline at the next arm, which is `_arm_restorer`'s default for a neutral entry under a baseline restorer. It lost: that reads the optimizer's own off as the baseline, and the pump stays off.
- Keeping `install_url_for` for the README. It lost: the README is static text and links to GitHub directly. The function had no other caller (`grep -rn install_url_for custom_components/` at the head prints nothing).

## Head

fc0a8a41d928fda0ff5cbbe02c63bc8c1c0af388, measured against merge base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 (origin/main's tip, 346ae68de9, at 2026-12-19 20:30 UTC, `date -u`; the branch is cut from it).

`tools/pr/prepr.sh` with `PREPR_SKIP_CLOSURES=1` ran its code steps and its self-test (`608 passed, 0 failed`) at 9f60dc0311 and passed. It was stopped by the session's 30-minute background limit after `claims hygiene`. The delta from 9f60dc0311 to this head is the one pin in `tests/features.py` named under Figures and the five `tests/mutation_ledger/killed_by/` pins on lines this diff rewrote (`circulation.py` `command` and `_register.restorer`, `off_restore.py` `_restore_key`), which `ci_predict.py` reported as stale. `git diff 9f60dc0311 HEAD --stat` lists only those files, and the full `tests/features.py` exits 0 at this head (`ALL 6488 FEATURE CHECKS PASSED`). So the clean prepr run at this head is `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1`, which writes no receipt; CI's governance job reruns the self-test.

## Mutation proof

- The blocking fix's own revert:
  `python3 tools/audit/seat/mutant_run.py --probe --diff 346ae68de9...HEAD --mutant 'custom_components/heatpump_optimizer/scenario_offer.py:763 LINE_REVERT' --cmd 'python3 tests/features_surface.py'` (with `PYTHONPATH=tests/hastub`)
  `PROOF custom_components/heatpump_optimizer/scenario_offer.py:763 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- The non-blocking fix's own revert:
  `python3 tools/audit/seat/mutant_run.py --probe --diff 346ae68de9...HEAD --mutant 'custom_components/heatpump_optimizer/circulation.py:64 LINE_REVERT' --cmd 'python3 tests/features_actuation.py'`
  `PROOF custom_components/heatpump_optimizer/circulation.py:64 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- Failing test first:
  - With the head's tests over the merge base's `scenario_offer.py`, `strings.json` and `translations/`, `tests/features_surface.py` printed `FAIL R11-SCEN-COV-5: the config and options scenario_savings forms carry no external offer ...` with `placeholder={'config': {'currency': 'SEK', 'external_offer': "\n\nExample external source: ... ha-nuclear-whatif ([install or view guide](https://github.com/tvofi/ha-nuclear-whatif#installation)) ..."}, 'options': {...same...}}`, then `1 of 828 FEATURE CHECKS (surface) FAILED`.
  - With the head's test over the merge base's `circulation.py` and `off_restore.py`, `tests/features_actuation.py` printed `FAIL the circulation restore returns each pump to the state it read before the first write ...` with `('off', (True,), False): []`, `('off', (True, False), False): [('turn_on', 'switch.circ')]`, `('off', (False,), False): [('turn_on', 'switch.circ')]`, `('off', (False, True), False): [('turn_on', 'switch.circ')]`, `('on', (True,), False): []`, then `1 of 207 FEATURE CHECKS (ACTUATION SEAM) FAILED`.
- Every added line in `circulation.py` and `off_restore.py`, drawn by `python3 tools/audit/seat/mutant_run.py --diff 346ae68de9...HEAD --path custom_components/heatpump_optimizer/circulation.py --path custom_components/heatpump_optimizer/off_restore.py --cmd 'python3 tests/features_actuation.py'`:
  - The first run left three survivors. Two were `CONST_SWAP`s of the restore value 1.0 to 2.0 (the on value in `circulation.py`'s state reader, and its `unread_value`), which `_send`'s truthiness treats as on. The test now pins the captured baseline (`async_armed_entry` value 1.0/0.0) and the legacy `unread_value` 1.0, and both are killed on the re-run.
  - The one survivor left is the `_pump_restored` docstring's `LINE_REVERT`. It is a docstring, so the mutant is equivalent.

## Null control

- `R11-SCEN-14` (unchanged, green at the head): with ha-nuclear-whatif installed, `async_maybe_offer_external_integration` still raises `scenario_external_offer`, and the repair's decline still stores `install_declined`, `connect_offered` and `connect_declined` and clears the issue. `R11-SCEN-COV-5` at the head still checks that the repair's `confirm` form renders and that `connect` makes an entry. The repair offer is untouched.
- Circulation: the rows whose prior state is on restore `turn_on` at the merge base and at the head; the base's fixed neutral produced the same. The legacy row (`{"circulation_space": null}` persisted, the pump held off) restores `turn_on` at both ends. The cooling hand-back check (`the cooling hand-back: each armed space writer restored once ...`), whose pump reads on, is unchanged and green.
- `GOLDEN_MODE=drift` against the merge base: `tests/golden.py` exits 0, and both claim files are byte-identical to the base (`git diff 346ae68de9...HEAD -- tests/golden/` prints nothing).

## Figures

- Scoped gate: `python3 tests/closure.py select --diff 346ae68de9 --workdir "$D"` printed `MODE: SCOPED -- 33 script(s) run, 10 scoped out`. Each script in `$D/scope.run`, plus `tests/layout.py`, `tests/env_drift.py --claims-only 346ae68de9` and `tests/closure.py selftest`, was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift` and exited 0.
- D12 matrix over the axes this diff reaches:
  - Scenario: the config flow × options flow `scenario_savings` form on a clean install (nothing declined, ha-nuclear-whatif not installed: the one state the pitch rendered for). Before this diff the other states (enabled, declined, installed) already rendered `""`. `R11-SCEN-COV-5` also walks `strings.json` plus every `translations/*.json` × {`config`, `options`} (14 descriptions) for `{external_offer}` or `nuclear`, and finds none.
  - Circulation: prior state {off, on} × the optimizer's writes {on; on, off; off; off, on}, plus the legacy row: 9 rows in `tests/features_actuation.py`, check `the circulation restore returns each pump to the state it read before the first write ...`. The existing 160-row cooling matrix (`every row of the matrix: the space writers write outside cooling ...`) is green. The hot-water pump registers through the same `_register` and restorer factory, so its rows are the space pump's.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 346ae68de9`: `Architecture score: dS +0.0000 NULL`.
- `tests/features.py`: the pin `the two circulation pumps and the supply switch are restored to on (neutral 1.0) ...` read `Restorer.neutral` 1.0 for both pumps, and the design moves from that value, so it went red at the first head. The check is rewritten to read each restorer's `(entity_id, neutral, unread_value, baseline_of set)`: the supply switch `("switch.hp", 1.0, None, False)`, each pump `(…, None, 1.0, True)`. `python3 tools/audit/seat/features_block.py --prelude 'from heatpump_optimizer import pump_arbiter as _pa' 'R11-SEAM-actuation-release: one restore owner'` prints it `ok`.
- `tests/doc_claims.py`: the 40-word comment ratchet refused a first draft of `circulation.py`'s module docstring (`long units 0 -> 1`). The sentence was split, and the re-run printed `ALL 476 checks PASSED`.

## Unpinned sites

- custom_components/heatpump_optimizer/circulation.py:64 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_actuation.py in the `mutant_run.py --diff` run under Mutation proof
- custom_components/heatpump_optimizer/circulation.py:76 RETURN_DEL: pinned by mutation-autofix; killed by tests/features_actuation.py (same run)
- custom_components/heatpump_optimizer/off_restore.py:407 BOOLOP: pinned by mutation-autofix; killed by tests/features_actuation.py (same run)
- custom_components/heatpump_optimizer/off_restore.py:407 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_actuation.py (same run)
- `custom_components/heatpump_optimizer/circulation.py:80 LINE_REVERT`: equivalent, a docstring line; it survives because no behaviour reads it.

## Red checks

- `tests / mutation` at fc0a8a41d928: red by construction on the 4 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

- dev/governance/roles/fixer.md: cost: prepr.sh's owed self-test took 777 s on this seat and the whole run went past the cloud session's 30-minute background limit, which stopped it, so the run at the handoff head is `PREPR_SKIP_CODE=1` (see Head). Carry: dismissed: a limit of this seat's environment, not a gap in the policy

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
