Fix review: blocked af4d03326d9115b4f0a7b128f173f806c97baac7 class-open: features_freeze._Scope.is_module reads a class-body name the class also binds as local, so an alias copy reading it before its class binding passes

bus-nonce: 54f4134da1f7b5ef30c10e9df94f9062

## Block

The prior block (`cf04917378`, inner-scope shadow) is resolved at this head: `ev/attacks.log` rows `prior: inner param shadow, aliased` and `prior: comprehension shadow, aliased` print `['f']` at af4d03326d and `[]` at cf04917378, with the other-origin control `[]`.

A seam of the same predicate remains. The body claims `_Scope.is_module` "resolves each use the way CPython does". In a class body, a name the class binds is compiled to `LOAD_NAME`, which falls back to the module's globals when it is read before the class binding exists. `is_module` returns False for every read of a class-bound name in the class's own scope (`if (first or scope.kind != "class") and name in scope.bound`), so the frozen side keeps `X` as written while the seam's alias `Y` (bound nowhere in the class) is re-spelled `a.X`: one side re-spelled, the other not, the prior block's shape. Runtime truth: `exec("class C:\n    Z = X\n    X = 1\n", {"X": "module"})` gives `C.Z == 'module'` (`ev/attacks.log`).

Reproduction at this head (`ev/attack2.py`, `ev/attack.py`; seam `from a import X as Y`, frozen `from a import X`):
- RESULT class body `X = X` idiom (seam `class C: X = Y`): `[]`, a copy expected (`['C']`).
- RESULT class body read then rebind (`Z = Y; X = 1`): `[]`, copy expected.
- RESULT class body `X = Y; X += 1`: `[]`, copy expected.
- RESULT class body `Z = Y; def X(self)`: `[]`, copy expected.
- RESULT control, the `X = X` idiom aliased to another origin (`b`): `[]`, as expected.

The fixer's symtable census cannot see this seam: symtable classifies the name local to the class, so agreement with it is not agreement with CPython's lookup. The `class body` row of `_FFZ_SHADOWS` (`X = 1; Z = X`) drives only read-after-bind.

To lift it: decide class-body reads of a class-bound name by the order the body binds them (a read before the class's first binding, including the right-hand side of that binding, is the module's), or compare such a name as written on both sides as the module-level double-binding rule does; then add the read-before-bind rows above to `null control (copy, the scopes)`, aliased, as written and to another origin.

## Round

Fourth-or-later is not reached: this is the third round on #4030 (fda332325547, cf04917378, af4d03326d). Scope: the PR's own delta since the last reviewed head, `git diff cf049173787a 239ca5222f` (`ev/delta_cf0491_239ca5.diff`: dev/audit/harnesses/features_freeze.py and tests/entities.py only), plus the main merges ce45ebfd67 and af4d03326d, which bring main's commits and change none of the PR's own paths (three-dot diff at af4d03326d names the same 9 files as the packet).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main af4d03326d` exits 0 (`ev/merge_tree.txt`); merge base e5428f39dc is origin/main's tip.
- RESULT VERSION, manifest version, RELEASE_NOTES: untouched (three-dot name list).
- RESULT the freeze section of tests/entities.py (lines 45667-46013, run by `ev/mut.py` over the guard at this head): 10 checks, 0 FAIL, among them `null control (copy, the scopes)`.
- RESULT my mutants of the scope rule, each run through that section: 8 mutants (class skip dropped, global declaration ignored, walrus binding its comprehension, first iterable inside, defaults inside, except name unbound, the seam-import shortcut dropped, `_Origins.visit_Global` dropped): `RESULT mutants=8 survivors=0` (`ev/mutants.log`); each reddens `null control (copy, the scopes)`, the shortcut mutant three more rows. The fixer's 29-mutant figure was not re-run.
- RESULT attacks: `ev/attacks.log` (`attack` 9 cases, 2 differing at head; one of those, the try/except row, is my wrong expectation: `except ... as X` makes X local to all of f, so `[]` is correct; the other is the class-body seam above. `attack2` 5 cases, 3 differing, all the class-body seam).
- CI: classify printed WAIT at every poll from 12:57 UTC (`ev/classify.log`, `pending: gate red: none`); not waited out, since the block is on code and does not turn on CI. `tests / nightly-status` red is outside the owed-reds set.
- RESULT my own symtable census on Python 3.14 (`ev/census.py`, `ev/census_py314.log`): `statements=23071 differing=1345`, every sampled difference a comprehension variable symtable lists at module level (PEP 709 inlining on 3.12+), so my census definition is wrong on 3.14 and does not re-derive the body's 3.11 `differing 0`; I treat that figure as unverified, not refuted.
- The body's figures quoted at 57272cf769 and 239ca5222f, the 166-row count and the 3.11 symtable census were not re-derived; the census definition cannot detect this seam either way.

## Findings

- Note: record-label: dev/programme/delivery/4030.md labels this PR `R11-CARRY-TICK-OWED: carries`, though it is group R11-ARBITER-PLANT phase 2; carried from the earlier verdicts, unchanged at this head. Carry: dismissed: the delivery record row is the orchestrator's to write at merge (delivery-status-tracking.md)
