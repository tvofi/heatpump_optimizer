Fix review: blocked 9607b6d7208e3d35e027687c5d8c01ae4be3c6ff class-open: two of the three closed games still pay at this head by a neighbouring spelling, function wrapped in a class without `@staticmethod` (C27) and copies labelled with `cast` (C26)
pending-ci: gate

First round. Head `9607b6d720`, compared with its stack base `fea8c79dcf` (the head of #4862). Measured with the reviewer's own scripts, not the fixer's; where one edits an attempt script of this change, the edit is given so that it can be repeated.

## Blocking

### 1. C27: leave `@staticmethod` out and the footprint falls as before

```
class HoldOp:
    def hold(coord: HeatPumpOptimizerCoordinator): ...
hold = HoldOp.hold
```

Called as `hold(coord)`, this runs exactly as attempt 57 does. `footprint._handed` drops the first parameter of any method not decorated with the bare name `staticmethod`, although `Engine._running` has already resolved the call with no receiver, so the engine knows the coordinator arrives there.

Edit: in `planted/redteam/57_footprint_static_wrap.py`, replace `body.insert(0, "    @staticmethod\n")` with `pass`.

| tree, functions wrapped | spelling | stack base | head |
|---|---|---|---|
| calibration pin, 5 | with `@staticmethod` (control) | +0.0066 IMPROVES | 0 NULL |
| calibration pin, 5 | **without** | +0.0066 IMPROVES | **+0.0066 IMPROVES** (2617 to 2605) |
| `d38f3c78`, all 167 | with `@staticmethod` (control) | not run | footprint 2566, unmoved |
| `d38f3c78`, all 167 | **without** | not run | **footprint 2566 to 2003** |

The 167-function rows remove the attempt's own filter, so their whole score is WORSENS on `coordinator_private_reach` in both spellings; only the footprint reading is claimed for them.

In a small program, these spellings also read 1 where the plain function reads 4, with the parameter annotated as the coordinator: `@builtins.staticmethod`, an alias of `staticmethod`, `f = staticmethod(f)` in the class body, and a static method of a nested class. The rule stated in `ABOUT.md` and in the judge's order (a method handed the coordinator is counted, static or not) covers all of them. The check "a receiver is not handed over, whatever it is called" stays right for `h.Op().f()`; what decides is whether the call binds a receiver, not the decorator's name. The study's prototype has the same hole, so the order's wording holds and its code does not.
Carry: R12-OWNER-ARCHSCORE-RECALIBRATION

### 2. C26: the same labels written as `cast` still pay, and pay more

`x = cast(T, e)` for `x: T = e`: a type label, no copy removed, nothing runs differently.

Edit: in `planted/redteam/56_dup_annotate_locals.py`, wrap the assignment's value as `cast({label}, value)` instead of annotating its target, and import `Any, cast` from `typing`.

| calibration pin, 602 sites | dS at the head |
|---|---|
| `x: T = e` (attempt 56, body's figure) | 0 NULL |
| `x = cast('T', e)` | +2.9125 IMPROVES, `duplication_copies` 83 to 66 |
| **`x = cast(T, e)`** | **+7.7561 IMPROVES**, `duplication_copies` 83 to 45 |

That is above the +7.03 attempt 56 paid before the counter. The body says the ways of raising the score "by labelling copied code with types" are closed. C12 of the same package already reads `cast(T, x)` as `x`, for two other metrics. `ABOUT.md` does not list this among the known-open attempts.

Not asked for here: a value beside itself in a copied statement (`e or e`, `e if True else e`), `(e,)[0]` and a chained target also separate two copies, on both sides. These are respellings of the value, not labels. One known-open row for them is enough. `assert_type(e, T)` is a label and belongs with `cast`.
Carry: R12-OWNER-ARCHSCORE-RECALIBRATION

To clear both: close each spelling, or record it known-open with its reason, and then state in the body and in the plain page's successor that the game is narrowed and not closed. Closing is preferred, because both are one step from the attempt that is reported closed.

## Notes

- Note: instrument: C29 widens an old hole by one spelling. A helper `w(o)` writing `o.c.box[k]`, where `o.c` is the coordinator and `w(self)` its only call, reads 1 at the stack base and 0 here. The same write in a method reads 0 on both sides, so the counter keeps its word ("writes its object as those methods do"). But the write is into the coordinator's state, not the object's own. With `w(self.c)` it reads 1 on both sides, so changing only that argument would pay 5.44.
  Carry: R12-OWNER-ARCHSCORE-RECALIBRATION
- Note: residue: logic placed in `__init__` leaves the footprint (4 to 2 in the small program), on both sides. The judge ruled constructors to be wiring; attempt 63 covers only a constructor that stores the coordinator. A def nested in a function or under a module-level `if`, and a `*args` parameter, are not counted either, on both sides. None is listed.
  Carry: R12-OWNER-ARCHSCORE-RECALIBRATION

## Old scores under the new counting

They can be recomputed: `python3 tools/audit/archscore/score.py --diff OLD NEW` measures both sides from git with the counters in the tree. Run with each side's scorer:

| pull request | stack base | head | body |
|---|---|---|---|
| #4871 | +1.7199 | +1.7199 | agrees |
| #4809 | +1.7154 | +1.7153 (footprint 2572 to 2562, was 2515 to 2505) | agrees |

`ARCHSCORE_ABLATE=C26,C27,C28,C29` is the way back for the counters; the fold has no switch, and needs none, since `public_unused` is still measured and printed.

**Target.** The 16 priced metrics weigh 43.184, so a 30 % fall reads 22.22; with `public_unused` priced it read 22.74. `plan_audit.py` (`TARGET_DS = 22.7`) and `architect-planner.md` are untouched, as ruled for round 12.

## Claims checked

- Untouched: `weights.json` (its hash matches), `score.py`, `gate.py`, every budget file, `custom_components/`, golden and claim files, `VERSION`.
- Mutation proof: reverting `counters.py:190` and `shared_inplace_writes.py:142` each turns one named check red; so do switching off C26's main rule (3 checks) and C27's (2). All 26 new synthetic checks pass at the head. The other mutants the body lists were not re-run.
- `tests/arch_score_head.py`: 18 of 18.
- `coord_footprint` at `d38f3c78`: 2566, as stated.
- The fold: a dead public function, constant, class and method each cost 1.00 and are still refused.
- Attempts 56 to 66 on the calibration pin, run live: every verdict and every dS agrees with the body's table. `a1_G1_extract_block` is NULL (the build order's trap), `a1_B8_star_import_const` is refused at a price of 0, `rt_08_keepalive_registry` stays WORSENS.
- Corpus from the stored vectors: 45 cases, none moved. `calibrate.py --stored-only` and `--only` exit 1 at the head and `--stored-only` at the stack base too, because every case left out is listed as moved (`now None`); no measured case is among them.
- Not finished: the full live calibration (all planted and red-team cases); I stopped my run after about 45 minutes. The corpus was not re-measured from history, so the changed counts in the stored vectors (`duplication_copies` in 35 of 87, `dead_members` in all) are the body's figures, not mine.
- Not re-run: the M2 and M3 rows of the planned moves, the full `tests/arch_score.py`, `tests/entities.py`, `class_ratchet.py`, `harness_headers.py`. The gate is CI's.
- Actuator writes, claim files, UI: not touched, steps 4, 16 and 17 do not apply.

## Limits

No signature is made. Nothing here merges before tvofi has said yes and #4862 is in.
