Make `tests/structure.py`'s counters see every spelling their docstrings claim (group R12-SEAM-structure-counters, ADR-R12-014), with no budget raised.

A counter that sees more reads more. Against main every existing row of `tests/structure_budgets.json` is equal or lower; three rows are new, recorded at what the tree holds (`dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 889).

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

d3c389fb881d16d847fec4b81c40e6d4901f87ac

Merge base with main: 7aaeca63f4714c93fc586e68efb0b3bde8ec762a.

## Mutation proof

By hand: each edit below reverts one predicate, and `r12_counter_self_check()` in `tests/structure.py` (20 checks, 0 failed unmutated) is run on the result. Each turns exactly one check red.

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

Production, on the lines rewritten here:

- `prices_from_tibber_payload`: dropping the `isinstance` filter raises `AttributeError` in the Tibber block of `tests/features.py`; dropping the `total` filter reds "every Tibber total the parse returns is a finite float; the rest drop"; dropping the `start` filter reds "#2233/#2236: a Tibber body with no usable row is a failure reason".
- The live mode, on a prefix of `tests/entities.py` up to the away switch (1153 checks, 0 failed unmutated): reading the payload's copy reds 2 checks, among them "hvac_action follows the live mode, not the stale payload's"; returning nothing from `_live_mode` reds 10 or more; deleting the return in `is_on` reds 3; disabling the guard in `async_turn_on` reds 2; disabling the off guard in `hvac_action` reds 1. The four sites are pinned under `killed_by`.
- `_page_schema`: reverting the bucket write (`mutant_run.py --probe`, `LINE_REVERT`) is killed by `tests/config_flow_steps.py`. The probe labels it `VACUOUS rule A` because this diff does not change that script; the kill is an existing test's.

Six `killed_by` entries named lines this diff deleted or rewrote and are removed; four replace them. The ledger's completeness check reports 0 problems.

## Null control

- The head's 20 self-checks run against main's counters: 20 fail. Some of these fail because main lacks the function they call, so the harness readings under Figures are the like-for-like comparison.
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

- `python3 tests/structure.py`: 104 counting rules hold; every row at its budget.
- `python3 tools/audit/archscore/score.py --diff 7aaeca63f4 HEAD`: `Architecture score: dS +1.4150 IMPROVES` (`coordinator_private_reach` 7 -> 2) with this branch's counters on both trees; `dS +0.0000 NULL` with main's counters, which read neither
- `python3 tests/ci_ratchet.py` graded over `tests/ci_budgets.json`: `archscore.coordinator_private_reach` reads 0 on main, 7 on this branch before `_live_mode` and 2 at the head, budget 2.
- Differential run of the two rewritten functions, main against the branch: 617 Tibber payloads (every pair of 9 totals and 5 starts, plus malformed rows) and 23 options pages with and without the after-save field, identical output. Two of the 46 page renders raise the same error in both trees, for want of a fuller stub.
- Seams of the class, by the harness list above: closed here for `tests/structure.py`; the scorer's halves are carried.

- The scorer's vector on the tree and on the tree with fixture 04p planted (4 files perturbed): identical.

Affected suites at the head, scoped by `python3 tests/closure.py select` (35 scripts run, 9 scoped out):

- At the head: `arch_score.py`, `arch_score_head.py`, `class_ratchet.py`, `cycle_lane.py`, `doc_claims.py`, `entities.py`, `features.py` (6488 checks), `harness_headers.py`, `structure.py`, and the golden drift comparison against the merge base: all exit 0.
- At 3c049b2df5, which the head's last two commits change only in `tests/structure.py`, its budget file and four ledger pins: the scoped scripts those files do not reach, 23 of them, all exit 0. `arch_score.py` was red there and is repaired by the head commit.
- Not run here: `stress.py`, left to CI's gate; `golden.py`, which the drift comparison replaces.

- Scoped prepr receipt: `PRE-PR: d3c389fb881d16d847fec4b81c40e6d4901f87ac 000000000000000000 rc=0 elapsed=117s`

## Red checks

none

## Forward-carry

n/a: the round-12 groups are not on the roster the carry audit reads yet, so no routed line resolves; both items are stated here. The scorer's half (`D7-k1-17` and the archscore halves of `D7-k1-9`, `D7-k1-11`, `D7-k1-27`, `D7-k1-28`, `D7-k1-31`) belongs to group R12-ARCHSCORE-COUNTERS. The seven round-12 register findings routed to this group (`D7-s1-01` to `D7-s1-06`, `D10-s3-02`) are neither built nor claimed: the register holds only their id, verdict and class, and no ref searched on origin holds their claim or harness, so none could be re-verified at main. They stay with R12-SEAM-structure-counters until that text is available.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
