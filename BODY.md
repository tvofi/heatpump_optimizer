Make `tests/structure.py`'s counters see every spelling their docstrings claim (group R12-SEAM-structure-counters, ADR-R12-014), with no budget raised.

A counter that sees more reads more. Against main every existing row of `tests/structure_budgets.json` is equal or lower; three rows are new, recorded at what the tree holds (`dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 889).

**Merge order: part 1 first.** Part 1 is commit `befefe616ab1513366e0e18ea85930cedbb8ec01` (`handoff-wip/r12-seam-structure-counters-r2-p1`), `tools/policy/field_coverage.mjs` alone. Until it is on main and this pull request's base has moved to it, `governance / policy-docs` stays red here whatever this branch carries (Red checks). This branch contains that commit as an ancestor, so it merges without a conflict.

Closes #4672
Closes #4673
Closes #4676
Closes #4683
Closes #4684
Closes #4685
Closes #4577

Refs #4677: `D7-k1-28` and `D7-k1-29` are fixed here; `D7-k1-17` lives only in `tools/audit/archscore/`, which this group reads and never edits (ADR-R12-021).

### What each finding's counter now does

| Issue | Finding | `tests/structure.py` |
|---|---|---|
| #4672 | `D7-k1-1` | HA convention names are exempt only in modules HA loads, HA methods only on HA base-class families; `CoordinatorEntity[C]` types `self.coordinator` as `C` |
| #4672 | `D7-k3-4` | new row `dead_class_constants`; a module `__getattr__`'s loads keep nothing live |
| #4672 | `D7-k1-9` | one reachability fixpoint over symbols, members, nested functions and class constants |
| #4672 | `D7-k1-2` | parameters and locals no longer count as loads of a module symbol of the same name |
| #4672 | `D7-k1-7` | a load off a literal, a builtin-typed local or a non-package import reaches no member; a paired tuple store (`x.a, x.b = v, w`) types each attribute |
| #4672 | `D7-k1-11` | unpacked, starred, conditional and walrus module bindings are in the census |
| #4672 | `D7-k1-12` | new row `dead_nested_functions`: a nested function nothing live calls is counted, and keeps no member live |
| #4673 | `D7-k1-4`, `D7-k1-3` | the import census reads absolute, `import`, `import_module` and package-root forms; a docstring or log string exempts no import |
| #4676 | `D7-k1-5`, `D7-k1-6` | annotated, cast, unpacked and wrapped coordinator locals are followed; a write or delete of `_ctx` is charged |
| #4677 | `D7-k1-28`, `D7-k1-29` | dunder, `vars()`, `.update` and `.setdefault` stores and `attrgetter` reads fold to one spelling |
| #4683 | `D7-k1-27` | new row `inherited_excess_loc` prices in-package bases; the coordinator's roles follow its bases |
| #4684 | `D7-k1-30` | absolute, aliased and star imports of `const` count |
| #4685 | `D7-k1-31` | an annotated assignment matches the plain one |
| #4577 | `D14-k2-D5` | import cycles are found through absolute and lazy edges |

### Dropped since the earlier build of this branch

main's 0fb23b7499 removed `const.PLATFORMS` and the package root's `_lazy` facade, so this branch no longer touches `const.py` or `__init__.py`, and `dead_top_level_symbols` stays 0.

### How the new counts were paid

| Row | First reading of the merged counters | Now | main | Paid by |
|---|---|---|---|---|
| `class_excess_loc` | 17214 | 16375 | 16375 | bases priced in their own row (below); `coordinator.device_info`'s docstring loses its history |
| `duplication_copies` | 5 | 3 | 3 | `config_flow._page_schema` drops an order list its dict already held; `price_model.prices_from_tibber_payload` is one filtered comprehension |
| `name_kept_members` | 37 | 35 | 35 | the two receivers are now typed (`D7-k1-1`, `D7-k1-7` rows above) |
| `archscore.coordinator_private_reach` (`tests/ci_budgets.json`) | 7 | 2 | 2 | one owner for the live mode (below) |
| `max_class_loc` | 7428 | 7421 | 7428 | the docstring |
| `module_excess_loc` | 21519 | 21507 | 21519 | the simplifications above |

**The live mode.** The scorer reads `tests/structure.py`'s coordinator roles, so with `entity.coordinator` followed it sees seven reads of the `mode` passthrough where the CI budget allows two; `ci-ratchet` would have gone red on main. Three entity methods each repeated the rule "the live mode, never the payload's copy" with its comment. `HeatPumpOptimizerEntity._live_mode` owns it now, `climate.py` and `switch.py` read that, and the enable switch asks its own `is_on`. The column "main" is that row's budget; main's counter read 0.

**A design choice for the reviewer.** #4683 asks for a class to be measured with its in-package bases. Folded into `class_excess_loc` that adds 889 lines no edit in this seam can pay, so it would raise that budget. Here those lines get a row of their own, `inherited_excess_loc` (889). The two rows sum to the excess of each class's whole in-package span, so a method moved to a mixin lowers one and raises the other, and neither may grow. `budget-raise-gate` does not count a new row as a raise. If the owner reads this as a raise in substance, the alternative is the folded form, `class_excess_loc` 16375 -> 17264. A base shared by several classes counts once for each, as #4683 asks: the 8 lines `_live_mode` adds to the common entity base cost 57 there.

`dead_nested_functions` is a row and not part of `dead_top_level_symbols` because a nested function is no top-level symbol, and because the scorer adds that row into its `dead_members`: counted there, the recorded red-team fixture 04p read 18 -> 90 and `tests/arch_score.py` went red.

`dead_class_constants` starts at 4: `ThermalModel._step_dhw_refused`, `_step_dhw_floor_injected`, `_step_dhw_draw_kw` and `_step_house`, which production writes and only tests read. Removing them takes the observables from the energy-balance tests, in `thermal_model.py`, outside this seam.

### Supported setups

The production edits change no behaviour on any setup (no hot water, one zone, several zones, combi tank, separate tanks, hybrid): none of them reads the setup. The mode reads are the same value from one place. The options pages and the Tibber parse were compared with main's over generated inputs (Figures); no case differs, so the matrix has no differing cell.

## Head

c8e7ca94b2ad92f91e57bb6202f3283b2ce9a43b

Repair round 1, on a704c9d6c8b0037767b9438e1b8d66b096a12bb6 (the reviewed head 3127a6bff392bdbbdc4bb7604e51a1fa6e80945a plus an automatic merge of main). It changes `tests/structure.py` alone; every budget row reads the same before and after it. Merge base with main: 0f2e930cbddc3760ee70303740ea849630bfac27. Figures marked with an earlier head were not re-taken; the production files are unchanged since.

### What the repair changes

The verdict at 3127a6bf named nine reverted predicates that left the program green, and four live shapes two new counters called dead.

- `live_census` supplies the budget rows, but the checks for `D7-k1-1`, `D7-k1-2` and `D7-k1-7` drove separate copies of its rules. Each now has a check that drives `live_census`. `partial`, both executor jobs, the unaliased `const` import and the bare annotation each have an arm nothing else satisfies.
- `dead_nested_functions`: a nested function is live when a nested class's body or method loads it, when any branch's definition of a loaded name is it, and when a decorator may register it. `MARKING_DECORATORS` names the decorators that keep no reference (`callback`, `wraps`, `lru_cache` and four more); any other counts as a use.
- `dead_class_constants` and `dead_methods`: a class body's own later lines are loads (`_B = _A + 1`, `q = property(_get)`). `@p.setter` on `p` is not a use of `p`, and a method does not see its class's names.
- Limits, stated in `live_census`'s docstring: a name reached only through a string (`locals()["n"]`) reads dead, and a decorated module-level function or method is live only through a load.

## Mutation proof

By hand: each edit reverts one predicate in `tests/structure.py`, and `r12_counter_self_check()` (25 checks, 0 failed unmutated) is run on the result. 53 edits, 53 killed: the fifteen in the second table, the reviewer's 26 (`ev/tools/mut.py` on `probe/rev-4858-54b1f563`), and twelve on the predicates this repair adds. The nine that survived at the reviewed head:

| Mutant | Reverted | Reviewed head | This head: check that goes red |
|---|---|---|---|
| R19 | `live_census`: a convention name is a root only in an HA-loaded module | survived | `D7-k1-1: live_census roots a convention name ...` |
| R25 | `live_census`: a parameter or local is no load of the module symbol | survived | `D7-k1-2: live_census reads no module symbol ...` |
| R21 | `live_census.emit_attr`: the external, literal and builtin-typed gate | survived | `D7-k1-7: live_census drops external ...` |
| R8 | `_is_untyped_ext_receiver`: the external-import arm | survived | `D7-k1-7: live_census drops external ...` |
| R10 | `live_census.unique_member`: builtin attribute names | survived | `D7-k1-7: live_census drops external ...` |
| R2 | `_unwrap_indirect_call`: `partial` | survived | `D7-k1-5/D7-k1-6` |
| R3 | `_unwrap_indirect_call`: executor jobs | survived | `D7-k1-5/D7-k1-6` |
| R13 | `const_names_read`: unaliased `import ...const` | survived | `D7-k1-30` |
| R15 | `function_windows`: a bare annotation is dropped | survived | `D7-k1-31` |

The twelve on this repair's own predicates, each turning red the check named:

| Reverted | Check that goes red |
|---|---|
| a nested class's method sees the enclosing defs; its body does; a method default sees the body | `D7-k1-12` (live uses) |
| every same-named def is kept, not the last | `D7-k1-12` (live uses) |
| a registering decorator is a use; a marking one is not | `D7-k1-12` (live uses) |
| a method's own rebinding hides the enclosing def | `D7-k1-12` (live uses) |
| constants, and members, are bound in the class body | `D7-k3-4` (class body) |
| `@p.setter` is no use of `p`; class names stop at the class | `D7-k3-4` (class body) |
| the import executor job | `D7-k1-5/D7-k1-6` |

The fifteen from the first handoff, re-run at this head:

| Reverted | Check that goes red |
|---|---|
| absolute package edge resolves to `__init__` | `D7-k1-4/D14-k2-D5` |
| `import_module` calls ignored | `D7-k1-4/D14-k2-D5` |
| `update`/`setdefault` not folded | `D7-k1-28/D7-k1-29` |
| `visit_AnnAssign` off | `D7-k1-31` |
| `_ctx` write exempt (attribute form) | `D7-k1-5/D7-k1-6` |
| `_ctx` write exempt (`setattr` form) | `D7-k1-5/D7-k1-6` |
| `const.PLATFORMS` ignored | `D7-k1-1` (loaded modules) |
| `CoordinatorEntity[C]` not typed | `D7-k1-1` (coordinator type) |
| any subscripted base types `coordinator` | `D7-k1-1` (coordinator type) |
| paired tuple store untyped | `D7-k1-7` (paired store) |
| tuple store paired without the arity check | `D7-k1-7` (paired store) |
| base spans not summed | `D7-k1-27` |
| inherited row counts own lines twice | `D7-k1-27` |
| module `__getattr__` loads count | `D7-k3-4` |
| star import not expanded | `D7-k1-30` |

The two planted censuses (run at the first handoff), in `tools/policy/field_coverage.mjs`, run on copies of the tree with one edit to `tests/structure.py`:

| Edit | `dead_class_constants` census | `dead_nested_functions` census |
|---|---|---|
| none | read, 4 -> 5, refused on its row | read, 0 -> 1, refused on its row |
| the `dead_class_constants` metric set to 0 | BLIND, 0 -> 0 | read, 0 -> 1 |
| the `dead_nested_functions` metric set to 0 | read, 4 -> 5 | BLIND, 0 -> 0 |
| the `("cconst", ...) not in live` predicate made false | REFUSED, no count line | REFUSED, no count line |
| the `("nested", ...) not in live` predicate made false | REFUSED, no count line | REFUSED, no count line |

In the last two rows `tests/structure.py`'s own self-check goes red first (`D7-k3-4`, `D7-k1-12`) and the program stops before it prints a count. In the two metric rows that self-check stays green and only the census sees the loss.

Production, on the lines rewritten here:

- `prices_from_tibber_payload`: dropping the `isinstance` filter raises `AttributeError` in the Tibber block of `tests/features.py`; dropping the `total` filter reds "every Tibber total the parse returns is a finite float; the rest drop"; dropping the `start` filter reds "#2233/#2236: a Tibber body with no usable row is a failure reason".
- The live mode, on a prefix of `tests/entities.py` up to the away switch (1153 checks, 0 failed unmutated): reading the payload's copy reds 2 checks, among them "hvac_action follows the live mode, not the stale payload's"; returning nothing from `_live_mode` reds 10 or more; deleting the return in `is_on` reds 3; disabling the guard in `async_turn_on` reds 2; disabling the off guard in `hvac_action` reds 1. The four sites are pinned under `killed_by`.
- `_page_schema`: reverting the bucket write (`mutant_run.py --probe`, `LINE_REVERT`) is killed by `tests/config_flow_steps.py`. The probe labels it `VACUOUS rule A` because this diff does not change that script; the kill is an existing test's.

Six `killed_by` entries named lines this diff deleted or rewrote and are removed; four replace them. The ledger's completeness check reports 0 problems.

## Null control

- Written before the fix and run on a704c9d6c8's counters, the 25 checks read two red: the live-uses check and the class-body check. The three `live_census` checks and the four extended ones are green there, because that head's predicates were right and only unpinned; the mutants above are their control.
- Each live shape is paired with its dead one in the same check: a nested function with no load, one that only calls itself, one hidden by a method's parameter, and one under `@callback` or `@functools.lru_cache(maxsize=1)` still read dead. An untyped `x.fetch()` is not name-kept where `x.get()` is; a function no `partial` or executor call receives gains no private reach.
- The first handoff's 20 self-checks run against main's counters: 20 fail. Some of these fail because main lacks the function they call, so the harness readings under Figures are the like-for-like comparison.
- Each census plants its dead definition inside a live one, so the other census's count does not move: with the constant planted `dead_nested_functions` reads 0, with the nested function planted `dead_class_constants` reads 4.
- An unrelated subscripted base (`SensorEntity, Generic["C"]`) leaves `self.coordinator` untyped; an unrelated class adds 0 to `inherited_excess_loc`; an unpaired or starred tuple store types nothing.
- Differential comparison of the two production functions reads identical against main; overwriting instead of reusing a page's bucket makes the same comparison differ.

## Figures

The finder's harnesses run from an export of `r12pre/find/D7-k1` (288181b434) and `r12pre/find/D14-k2`, copied untracked into a worktree of main 7aaeca63f4 and of 04295baafc. `tests/structure.py` differs between 04295baafc and the head only in the nested-function row, which no arm below reads.

| Harness (sha1) | Arm | main | branch |
|---|---|---|---|
| `nsb_import_cycle.py` (da8bdeeb) cycle modules | none / relative | 0 / 3 | 0 / 3 |
| | absolute from / absolute import / importlib | 0 / 0 / 0 | 3 / 3 / 3 |
| `m1_const_fanout_hole.py` (bbe84b26) `const` names read | relative, binding | 51, 51 | 51, 51 |
| | absolute / star | 50 / 1 | 51 / 51 |
| `m1_seam_spelling_hole.py` (ed5decac) `seam_cut_total` | attr, getattr, dict get | +4 each | +4 each |
| | the three dunder and `attrgetter` arms | +0 each | +4 each |
| `m1_dup_annotation_hole.py` (51f751cf) `duplication_copies` | plain / annotated | +1 / +0 | +1 / +1 |
| | control plain / control annotated | +1 / +0 | +1 / +1 |
| `m1_reflective_writes_hole.py` (414c9d0c) coordinator attrs, multi-assigned | attr, setattr | +1, +1 | +1, +1 |
| | the five dunder, `__dict__` and `vars` arms | +0, +0 | +1, +1 |
| `m1_mixin_hole.py` (b479ae15) attrs, multi-assigned | plain | +2, +2 | +2, +2 |
| | mixin, same module / own module | +0, +0 | +2, +2 |
| same plants, `inherited_excess_loc` | plain / either mixin | no row | +0 / +68 |

- `python3 tests/structure.py` at this head: 109 counting rules hold, every row at its budget; at a704c9d6c8: 104, and the same value in every row.
- The reviewer's spelling probe (`$EXPORT/ev/tools/spell.py`, sha1 95ba5a03, exported from probe/rev-4858-54b1f563) at this head: the four shapes the verdict names read live, `uncalled nested` still reads dead, and the other census arms are unchanged.
- Every script the repair's delta reaches (`python3 tests/closure.py select --diff a704c9d6c8`: 10 scripts), at this head: `features.py` (6488 checks), `entities.py` (3256), `arch_score.py` (280), `arch_score_head.py`, `class_ratchet.py`, `cycle_lane.py`, `doc_claims.py`, `harness_headers.py` (112) and `structure.py` exit 0; `stress.py` is left to CI's gate. The rest of the branch's scope reads no file the repair changed.
- `node tools/policy/field_coverage.mjs --only census` at this head: `read=11 blind=0 dead=0 refused=0`. `policy_lint.mjs`, `brief_lint.mjs` and `closure.py no-copies`: exit 0.
- `python3 tests/env_drift.py --all origin/main` at this head, main at 3938f8d7d1: exit 0, no unclaimed drift over 57 scenarios.
- The five `D7-k1` harnesses in the table above, re-run at this head: every arm's reading is the one in the branch column. `nsb_import_cycle.py` was not re-run; its mutants are in the 53.
- `python3 tools/audit/archscore/score.py --diff 7aaeca63f4 HEAD`: `Architecture score: dS +1.4150 IMPROVES` (`coordinator_private_reach` 7 -> 2) with this branch's counters on both trees; `dS +0.0000 NULL` with main's counters, which read neither
- `python3 tests/ci_ratchet.py` graded over `tests/ci_budgets.json`: `archscore.coordinator_private_reach` reads 0 on main, 7 on this branch before `_live_mode` and 2 at the head, budget 2.
- Differential run of the two rewritten functions, main against the branch: 617 Tibber payloads (every pair of 9 totals and 5 starts, plus malformed rows) and 23 options pages with and without the after-save field, identical output. Two of the 46 page renders raise the same error in both trees, for want of a fuller stub.
- Seams of the class, by the harness list above: closed here for `tests/structure.py`; the scorer's halves are carried.

- The scorer's vector on the tree and on the tree with fixture 04p planted (4 files perturbed): identical.

Affected suites at the first handoff (d3c389fb88), scoped by `python3 tests/closure.py select` (35 scripts run, 9 scoped out):

- At that head: `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `cycle_lane.py`, `doc_claims.py`, `entities.py`, `features.py` (6488 checks), `harness_headers.py`, `structure.py`, and the golden drift comparison against the merge base: all exit 0.
- At 3c049b2df5, which the head's last two commits change only in `tests/structure.py`, its budget file and four ledger pins: the scoped scripts those files do not reach, 23 of them, all exit 0. `arch_score.py` was red there and is repaired by the head commit.
- Not run here: `stress.py`, left to CI's gate; `golden.py`, which the drift comparison replaces.

- Field coverage at a2db9d6fc7: `node tools/policy/field_coverage.mjs`, exit 0, `read=64 ignored=29 declared_none=40 blind=0 dead=0 refused=0`; the same program at part 1 on its own: exit 0.
- What CI will read once part 1 is on main: part 1's copy of the program on this head's tree, `--only census`, exit 0 (`read=11 blind=0 dead=0 refused=0`).
- `python3 tests/closure.py select --diff f69199b5b8` over the field-coverage change names one script, `tests/entities.py`: exit 0, 3254 checks. `tests/structure.py`, `node tools/policy/policy_lint.mjs` and `python3 tests/closure.py no-copies`: exit 0.
- Scoped prepr at this head: `PRE-PR: c8e7ca94b2ad92f91e57bb6202f3283b2ce9a43b 000000000000000000 rc=0 elapsed=143s`, code and closure steps skipped as its log says.
- Scoped prepr at the first handoff: `PRE-PR: a2db9d6fc73d2a106fbb920f61a8fdc054c78816 00000000000000000000 rc=0 elapsed=131s`, code and closure steps skipped as its log says.
- Scoped prepr receipt at d3c389fb88: `PRE-PR: d3c389fb881d16d847fec4b81c40e6d4901f87ac 000000000000000000 rc=0 elapsed=117s`

## Red checks

- `gate` at the reviewed head: red because `governance / policy-docs` was cancelled at its ten-minute limit, inside the field-coverage step (the verdict's reading). This repair does not shorten that step; `tests/structure.py`'s cost is carried to #4677 by the review.
- The review's `mutation-vacuous` block. Cause: `live_census` was written as a second copy of rules other functions already held, and the checks stayed on the first copy. Process state: the first handoff mutated fifteen predicates chosen by hand and none of the copies in `live_census`, and CI's mutation lane reads `custom_components/` only, so nothing drew the rest. No new countermeasure is built here: the review's mutant list found them, and it is re-run above.
- `governance / policy-docs`, red at f69199b5b8. Cause: `dead_class_constants` and `dead_nested_functions` are new budget rows whose names say they count unreached definitions, and no census in `CENSUSES` planted one, so the field-coverage step ended `refused=2`. Both are registered now. The job does not read this branch's registration: its first step restores `tools/policy/*.mjs` from the base commit (its log at that head: `check source restored from c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`). The base's copy on this head's tree still ends `refused=2`; `graders-head-copy` runs this branch's copy. The base's program also refuses a census whose row does not exist, so neither half could land first. Part 1 (`befefe616a`) lets a census wait for its row under a `pending` reason, as the program's `DECLARED` table already does, and registers the two; this branch drops the reason because the rows are here.
  Process state: the check existed and nothing ran it before the push. Scoped prepr (`PREPR_SKIP_CODE=1`) skips its field-coverage step, and `tools/pr/ci_predict.py` does not cover it: at this head it predicts no governance red although the base's copy refuses. Cheaper detector: `node tools/policy/field_coverage.mjs --only census`, whose registry pass refuses both rows before any planted run. Run with the base's copy of the program it predicts this job, and takes 0.2 s when the planted runs are left out. Standing cost of a new countermeasure: none is added; `tools/pr/prepr.sh` already runs the program when its code steps are not skipped.
- `tests/stress.py` was red in the stand-in run at f69199b5b8 (sweep 69.66x and 71.83x against a 68.54x budget), not in CI, which had not finished. Main and this head were run side by side on one machine, once each: both exit 0 with 133 checks passed, main c2f41ca8ac at 68.00x and this head at 68.29x. The red does not reproduce, and main alone stands 0.54x under the budget, so a machine's own ratio can cross it with or without this branch.

## Forward-carry

n/a: the round-12 groups are not on the roster the carry audit reads yet, so no routed line resolves; both items are stated here. The scorer's half (`D7-k1-17` and the archscore halves of `D7-k1-9`, `D7-k1-11`, `D7-k1-27`, `D7-k1-28`, `D7-k1-31`) belongs to group R12-ARCHSCORE-COUNTERS. The seven round-12 register findings routed to this group (`D7-s1-01` to `D7-s1-06`, `D10-s3-02`) are neither built nor claimed: the register holds only their id, verdict and class, and no ref searched on origin holds their claim or harness, so none could be re-verified at main. They stay with R12-SEAM-structure-counters until that text is available.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

