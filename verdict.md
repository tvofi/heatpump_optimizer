Fix review: blocked 9d7b2d4cc93b1567df16c0f3fc390270bd25d5fc harness: a recorded bundle whose settings are never read is printed as a result, and the register holds issue-4242 with another duty mode than its spec
pending-ci: gate

Round 1 of this review. Measured at the head above with the tool's own code paths; the planted inputs and mutants are this reviewer's, not a finder's.

## Blocking

1. **The settings proof is not applied to a bundle.** `replay_all` sends a bundle through `run_row` and prints it; `settings_proof_from` is called only in `described_row`. The module docstring says a row whose stored key was never read is refused, and the spec asks that of every test house. Three planted bundles, built from `synthesize`, run with `--null --install install-1 --bundle install-1=<file>`:
   - correct configuration: price 18.69, starts 8, `same`;
   - the same configuration wrapped under `options` inside the entry's data: price 15.405, starts 2, `same`, no refusal: the default house was solved and reported as the install;
   - one misspelt key (`pv_peek_kw`): price 18.69, `same`, no refusal.
   The wrapped house is the fault the order names. The described path refuses both (self-test, re-run). The body says the bundle path was not exercised.
   Fix: one proof for both paths, with a planted wrapped bundle in `--self-test`. If a real entry may hold keys that are legitimately unread, name them in the row.
   Carry: R12-OWNER-INSTALL-REPLAY
2. **issue-4242 is not replayed in its own configuration.** The spec's gap for it is pump duty control, and the public issue says *Control*; the register stores `pump_duty_mode: observe`. It also names a switch and a mode select, neither registered. Plain day, 30 minutes:
   - as registered: price 18.69, missed hot water 0.042, starts 8, identical to issue-4239;
   - with `control`: 18.57, 0.042, 8;
   - with `control`, switch and mode select: 19.329, 0.0, 5.
   So all 14 SUSPECT lines pair this entry with issue-4239, and the tool was reporting this fault. The body explains them as a mode that moves nothing.
   Carry: R12-OWNER-INSTALL-REPLAY

## Notes, not blocking

3. Note: harness: the default baseline is the newest tag, not a previous release of the tree. At this head that is v11.3.0, which is not an ancestor: the full default run gave 98 of 98 described rows `baseline NOT RUN` (ImportError on `HassJob`), and still exited 0. Merged with main bb113e71 the default and v11.2.0 both compare (one row each, `same`). `git tag --merged HEAD` would pick the right one; a run that compared no row should not exit 0.
   Carry: R12-OWNER-INSTALL-REPLAY
4. Note: harness: four of this reviewer's five self-test mutants survive (13 of 13 pass): missed hot water summed as 0, rooms under summed as 0, the validator refusal off, the raised-cycle refusal off. `self_test`'s docstring says each refusal fires on a planted fault. The mutant the body names (bulk-copy exclusion off) is killed by the two checks it names. `plan_figures` needs one check on a hand-made horizon.
   Carry: R12-OWNER-INSTALL-REPLAY
5. Note: register: issue-3225's public text gives `mixing_valve_mode: smart_write` and both tank slots mapped to one probe; the register has `manual` and no buffer probe. Adding the probe moves price 31.673 to 33.339 and starts 8 to 6, and leaves missed hot water at 103.039 K.h (105.293 without). The body's guess that the missing probe causes that figure is therefore not supported; the cause is open.
   Carry: R12-OWNER-INSTALL-REPLAY
6. Note: register: the solar sizes and the 500 l tank stand neither in the seven issue texts read nor in the tree at the merge base. The spec gives only combinations, so they read as made up by the fixer. `_doc` should say which values are made up, since each sits under an issue number. No name, place or entity id was found in the new entries.
   Carry: R12-OWNER-INSTALL-REPLAY
7. Note: harness: `--install` with an unknown label prints no row and exits 0.
   Carry: R12-OWNER-INSTALL-REPLAY
8. Note: closure: `tests/entities.py` now reads `dev/audit/config/bundles.json`, which is inert and not among that script's recorded reads. A diff of that file alone selects 0 scripts, so a bad register entry is not checked on its pull request. The entry was written by hand; the closures job may record the read.
   Carry: R12-OWNER-INSTALL-REPLAY
9. Note: paperwork: the body gives no architecture score before and after.
   Carry: dismissed: tool only, no production line changes

## Checked

- `--self-test` at the head: 13 of 13 pass, 92 s.
- Default run at the head: 98 described rows and install-1 all printed; 5 NO EFFECT and 14 SUSPECT lines, as the body counts them. Its `98 same` was not re-run in full: one row against v11.2.0 at the head reads `same`.
- The described path uses `tests/replay.py:run_fixture`; no second replay path.
- D12 matrix and no-setup-worse rule: no row reached, nothing under `custom_components/` changes.
- `VERSION`, release notes, golden and claim files untouched. `git merge-tree` with main bb113e71 is clean (`tests/closures.json` resolved by its driver).
- Not run here: `tests/entities.py`, the gate, the architecture score. No check runs were read; the brief names no pull request.

RESULT: blocked, 2 blocking, 7 notes.
