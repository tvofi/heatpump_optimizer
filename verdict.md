Design review: revise 9d58d9276026851dea9563f9e109efd2391b5b10 architecture-unsound

Reviewed at design SHA 9d58d9276026851dea9563f9e109efd2391b5b10, judged against base 623503266d87204ac5c6c749badfdb2530b5b111. The note names 4a08b5f060, an ancestor of that base. The only commits between them are #4008's RCA and delivery record, and they change neither `tests/` nor `custom_components/`, so every figure in the note holds at the base.

Checked and sound:
- The rule (I/C/A, with bounds B1 and B2) is one rule per store, and the per-field verdicts are left to the fixer, as the brief asks.
- `LOADERS` (`tests/finite_boundary.py:520`) wires every store that has a cell-only entry.
- The positional claim holds. `_a6_whole_cost` (`tests/finite_boundary.py:2218-2233`) compares leaves by path. Only `_a6_lost` (`:2075-2092`) counts survivors.
- The comfort type leak holds. `ComfortLearner.from_dict` (`custom_components/heatpump_optimizer/comfort_learning.py:259-261`) keeps any dict row of `history` without validating it.
- The owning seam is right: each record's parser owns its rule, and `store.py` owns only the declaration text.
- The null control and the mutation proofs move under the perturbation the finding names.

Revise points:

1. `design.md` §3 "Part 0", the sentence "Part 0 therefore carries the comfort `history` validation fix, or it lands with Part 2; the fixer picks one". Both options put a loader fix in the same pull request as the grader change it depends on. The comfort fix's evidence (its five entries going stale, and `[1]` refused out of domain) exists only under Part 0's new grader. Role contract step 2 refuses a design that relies on a grader's new behaviour inside the pull request that changes that grader. The same sentence also contradicts "Part 0 (new, first, tests only)", because the fix edits production code in `comfort_learning.py`. Fix wanted: order the parts so that no part's evidence depends on a grader change in its own pull request. One order that works: the comfort `history` row validation lands first, in Part 2's seam, with its own direct failing test on today's code (a `history` row holding `[1]` or `"x"` does not survive, and the other rows are kept), and its entries are re-recorded at the cost the current grader measures. Part 0 then lands tests-only and deletes whatever entries its survivor count zeroes. Name the order in §7.

2. `design.md` §3 Part 0, "paired ... with the cell probe also running `_A6_WRONG` through its out-of-domain check". At the base, the out-of-domain refusal (`tests/finite_boundary.py:2272-2273`) runs only on `_a6_probes` outs, which are numeric or choice values. No store has ever been driven with `None`, `"x"` or `[1]` through that check. The designer's dump found the comfort leak only because `[1]` changes the leaf path. A wrong-typed `None` or `"x"` that survives at the same path is excluded from the cost by `k != tuple(path)`, so it is invisible to the measurement the note rests on. The note sizes Part 0 as the five comfort fields, but the refusal set this new check would produce at the base is unmeasured. It could cover any store, and so any part's loader. Fix wanted: the note's first step measures that set at the base, grouped by store, with its enumerator in `## Figures`. Then either Part 0's scope is stated from that measurement, with each leak routed to the part that owns its loader, or the check is scoped so that it refuses only what is measured.

Notes for the fixer (carried observations, not revise points):
- R11-OUTSIDE-DUTY-LEDGER-KEPT's design (`design/R11-OUTSIDE-DUTY-LEDGER-KEPT` `design.md:49`) adds `pump_duty` leaves (`log/#/start`, `tank_open`, `tank_close`, `dhw_min`, `seen_min`) to `DOMAINS["pump_duty"]`. Any of them that the sweep finds spent at Part 5's merge base falls under this group's rule, as #3907's `draw/approach/*` fields do. Carry: R11-SEAM-store-cells (item duty-ledger-leaves)
- For Part 0's survivor count over nested lists (`price_tiles/.../days/#/*`), the null control must include a loader that drops the bad row and duplicates a neighbour. The multiset match in `_a6_lost` already accepts that shape, and it must still count as a cost. Carry: R11-SEAM-store-cells (item survivor-dup-control)

No decisions routed. The added Part 0 sits inside the instrument the brief names, and the brief's ban on weakening the sweep is met by the paired mutation proofs, provided point 2 is answered by measurement.
