Fix review: merge 97e57814e5bf87c573c37664ab373214541c2ff5

bus-nonce: 742236059d663c5780536094dbeffd9c
pending-ci: gate

## Evidence

- Round: a later round over the reviewed head b8d6ae0b3179a567ae41866c49a2279086a0f6c7 (review round 2 for this PR); the packet's scope line reads `delta`. Head reviewed: 97e57814e5bf87c573c37664ab373214541c2ff5 (ev/HEAD.txt). `git diff 23aeef5350 origin/main -- dev/governance/roles/` is empty, so the contract is current.
- The delta: `review_carry.py b8d6ae0b31 97e57814e5` prints `FRESH-REVIEW`, naming d7169cc581, e79ea026d6 and 97e57814e5. The branch's own change is d7169cc581, a one-line comment edit in tests/features_plan.py that splits the 923ee14e85 sentence. e79ea026d6 merges it with no resolution (`git show --remerge-diff` prints nothing, ev/remerge-e79ea026.txt). 97e57814e5 merges main 23aeef5350. Its only resolution is the LEDGER-MERGE driver's note on tests/structure_budgets.json (ev/remerge-97e57814.txt). Against 23aeef5350 that file moves only down: class_excess_loc 17045 -> 17035 and module_excess_loc 21797 -> 21795.
- Production delta: `git diff b8d6ae0b31 97e57814e5 -- custom_components/` is sysid.py only. That is #4051's `_may_start` hold re-derivation, arriving from main. It touches neither optimizer.py nor dhw_schedule.py, the two production files this PR changes, and it shares no state with `_relaxed_plans` / `_lowest_arm`. So no widening is owed.
- Previous block resolved: `python3 tests/doc_claims.py` at the head prints `ALL 449 checks PASSED` (ev/doc_claims-head.txt). Null control: with b8d6ae0b31's tests/features_plan.py checked out, it prints `1 of 449 checks FAILED` with `REFUSE tests/features_plan.py: long units 0 -> 1` (ev/doc_claims-null.txt). This matches the body's null control.
- Previous finding resolved: the body now reads `ALL 103 FEATURE CHECKS (PLAN SEAM) PASSED` at b8d6ae0b31 and d7169cc581. It dates the `ALL 449` doc_claims read to f1ad2a3a7b and d7169cc581. Re-run at the head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 103 FEATURE CHECKS (PLAN SEAM) PASSED` (ev/features_plan-head.txt).
- Previous red note resolved: the body's `## Red checks` now answers `tests / mutation` at b8d6ae0b31 and e79ea026d6. Both are the drive scheduler's `MUTATION TABLE REFUSED -- nothing was measured`, with no site measured surviving.
- `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED (ev/structure.txt).
- Merge: `git merge-tree --write-tree origin/main 97e57814e5` exits 0 (ev/merge-tree.txt). origin/main is e648b60aae.
- VERSION, the manifest, RELEASE_NOTES.md and tests/golden/ are untouched: the three-dot `--name-only` diff prints nothing.
- Mutation proof and finder's harness: carried from round 1 at b8d6ae0b31. That round killed all 6 of the reviewer's mutants and measured the harness at Haswell, base 2/13 and 6/13 against head 0/13. The delta changes no production line of this PR, so neither was re-taken.
- Live checks at the head: ev/checks.txt. CI classify: ev/classify.txt and ev/poll.log, final line `WAIT 97e57814e5bf87c573c37664ab373214541c2ff5 pending: gate red: none` (rc=3) at 23:24 UTC, after polling from 22:54 UTC. The review is otherwise complete, so the verdict is returned with `pending-ci: gate` for the relay.
- Red checks at the head: `tests / mutation` (job 144643652987) prints the same scheduler refusal at 97e57814e5: `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 3 not started for --budget-minutes` (optimizer.py:4790 GUARD_OFF, optimizer.py:5938 BOOLOP, dhw_schedule.py:791 BOOLOP). The ratchet line reads `1044 unpinned site(s) of 8751 candidate sites, 1044 at the ratchet base`. The body answers the identical refusal at e79ea026d6, saying no local detector predicts a CI wall-clock admission. `tests / nightly-status` is red as well, but it is outside the owed set.
- Not run: the full gate and the mutation table (CI's heavy runs are cited, never re-run).
