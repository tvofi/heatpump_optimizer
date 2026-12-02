Fix review: blocked 49863b1516e4ece03339ac529cddebcafcd5c3af class-open: features_freeze.canonical misses an alias copy whose def also binds the import-bound name locally

bus-nonce: rev4030-1796244061

## Block

Round 1, full scope. The new copy guard (`dev/audit/harnesses/features_freeze.py`, condition 4) is meant to refuse a same-text copy reached through an import alias. It does not when the copied statement also binds the import-bound name in an inner scope: an inner parameter, a comprehension variable, or a local store. `_global_reads` treats a name as local to the whole top-level statement if it is bound anywhere inside it, so `canonical` leaves the reference file's outer read `X` unrenamed. On the seam side the alias `Y` is renamed to the origin `a.X`. The two dumps then differ, and the copy passes as the script's own. This is the defect class the PR closes (the guard passing a copy it was written to refuse), on a part of the canonicaliser's input domain that `null control (copy, the import forms)` does not cover. Its edge row `a parameter of the import's name` covers only a def whose sole use of the name is a parameter.

Reproduction at the head, on a clean worktree (`ev/probe.py`, output in `ev/probe.out`), calling `copies(seam, [frozen])`:
- RESULT same-name inner param, seam `from a import X as Y` / frozen `from a import X`, def reads it at the outer level and `def g(X): return X` inside: `[]` (not refused).
- RESULT same-name inner param, no alias (control, the same seam spelled `from a import X`): `['f']` (refused).
- RESULT comprehension var shadows, `return Y(), [X for X in range(3)]` against `return X(), [X for X in range(3)]`: `[]` (not refused).

The names tests/plants.py binds are not affected. They are spelled as their bare name, which is what the reference file reads, so the end-to-end probe through `refusals` refuses the comprehension-shadow copy of a plants def (`ev/probe2.out`, row `alias + comprehension shadow`). The gap is in globals the frozen file reaches through an import from any other module (the `_SaCoord` / `Coord` case the docstring names).

To lift the block: rename only the reads that resolve to module scope (a scope-aware read set, or leave a name that the statement also binds locally unrenamed on both sides consistently). Add a row driving an import-bound name both read at the outer level and shadowed in an inner scope, aliased and not.

## Evidence

- RESULT head 49863b1516e4ece03339ac529cddebcafcd5c3af reviewed (`ev/HEAD.txt`). The body's head line names it, with authored code head 89f06c576c. The current merge base is b622014654; the body measured at 5b5d86ff38, and `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT `git merge-tree --write-tree origin/main 49863b1516` exits 0, so it merges cleanly (`ev/merge-tree.txt`).
- RESULT harness re-run, tree × guard at the merge base b622014654, the head and #3907's 7144d7884c (`ev/harness.out`). Every row matches the body's Figures: base/base 0; base tree, head guard 2 (`_dhw_ctx`, `_hsr_opt`); head tree 0 under either guard; 7144d7884c with the head guard 3 (`_dhw_ctx`, `_hsr_opt`, `_t2_coord`) and with the base guard 0; control A at the head, base guard 0 and head guard 1 (`_t2_coord`). The null holds: the base guard refuses none. The harness is the fixer's (`r11_arbiter_plant_alias.py`, committed here); no finder harness is named. The guard is a test-tree instrument and the class comes from the group's own design.
- RESULT moved plants: all 19 statements removed from tests/features.py are AST-identical to those added to tests/plants.py: 16 seeds, `_r11ar_cycle`, `_dhw_ctx` and `_hsr_opt`. The two removed from tests/features_plan.py are the alias copies; they are now imported from tests/plants.py.
- RESULT at the head: tests/entities.py ALL 2853 ENTITY CHECKS PASSED (15m36s, `ev/entities-head.*`); tests/features_plan.py ALL 96 PASSED; tests/features_surface.py ALL 192 PASSED; tests/structure.py STRUCTURE RATCHET PASSED. tests/features.py was not re-run: per the contract, that heavy run is left to CI.
- RESULT the budget change is `tests/features_frozen_budgets.json` `lines` 106609 -> 106452, down. `wc -l tests/features.py` at the head reads 106452. No other `*_budgets.json` moves.
- RESULT VERSION, the manifest and RELEASE_NOTES.md are untouched, and so is tests/golden/ (three-dot diff empty), so there is no claim-file comparison to make.
- RESULT mutation proof (the reviewer's own mutants, driven through the features-freeze section of tests/entities.py, run alone; driver `ev/mut.py`, output `ev/mut.out`): 7 mutants of the guard, all killed: M1 `canonical` renames nothing (3 of 11 FAIL); M2 the attribute join dropped (1 FAIL, `the import forms`); M3 `resolves`' seam-import branch dropped (3 FAIL); M4 the unbound-name spelling dropped (1 FAIL); M5 the plants bare-name case dropped (3 FAIL); M6 the reference texts left un-canonicalised (4 FAIL); M7 the seam imports not spelled (4 FAIL). The unmutated section passes all 11 checks. Plant-move mutants were not re-run: the moved statements are AST-identical to the removed ones (above), and CI runs the feature scripts.
- RESULT CI on this head: `merge_train.py classify` still printed `WAIT ... pending: gate red: none` at its last run, 21:16:55 UTC (`ev/classify.log`). The poll was stopped at its 30-minute limit. This verdict is a block on code, so it does not depend on CI.
