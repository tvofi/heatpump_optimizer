# R11-CARRY-FIXER-CONTRACT: nothing left to build at 4a08b5f060f92ac203d9de0300dcf4c541545906

Question: every carry in this group already landed on main through PR #4004 (fix/r11-carry-fixer-contract, commit c4d34e1a49, merged at fe561d0597, an ancestor of base 4a08b5f060). Should the orchestrator mark the group done (resume.stage: done) rather than re-dispatch it? This seat pushed no code and opened no pull request.

Null control, measured at base 4a08b5f060 (each carry is dismissed because its two texts already agree there):

- Carry 0 (domain probe, steps 8 and 18): `grep -c -i domain dev/governance/roles/fixer.md` prints 3; the carry measured 0. fixer.md:124 quotes fix-review.md step 6 (fix-review.md:29, "a predicate's unguarded domain"); fixer.md:253 lands "a `class-open` verdict's domain probe" for step 8's rule; dev/audit/harnesses/classify_busy_domain.py is in the tree. fixer.md is 312 lines (`wc -l`), against the cap of 315 in dev/governance/config/policy_budgets.json.
- Carry 1 (mutant_run docs): tools/audit/seat/mutant_run.py:61-62 and instruments/mutant_run.py.md:23-24 both say a survivor under custom_components/ owes a survivor_triage record and any other survivor is answered under `## Unpinned sites`, which matches tests/mutation_table.py `_TRIAGE_KEY` (rooted at `PKG`).
- Carry 2 (40-mutant residue, step 2): fixer.md:26-30 says "the first 40 mutants ... and one comparison per line: mutate the rest by hand (`mutant_run.py --diff <base>...HEAD --list`)".
- Carry 3 (step 17 vs step 14): fixer.md:240-241 says "a departure is raised, not made; one step 14 forces is made, then raised."
- Carry 4 (step 6 DIRTY arm vs dispatch brief): fixer.md:102-103 merges "only when `git merge-tree ...` reports a conflict or the head is `DIRTY`"; tools/audit/seat/cloud_dispatch.py:332-333 says "reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6"; the self-test at cloud_dispatch.py:1529-1532 pins that sentence.

Done condition ("fixer.md and the dispatch brief agree on every named step") holds at the base.
