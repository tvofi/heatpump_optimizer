Fix review: merge 0f2daeaccd0b4221f68992a5a95bcbe9796e3425

bus-nonce: 5b3a52e8d4a2cf34274eda7c07c6259a

## Verdict

Round 1 (no reviewed head before this one). Tests-only: the three-dot diff over merge base d507c2ac6a touches no file under `custom_components/`, no `*_budgets.json`, no golden or claim file, and neither `VERSION`, the manifest nor `RELEASE_NOTES.md`. `git merge-tree --write-tree origin/main 0f2daeac` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`, the inert_reads set union), so the merge is clean.

## Evidence

- RESULT mutation-proof: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh guard_pins`, re-run at the head 0f2daeac on Linux, reads `SURVIVED NULL` and 34 of 34 `KILLED`, EXIT 0 (ev/run_guard_pins.log). Re-derives the body's first figure.
- RESULT attribution (this reviewer's own instrument, ev/attrib.py, not the finder's or the fixer's): for each of the 34 patches it imports `tests/guard_pins.py` in a patched copy and lists the `_lrn_pins()` keys that go False. The NULL lists none. Each of the 34 patches turns its own named pin False and no other pin (34 `OWN`, 0 `OTHER`; ev/attribution.log). So no kill comes from a different pin failing for a different reason.
- RESULT extra mutants not in the spec (ev/extra_mutants.json/.log): `COP_LEARNING_MAX_STEP = 0.06`, `HOUSE_LOSS_MIN_DELTA = 6.05`, `delta_t < HOUSE_LOSS_MIN_DELTA - 0.2`. Each is killed by its own pin (1165914e, 355c3d7d), so the pins are not tied only to the judge's exact patch.
- RESULT ledger: `run.sh ledger_guard_pins` at the head reads NULL SURVIVED, 34 KILLED and 4 SURVIVED (`8a040c32.CMP_BOUND.1`, `13bad77a.CMP_BOUND.2`, `ff55e496.CMP_BOUND.1`, `e00915fb.CMP_BOUND.2`; ev/run_ledger_guard_pins.log). That matches the body's "38 sites over 32 anchors, 34 KILLED" and its four held anchors. The PR adds no row for any of the four CMP_BOUND anchors. It adds 28 `coordinator.py` rows (`--diff-filter=A`) and modifies 40 rows.
- RESULT re-pin: `run.sh ledger_features_plan` reads NULL SURVIVED, then `KILLED 130e5a38.CONST` and `KILLED 8640956a.GUARD_OFF` (ev/run_ledger_features_plan.log). I did not re-run `ledger_features_surface` (41 sites) or part F `features_surface`; those two figures are the fixer's, not re-derived here.
- RESULT suite: `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head prints `ALL 295 GUARD PIN CHECKS PASSED`, 34 of them `R11-D3-PINS-fabric` (ev/guard_pins_head_tail.log).
- Null controls: each pin asserts its probe's null arm in the same function. The NULL mutant survives in every driver run above.
- Class (step 6): the group's population is the judge's 47 findings at a826f55f8c. The body accounts for all of them: 34 pinned (part C) and 13 returned as non-findings (part F: 12 killed by `tests/features_surface.py`, 74dbcc2e an equivalent at the tie). I took the 47 and their partition from the body and the spec files and did not re-enumerate the judge's verdict branch.
- Production delta: none, so step 16 (actuator release) does not apply.
- Red checks (owed set from `merge_train.py owed-reds`): the range's reds on owed contexts, `tests / fast (3.14)` (doc_claims comment ratchet), `tests / closures`, `gate` and `pr-contract / pr-contract`, are each named and answered in the body's `## Red checks`. `UNDER-SCOPED`/`INERT` belongs to closures-autofix and is named there. At this head, `gate` reads failure with "FAIL run(s) [46606914405] at this head are still being judged; their gate decides". That was its placeholder while `tests / closures` was still in progress, not a red. classify read WAIT until closures finished and then GREEN.
- CI: `merge_train.py classify 0f2daeac --pr 3994` printed WAIT (`pending: gate red: none`) from 09:09 to 09:23 UTC, then `GREEN 0f2daeaccd0b4221f68992a5a95bcbe9796e3425 pending: none red: none` (rc=0) at 09:24:57 UTC (ev/classify.log).

## Notes

- Note: figure: the body's "285 guard pin checks pass" reads 295 at this head, because main's merged pins are now in the same script. Only the count is stale; the 34 fabric checks pass. Carry: dismissed: paperwork, the body's count was taken at 0ca71954a8 before the main merges
- Note: figure: the kill table marks 1a24365a (`BOOLOP 13bad77a`) and ff56936f (`BOOLOP e00915fb`) "unpinned (sibling site survives)". This PR writes `killed_by` rows for both BOOLOP anchors, and both are correct (`KILLED 13bad77a.BOOLOP`, `KILLED e00915fb.BOOLOP`). The surviving siblings sit under the separate CMP_BOUND anchors. Carry: dismissed: paperwork, the ledger itself is right
- Note: carry-shape: several `## Forward-carry` items carry to #3916 with "built here". These are records of work this PR settles, not findings handed on. Nothing is deferred to the own group except df4b0a02, an orchestrator ruling, which `fixer.md` allows. Carry: dismissed: no deferred own-group finding

## Findings

- Residual: four sibling CMP_BOUND sites survive `tests/guard_pins.py` at this head: `_file_lead_predictions` 8a040c32 site 1, `_fold_solar_aperture` 13bad77a site 2, `_on_power_event` ff55e496 site 1, `_track_curve_comfort` e00915fb site 2. They are outside the note's 34 findings, so their anchors keep no `killed_by` row. Control: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` reads them SURVIVED with NULL SURVIVED. Re-measure at the receiving stage's own merge base. Carry: #3755
- Residual: `fabric_learning.py:learned_zone_temperature GUARD_OFF 3e72e988` still names `tests/features.py`, which fails on the unedited copy-tree (`KILLED NULL`), so no kill is measured either way. Carry: #3755
