Make `tests/structure.py`'s counters see every spelling their docstrings claim (group R12-SEAM-structure-counters, ADR-R12-014), with no budget raised.

A counter that sees more reads more. Against main every existing row of `tests/structure_budgets.json` is equal or lower; three rows are new, recorded at what the tree holds (`dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 882).

**Merge order: the red is named at the merge.** Part 1, commit `befefe616ab1513366e0e18ea85930cedbb8ec01` (`tools/policy/field_coverage.mjs` alone, +55/-5), is in this head and does not land as its own pull request. `governance / policy-docs` on a pull request runs the base's copy of that program, so it stays red here until this merges; the signed review verdict covers `befefe616a`.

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
| #4685 | `D7-k1-31` | an annotated assignment matches the plain one, in its form and in its size |
| #4577 | `D14-k2-D5` | import cycles are found through absolute and lazy edges |

### Dropped since the earlier build of this branch

main's 0fb23b7499 removed `const.PLATFORMS` and the package root's `_lazy` facade, so this branch no longer touches `const.py` or `__init__.py`, and `dead_top_level_symbols` stays 0.

### How the new counts were paid

"First reading" was taken before the later merges of main; "Now" is `7830b821`, before the pull requests this head stands on, and "main" the budget file at its merge base 7fb57fa32cdc2803d5f64a077bd7abc2009dc0dd. At this head, against main `29be5a78`: `class_excess_loc` 16147 (main 16209), `duplication_copies` 2 (2), `name_kept_members` 35 (35), `max_class_loc` 7290 (7344), `module_excess_loc` 21285 (21365).

| Row | First reading of the merged counters | Now | main | Paid by |
|---|---|---|---|---|
| `class_excess_loc` | 17214 | 16306 | 16306 | bases priced in their own row (below); `coordinator.device_info`'s docstring loses its history |
| `duplication_copies` | 5 | 2 | 2 | `config_flow._page_schema` drops an order list its dict already held; `price_model.prices_from_tibber_payload` is one filtered comprehension |
| `name_kept_members` | 37 | 35 | 35 | the two receivers are now typed (`D7-k1-1`, `D7-k1-7` rows above) |
| `archscore.coordinator_private_reach` (`tests/ci_budgets.json`) | 7 | 2 | 2 | one owner for the live mode (below) |
| `max_class_loc` | 7428 | 7374 | 7381 | the docstring |
| `module_excess_loc` | 21519 | 21440 | 21452 | the simplifications above |

**The live mode.** The scorer reads `tests/structure.py`'s coordinator roles, so with `entity.coordinator` followed it sees seven reads of the `mode` passthrough where the CI budget allows two; `ci-ratchet` would have gone red on main. Three entity methods each repeated the rule "the live mode, never the payload's copy" with its comment. `HeatPumpOptimizerEntity._live_mode` owns it now, `climate.py` and `switch.py` read that, and the enable switch asks its own `is_on`. The column "main" is that row's budget; main's counter read 0.

**A design choice for the reviewer** (its figures are those of `7830b821`; the row reads 882 at this head). #4683 asks for a class to be measured with its in-package bases. Folded into `class_excess_loc` that adds 889 lines no edit in this seam can pay, so it would raise that budget. Here those lines get a row of their own, `inherited_excess_loc` (889). The two rows sum to the excess of each class's whole in-package span, so a method moved to a mixin lowers one and raises the other, and neither may grow. `budget-raise-gate` does not count a new row as a raise. If the owner reads this as a raise in substance, the alternative is the folded form, `class_excess_loc` 16362 -> 17251. A base shared by several classes counts once for each, as #4683 asks: the 8 lines `_live_mode` adds to the common entity base cost 57 there.

`dead_nested_functions` is a row and not part of `dead_top_level_symbols` because a nested function is no top-level symbol, and because the scorer adds that row into its `dead_members`: counted there, the recorded red-team fixture 04p read 18 -> 90 and `tests/arch_score.py` went red.

`dead_class_constants` starts at 4: `ThermalModel._step_dhw_refused`, `_step_dhw_floor_injected`, `_step_dhw_draw_kw` and `_step_house`, which production writes and only tests read. Removing them takes the observables from the energy-balance tests, in `thermal_model.py`, outside this seam.

### Supported setups

The production edits change no behaviour on any setup (no hot water, one zone, several zones, combi tank, separate tanks, hybrid): none of them reads the setup. The mode reads are the same value from one place. The options pages and the Tibber parse were compared with main's over generated inputs (Figures); no case differs, so the matrix has no differing cell.

## Head

`2395affaddb8cf5e0e42aa5e6b2df4327cdc23f1` is `10dcf31d` with #4909's `30cde02f` (one comment split) merged in by the repository's merge drivers, with no hand resolution.

`10dcf31df82ed17a4ead86e6dedf99a008b24141` is `697e51a7` with #4909's fix `ab8f1d38` merged in by the repository's merge drivers, with no hand resolution.

`697e51a798ed42e528e1cd40924c402d456ce6b3` is the merge5 head with nzone-schema's `dba91e16` merged in by the repository's merge drivers, with no hand resolution.

`a105b98f710ae1b668334268a5dfdd42686d2e19`

One merge on `65379a9f5dfe4ba7e7ef00e3d256c970414e343d`: #4908's `1a9285d3d9af805f185e58afab0afbb2e6dfa2af`, which merges before this change. One text conflict, in `tests/structure_budgets.json`, resolved by the ledger merge driver, which applied both sides' deltas; the merged tree measures exactly those values. `tests/closures.json` was merged as a set by the same driver. Every other line this change adds or removes is the same before and after the merge.

The head before, `65379a9f5dfe4ba7e7ef00e3d256c970414e343d`: three commits on the reviewed head `7830b821b851b1fdc1d0f02a52ff161388e2511c`:

- `e8c1e84abcb5dd7bb73fc7a2a66c9b796768006d` merges `c93e03691396e0f000bc952dcc8e27bdf169931a` (#4909, R12-EVAL-regret-installs), which holds #4845, #4880 and #4879 and stands on main `29be5a78490e575a46c17cc2798f3d868a6f12c8`, now the merge base. Those merge first; until they do, this diff against main carries their changes too. One text conflict, in `tests/structure_budgets.json`, resolved by the ledger merge driver, which applied both sides' deltas. Every line this change adds to or removes from `custom_components/` is the same before and after the merge.
- `a4eb3fe5acb71cf60b4cf2ea94befbf90c56fb9b`: on the merged tree `duplication_copies` read 4 against its record of 2, and the counter was wrong. A two-statement window must hold 30 syntax nodes. The digest reads `x: T = v` as `x = v`, but the size still counted the nodes of `T`, so two empty annotated starts (`a: dict[...] = {}`, `b: dict[...] = {}`) read as a copy where the plain spelling reads none. That joined `issued_forecasts._decode_cols` with `price_model._entries_by_day`, and `issued_forecasts.horizon_summary` with `settings_index.index`, which share no rule. The size now leaves the annotation out. `duplication_copies` reads 2 and no other row moves.
- that head records `inherited_excess_loc` 889 -> 882, the value the merged tree measures.

The head before, 7830b821b851b1fdc1d0f02a52ff161388e2511c:

A merge of main at 7fb57fa32cdc2803d5f64a077bd7abc2009dc0dd (the merge base at that head) into 6edaf15357f7c863468b2196e5d9d7990fa9e32b (the reviewed head), because the two conflicted in `tests/seam_map.json`. Each side had appended one entry at the end of that map, and both are kept: `coordinator.predicted_next_room_temp` (this branch) and `coordinator._capture_whatif` (main), each `core`. The file has no merge driver, so that hunk was resolved by hand; it is the only one. `tests/structure_budgets.json` was resolved by the ledger merge driver, which applied both sides' deltas (`max_class_loc` 7374, `module_excess_loc` 21440, each below main's), and the merged tree measures exactly those values. The pull request's own added and removed lines are the same before and after the merge in 20 of its 22 files. The other two are that map (the comma main's entry moves) and that budget file (the same deltas, -7 and -12, on main's new values).

The head before it, 6edaf15357f7c863468b2196e5d9d7990fa9e32b: a merge of main at 957fc661c1dac3969162e424fc1157738c600bd5 (the merge base at that head) into 84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2, because GitHub reported the pull request as conflicting. No hunk was resolved by hand. The one file with a real conflict, `tests/structure_budgets.json`, was resolved by the repository's ledger merge driver, which applied both sides' deltas (`max_class_loc` 7403, `module_excess_loc` 21457, each below main's); the merged tree measures exactly those values. In the five other files both sides changed, each side's added and removed lines are the same before and after the merge.

The head before that, 84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2: Repair round 2, on 8dfa1a74cbf504abb586ed1ff5d6b3becae65c4b (the reviewed head): commit 98ddf60ec422eb7100d02fcce94e377e9789df4d, then a merge of main at ed93672c04138000de371b57df5c5c09f228bab3, the merge base at that head. The commit changes `tests/structure.py` alone, and in it only the self-checks: no counter's code and no budget row moves. The merge was needed: main and this branch both lowered `max_class_loc` and `module_excess_loc` in `tests/structure_budgets.json`, and GitHub reported the pull request as conflicting. The repository's ledger merge driver applied both sides' deltas (7415 and 21492, each below main's), and the merged tree measures exactly those values. Figures marked with an earlier head were not re-taken; what they measure is unchanged since.

### What round 2 changes

The verdict at 8dfa1a74 named fifteen lines of the first repair that revert with the program green. Each has an arm now:

- a new check, `check_class_body_shapes`, reads a class constant from a later line after an annotated and an unpacked assignment, a method's decorator, defaults, parameter annotations (each of the five parameter kinds, plain and string) and return annotation (plain and string); one arm holds that a bare `_A: int` binds nothing;
- the nested-function check gains a dead arm for a lambda's parameter and for `global n`, and one for each member of `MARKING_DECORATORS`, written out by name so that dropping a member goes red;
- the same check gains a live arm for each other place an enclosing scope's names are passed down (lambda, comprehension, base, decorator, default, annotation, receiver).

One limit found while writing them, left as it is: a nested function named only inside a string annotation (`v: 'n'`) reads dead, which `live_census`'s docstring already states for names reached only by a string.

### What repair round 1 changed

The verdict at 3127a6bf named nine reverted predicates that left the program green, and four live shapes two new counters called dead.

- `live_census` supplies the budget rows, but the checks for `D7-k1-1`, `D7-k1-2` and `D7-k1-7` drove separate copies of its rules. Each now has a check that drives `live_census`. `partial`, both executor jobs, the unaliased `const` import and the bare annotation each have an arm nothing else satisfies.
- `dead_nested_functions`: a nested function is live when a nested class's body or method loads it, when any branch's definition of a loaded name is it, and when a decorator may register it. `MARKING_DECORATORS` names the decorators that keep no reference (`callback`, `wraps`, `lru_cache` and four more); any other counts as a use.
- `dead_class_constants` and `dead_methods`: a class body's own later lines are loads (`_B = _A + 1`, `q = property(_get)`). `@p.setter` on `p` is not a use of `p`, and a method does not see its class's names.
- Limits, stated in `live_census`'s docstring: a name reached only through a string (`locals()["n"]`) reads dead, and a decorated module-level function or method is live only through a load.

## Mutation proof

At `65379a9f5d`, the check `D7-k1-31` gains an arm: two functions whose only shared window is two empty starts, plain and annotated, make no clone. With the old size the program is red on that check alone (`FAIL  D7-k1-31: duplicate_clones treats AnnAssign identically to Assign`); with the new one 110 counting rules hold. The arm's plain half and the check's older annotated clone, which must still be found, are the null control.

Round 2, by hand, at 84c8c3bf4a (the merges into 6edaf15357 and 7830b821b8 leave `tests/structure.py` byte-identical): each edit is one text change to `tests/structure.py`, and `r12_counter_self_check()` (26 checks, 0 failed unmutated) is run on the result. The fifteen the verdict names:

| Mutant | Reverted | Check that goes red |
|---|---|---|
| N26 | an annotated class-body assignment binds its name | `D7-k3-4: a class body's annotations ...` |
| N23 | a method's decorator sees the class body | the same |
| N18, N19 | a parameter annotation, a return annotation sees the class body | the same |
| N24, N25 | the same two as strings | the same |
| N20 | a string annotation's name reaches `local` | the same |
| N16 | a bare `_A: int` binds nothing | the same |
| N21 | `global n` hides the enclosing def | `D7-k1-12` (live uses) |
| N31 | a lambda's parameter hides the enclosing def | `D7-k1-12` (live uses) |
| N10, D-asynccontextmanager, D-cache, D-contextmanager, D-singledispatch | that name's entry in `MARKING_DECORATORS` | `D7-k1-12` (live uses) |

All the reviewer's mutants on probe/pre-4858-8dfa1a74 (`ev/tools/mut.py`, `mut2.py`, `mut3.py`): 41, 22 and 10, all killed, N30 now by the self-check too. A further set drawn by rule, over `closure_names`, `body_names` and `walk`: every call that passes a scope down given an empty one, every parameter kind and default list dropped, and each decorator name replaced: 51 edits, 50 killed. The survivor stops `body_names` descending into a lambda; a lambda cannot hold a `def`, so no input separates the two.

Round 1, at c8e7ca94b2:

By hand: each edit reverts one predicate in `tests/structure.py`, and `r12_counter_self_check()` (25 checks, 0 failed unmutated) is run on the result. 53 edits, 53 killed: the fifteen in the second table, the reviewer's 26 (`ev/tools/mut.py` on `probe/rev-4858-54b1f563`), and twelve on the predicates this repair adds. The nine that survived at 3127a6bff3:

| Mutant | Reverted | 3127a6bff3 | This head: check that goes red |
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

The fifteen from the first handoff, re-run at 84c8c3bf4a:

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

- Round 2: the reviewed head's 25 checks stay green under the fifteen mutants (the verdict's `ev/survivors-full-structure.txt` and `ev/survivors-full-structure2.txt`); 84c8c3bf4a's 26 go red under each and are green unmutated. The class-body check pairs its live shapes with the same class and no load, where `_T` reads dead.

- Written before the fix and run on a704c9d6c8's counters, the 25 checks read two red: the live-uses check and the class-body check. The three `live_census` checks and the four extended ones are green there, because that head's predicates were right and only unpinned; the mutants above are their control.
- Each live shape is paired with its dead one in the same check: a nested function with no load, one that only calls itself, one hidden by a method's parameter, and one under `@callback` or `@functools.lru_cache(maxsize=1)` still read dead. An untyped `x.fetch()` is not name-kept where `x.get()` is; a function no `partial` or executor call receives gains no private reach.
- The first handoff's 20 self-checks run against main's counters: 20 fail. Some of these fail because main lacks the function they call, so the harness readings under Figures are the like-for-like comparison.
- Each census plants its dead definition inside a live one, so the other census's count does not move: with the constant planted `dead_nested_functions` reads 0, with the nested function planted `dead_class_constants` reads 4.
- An unrelated subscripted base (`SensorEntity, Generic["C"]`) leaves `self.coordinator` untyped; an unrelated class adds 0 to `inherited_excess_loc`; an unpaired or starred tuple store types nothing.
- Differential comparison of the two production functions reads identical against main; overwriting instead of reusing a page's bucket makes the same comparison differ.

## Figures

At this head, against origin/main `29be5a78490e575a46c17cc2798f3d868a6f12c8`, 2026-12-24, each exit 0:

- `python3 tests/structure.py`: 110 counting rules hold, every row at its budget, none above main's.
- `python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=24 void=1 failed=0`.
- `python3 tests/closure.py no-copies` and `python3 tests/env_drift.py --claims-only 29be5a78`; no claim file differs from main.
- The D5 and D6 unit count: D5 `s2` 4185 of 4500.
- `node tools/policy/field_coverage.mjs --only census` at `65379a9f5d`: exit 0, `read=11 ignored=0 declared_none=0 blind=0 dead=0 refused=0`; not repeated here.
- No other suite was run here after the merge; the rest is left to a cloud run and to CI.

At the earlier heads they name:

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

- main moved to 9f4fa043ef after the measurements below; `git merge-tree` of it and 7830b821b8 reports no conflict, so the head was not merged again.
- `python3 tests/structure.py` at 7830b821b8, the check that owns `tests/seam_map.json`: exit 0, 110 counting rules hold, every row at its budget. The merged map parses with no duplicate key.
- The scoped gate at 7830b821b8, against main 7fb57fa32c (`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main ./tests/run.sh`): `MODE: SCOPED -- 35 script(s) run, 9 scoped out.`, `37 TEST SCRIPT(S) PASSED; 8 SCOPED OUT AND NOT RUN`, exit 0. It holds `features.py` (6487 checks), `entities.py` (3293), `stress.py` (136 checks, the sweep at 62.77x against 68.54x), `harness_headers.py` (112) and the golden drift comparison (57 scenarios, no unclaimed drift).
- `node tools/policy/field_coverage.mjs --only census` at 7830b821b8: `read=11 ignored=0 declared_none=0 blind=0 dead=0 refused=0`, exit 0. `policy_lint.mjs` and `closure.py no-copies`: 0 errors, exit 0.
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD` at 7830b821b8, main at 7fb57fa32c: `Architecture score: dS +1.4150 IMPROVES` (`coordinator_private_reach` 7 -> 2), as at 6edaf15357.
- Scoped prepr at 7830b821b8: `PRE-PR: 7830b821b851b1fdc1d0f02a52ff161388e2511c 000000000000000000 rc=0 elapsed=141s`, code and closure steps skipped as its log says.
- The mutants and the finder's harnesses were not re-run at 7830b821b8: `git diff 84c8c3bf4a 7830b821b8 -- tests/structure.py` is empty.
- `python3 tests/structure.py` at 6edaf15357: exit 0, 110 counting rules hold, every row at its budget.
- The scripts round 2 reaches (`python3 tests/closure.py select --diff 8dfa1a74cb`: 10 scripts), at 98ddf60ec4: `features.py` (6488 checks), `entities.py` (3256), `arch_score.py` (280), `arch_score_head.py` (18), `class_ratchet.py`, `cycle_lane.py` (25), `doc_claims.py` (478), `harness_headers.py` (112), `stress.py` (133) and `structure.py` exit 0.
- `node tools/policy/field_coverage.mjs --only census` at 6edaf15357: `read=11 ignored=0 declared_none=0 blind=0 dead=0 refused=0`, exit 0.
- `node tools/policy/field_coverage.mjs --only census` at 98ddf60ec4: `read=11 blind=0 dead=0 refused=0`. `policy_lint.mjs` and `closure.py no-copies`: exit 0.
- The scoped gate at 6edaf15357, against main 957fc661c1 (`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main ./tests/run.sh`): `MODE: SCOPED -- 35 script(s) run, 9 scoped out.`, `37 TEST SCRIPT(S) PASSED; 8 SCOPED OUT AND NOT RUN`, exit 0. It holds `stress.py` (136 checks, the sweep at 65.14x against 68.54x), `harness_headers.py` (112 checks) and the golden drift comparison (57 scenarios, no unclaimed drift).
- The scoped gate at 84c8c3bf4a, against main ed93672c04 (`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main ./tests/run.sh`): `MODE: SCOPED -- 35 script(s) run, 9 scoped out.`, `37 TEST SCRIPT(S) PASSED; 8 SCOPED OUT AND NOT RUN`, exit 0. It holds `stress.py` (the sweep at 64.77x against 68.54x), `harness_headers.py` (112 checks) and the golden drift comparison.
- The 73 reviewer mutants and the 51 drawn by rule were re-run at 84c8c3bf4a, after the merge of ed93672c04: 73 killed, 50 of 51 killed. The planted-census and production mutants were not re-run.
- Scoped prepr at 6edaf15357: `PRE-PR: 6edaf15357f7c863468b2196e5d9d7990fa9e32b 000000000000000000 rc=0 elapsed=103s`, code and closure steps skipped as its log says; its merged-structure step passes on this head merged with main 0bd38e01a5.
- Scoped prepr at 84c8c3bf4a: `PRE-PR: 84c8c3bf4aebdaa667cdf263f461eb7d21d5e0a2 000000000000000000 rc=0 elapsed=119s`, code and closure steps skipped as its log says.
- The five `D7-k1` harnesses at 8dfa1a74, re-run by the review: every arm moves as in the branch column. Round 2 edits no line they read.
- `python3 tests/structure.py` at c8e7ca94b2: 109 counting rules hold, every row at its budget; at a704c9d6c8: 104, and the same value in every row.
- The reviewer's spelling probe (`$EXPORT/ev/tools/spell.py`, sha1 95ba5a03, exported from probe/rev-4858-54b1f563) at c8e7ca94b2: the four shapes the verdict names read live, `uncalled nested` still reads dead, and the other census arms are unchanged.
- Every script the repair's delta reaches (`python3 tests/closure.py select --diff a704c9d6c8`: 10 scripts), at c8e7ca94b2: `features.py` (6488 checks), `entities.py` (3256), `arch_score.py` (280), `arch_score_head.py`, `class_ratchet.py`, `cycle_lane.py`, `doc_claims.py`, `harness_headers.py` (112) and `structure.py` exit 0; `stress.py` is left to CI's gate. The rest of the branch's scope reads no file the repair changed.
- `node tools/policy/field_coverage.mjs --only census` at c8e7ca94b2: `read=11 blind=0 dead=0 refused=0`. `policy_lint.mjs`, `brief_lint.mjs` and `closure.py no-copies`: exit 0.
- `python3 tests/env_drift.py --all origin/main` at c8e7ca94b2, main at 3938f8d7d1: exit 0, no unclaimed drift over 57 scenarios.
- The five `D7-k1` harnesses in the table above, re-run at c8e7ca94b2: every arm's reading is the one in the branch column. `nsb_import_cycle.py` was not re-run; its mutants are in the 53.
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD` at 6edaf15357, main at 957fc661c1 (and `--diff 7aaeca63f4` at the earlier heads): `Architecture score: dS +1.4150 IMPROVES` (`coordinator_private_reach` 7 -> 2) with this branch's counters on both trees; `dS +0.0000 NULL` with main's counters, which read neither
- `python3 tests/ci_ratchet.py` graded over `tests/ci_budgets.json`: `archscore.coordinator_private_reach` reads 0 on main, 7 on this branch before `_live_mode` and 2 at the head, budget 2.
- Differential run of the two rewritten functions, main against the branch: 617 Tibber payloads (every pair of 9 totals and 5 starts, plus malformed rows) and 23 options pages with and without the after-save field, identical output. Two of the 46 page renders raise the same error in both trees, for want of a fuller stub.
- Seams of the class, by the harness list above: closed here for `tests/structure.py`; the scorer's halves are carried.

- The scorer's vector on the tree and on the tree with fixture 04p planted (4 files perturbed): identical.

Affected suites at the first handoff (d3c389fb88), scoped by `python3 tests/closure.py select` (35 scripts run, 9 scoped out):

- At that head: `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `cycle_lane.py`, `doc_claims.py`, `entities.py`, `features.py` (6488 checks), `harness_headers.py`, `structure.py`, and the golden drift comparison against the merge base: all exit 0.
- At 3c049b2df5, which the last two commits up to d3c389fb88 change only in `tests/structure.py`, its budget file and four ledger pins: the scoped scripts those files do not reach, 23 of them, all exit 0. `arch_score.py` was red there and is repaired by d3c389fb88.
- Not run here: `stress.py`, left to CI's gate; `golden.py`, which the drift comparison replaces.

- Field coverage at a2db9d6fc7: `node tools/policy/field_coverage.mjs`, exit 0, `read=64 ignored=29 declared_none=40 blind=0 dead=0 refused=0`; the same program at part 1 on its own: exit 0.
- What CI will read once part 1 is on main: part 1's copy of the program on the tree of a2db9d6fc7, `--only census`, exit 0 (`read=11 blind=0 dead=0 refused=0`).
- `python3 tests/closure.py select --diff f69199b5b8` over the field-coverage change names one script, `tests/entities.py`: exit 0, 3254 checks. `tests/structure.py`, `node tools/policy/policy_lint.mjs` and `python3 tests/closure.py no-copies`: exit 0.
- Scoped prepr at c8e7ca94b2: `PRE-PR: c8e7ca94b2ad92f91e57bb6202f3283b2ce9a43b 000000000000000000 rc=0 elapsed=143s`, code and closure steps skipped as its log says.
- Scoped prepr at the first handoff: `PRE-PR: a2db9d6fc73d2a106fbb920f61a8fdc054c78816 00000000000000000000 rc=0 elapsed=131s`, code and closure steps skipped as its log says.
- Scoped prepr receipt at d3c389fb88: `PRE-PR: d3c389fb881d16d847fec4b81c40e6d4901f87ac 000000000000000000 rc=0 elapsed=117s`

## Architecture score

- coord_footprint: this change does not move it. Until #4907 is on main, the diff against main shows its ten statements: they hand a failed cycle's writes back, report a failed or refused write to the tick and keep a release to an absent entity owed, beside the actuation that owns them. They are answered in #4907's own body, and once it is merged this rise is gone from this diff. Measured with the score's own counter at main `29be5a78`, at #4909's `c93e0369` and here: 2509, 2515 and 2515.

## Red checks

- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880, #4879 and regret-installs): `governance / wave-script`, `arch-score / arch-score`, `tests / closures`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`, and `gate` where one of them was red. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4845's `0437a8e4`, #4855's `3333c944` and `b1ba6677` and #4907's `8fefed0c` and `f57c2603`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- At #4908's own `a12036a4` and `1a9285d3`, which this head holds: `arch-score / arch-score` (its body lacked a line for `coord_footprint`), `tests / replay` (one cycle-cost bound, read there as runner noise) and `tests / mutation` (unpinned sites that `mutation-autofix` pins). Each is answered in #4908's own `## Red checks`; none is raised by this change.
- `tests / mutation`, until #4909 and #4908 are on main: this diff carries their 109 unpinned sites, listed under `## Unpinned sites`. None is a line of this change. Cheaper detector: `tools/pr/ci_predict.py`.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- The stand-in run at 6edaf15357 (`ciproxy/4858-6edaf153`) names two reds. Neither is this branch's:
  - `tests/golden.py`, red in its gate and green when run alone. That gate was run with no `GOLDEN_MODE`, and `tests/run.sh` then compares exactly against the recorded floats, where `tests/golden.py` alone compares against main on the same machine. With `GOLDEN_MODE=strict` on one machine, main 7fb57fa32c and 6edaf15357 both read `56 of 57 GOLDEN SCENARIOS CHANGED`, and the two outputs are identical. In drift mode 6edaf15357 reads no unclaimed drift over 57 scenarios.
  - `tests/features.py`, the check `_bootstrap drops the package directory so datetime is stdlib`. It does not reproduce here: main 7fb57fa32c passes all 6487 checks run on its own, and this head passes the script in the gate above. The check, `tests/harness.py` and `process_worker.py` are byte-identical to main's. The check goes red when `custom_components` is on `sys.path` twice: `tests/harness.py` inserts it once unguarded, and the check removes one copy. With `custom_components` also in the caller's `PYTHONPATH` the check's own block fails on main, on 6edaf15357 and on this head alike; without it, it passes on all three. Whether the stand-in's shell had that `PYTHONPATH` is not known here. Main's test is left as it is: outside this pull request.
- `governance / policy-docs` at 8dfa1a74cb: `refused=2`, the base's copy of the program refusing the two new census rows. The cause is the one below: part 1 (`befefe616a`) is not on main at ed93672c04, and nothing on this branch can turn it green.
- `tests / graders-head-copy` at 8dfa1a74cb: cancelled at its ten-minute limit (2026-12-23T15:51:37Z to 16:01:52Z), inside `field_coverage.mjs`, which ran from 15:54:00Z. No check in it failed. Its cost is carried to #4677 by the review; this repair does not change it.
- The `mutation-vacuous` block at 8dfa1a74cb. Cause: round 1 pinned the shapes the first verdict listed and not every line it rewrote, so lines added for the same reason went without an arm. Process state: its mutants were chosen by hand from the predicates its author had in mind. Here the mutants are drawn by rule from every line that passes a scope down (Mutation proof). No new standing check is built: CI's mutation lane reads `custom_components/` only, and widening it is outside this group.
- The stand-in run at 8dfa1a74cb (`ciproxy/4858-8dfa1a74`) names three reds. Its result says their causes were not captured, so which check failed in the two scripts is not known here. None reproduces at 98ddf60ec4, whose delta from that head is self-checks in `tests/structure.py`; the two scripts pass again in the gate at 84c8c3bf4a (Figures):
  - `tests/stress.py`: 133 checks passed, run with nothing beside it; the sweep reads 67.00x against its 68.54x budget. The margin is thin, as the f69199b5b8 entry below records for main too.
  - `tests/harness_headers.py`: 112 checks passed, run beside two other scripts. The review saw one CPU-cost check of an unrelated script go over its limit on a loaded machine (248.4 s against 240 s); whether the stand-in's red is that one is not shown.
  - `verdict-bus` (`bash tools/audit/seat/bus.sh --self-test`): 271 checks, 0 failed; the stand-in read 1 failed. This branch changes no file under `tools/audit/seat/`.
- `gate` at 3127a6bff3: red because `governance / policy-docs` was cancelled at its ten-minute limit, inside the field-coverage step (the verdict's reading). This repair does not shorten that step; `tests/structure.py`'s cost is carried to #4677 by the review.
- The `mutation-vacuous` block at 3127a6bff3. Cause: `live_census` was written as a second copy of rules other functions already held, and the checks stayed on the first copy. Process state: the first handoff mutated fifteen predicates chosen by hand and none of the copies in `live_census`, and CI's mutation lane reads `custom_components/` only, so nothing drew the rest. No new countermeasure is built here: the review's mutant list found them, and it is re-run above.
- `governance / policy-docs`, red at f69199b5b8. Cause: `dead_class_constants` and `dead_nested_functions` are new budget rows whose names say they count unreached definitions, and no census in `CENSUSES` planted one, so the field-coverage step ended `refused=2`. Both are registered now. The job does not read this branch's registration: its first step restores `tools/policy/*.mjs` from the base commit (its log at that head: `check source restored from c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`). The base's copy on this branch's tree still ends `refused=2`; `graders-head-copy` runs this branch's copy. The base's program also refuses a census whose row does not exist, so neither half could land first. Part 1 (`befefe616a`) lets a census wait for its row under a `pending` reason, as the program's `DECLARED` table already does, and registers the two; this branch drops the reason because the rows are here.
  Process state: the check existed and nothing ran it before the push. Scoped prepr (`PREPR_SKIP_CODE=1`) skips its field-coverage step, and `tools/pr/ci_predict.py` does not cover it: at c8e7ca94b2 it predicts no governance red although the base's copy refuses. Cheaper detector: `node tools/policy/field_coverage.mjs --only census`, whose registry pass refuses both rows before any planted run. Run with the base's copy of the program it predicts this job, and takes 0.2 s when the planted runs are left out. Standing cost of a new countermeasure: none is added; `tools/pr/prepr.sh` already runs the program when its code steps are not skipped.
- `tests/stress.py` was red in the stand-in run at f69199b5b8 (sweep 69.66x and 71.83x against a 68.54x budget), not in CI, which had not finished. Main and this head were run side by side on one machine, once each: both exit 0 with 133 checks passed, main c2f41ca8ac at 68.00x and this head at 68.29x. The red does not reproduce, and main alone stands 0.54x under the budget, so a machine's own ratio can cross it with or without this branch.

## Unpinned sites

None of these is a line of this change: they are the sites of #4909 and #4908, which this head holds, against main `29be5a78`, with their lines at this head. Each is answered in its own pull request's body and leaves this diff once that is merged.

- `custom_components/heatpump_optimizer/coordinator.py:1665 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1709 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6271 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6271 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7073 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:737 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:837 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:851 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:21 CONST` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:66 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:70 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:76 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:78 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:82 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:84 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:89 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:93 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:99 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:104 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:110 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:112 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:119 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:121 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:138 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:141 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:143 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:148 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:153 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:160 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:171 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:194 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:195 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:198 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:201 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:239 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:242 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:248 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:249 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:254 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:259 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:260 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:270 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:274 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:283 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:288 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:293 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:294 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:297 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:298 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:301 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:310 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:334 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:343 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:353 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:359 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:362 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:385 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:387 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:539 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:543 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 CLAMP_DROP*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:548 CLAMP_DROP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2235 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2244 GUARD_OFF` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 CLAMP_DROP*3` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:3695 GUARD_OFF` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2` (#4908's): pinned by mutation-autofix

This change adds none of its own.

Sites the diff against main adds, listed from the predictor at this head:

- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:658 CLAMP_DROP`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:658 RETURN_DEL`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2233 RETURN_DEL`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2242 GUARD_OFF`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2244 CLAMP_DROP*3`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2244 RETURN_DEL`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:3693 GUARD_OFF`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.

## Approval

Not given, and none is asked for here: this change edits no policy file. Its diff against main shows `dev/governance/dimensions/D15.md` only because #4909 (regret-installs) is not on main yet. That edit is #4909's own and waits for the owner's approving review there; it is gone from this diff once #4909 is merged.

## Forward-carry

n/a: the round-12 groups are not on the roster the carry audit reads yet, so no routed line resolves; both items are stated here. The scorer's half (`D7-k1-17` and the archscore halves of `D7-k1-9`, `D7-k1-11`, `D7-k1-27`, `D7-k1-28`, `D7-k1-31`) belongs to group R12-ARCHSCORE-COUNTERS. The seven round-12 register findings routed to this group (`D7-s1-01` to `D7-s1-06`, `D10-s3-02`) are neither built nor claimed: the register holds only their id, verdict and class, and no ref searched on origin holds their claim or harness, so none could be re-verified at main. They stay with R12-SEAM-structure-counters until that text is available.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
