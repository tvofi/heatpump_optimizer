Replaces `rank_sensor_gaps`, `rank_sensor_advisor`, `feedback_gaps`, and typed "recommended" text with one ordered table (`input_rank.py`), keeps required stars only on fields with no starting value, prefixes empty-by-default optional fields with localized `Optional.`, fixes prefill platform attribution, unit conversion, and executor offloading, records four improved structure rows, updates stale user-facing docs and dangling `"that switch"` wording, and restores live test checks (`#5101`, `#5183`, `#5207`, `#5466`, `#5488`, `#5506`; design `93c0c40511ccb078b4b4c4313657ef9f2d61b205`, verdict `a1c1bba776824bd414def97c4ec4d07737536c32`).

## Head

`8be12589a3c78329eaf88c6e3679382038640526` (branched from `64be378105c6ada8ec622a85c65ac22ea55b7626`, merged `handoff-wip/r13-settings-table` `94c26a12f483601548fd569f0e57822ca9e401bb`).

## Mutation proof

`tests/mutation_table.py --scope changed --base g3-settings-table --max 0` at `8be12589a3` exited `0`: `0 unpinned site(s) of 13383 candidate sites, 0 at the ratchet base 94c26a12f483601548fd569f0e57822ca9e401bb; the ledger agrees with the deterministic inventory` (`MUTATION TABLE PASSED (empty pool)`).

- 54 stale dispositions for deleted functions were pruned in `ef4ce681f4`.
- `--pin-killed` across `tests/guard_pins.py`, `tests/config_flow_steps.py`, `tests/features_surface.py`, `tests/features.py`, and `tests/doc_claims.py` pinned 28 of 33 new sites (null control `coordinator.py:369 NULL_COMMENT` survived every driver).
- Three new checks added to `tests/features_surface.py` in `6ab45d7b0b` killed and pinned 4 of the 5 survivors (`coordinator.py:5581 RETURN_DEL`, `input_rank.py:101 BOOLOP`, `input_rank.py:250 RETURN_DEL`, `topology.py:1478 GUARD_OFF`).
- The remaining 1 site (`topology.py:1476 GUARD_OFF`, `if not items:` in `topology.word_missing`) is recorded as `equivalent` in `tests/mutation_ledger/survivor_triage/topology.py/word_missing.GUARD_OFF.1cb525c8.json` because dropping the early return only builds a pure local `labels` dict before returning `[... for row in items] == []`.
- `tests/typing_ruler.py` was skipped in `--max 0` because `HPO_TYPING_PYTHON` is unset.

## Null control

All 50 unmoved plan fixtures in `tests/env_drift.py --all g3-settings-table` stayed unchanged vs `94c26a12f4` (28 `byte-identical` + 22 `may-drift` `did not move here`). Only `config_flow` (49 `.required` leaves: `Required -> Optional` on defaulted fields) and the 6 `coord_*` fixtures (8 leaves each vs `g3-settings-table`: `sensor_advisor` and `feedback_gaps` removed; `sensor_gaps`, `gaps`, `top_slot`, `native_value` switched to `input_rank`) moved, and all 7 are claimed in `tests/golden/claimed_drift.txt`.

## Figures

`structure.py` at `8be12589a3` (`STRUCTURE RATCHET PASSED`, recorded in `298d469a95`, `recorded_at` unchanged at `463533c559bff0b71d7bbfaf04ce4f56f1624565`):
- `class_excess_loc`: `13869 -> 13853`
- `inherited_excess_loc`: `496 -> 466`
- `max_class_loc`: `5406 -> 5405`
- `module_excess_loc`: `15861 -> 15623`

`dev/audit/rounds/round4/D6/claims.py` at `8be12589a3`: `claims_extracted=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`, `arch_modules_on_disk=162`, `arch_map_listed=162`, `arch_map_missing=0`, `arch_map_phantom=0`.

## Red checks

- `tests/features_model.py` (`1 of 1231 FEATURE CHECKS (MODEL SEAM) FAILED`, run at `7a996aa3b4`): pre-existing `#5184` regression from base `r13-settings-table` commit `39006278ba` (`comfort_learning.py`). Out of scope for `R13-INPUT-RANKING`.
- `tests/env_drift.py --all g3-settings-table` (rc=1, run at `7a996aa3b4`): 0 `UNCLAIMED` lines and 7 `CLAIMED` lines; exits 1 solely on `7 COMMITTED FIXTURE(S) ARE STALE` because golden files are not re-recorded here.
- `tests/entities.py` (`2 of 3498 ENTITY CHECKS FAILED`, run at `8be12589a3`): only the two `#1471` checks failing with `no github remote on origin` in the offline burst clone.
- `tests/typing_ruler.py` (rc=0, run at `7a996aa3b4`): source-only (`ALL 14 typing-ruler source checks PASSED`); mypy census requires CI (`HPO_TYPING_PYTHON` unset).

## Forward-carry

`#5184` `comfort_learning.py` vs `tests/features_model.py:16968` failure. Carry: `R13-SETTINGS-TABLE`.
Re-recording the 7 claimed golden fixtures on canonical CI and running the Linux closure check / mypy typing census. Carry: PR integration / CI.

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
