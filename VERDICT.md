Fix review: blocked 6c3f1ec28e186b19e551eb3c016ae1654053d12f class-open: axis language unenumerated (e.g. de room_source_a_surface_entity label)

bus-nonce: a654b7a13e2c465c0b595dcc9b2c03ce

Round: first review of #4353, at head `6c3f1ec28e186b19e551eb3c016ae1654053d12f`. The scope is full: the whole three-dot diff over merge base `841de52392807b9a74aca70757083f19e16c72f6`.

## Block

- The six new setup slots get labels in `_SV` only. `topology._TRANSLATIONS` carries five languages (sv, de, fi, nb, da), and every pre-existing slot label is in all five. For example, "Stove or flue sensor" appears in each table. `tests/features_surface.py`'s check "every D12 setup row reads the same plant in every language, with every slot label and summary heading translated" quantifies over all of `_TRANSLATIONS`, but its `_d12_rows` include no room-source install, so it never reaches the new slots. The PR's own label check tests `"sv"` only. Measured at the head with `ev/lang_probe.py` (A masonry + B air-to-air): `LANG sv: 4 room-source slots, 0 untranslated`, while `de`, `fi`, `nb` and `da` each print `4 room-source slots, 4 untranslated` (`ev/lang_probe.out`). A German, Finnish, Norwegian or Danish install with a room source therefore gets English labels in setup_topology. The existing invariant refuses that for every other slot. The perturbation is its own control: the GUARD_OFF and always-true mutants (`ev/mut-guardoff.log`, `ev/mut-alwaystrue.log`) make the room slots reach the D12 rows, and that check then fails with `full/de: English labels ['room_source_a_surface_entity', ...]`. Owed: de, fi, nb and da entries for the six labels, plus a room-source row in `_d12_rows` (or the PR's label check run over every `_TRANSLATIONS` language) that fails with any one entry removed.

## Evidence

- Head: the PR head reads `6c3f1ec28e186b19e551eb3c016ae1654053d12f` (REST `pulls/4353`), and `ev/HEAD.txt` holds it. `review_carry.py 0094206b4a1a4e27aa4d233deb4fd6dfe4d44bb1 6c3f1ec28e186b19e551eb3c016ae1654053d12f` prints `CARRY`, because the only commit on top is the bot's `ci: pin killed mutants`.
- Merge: `git merge-tree --write-tree origin/main 6c3f1ec28e186b19e551eb3c016ae1654053d12f` exits 0 (tree `99554299df`). `LEDGER-MERGE: resolved` appears for `dev/audit/rounds/round4/D6/claims.{md,json}`. No conflict.
- CI: the cloud CI ref `ciproxy/4353-0094206b` RESULT reads `VERDICT: PASS` at `0094206b4a` (MODE: SCOPED, 34 scripts run). Live `merge_train.py classify 6c3f1ec28e186b19e551eb3c016ae1654053d12f --pr 4353` printed `WAIT 6c3f1ec28e186b19e551eb3c016ae1654053d12f pending: gate red: none` (rc 3) on both runs (`ev/classify-first.txt`, `ev/classify.txt`). The block is on code, so it does not depend on CI.
- Tests at the head: `tests/features_surface.py` prints `ALL 826 FEATURE CHECKS (surface) PASSED`.
- Mutants (reviewer's own, each in a fresh worktree at the head, driver `tests/features_surface.py`, logs `ev/mut-*.log`):
  - `_slot_driven` GUARD_OFF (`if False:`): killed, 3 FAILs.
  - `return key in room_keys` changed to `return True`: killed, 3 FAILs.
  - `read_entity_keys` returning all three roles whatever the kind: killed, 2 FAILs.
  - `read_entity_keys` dropping the flag: killed, 2 FAILs.
  - Slot place `upper_zone` changed to `lower_zone`: killed, 1 FAIL.
  - Flag domains `_FLAG` changed to `_SENSOR`: survives `features_surface.py` (rc 0) and is killed by `tests/config_flow_steps.py` (`FAIL over 38 installs, every slot picker offers exactly the slot's domains`, 1 of 1038, `ev/mut-flagdom-cfs.log`).
  - The bot's pin (`_slot_driven GUARD_OFF b346d119`, killed_by `tests/features_surface.py`) agrees with the GUARD_OFF result.
- Picker domains: `config_flow._room_source_fields` offers surface as `_entity_of("sensor","temperature")` when the kind is stored, power as `_entity_of("sensor","power")` when it is instant, and flag as `_flag_entity()` (`topology.FLAG_DOMAINS`) when the kind is active. These equal the `_ROOM_ROLE` rows and the `read_entity_keys` split.
- Null control: the body's `rs_probe.py` (`ev/rs_probe.py`) was re-run at the merge base and at the head (`ev/null_control.txt`): `rows 30 identical 12 differ 18`. The 12 identical rows are exactly the no-source and kind-`none` cells. Every differing row is `rest_identical True` and adds only the read roles. The probe covers en and sv only, which is the gap in the block.
- D12 matrix: the PR's 18-row check (3 wood layouts by 6 source cells: none, kind none with probes, A stored, A instant, A stored + B instant, B stored alone) covers no source, one slot stored, one slot instant and both slots. Its translation row is missing, see the block.
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Docs: `docs/configuration.md`'s `assign_entity` list gains the six keys and its count goes from 32 to 38, which matches `ASSIGNABLE_KEYS`. The D6 C24/C25 rows are regenerated.
- VERSION, manifest and notes heading: not in the diff. Claim files: not in the diff.
- Figures I did not re-derive: the structure counts (`const_modules_over_50`, `functions_cc_over_15`) and the archscore dS. CI's `structure` passed in the ciproxy RESULT.
