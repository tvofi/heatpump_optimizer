Fix review: merge 1123a9ac0574e09fe1d167af1150cd556eb09512
pending-ci: gate

Round 2, delta only: `git diff 189e8cf05740ec25c6ce487e8aaa66c68448ba5a 1123a9ac0574e09fe1d167af1150cd556eb09512` (six files: `class_ratchet.json`, `tests/closures.json`, three class enumerators, `prepare_baseline.sh`). No production file is in the delta, so nothing widens it. Every plant and mutant below was applied to a throwaway copy.

## Prior block items

1. Resolved: `n_objective_as_money.py` sees the class's own finding. All six edits the prior verdict read as 0 now read seams=1 on a copy of the real `optimizer.py` (`--pkg`): space `baseline_cost` and `predicted_cost` on `energy_cost_of`, the combined solve's `float(energy_cost_of(baseline_power))`, the closure tuple returning `energy_cost_of` by name, `_baseline_dhw_economics` handed `objective`, and `money_prices` returning `self.prices`. The five it already saw still read 1. The unedited copy reads 0. Rebinding `paid_cost_of` reads 2, the two figures it books. Ten perturbations and two `refuse` controls are registered.
   Carry: #3771
2. Resolved: `n_vocabulary_drift.py`'s third seam. `if (false) {` in `checkPrBody` on the real `policy_lint.mjs` reads 1; so do the refusal lowered to a warning, the negation dropped, and the condition commented out. The stage, verdict and friction seams each have a perturbation.
   Carry: #3766
3. Resolved: an unread vocabulary is refused. Renaming `STAGE_KIND`, `KNOWN_STAGES`, `MECHANICAL_CLASSES`, `VERDICT_CLASSES` or `checkPrBody` in copies of the real sources exits 1 with `REFUSE ... not found`. Six `refuse` controls, the emptied vocabulary included, run in the ratchet.
   Carry: #3766
4. Resolved: `prepare_baseline.sh`. With the `py_only_dir` filter removed, `--print-keep` goes from 356 to 469 files and `--strip-self-test` now exits 1, `FAIL strip kept a report under a tools/ referenced directory`. With directory keeps dropped it exits 1 on the instrument arm.
   Carry: #3761
5. Resolved: `n_uncleared_issue.py:57`. The revert makes `--perturb-modules` read 0 where 1 is wanted, and `class_ratchet.py --self-test N-uncleared-issue` reports failed=1. The tree count stays 10.
   Carry: #3796

## Notes

- Note: enumerator-scope: a premium added by augmented assignment (`predicted_cost += float(objective(heat_space))` after the clean booking) reads seams=0, because only plain assignments are read. It is not one of the instances #3771 lists and `optimizer.py` has no such statement on either name, so it does not block.
  Carry: #3771
- Note: unpinned-strictness: seven hand weakenings of `n_objective_as_money.py` and `n_vocabulary_drift.py` move no control: the `_solve_objectives` name test, `all` to `any` over a name's bindings, the `float` requirement, the `_energy_cost_fn` name test, the stub's `raw_prices=None` arm, the length-4 test, and the `//` line filter. They are mine; none is a mutant the driver draws. The code is right as written.
  Carry: #3771
- Note: unread-field: the delta adds a `reads` list to five entries of `class_ratchet.json`. No code at this head or on main reads that field and `_rule` does not describe it, so it guards nothing and can go stale silently.
  Carry: dismissed: inert metadata, no check relies on it
- Note: stale-body: the pull request body still names 189e8cf0 as its head and carries the earlier figures (classes=19, controls_run=16); at this head they are classes=23, controls_run=20.
  Carry: dismissed: body figures only
- Note: stacking: the prior note is answered. #4831 has merged at the head this branch carries (f3af3930010eddd4ee75bc3bc958537b9a0eec2f).
  Carry: dismissed: resolved by that merge

## Measured

- `tools/audit/seat/mutant_run.py --diff 189e8cf0...HEAD` over the three enumerators, killing command `tests/class_ratchet.py --self-test <class>`: 112 mutants drawn (73, 33, 6), 0 survived. Control: the same driver with a command that cannot fail reports all 33 of `n_vocabulary_drift.py`'s as SURVIVED.
- `tests/class_ratchet.py`: classes=23 controls_run=20 void=2 failed=0. `--self-test` on the six classes touched: failed=0. `--strip-self-test`, `--wall-self-test`, `--copy-self-test`: ok.
- `tests/closures.json`: the two paths dropped, `audit-fix.js` and `audit-wave.js`, do not exist at this head.
- `git merge-tree --write-tree origin/main 1123a9ac0574e09fe1d167af1150cd556eb09512` against d92805c868dc0cd558f0b95c643a9781fc9f41a7: exit 0.
- The delta touches no `custom_components/`, `VERSION`, manifest, `RELEASE_NOTES.md`, budget, golden or claim file.

Limits: this head has no check runs yet, so the `tests / closures` red the body leaves open is neither confirmed nor cleared; I did not re-derive the closure, and the gate decides it. The plants and hand mutants are the reviewer's, not the finder's. The packet's carry self-audit was not run: this job came without a packet.

RESULT prior_blocks_resolved=5 of 5
RESULT driver_mutants=112 survived=0
RESULT verdict=merge
