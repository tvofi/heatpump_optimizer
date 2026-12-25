Fix review: merge 18e2880093326f4f5c7a56787724d99a43199cd1
pending-ci: gate

Third round, delta only: `5e4a1d7c..18e28800`, 7 files, none under `custom_components/`. The verdict of `5e4a1d7c` (cf84c196) was blocked `class-open`; both of its items are resolved. The programs and lists below are the reviewer's own; where an attempt script of this change is edited, the edit is given.

This is not a clearance to land. Nothing here merges before tvofi has said yes and #4862 is in, and `expected.json` and `tests/arch_score.py` need tvofi's approving review.

## The block, item by item

### 1. C26, the name of a label: resolved

Edit: attempt 56 (`alias`), its inserted line replaced by the binding shown and the call renamed to match. Calibration pin, whole vector, dS:

| spelling | counters of `5e4a1d7c` | head |
|---|---|---|
| `cast(T, e)` (control) | 0 NULL | 0 NULL |
| `as_: Any = cast` | +7.7561 IMPROVES | 0 NULL |
| `from .xlabels import as_` | +7.7561 IMPROVES | 0 NULL |
| a `NewType` | +7.7561 IMPROVES | 0 NULL |
| an annotated alias in another module, re-exported; a re-export through a subpackage's `__init__` | not taken | 0 NULL each |
| `(as_,) = (cast,)`, known-open 71 | not taken | +7.7561 IMPROVES, as recorded |

The other ways I tried still pay +7.7561: a walrus, a class attribute, `t_ = typing`, `typing` itself taken from another module, `from .xlabels import *`, and an absolute import of the package's own module. Row 71 now says that a label reached another way than C26's row lists stays open, and that a name has no last spelling. That is the row the last verdict asked for. The absolute import is note 1.

### 2. C27, the 33 statements: resolved

`ABOUT.md` and the body say narrowed, not closed, and the text lists the bindings that are followed. Tree `29be5a78`, attempt 57 with its filter `reaches(f) == reach` set to `True`, `coord_footprint`:

| binding | reads |
|---|---|
| unwrapped; `f = Op.f`; `f: object = Op.f`; `f = z = Op.f` | 2566 each |
| `cast(object, Op.f)`, a lambda, an instance with `__call__`, `partial`, a table, a conditional | 2533 each |
| the def under a class-level `if` | 1985 |

On the pin the six in the middle row read 0 NULL, so the row's "it pays nothing on the pin, so no attempt can read IMPROVES" holds for them. The class-level `if` pays +0.0066 there, and row 68 now names it.

## The last verdict's notes

| note | at this head |
|---|---|
| C29 depends on the constructor's label | resolved: the condition is in the body and in `ABOUT.md`, and a check holds it |
| the mutation `pkg.binds(key, m, q)` to `pkg.binds(key, "", q)` survived | resolved: it turns one stored check red |
| `hub_solve_writes` not finishing on one planned tree at #4862's head | not this change's; the body leaves it to the orchestrator. Not measured here |

## Notes

- Note: text: the C26 row says a label is followed under the name "another module of the package gives" it. Only a relative import is. `from custom_components.heatpump_optimizer.xlabels import as_` pays +7.7561, admissible. The package holds no such import today, and `package_imports`' docstring shows the relative form. "By a relative import" in the row settles it.
  Carry: R12-CLASS-CLOSE-GOV
- Note: mutation: two hand mutations in `common.py` leave all 375 stored checks green, and both lines do work. (a) Line 1148, the merge of the labels into the role engine's names: without it a coordinator handed on as `as_(Any, coord)`, `N(coord)` or under a re-exported name is lost to the footprint, as it was at `5e4a1d7c` (2 there, 4 here, the reading of `cast`). (b) Line 325, `__init__.py` as a module to look in. The driver draws neither. One check of an alias in the list that begins `coord or 1`, and one re-export from an `__init__`, would hold them.
  Carry: R12-CLASS-CLOSE-GOV
- Note: figure: the body's table gives 56c and 56e +7.7561 and 56d +2.9125 under "counter off". With `ARCHSCORE_ABLATE=C26` at this head they read +7.0262, +7.0262 and +2.5847; 56f to 56h read +7.0262, as stated. The higher figures look like those of an earlier build of the counter; I did not trace them. No verdict changes.
  Carry: dismissed: paperwork in the body, no verdict depends on it
- Note: roster: `wave-r12-groups.json` at `0229e17e` holds no row and no carries for this group, so there was none to read, and the last verdict's carries to `R12-OWNER-ARCHSCORE-RECALIBRATION` name a group the roster does not have.
  Carry: dismissed: for the orchestrator, who owns the roster

## Checked

- Mutations, `tests/arch_score.py --stored` (375 of 375 on the head and on an inert edit). Both `LINE_REVERT` proofs the body quotes reproduce: `counters.py:185` turns two checks red, `common.py:353` two. Also red: no annotated alias, no re-export by name, no name read off a module, one pass instead of a fixed point, no `NewType`. Of the driver's 37 drawn mutants I ran those two, `common.py:319`, which stops in an error, and `common.py:321` (`-2` for `-1`), which survives and is equivalent, as the body says.
- `expected.json`: 15 known-open, all IMPROVES; 112 closed attempts, none IMPROVES.
- `tests/arch_score_head.py` 18 of 18, `gate.py --self-test` passes, `tests/structure.py` passes, `class_ratchet.py` 0 failed.
- The whole branch leaves every budget file, `custom_components/`, golden files, `VERSION`, the notes and `dev/governance/` alone; the delta leaves `weights.json`, `score.py` and `gate.py` alone.
- `git merge-tree` against main at `0e6d4a5b` is clean. The body names this head.

## Not checked

- The full live calibration, `tests/entities.py`, the corpus rows, the scores of rounds 11 and 12 and the M2 and M3 rows: the body's figures. The gate is CI's, and this branch has had no CI run.
- The other 33 drawn mutants.
- The red history of the range was not read here: UNCHECKED.
