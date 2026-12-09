Fix review: merge 025f949d486356b58fa459ba32a3ab26a62102b7

bus-nonce: f79f5c92585827627d26f0b8b157d464

## Summary

R11-SEAM-product-text (PR #4196) is reviewed in round 1, from a detached worktree at 025f949d486356b58fa459ba32a3ab26a62102b7. The merge base is fadeb8cda158cdfb2d7f33bbaadc5d8d0ffb0abc. The diff touches `services.py`, `topology.py`, the card, the translations, docs, tests, claims, closures and the mutation ledger. Every check below was re-run at this head. All of the fix's production lines are killed by checks that fail for the reason the body gives. CI classifies GREEN and the head merges cleanly with origin/main.

## Evidence

- RESULT classify: `GREEN 025f949d486356b58fa459ba32a3ab26a62102b7 pending: none red: none`. Read twice, at the start and just before this verdict. The live PR head was re-read through the REST API and is still 025f949d486356b58fa459ba32a3ab26a62102b7.
- RESULT merge: `git merge-tree --write-tree origin/main 025f949d48` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`). There is no conflict.
- RESULT vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`.
- RESULT head checks: `tests/features_surface.py` gives `ALL 586 FEATURE CHECKS (surface) PASSED`. `tests/plan_view.py` then `node tests/card.mjs` gives `ALL CARD CHECKS PASSED` (ev/features_surface_head.txt, ev/card_head.txt).
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_surface.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_surface.txt).
- RESULT own mutants: these are the reviewer's own targeted mutants, separate from the fixer's probe. 15 of 16 are killed (ev/own_mutants.txt).
  - `services.py`, killed by `features_surface.py` with the #3798 fallback rows failing:
    - `_english` returns the key;
    - the window fallback goes back to exception-style text;
    - the manual-plan fallback goes back to `str(err)`.
  - `topology.py`, killed by the 96-row layout catalog check, the no-emitter check or the 24-row buffer check:
    - `contradicted` ignores the lower answer;
    - `contradicted` ignores the upper answer;
    - a missing answer counts as contradicting;
    - `_layouts_for` reads answers by the install's zone count;
    - the summary heading ignores `is_store`;
    - the `_slot_labels` buffer guard is off;
    - `_positional` drops the requirement.
  - The card, killed by `tests/card.mjs`:
    - the `placeLabel` gate is off;
    - `edgeLabel` drops `topo`;
    - the radiators role label is dropped;
    - the floor role label is dropped;
    - the buffer role label is off.
  - The one survivor is `b.cfgPage = ... placeLabel(b.place)` without `topo` (C6). It is an equivalent mutant: `SETUP_CONFIGURE_PAGE.buffer_tank` is `setup.page_building`, so `placeLabel` is never reached there for `buffer_tank`. Nothing observable changes.
- RESULT null control (Carry 2): with the base `services.py` under the head's tests, `features_surface.py` exits 1 and all 6 `#3798` fallback rows fail. This matches the body (ev/null_control_base_services.txt). With the fix reverted, the pinned tests fail.
- RESULT claims: `env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE`, rc=0. `GOLDEN_MODE=drift tests/golden.py` gives the same result. The five claimed fixtures (`coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_two_zone`) carry the text-only direction the body states.
- RESULT ratchet: `tests/structure.py` prints `STRUCTURE RATCHET PASSED`, including `functions_cc_over_15 25 <= 25`. No budget file is raised.
- RESULT archscore: `score.py --diff <merge-base>` prints `Architecture score: dS +0.0000 NULL`.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff. `strings.json` equals `translations/en.json`.
- RESULT census (Carry 2): the body's regex over `services.py` gives 7 lines at merge base fadeb8cd (471, 495, 518, 881, 1174, 1346, 1469) and 2 at the head (514 is the key selector, 1488 is the log line). The counts match the body. The base line numbers differ by 2 from the body's, which were taken at the earlier merge base 2d1d24a4.
- RESULT class enumeration: the keyed-raise class was searched beyond the body's rule. Across `custom_components/heatpump_optimizer/*.py`, 37 keyed `ServiceValidationError`, `HomeAssistantError` and `ConfigEntry*` constructions were inspected (services 29, button 5, coordinator 2, debugger 1). Apart from the two `_english` sites, none passes exception text as its message. The class is closed by this diff.
- RESULT D12 matrix: the five rows in the body are each driven by a named check that the own mutants above showed is live:
  - zones x upper answer x lower answer x language (96 rows);
  - buffer store x valve x tanks x language (24 rows);
  - lower answer x topology (8 rows);
  - layout-editor place and edge, plus the health page's buffer label (7 rows);
  - refusal routes (6 rows).
  The axes the body lists as not reached (DHW, cooling, control surface, sensor presence) are not read by any changed line. No reachable row is missing.
- RESULT owed reds: `merge_train.py owed-reds` lists `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`, and none of these is red at the head. The latest `pr-contract / pr-contract` run (148225581238) and `gate` (148241241017) are success. `tests / nightly-status` is red but outside the owed set.

## Notes

- Note: stale-body: the `## Red checks` section still describes `pr-contract / pr-contract` as failing on codeql settling. Its latest run at this head, 148225581238, is success, and classify reads GREEN. The `## Head` paragraph is also duplicated. These are paperwork only.

## Findings

none
