Fix review: blocked 20c966539ef7b3f970e7c05a3ab6f018fbb4719a class-open: axis A call the tree does not decide unenumerated (e.g. a dataclass field set by the constructor, a constant-name setattr)

bus-nonce: ea63747cd0fea2cd575bdd9c99ad1114
Round 1, full scope. Harness: the class enumerator `tools/audit/classes/n_stale_step_actuation.py`, at main and at the head. The probes in `ev/` are the reviewer's own.

## Block

The new resolver reads some calls as decided that the tree does not decide, and then drops a true write. Main's bare-name rule lists every one of these. The docstring states "A call the tree does not decide joins every function of that bare name, so it can only over-report", and the body states that an attribute stored from outside its class is undecided. Both are false for the stores below. This enumerator is the gate's barrier for the class, so a stale write in one of these shapes leaves `seams=` unchanged and passes.

`ev/probe_shapes.py` plants one true stale write per shape in the PR's own clean fixture. Eight shapes are listed by main's rule and not listed at the head (`ev/probe_shapes.txt`):

- `dataclass_field`: `_x: Log` in the class body, `self._x = Log()` in a method, built elsewhere as `B(_x=Pump())`. `attr_classes` reads `self.` stores only. Carry: #3764
- `class_attr`: `_dev = Pump()` in the class body beside `self._dev = Log()`. Same cause. Carry: #3764
- `attr_setattr`: `setattr(a, '_log', Pump())` from outside the class. `foreign` reads attribute stores only. Carry: #3764
- `object_setattr`: `object.__setattr__(self, '_x', Pump())`. Same cause. Carry: #3764
- `dict_update`: `self.__dict__.update(_x=Pump())`. Same cause. Carry: #3764
- `class_alias`: `record = Pump.record` in the class body of a subclass. `method` reads `def`s only. Carry: #3764
- `protocol_factory`: a factory annotated `-> Proto`, a package Protocol. `built` takes the Protocol as the class, and its implementers are not its heirs. Carry: #3764
- `match_capture`: `case logging:` rebinds an imported name. `_stores` does not read match captures. Carry: #3764

What this does and does not show: no current seam is hidden by these shapes. In the shipped package, one decided attribute is also stored in a class body (`PriceShapeLearner.model`, a dataclass field, harmless), and no class body aliases a method. The package also uses Protocols, `setattr` and `vars(...).update`. The loss is in what the barrier refuses from now on.

Wanted: these stores make the attribute, method or name undecided, with a planted control for each cause, or the docstring states each one as residue. A sketch covering class-body stores and constant-name `setattr`/`__setattr__` (`ev/repair_sketch.diff`) lists those four shapes again and still reads 26 on the tree, so the fix does not cost the precision this PR is for.

## Verified

- Seams 30 at main, 26 at the head; 11 stay, 19 leave, 15 join. The names match the body's lists.
- Main's rule on the head's package reads 30, so the drop comes from the rule, not from the package.
- Mutation proof: with the call join put back to the bare name, `--controls` exits 1 with the null at 1 and all four plants at 2; the tree count is 30. At the head all five controls hold.
- PR #4843's `d938b63e1b` merged with this head reads 26 and names neither function. Main's rule on that tree reads 31 and names one.
- No current seam is masked by undecided joins: dropping them all makes no seam appear (`ev/undecided_masks.txt`).
- `VERSION`, the manifest, the notes, the goldens, the claim files and production are untouched, so no drift run was owed.
- `tests/entities.py`: all 3256 checks passed, exit 0. The `FAIL` lines inside the log are planted controls of its own self-tests.
- The head merges into main with no conflict. CI at this head had not run: `gate` and `prelude` were queued, and earlier runs were cancelled.

## Notes

- Note: over-report-claim: an undecided join can also under-report. It can turn a getter into a writer, and then a new write through that getter adds no seam (probe `getter_undecided`). Main's rule does the same, so this is not a regression, but "can only over-report" is false for it too. Carry: #3764
- Note: inherited-red: `tests/class_ratchet.py` fails at this head on `N-swallowed-failure`, 56 against a record of 54. It reads the same at main `6502411cdb` and at the merge base `c696b9e580`, so this PR did not cause it. The body's "18 classes, 0 failed" does not hold at this head. Carry: #3784

RESULT seams_main=30 seams_head=26 mutant_null=1 shapes_lost=8 repair_sketch_seams=26
