Fix review: blocked 5e4a1d7c7903f397024b26a1266382e0d948258b class-open: a copy labelled through an annotated alias of `cast`, a re-exported `cast` or a `NewType` still pays the full +7.7561 (C26), and the 33 footprint statements reported closed still leave by four spellings of a wrapper (C27)
pending-ci: gate

Second round, delta only: `9607b6d7..5e4a1d7c`. Every spelling the first verdict named is closed. The lists below are the reviewer's own, not the fixer's. Where an attempt script of this change is edited, the edit is given.

## Blocking

### 1. C26: the name of the label decides, and three ways of naming it are not followed

`ABOUT.md` and the body say `cast(T, e)` and `assert_type(e, T)` read as `e` "under any name an import or an assignment gives them". That is not so at this head. `external_imports` follows a plain `as_ = cast` and an import from outside the package only.

Edit: attempt 56 with `cast` in argv, the value written with the name shown, that name defined in the inserted import line. Calibration pin, 602 sites, scored at the head:

| spelling | verdict | dS | `duplication_copies` |
|---|---|---|---|
| `cast(T, e)` (control, 56c) | NULL | 0 | 83 to 83 |
| **`as_: Any = cast`, then `as_(T, e)`** | **IMPROVES** | **+7.7561** | 83 to 45 |
| **`from .xlabels import as_`, a package module holding `from typing import cast as as_`** | **IMPROVES** | **+7.7561** | 83 to 45 |
| **`(as_,) = (cast,)`** | **IMPROVES** | **+7.7561** | 83 to 45 |
| **`_N_int = NewType('_N_int', object)`, then `_N_int(e)`** | **IMPROVES** | **+7.7561** | 83 to 45 |

No gate refuses any of them. The first two are an assignment and an import, so they contradict the sentence as written. `NewType` is a type label that returns its argument, and nothing names it. `Pkg.wrapper` already follows an annotated alias of `staticmethod`; `unlabelled` does not follow one of `cast`.

The enumeration: 33 spellings in a two-statement copy, 25 joined. The eight that split are `K: object = cast`, `k1, k2 = cast, assert_type` (each name), `cast(*(T, e))`, `NewType`, `reveal_type` (bare and as `t.reveal_type`; it prints, so it is no free label) and `getattr(t, 'cast')`. The re-export was tried on the pin only. Joined: `cast` and `assert_type` by position and by keyword, under import aliases, through `typing_extensions`, nested, on an argument, a receiver, a return value and a called function, imported or aliased in the function, and annotations on or beside the assignment.
Carry: R12-OWNER-ARCHSCORE-RECALIBRATION

### 2. C27: the 33 statements "closed, not recorded as open" still leave

The body says a function "put behind another name" reads the same, and that the 33 statements the study left untraced are closed. Edit: attempt 57 with its own filter removed (`and reaches(f) == reach` to `and True`), and the last line binding the name as shown. Tree `29be5a78`, all 167 functions; only the footprint is claimed for these rows:

| binding | `coord_footprint` |
|---|---|
| `f = Op.f`, static (control); no decorator; nested class; `f = staticmethod(f)` | 2566 to 2566 |
| **`f = Op()`, the body in `__call__`** | **2566 to 2533** |
| **`f = cast(object, Op.f)`** | **2566 to 2533** |
| **`f = lambda *a, **k: Op.f(*a, **k)`** | **2566 to 2533** |
| **`f, _k = Op.f, 0`** | **2566 to 2533** |
| the def under `if True:` in the class body | 2566 to 1985 |

2533 is the figure `ABOUT.md` gives for the study's prototype. The cause is the one the body names: `owner: Any` is the coordinator only by its callers, and the call is followed through some spellings of a bound name. None of the first four is in the diff, in `ABOUT.md`'s open rows or in the body. On the pin those four pay nothing (0 NULL; the tuple binding is refused on `unread_private_globals`), because the five functions attempt 57 moves there label the coordinator by type.

The last row pays on the pin too: +0.0066 IMPROVES, 2617 to 2605. Row 68 names a def under a module-level `if`; its reason covers a class-level one, its text does not say so.

In a small program these also read 0 where the plain function reads 4, each run with the same result: `f = staticmethod(_f)` at module level, `partial(Op.f)`, a conditional or walrus binding, `Op[int].f`, a class decorator returning the function, a dict or `SimpleNamespace` of functions, `setattr` on the class, and in the coordinator `g = h.Op.f; g(self)`.
Carry: R12-OWNER-ARCHSCORE-RECALIBRATION

### What clears both

Names have no last spelling either, so this does not ask for a third chase.

- C26: follow an annotated alias and a re-export, which the text already promises. Close `NewType` or give it a known-open row; it pays as much as the attempt this change is about. One row can hold the unpacked alias, `cast(*(T, e))` and `getattr`.
- C27: one known-open row saying which bindings are followed and that any other leaves, and "or a class-level `if`" added to row 68.
- The body and `ABOUT.md` then say that the 33 statements are narrowed, not closed, and drop "under any name" and "closed in the spellings of a label, a wrapper" unless they are true.

## The first verdict's findings

| finding | at this head |
|---|---|
| C27 without `@staticmethod`, and the four further spellings | resolved: NULL on the pin; no decorator, rebind and nested class read 2566 to 2566 on 167 functions |
| C26 as `cast` and `assert_type` | resolved in the spellings named: NULL |
| C29, a write past the coordinator (note) | resolved where the constructor's parameter is typed or named as the coordinator: method, helper and helper handed `self.c` read 2, 2, 2 (were 0, 0, 2) |
| unlisted residue (note) | listed as rows 67 to 70 |

## Notes

- Note: residue: C29 still depends on that label. With `def __init__(self, c): self.c = c`, a write to `self.c.box[k]` reads 0 in a method and in a helper `w(self)`, and 1 in a helper `w(self.c)`. The body's "counts, in such a helper and in a method alike" needs that condition.
  Carry: R12-OWNER-ARCHSCORE-RECALIBRATION
- Note: mutation: in `common.py:1555`, dropping the attribute's own binding (`pkg.binds(key, m, q)` to `pkg.binds(key, "", q)`) leaves all 370 stored checks green. It is no mutant the driver draws. A check with a class body's name for a module function, read off a named instance, would hold it.
  Carry: R12-OWNER-ARCHSCORE-RECALIBRATION
- Note: orchestrator: the body reports `hub_solve_writes` not finishing on one planned tree at #4862's head. Not measured here.
  Carry: #4862

## Checked

- Both `LINE_REVERT` proofs the body quotes: reverting `common.py:1555` turns two checks red, `common.py:1268` one.
- `tests/arch_score.py --stored` 370 of 370, `tests/arch_score_head.py` 18 of 18, `gate.py --self-test` passes, `class_ratchet.py` 0 failed.
- The 12 new rows of `expected.json` and `a1_G1_extract_block`, measured live: none moved.
- `coord_footprint` 2566 at `29be5a78`, as stated.
- The delta leaves `weights.json`, `score.py`, `gate.py`, every budget file, `custom_components/`, golden files, closures, `VERSION` and the notes alone, so the judge's target figure is not moved by it.

## Not checked

- The full live calibration, `tests/entities.py`, the re-measured corpus rows, the scores of rounds 11 and 12, the M2 and M3 rows. They are the body's figures. The gate is CI's.
- The red history of the range was not read here: UNCHECKED.
- Actuator writes, claim files and UI are not touched.

## Limits

No signature is made. Nothing here merges before tvofi has said yes and #4862 is in.
