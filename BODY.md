HACS default-repository review hacs/default#14201 (CHANGES_REQUESTED at v10.4.16) asks two changes; both are built here.

- **The review's first ask: no config or options dialog promotes another project.** The `scenario_savings` step's description in the config flow and the options flow carried `{external_offer}`, which `scenario_offer.external_offer_placeholder` filled with the ha-nuclear-whatif pitch and an install link. The placeholder is gone from the two descriptions in `strings.json` and all six `translations/*.json`. Both flows now pass `{"currency": ...}` alone. Four names used only by the pitch are deleted: `external_offer_placeholder`, `install_url_for`, `EXTERNAL_OFFER_TEXT` and `EXTERNAL_REPO`, along with their six `tests/mutation_ledger/killed_by/scenario_offer.py/` pins. The repair that offers to connect ha-nuclear-whatif once it is installed is unchanged: `async_maybe_offer_external_integration`, `_external_installed`, `ScenarioExternalOfferRepairFlow`, the issue strings, and the decline/accept marks the flows still write, which gate that repair. `README.md` names the integration in a short paragraph of its own after the Scenario savings sentence, with its link.
- **The review's second ask, built: the circulation restore returns the pump's prior state.** `circulation.py` registered `Restorer(..., neutral=1.0)`, armed only before an off write. So Off or unload switched a pump on even if the user had it off before the optimizer first wrote to it. Now every pump write arms `off_restore` with `baseline_of=_reading` (on 1.0, off 0.0). That is `off_restore`'s existing persisted-baseline mechanism, the one the heat curve and the number restore use. The first arm captures the reading and later arms keep it until a restore uses it up.
- **Legacy record.** An earlier release's persisted record (`{"circulation_space": null}`, armed with no baseline) would otherwise be dropped without being written. A pump that release held off across the upgrade would then stay off. `off_restore.Restorer` gains `unread_value`: what an entry with no baseline restores. Circulation sets it to 1.0, the earlier release's hand-back. With `write_unread=True`, a reading that is neither on nor off (`unknown`) arms the same entry, so such a write is still sent and restores on, as before.

Alternatives considered:
- A circulation-only fix that keeps `neutral=1.0` and reads the state at restore time. It lost: by then the reading is the optimizer's own write. `off_restore` already owns capture-before-first-write and persists it across a restart.
- Recapturing the legacy `null` entry's baseline at the next arm, which is `_arm_restorer`'s default for a neutral entry under a baseline restorer. It lost: that reads the optimizer's own off as the baseline, and the pump stays off.
- Keeping `install_url_for` for the README. It lost: the README is static text and links to GitHub directly. The function had no other caller (`grep -rn install_url_for custom_components/` at the head prints nothing).

## Head

d6b4a84f0c8e59fc46d250a85e4d26ff9ba70dc4 is this PR's head, measured against merge base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34. At the measuring run origin/main's tip was c5caddb844 (`git log -1 origin/main`, 2026-12-20 08:26 UTC, `date -u`), and `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged in. The red repair on top of 3d9c90060b is two commits: `tests/features.py` netted back to its frozen line count, and the four mutation-ledger pins for this diff's added sites.

The predecessor's head fc0a8a41d9 (code) was measured as the body's earlier revision states: prepr.sh code steps and self-test `608 passed, 0 failed` at 9f60dc0311, the full `tests/features.py` `ALL 6488 FEATURE CHECKS PASSED`. This pass reran `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` on the committed head with this body, which printed `PRE-PR: d6b4a84f0c8e59fc46d250a85e4d26ff9ba70dc4 ... rc=0 elapsed=2313s`.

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
- Red repair, `tests / fast (3.14, 1/4)`: the job's `tests/entities.py` failed `4 of 3238 ENTITY CHECKS FAILED`. The four were `tests/features.py keeps the freeze ...` and three of its null controls, each carrying `lines: tests/features.py has 106227 lines, above the 106226 tests/features_frozen_budgets.json records`. `git diff --numstat 346ae68de9...3d9c90060b -- tests/features.py` printed `6 5`: the rewritten restorer check's description grew by one line. Its description now takes two lines with the same content, and `wc -l tests/features.py` prints `106226`. Reproduced with the check's own reader, `features_freeze.tree_refusals(.)` from `dev/audit/harnesses/features_freeze.py`: at 3d9c90060b it returns the `lines:` refusal above, and at the head it returns `[]`. The rewritten check's block (`features_block.py` from `R11-SEAM-actuation-release` to `N-service-clamp/P1`) prints `ALL 196 FEATURES BLOCK PASSED`, the restorer check among them `ok`. The manifest's `lines` is not raised.
- Red repair, `tests / mutation` and `tests / mutation-autofix`: `tests / mutation` refused `623 unpinned site(s) against 619 at the ratchet base 346ae68de9..., 4 of them added by this diff`. The autofix lane printed `mutation-autofix: skip-measure-failed -- THE REPAIR DID NOT HAPPEN`, so no bot commit comes. `python3 tests/mutation_table.py --pin-killed --base origin/main` (`PYTHONPATH=tests/hastub`) over every default driver killed all four: `PIN KILLED: 4 pinned, 0 left unpinned`. The `off_restore.py:407 BOOLOP` site was killed by `tests/features.py`, the other three by `tests/features_actuation.py`. That run refused to write (`HEAD moved ... while the pins were measured`), because the features.py commit landed during it. It was re-run with `--scripts tests/features_actuation.py`, which printed `3 pinned, 1 left unpinned`: the BOOLOP site lives under that driver alone. Then with `--scripts tests/features.py` for the BOOLOP site: `pinned   custom_components/heatpump_optimizer/off_restore.py:407 BOOLOP -- killed by tests/features.py`, `PIN KILLED: 1 pinned, 0 left unpinned`. The four ledger files are committed under `tests/mutation_ledger/killed_by/`.

## Unpinned sites

- custom_components/heatpump_optimizer/circulation.py:64 GUARD_OFF: pinned in this PR, killed by tests/features_actuation.py (`--pin-killed`, under Figures)
- custom_components/heatpump_optimizer/circulation.py:76 RETURN_DEL: pinned in this PR, killed by tests/features_actuation.py (same run)
- custom_components/heatpump_optimizer/off_restore.py:407 BOOLOP: pinned in this PR, killed by tests/features.py (same run)
- custom_components/heatpump_optimizer/off_restore.py:407 GUARD_OFF: pinned in this PR, killed by tests/features_actuation.py (same run)
- `custom_components/heatpump_optimizer/circulation.py:80 LINE_REVERT`: equivalent, a docstring line; it survives because no behaviour reads it.

## Red checks

- `tests / fast (3.14, 1/4)` at 3d9c90060b: red on the `tests/features.py` frozen line count (106227 against 106226), which the fc0a8a41 rewrite of the restorer check grew by one line. Repaired here without raising the manifest (Figures). A cheaper detector exists: `dev/audit/harnesses/features_freeze.py`'s `tree_refusals`, which takes under a second. prepr.sh did not reach it because the line was added after its run at 9f60dc0311 (Head). Process state (b): the existing check was not rerun on the final delta. No new detector is built, because the existing one already catches this.
- `tests / mutation` at 3d9c90060b: red by construction on the four sites this diff added, as the earlier body predicted. They are pinned here (Unpinned sites).
- `tests / mutation-autofix` at 3d9c90060b: red on `skip-measure-failed`, the lane's no-repair outcome. No bot commit came, so `--pin-killed` was run by hand here, and no survivor was left to triage.
- `gate` at 3d9c90060b: red only as the aggregate of the three reds above.

## Forward-carry

none

## Friction

- dev/governance/roles/fixer.md: cost: prepr.sh's owed self-test took 777 s on this seat and the whole run went past the cloud session's 30-minute background limit, which stopped it, so the run at the handoff head is `PREPR_SKIP_CODE=1` (see Head). Carry: dismissed: a limit of this seat's environment, not a gap in the policy
- dev/governance/roles/fixer.md: cost: prepr.sh ran with `PREPR_SKIP_CLOSURES=1` at d6b4a84f0c, as the seat brief directs when the closures step cannot run in this environment; closures-autofix covers the pull request. Carry: dismissed: the brief's standing ruling (triage s6-batch194 P616), no gap to route

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

