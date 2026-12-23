Fix review: blocked f6db76ab7604cd5b4fca201209daab810327b5ba class-open: axis A call the tree does not decide unenumerated (e.g. a lazy import by relative name, a `__dict__` handed to a helper, a class with `__getattribute__`)

Round 2, delta scope: `git diff 20c966539e f6db76ab76`. Harness: the class enumerator `tools/audit/classes/n_stale_step_actuation.py`, at main `ed93672c04` and at the head. The probes in `ev/` are the reviewer's own.

## Prior findings

All eight shapes of the round-1 block are resolved. The round-1 probe now lists each one (`ev/probe_shapes.txt`), and all eight are planted in `SHAPES`.

- `dataclass_field`, `class_attr`, `attr_setattr`, `object_setattr`, `dict_update`, `class_alias`, `protocol_factory`, `match_capture`: resolved. Carry: dismissed: fixed here
- Note over-report-claim: resolved in the module docstring, which now states that a getter an undecided join makes a writer hides its callers. The `Tree` docstring still says the bare-name join "can only over-report". Carry: #3764
- Note inherited-red: not resolved at this head, see Notes. Carry: #3784

## Block

The module docstring states "A call the tree does not decide joins every function of that bare name", says what makes a name undecided, and lists four residue categories. The shapes below are read as decided, drop a true stale write that main's rule lists, and fall in none of the residue categories.

- `lazy_import_rel_name`, `lazy_import_rel_kw`: `pump = importlib.import_module('.pump', __name__)` in the package `__init__`. `_outside` rejects a constant holding the package's name, and a relative name does not hold it, so the package module is taken as an outside object. This is a gap in the guard this delta adds for `outside_object`. `ev/confirm.txt` shows the import resolving to the package's own module at run time. Carry: #3764
- `dict_handed`, `dunder_dict_handed`: `w(vars(b))` or `w(b.__dict__)`, where `w` does `d['_x'] = Pump()`. `_open_stored` reads the strings of the function that names `__dict__`, not of the one that receives it. The name is a constant and passes through one call, so the residue "relayed through more than one call" does not cover it. Carry: #3764
- `getattribute`: a class that defines `__getattribute__`. `method` and `attr_classes` do not look for it. Carry: #3764
- `own_callback_used`, `own_dataclass`: a package function named `callback` or `dataclass`, used as a decorator that replaces what it decorates. `PLAIN_DECORATORS` and `_plain` match the bare name, while the docstring says a decorator leaves a name undecided. Carry: #3764

No current seam is shown hidden by these. The package defines no `__getattribute__` and no decorator of those names; its one module-level `import_module` loads an outside library. The loss is in what the barrier refuses from now on.

Wanted: each shape made undecided with a plant in `SHAPES`, or named in the docstring's residue. Either closes it. A sketch of the first three (three small edits, in `ev/confirm.py`) lists all three, keeps 26 seams on the tree, the clean fixture at 0 and all 50 shapes.

## Verified

- Seams: 26 at the head, 30 at main, 30 with main's rule on the head's package.
- `--controls` at the head: null 0, four plants 1 each, `shapes=50`, no failure. `class_ratchet.json` runs `--shapes` on the gate with an expected count of 50.
- 19 hand mutants, each putting out one guard (`ev/mutants.txt`): 18 are caught by the null or by `--shapes`, including the call join put back to the bare name. One survives, see Notes.
- PR #4843's `d938b63e1b` merged with this head reads 26 and names neither `record_setpoint_override` nor `async_set_target_temperature`.
- The delta touches three files, none under `custom_components/` or `tests/`, and not `VERSION`. No drift run was owed.
- The head merges into main `ed93672c04` with no conflict.

## Notes

- Note: gate-red: `gate` is red at this head through `tests / fast (3.14, 3/3)`, whose one failing script is `tests/class_ratchet.py`: `N-swallowed-failure` 56 against 54. The delta did not cause it. Main `ed93672c04` passes the same script here (failed=0) and holds #4874, which changed that enumerator, so a merge of main should clear it; that merged tree was not run. The body's "18 classes, 0 failed" does not hold at this head, and its Red checks section says none. Carry: #3784
- Note: unpinned-guard: with `attr_classes` reading only a class and its bases, not its subclasses, the null and all 50 shapes still pass. A subclass that stores `self._x = Pump()` is then lost (`heir_attr` in `ev/confirm.txt`). The head handles it; a plant would hold it there. Carry: #3764
- Note: stale-body: the body does not mention `--shapes` or its 50 plants, in the null-control section or the figures. Carry: dismissed: paperwork only
- Note: probe-residue: other shapes the reviewer's probes mark lost are not part of the block. `setattr` under another name or handed over as a value, and a module patched through `sys.modules`, fall in the stated residue. `exec` of a constant string is taken as run-time code. `import_in_fn_mod` and `type_params` plant no real package write. Carry: dismissed: residue or invalid plants

RESULT seams_main=30 seams_head=26 controls_failed=0 shapes=50 prior_shapes_lost=0 new_shapes_blocking=7 mutants=19 survived=1 sketch_seams=26
