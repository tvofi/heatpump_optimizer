Fix review: merge 906abf5d391d4b96ff899309f6d0cc76fe320d39

Round 3, a delta over f6db76ab7604cd5b4fca201209daab810327b5ba: one commit, two files, none under `custom_components/` or `tests/`.

pending-ci: gate

## The block, item by item

The round-2 reviewer's own probe, run at this head (`ev/probe_round2.txt`), lists all seven shapes it blocked on, and each has a plant in `SHAPES`:

- `lazy_import_rel_name`, `lazy_import_rel_kw`: resolved. Only `logging.getLogger(...)` is now taken as an outside object.
- `dict_handed`, `dunder_dict_handed`: resolved. The function a `__dict__` is handed to is read too.
- `getattribute`: resolved, `__setattr__` with it.
- `own_callback_used`, `own_dataclass`: resolved. A decorator name the package binds itself is no longer plain.

The four shapes that probe still marks lost (`setattr` under another name or handed over as a value, `exec` of a string) are named in the docstring's residue.

Round-2 notes: `unpinned-guard` is resolved (`heir_attr` is planted); the `Tree` docstring now says what the bare-name join can hide; `gate-red` is a merge-base matter, see below; `stale-body` is still open.

## Checked at this head

- Seams: 26, line for line the list at f6db76ab; main's rule reads 30.
- `tests/class_ratchet.py N-stale-step-actuation`: failed=0, null 0, four plants 1 each, `shapes=96` (`ev/class_ratchet.txt`).
- 14 mutants, each putting out one guard this delta adds: 14 killed by `--shapes`, null 0 throughout (`ev/mutants.txt`).
- 22 new shapes of this reviewer's, siblings of the blocked ones: 20 listed (`ev/probe_new.txt`). The other two are the first note.
- `git merge-tree` against main ed93672c0413: no conflict. Merged with #4830's head, no class is left without `reads`.

Not run: `tests/class_ratchet.py` over all classes, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate.

## Findings

- Note: protocol-residue: two shapes are lost: a store into a `__dict__` that a property returns, and a class with `__getattr__` whose attribute is assigned only outside `__init__`. This review reads both as held by the residue "run by an operator or a protocol rather than a call", so they do not block; the package defines no `__getattr__`. `__getattr__` answers a read as `HOOKS` describes, so adding it there is a one-word change that would settle that one. Carry: #3764
- Note: the branch does not hold main ed93672c0413 yet. At f6db76ab the class ratchet was red on main's `N-swallowed-failure` record, which main has since repaired; the cloud test on the merged tree decides it. Carry: #3784
- Note: stale-body: the body names f6db76ab as its head and mentions neither `--shapes` nor its 96 plants. Carry: dismissed: paperwork, owed when the body is set for this head.
