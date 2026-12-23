Fix review: blocked 189e8cf05740ec25c6ce487e8aaa66c68448ba5a harness: N-objective-as-money reads 0 with its own finding D2-s3-01 put back, and the N-vocabulary-drift friction seam cannot go red

Round 1, full scope: no earlier `Fix review:` comment and no probe ref exists for this pull request. Measured at the head above against merge base 96384820e3c22d90f23537ab177ff84b990ac895, in detached worktrees. Planted defects were written only to throwaway copies.

## Block

1. `tools/audit/classes/n_objective_as_money.py` does not see the class's own finding. The docstring says it checks "every currency-booking site in optimizer.py"; the body holds #3771 closed on `count: 0`. The first sweep instance of #3771 (D2-s3-01: `baseline_cost`/`predicted_cost` priced on the objective series) is not among the sites it reads. One edit each in a copy of `optimizer.py`, read with `--pkg <copy>`:
   - `baseline_cost = float(energy_cost_of(baseline_power))` in the space solve: seams=0, want 1
   - `predicted_cost = float(energy_cost_of(heat_space))` in the space solve: seams=0, want 1
   - `float(energy_cost_of(baseline_power))` in the combined solve: seams=0, want 1
   - the closure tuple returning `energy_cost_of` by name instead of `self._energy_cost_fn(h.money_prices, dt)`: seams=0, want 1. This one edit puts back the premium in every figure `paid_cost_of` books.
   - `_baseline_dhw_economics` handed `objective`: seams=0, want 1
   - `_Horizon.money_prices` returning `self.prices`: seams=0, want 1
   Seen, seams=1 each: the closure call on `prices`, `energy_cost_of` to `_baseline_dhw_economics`, `OptimizationResult.prices`, `_deferred_energy_cost` and `_start_gap_cost` on `h.prices`. The `--perturb` control plants only `OptimizationResult.prices`, so it cannot show the gap.
   Needed: read the `baseline_cost`/`predicted_cost` bookings and any fourth closure that is not built on `money_prices`, with a perturbation per instance #3771 lists.
   Carry: #3771

2. `tools/audit/classes/n_vocabulary_drift.py`, third seam: vacuous. It greps the whole of `policy_lint.mjs` for `frictionResolves(`, which the function's own definition satisfies. Replacing `if (e.id && !frictionResolves(e.id)) {` in `checkPrBody` with `if (false) {` puts back D13-s2-02 and reads seams=0, want 1. The docstring says it checks that `checkPrBody` calls it. The `--perturb` control plants only the stage seam. Needed: match the call inside `checkPrBody`, and a perturbation for this seam and for the verdict-class seam.
   Carry: #3766

3. `tools/audit/classes/n_vocabulary_drift.py` reads 0 on a source it can no longer read. With `STAGE_KIND` renamed in `roster_lib.py`, or `MECHANICAL_CLASSES` renamed in `bus.sh`, the regex finds nothing, the word list is empty and seams=0 with rc=0. `tests/class_ratchet.py` states that an enumerator that went silent must not read as a pass, and the ratchet has a `refuse` control for unreadable input; this entry declares none. Needed: exit non-zero when a vocabulary is not found, with a `refuse` control.
   Carry: #3766

4. `tools/audit/prepare_baseline.sh`, the rule that keeps the finder wall closed has no check. With the `py_only_dir` filter removed, `--print-keep` on this tree keeps 113 more files, among them round 11's D1/s3 `REPORT.json`, `REPORT.reply.md` and `findings/D1-s3-0*.json`, which the body says cannot leak. `--strip-self-test` still prints ok and I2 still reads seams=0. Needed: a self-test arm with a `tools/` string naming a directory that holds a `.py` and a `.md`, the first kept and the second removed.
   Carry: #3761

5. `tools/audit/classes/n_uncleared_issue.py:57`: surviving mutant. Reverting to `consts.get(node.id, "$" + node.id)` (the driver's LINE_REVERT) leaves the tree at 10, `--null` at 0 and `--perturb` at 11, unchanged. The module-first lookup is this file's whole difference from main, so nothing pins it. The body discloses a survivor in `_const_map`, not this line. Needed: a fixture with one constant name in two modules, or drop the change.
   Carry: #3796

## Notes

- Note: stacking: the head carries #4831's `operation_runner.py` and `product_reads.py`, identical to #4831's head f3af3930010eddd4ee75bc3bc958537b9a0eec2f. #4831's last posted verdict is `blocked` at 2e6ed66cae3b and its present head has none, so this must not merge first. I did not review those files here.
  Carry: #4831
- Note: stale-body: the changes the body describes in `n_step_grid.py` and `p11_write_record.py`, and the `AnnAssign` change in `n_uncleared_issue.py`, are already on main and are not in this diff; its counts (classes=19, controls_run=16, N-uncleared-issue 11 -> 10) are now classes=23, controls_run=20 and 10 at both ends.
  Carry: dismissed: body figures only
- Note: checks: at the time of reading, `tests / closures`, `fast` 3/4 and 4/4 were queued, `fast` 2/4 and `coverage` were running, and `instrument-self-tests` was cancelled, not passed. The closures red the body leaves open is therefore neither confirmed nor cleared at this head, and I did not re-derive the closure.
  Carry: dismissed: live CI decides
- Note: mutation: the lane is green on an empty scope ("no production file in scope; nothing to mutate"), so it is no evidence for these tools.
  Carry: dismissed: lane works as designed

## Measured

- Finder's harness for D5-s8-07, `dev/audit/rounds/round11/D5/s8/ledger_lines.py`: mislocated 1358 at the merge base, 0 at the head; comment_units 3830 and py_mislocated 0 at both.
- D0-s3-01's probe, strip an export then `enumerate.py d15-installs`: rc=2 REFUSE at the merge base, `install-1 ... round=10` rc=0 at the head.
- D5-s2-07's probe, `run_check` with a plant on README.md then the card: base plant_refused=0 rc=1. At the head the I2 enumerator runs the same input and reads seams=0; with `files[:1]` put back it reads 1.
- Finder's `enum_uncleared_issue.py` (from the archived round-11 sweep SW5): seams=11 at both ends, flat, since this diff changes only the instrument.
- N-finally-return: 1 at the merge base, 0 at the head, and 1 with `--include-archive`. The movement is the exclusion of `dev/archive/`, which `R11-N-finally-return.md` specifies; it is not a repaired seam.
- N-orphan-doc: 0 at the head; with the one link in `docs/architecture.md` removed, 1.
- Body mutants re-run and killed: escaped newline (N-instrument-locator 634, self-test red), broken string (2289, red), plant loop, bundles keep, tools keep, archive filter. Mine: the docstring filter, killed.
- `tests/class_ratchet.py` at the head: classes=23 controls_run=20 void=2 failed=0. `text_ledger.py --self-test`: 22 checks, 0 failed. The three `prepare_baseline.sh` self-tests: ok.
- No change to `custom_components/`, `VERSION`, the manifest, `RELEASE_NOTES.md`, any budget or either claim file; no fixture drift is possible, so `env_drift.py` was not run. `git merge-tree` against main ed93672c04 is clean.

Limits: the round-11 enumerators #3761, #3766, #3770, #3771, #3788 and #3792 cite under `D14/` are not in the tree or in the archived sweep refs I searched (R11-N-objective-as-money.md records the same), so items 1 to 3 use edits I planted from the issues' own instance lists. Those plants, and the ones in 4 and 5, are the reviewer's, not the finder's. I did not measure whether production tests catch the item 1 edits. The packet's carry self-audit was not run: this job came without a packet.

RESULT money_reintroductions_missed=6 of 11
RESULT vocabulary_reintroductions_missed=3 of 6
RESULT wall_filter_removed_extra_files_kept=113 self_test=ok
RESULT uncleared_issue_line57_revert=survived
RESULT verdict=blocked
