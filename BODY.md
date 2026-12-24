Close what the structure counters still missed after #4858: round-12 findings D7-s1-01, D7-s1-02, D7-s1-05, D7-s1-06 and D10-s3-02, and the carried dead-code rule (group R12-SEAM-structure-counters-F, ADR-R12-014). No budget is raised.

stacked on 663c82dd84f4ed1196b5969c27a4129339192082 (batch B), not on main; #4858 is in that base. The group was cut from 37ae88a3ab and moved four commits up the same batch before the handoff, because those commits cure a red this branch would have shown (Red checks). "Base" below is 37ae88a3ab, where the findings were re-measured. `tests/arch_score.py` and the files under `tools/audit/archscore/` are code-owned.

| Finding | At the base | Here |
|---|---|---|
| D7-s1-01, cycles | #4858 cured the absolute and the literal `import_module` form; a rebound or home-made `TYPE_CHECKING`, `__import__` and a name built on `__package__` were missed, an aliased flag was a false cycle | every one of these read right |
| D7-s1-01, 13 scored and 7 watch-only metrics absent | closed with the number: 0 of the 24 are absent from both ratchets. `tests/structure_budgets.json` holds 4 of the 17 scored ones, `tests/ci_budgets.json` all 17 and the 7 watch-only | no change |
| D7-s1-02 | 22 coordinator parameters the scorer sees and the ratchet misses (25 in the finding) | 2, both explained below |
| D7-s1-05 | 16 of 19 spellings of a private read and 10 of 12 ways of packing twelve parameters missed | 0 and 0; the nulls add nothing |
| D7-s1-06 | 6 copies for the pair whose true count is 2 | 2, and 2 by position as before |
| D10-s3-02 | 7 parameters named as an entry typed `Any` in its three modules, 57 in the package (49 of them config entries); the census of doc_claims.py read 0 | 0, and the census refuses the next one |
| Carry | a symbol used only through an import inside a function read dead | live |
| D7-s1-03, D7-s1-04 | not built here, see Forward-carry | |

**The role engine** (`CoordinatorRoles`). It followed names; it now follows what a value holds: the coordinator, a collection of it, a mapping onto it, or a tuple by place. So it reads a helper's return annotation or `return` statements, takes the coordinator out of a loop, a comprehension or an unpacking, and resolves a call on a typed receiver, on a lazily imported module and through a local bound to functions. An annotation that only mentions the class (`Callable[[C], None]`) is no longer read as the coordinator.

The 2 left: `CoordinatorContext.publish_config(self)`, where the scorer takes the context for the coordinator, and `pump_arbiter.diagnostics_view`, reached through a table of functions. The class docstring states that limit.

**A design choice for the reviewer: one new row, `coordinator_module_reach`, at 12.** The engine now sees `CoordinatorContext` publish onto the coordinator (2 writes, weighted 3 each) and `CoordinatorDiagnostics` read it into a view (6 reads). Both sit in `coordinator.py` on purpose (#1739). Folded into `coordinator_private_reach` that would raise 0 to 12. The row keeps their growth priced, as #4858 did with `inherited_excess_loc`. If tvofi reads this as a raise in substance, the alternative is the folded form.

**Paid, not raised.** `async_adopt_heat_loss_refit` is now seen as a helper of the coordinator, 35 lines more in `class_excess_loc`. Two docstrings in `coordinator.py` lose their history and keep their rules (36 lines). `debugger.cycle_row` was seen reading the whole private price list through a property; the property is now `price_rows`, the count it needed.

**The entry census** asked whether a function reads an entry attribute, so one that only hands the entry on was invisible. It now refuses `Any` on any parameter named as an entry. 49 are `HeatPumpOptimizerConfigEntry`; the 8 that hold something else say what. Annotations only: no behaviour changes on any setup, so the combination matrix has no differing cell.

**The scorer's counters** (D7-s1-05, D7-s1-06) are fixed because the group's brief asks for these findings; weights and stored calibration are untouched, and today's tree reads the same in all three. They merge without a text conflict into 9607b6d720 (#4862 and the recalibration stacked on it).

## Head

cdd6d942302d389b0759e5b5b1d80f1ebfe02f78

Measured 2026-12-24T22:44:09Z; base 663c82dd84f4ed1196b5969c27a4129339192082.

## Mutation proof

- `tests/structure.py`, by hand: 63 single edits, each reverting one rule of the new code, run on the script's own counting rules. 63 turn a rule red, the unedited file none. Earlier passes left 12 alive; added cases kill 11 and the last was a line that did nothing, now deleted.
- `tools/audit/seat/mutant_run.py --diff 663c82dd...HEAD` over the three metric files, killed by the three new checks of `tests/arch_score.py`: 1 survivor, `layering.py:284 CONST_SWAP` (`e = read[1]`). Equivalent: the expression inside the read is a node of the same walk and is counted on its own visit.
- Annotations: each of the 148 entry parameters of the package set to `Any` alone; the census refuses 148.
- `price_rows`: `tests/debug_collect.py` drives the property with 3 rows, none and `None`.

## Null control

- The three new checks of `tests/arch_score.py`, run in a worktree of the base: the three finding checks fail, their three null checks pass.
- An import under typing's own flag, an alias of it, or the `else` of its negation closes no cycle; `d["_x"]`, `vars()["_x"]` and a computed name are no private read; `for c in <list of (id, coordinator)>` makes `c` a pair, not the coordinator.
- `tests/typing_ruler.py --mypy` with the seven new `if TYPE_CHECKING:` guards turned off: green, as their triage entries say.

## Figures

- `python3 -I dev/audit/harnesses/r12_structure_counters_f.py <tree>`, base then head: missed coordinator parameters 22, 2 (of 455 the scorer sees); untyped entry parameters 57, 0; the four new cycle forms 0, 1 each; the aliased-flag null 1, 0; the carried symbol reads dead True, False.
- The finder's own harnesses are on no ref this seat could find, so this one is written from the finding texts and lands here. It reads what they describe, and D7-s1-04's 11 fields and D7-s1-06's 6 match the texts exactly.
- Cost of the engine on today's tree, CPU seconds, base then head: roles 3.4, 2.2; reach and writers 1.2, 1.3. A unit is read again only when something it reads has changed. The version before that change took 9.2 and 4.4; both give the same roles, slots, sites and writers on four trees, the calibration's pinned one among them.
- `python3 tests/structure.py`: `class_excess_loc` 16040 to 16037, `max_class_loc` 7212 to 7174, `module_excess_loc` 21160 to 21122, `name_kept_members` 35 to 34, `coordinator_module_reach` new at 12, `inherited_excess_loc` 811 to 810 (a line the batch had already saved and not recorded), every other row as it was.
- `python3 tools/audit/archscore/vector.py .`, base then head: `coord_footprint` 2499, 2500; `coordinator_private_reach` 6, 2, which the batch cured and not this diff; every other metric equal.
- Scoped suite: the scripts `python3 tests/closure.py select` names, but `tests/stress.py`, which is left to CI. `tests/finite_boundary.py`, `tests/debug_collect.py`, `tests/structure.py`, `tests/typing_ruler.py --mypy` and `tests/arch_score.py --stored` (94 checks): exit 0 at 364eb4d5a6; `tests/structure.py` again at the head and on a git-less copy of the head merged with main: exit 0. The head adds one number to `tests/structure_budgets.json` over 364eb4d5a6. `tests/arch_score.py` in full: 286 checks passed, no recorded verdict moved, run before `CoordinatorRoles` was made cheaper. The rest ran on e3454034a6 or, for `backtest`, `optimality`, `boost_drift_replay`, `cycle_lane` and `edge`, on this branch before it moved up the batch: all exit 0. No production file of this diff has changed since; `tests/structure.py` changed by that rewrite, whose output is identical (the cost line above), and `tests/finite_boundary.py` by one stand-in field, its only red.

- `node tools/policy/field_coverage.mjs --only census`: `read=11 blind=0 dead=0 refused=0`, exit 0.
- Scoped `tools/pr/prepr.sh` at 364eb4d5a6: rc 0, its code and closure steps skipped as its log says.

## Unpinned sites

The seven `if TYPE_CHECKING:` guards this diff adds (`circulation.py:30`, `early_cutoff.py:89`, `fault_hold.py:42`, `heat_curve.py:70`, `number_restore.py:26`, `pump_signals.py:103`, `supply_hold.py:86`, all `GUARD_OFF`) are triaged as equivalent under `tests/mutation_ledger/survivor_triage/`: the flag is False whenever the module runs.

`custom_components/heatpump_optimizer/climate.py:175 GUARD_OFF` comes from the batch this stacks on (139858e66b), not from this diff: pinned by `mutation-autofix`.

## Red checks

`mutation`: predicted red until `mutation-autofix` pins `climate.py:175`, a site of the batch this stacks on. No cheaper detector is needed: `tools/pr/ci_predict.py` names it before the push.

`archscore.coordinator_private_reach` read 6 at 37ae88a3ab against the 2 `tests/ci_budgets.json` allows; the batch's 139858e66b cured it, and the reading here is 2.

- The body lint did not read the red history in this box.
- `tests / mutation` at 364eb4d5a62c: red by construction on the 1 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- D7-s1-03 (hidden hub writes), `tools/audit/archscore/metrics/hub_solve_writes.py`: #4862 rewrites that engine. Of 13 constructed writes the base misses 10 and 9607b6d720 misses 3: a bound method (`put = cfg.update; put(x=1)`), `object.__setattr__(cfg, "x", 1)` and `vars(cfg)["x"] = 1`. Building it on this base would write #4862 twice. For #4862, whose issue #4678 this is; the carry audit reads the round-11 roster, which does not hold it. Carry: dismissed: owned by #4862 on the round-12 roster
- D7-s1-04 (loose payload containers), `tools/audit/archscore/metrics/untyped_payload_keys.py`: the keys half is cured on 9607b6d720. The container half is open there too: 11 fields of `payload.py`. Three of them are open on purpose (`payload.py`'s module text, `dict[str, object]`), so counting containers takes `untyped_payload_keys` from 0 to at least 3. That needs tvofi's ruling: whether `dict[str, object]` counts, or only `Any`. For #4862 (issue #4679), after the ruling. Carry: dismissed: waits on a ruling and is owned by #4862 on the round-12 roster

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
