R11-SEAM-store-cells, part 0 of the approved design (`design/R11-SEAM-store-cells` at e6977c1f00, `Design review: approve` at a8486c7799): the sweep's order-free marker. `tests/finite_boundary.py` and `custom_components/heatpump_optimizer/store.py` only; no loader is edited, so no entry of `_A6_CELL_SPENT` moves in this part (the brief's figure, `RESULT domain_cell_spent`, stays at the base's value). Parts 1-7 write the markers and `whole=` reasons; this part gives them a marker the sweep admits by declaration and measures by multiset.

- `store.Domain` gains `order_free`: the consumer that reads a flat list as a multiset; a list its loader pairs by index with a sibling names it as zipped with that sibling in backticks.
- `_a6_order_free_refusals` admits the marker by declaration over `store.DOMAINS`, never by a seed's shape: (a) a flat terminal list, one `#` and that the last segment (a `#/#` grid and a fixed-index `/0` row fail it); (b) no `whole=`; (c) every other flat cell-only list of its record is marked too, or is a marked list's zipped partner (two index-aligned lists of one record are positional: the design-review note promises-positional); (d) a named partner is a flat list of the same record, and its own marker, if any, names this list back.
- `_a6_whole_cost` compares a marked list (or its zipped pair, as index-zipped rows) as a multiset: a moved survivor costs nothing, a missing one costs one, a surplus copy of a survivor costs one (the design-review note survivor-dup-control), and one surplus element equal to no survivor is the probed cell's own repair. Every other leaf is compared by path, as before.
- `_a6_order_free_arm` drives one planted control per admission clause and per comparison rule, and prints the admission's verdict on every flat cell-only list with the marker planted on it alone (`ORDER_FREE_ALONE`).

Alternatives: a second `Domain` field for the partner (lost: one reason field carries both the consumer and the partner, as the design names it, and clause (d) refuses a partner that does not resolve); clause (c) as a test of the seed's list lengths (lost: the design admits by declaration, and a seed with unequal lengths would admit the promise lists); a dedicated clause on a step-indexed record (`start`/`step_minutes` siblings; lost: it names one record's field names, where (c) refuses every index-aligned sibling pair the declarations hold).

Carry 0 (the 86 cell-only entries of `_A6_CELL_SPENT`, from #3714 item 8b287256): open, part 0 of the design's seven. This part builds the sweep the later parts' markers need and moves no entry; parts 1-7 of this group delete or give `whole=` to each entry, re-measured at their own merge bases with `RESULT domain_cell_spent`.

## Head

a4b933e87c8b92331670d22a941d3abb2da1dd35, measured on merge base 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 (origin/main 6aee1e5b92 at 2026-12-02T13:40Z).

## Mutation proof

Ten mutants, each a single replacement in `tests/finite_boundary.py` applied to a `git archive` copy of the head, then `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (three at a time, each run's `FAIL` lines kept); every one exits 1. `tools/audit/seat/mutant_run.py --spec <the same spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'` at step head 08941a5eb9 printed `SURVIVED NULL` and `KILLED` for all ten, `clause-d-sibling` then by a `KeyError`; clause (d) now reads its partner once, so that mutant reads as the admission check at the head.

| mutant | replaced | by | FAIL |
|---|---|---|---|
| clause-a | `if parts.count("#") != 1 or parts[-1] != "#" or len(parts) < 2:` | `if False:` | the order-free admission refuses each planted marker by its own clause, and admits the rings the rule calls order-free (R11-SEAM-store-cells part 0, its controls) |
| clause-b | `if d.whole:` | `if False:` | the order-free admission refuses each planted marker by its own clause, and admits the rings the rule calls order-free (R11-SEAM-store-cells part 0, its controls) |
| clause-c | `if n not in paired and not v.whole and not v.order_free]` | `if False]` | the order-free admission refuses each planted marker by its own clause, and admits the rings the rule calls order-free (R11-SEAM-store-cells part 0, its controls) |
| clause-d-sibling | `if partner is not None and mate is None:` | `if False:` | the order-free admission refuses each planted marker by its own clause, and admits the rings the rule calls order-free (R11-SEAM-store-cells part 0, its controls) |
| clause-d-back | `elif mate is not None and mate.order_free and _a6_partner(mate) != name:` | `elif False:` | the order-free admission refuses each planted marker by its own clause, and admits the rings the rule calls order-free (R11-SEAM-store-cells part 0, its controls) |
| zipped-tuple | `return (tuple(path[:-1]),) + ((tuple(path[:-2]) + (partner,),) if partner else ())` | `return (tuple(path[:-1]),)` | a zipped order-free pair costs nothing for a moved (peak, label) row, and costs a loader that drops peak i with label j; ... |
| multiplicity | `copies = sum(n for r, n in extra.items() if r in kept)` | `copies = 0` | an order-free ring costs nothing for a moved survivor, and still costs a loader that drops it whole ... |
| repair-allowance | `max(0, fresh - 1)` | `fresh` | an order-free ring costs nothing for a moved survivor, and still costs a loader that drops it whole ... |
| missing-count | `return sum((kept - have).values()) + copies` | `return copies` | an order-free ring costs nothing for a moved survivor, and still costs a loader that drops it whole ...; a zipped order-free pair costs nothing for a moved (peak, label) row, and costs a loader that drops peak i with label j; ... |
| multiset-exclusion | `if k != tuple(path) and not any(k[:len(p)] == p for p in lists)` | `if k != tuple(path)` | an order-free ring costs nothing for a moved survivor, and still costs a loader that drops it whole ...; a zipped order-free pair costs nothing for a moved (peak, label) row, and costs a loader that drops peak i with label j; ... |

Failing test first: step head 08941a5eb9's `tests/finite_boundary.py` against the base's `store.py` (no `order_free` field) exits 1 with `AttributeError: 'Domain' object has no attribute 'order_free'` in `_a6_order_free_lists`, before any check of the arm prints.

The diff adds no `.py` line outside `tests/` and `dev/` but the `order_free: str = ""` field and its docstring in `store.py`: deleting the field is the failing-test-first run above.

## Null control

- The healthy rich seed still round-trips unchanged through every loader and saver (the existing check "the healthy rich seed round-trips unchanged ... (null control)", ok at the head).
- No marker exists in `store.DOMAINS` at the head: `RESULT domain_order_free_refused=0` and every `RESULT domain_*` line of the base reads the same at the head (below), so the arm moved no existing figure.
- Per comparison rule, the control that would have read otherwise had the rule been false: the ring unmarked costs 2 (the base's `dhw_draws:reservoirs/evening/#` entry), marked it costs 0; the peaks with no partner named cost 2 (labels compared by path), with the partner 0, and through a loader that drops peak i with label j, 1.

## Figures

All from `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (`tests/finite_boundary.py` Arm 6), at the merge base and at the head:

- `RESULT domain_cell_spent`: 86 at the base, 86 at the head (no loader edited; part 0 owns no entry). `RESULT domain_cell_fields` 208 and 208; `RESULT domain_whole_fields` 78 and 78; `RESULT domain_whole_unused` 0 and 0; `RESULT domain_cell_refused` 0 and 0; `RESULT domain_refused` 0 and 0.
- `RESULT domain_order_free_refused=0` (head only: the instrument is new).
- `ORDER_FREE_COST` lines (head): ring 0; ring dropped whole 2 (= the evening reservoir's 3 elements less the probed one); ring with a copy 1; ring with a repair 0; ring unmarked 2; peaks 0; peaks mispaired 1; peaks unzipped 2.
- `RESULT domain_order_free_flat=15`: the rule is every declaration in `store.DOMAINS` that is not an alias, carries no `whole=`, ends `/#` and holds one `#`. Each, the marker planted on it alone (`ORDER_FREE_ALONE`): refused by (c) — `accuracy/promises/*/room/#`, `accuracy/promises/*/cost/#` (index-aligned per step), `peaks/peaks/#`, `peaks/peak_days/#`, `peaks/closed_peaks/#` (alone: each needs its siblings marked or zipped), `days_seen/#`, `quarter_days_seen/#` (alone: each needs the other marked); admitted — `accuracy/draw/idle/#`, `reservoirs/*/#`, `disinfection_owned/#`, `month_reports/*/basis/#`, `immersion_events/#`, `vent_cusum/evidence/#`, `cop_health_cusum/evidence/#`, `cop_health_cusum_measured/evidence/#`. The admitted ones the design-review note asked to be checked (`*/evidence/#`, `immersion_events/#`, `month_reports/*/basis/#`, `disinfection_owned/#`) have no other flat list in their record, so none is index-aligned with a sibling; admission decides shape only, and a part that writes a marker on any of them owes a reason naming its multiset consumer (none is in `_A6_CELL_SPENT`, so no part of this group marks them).
- Admission controls (all eight refused by their own clause; the five marked rings admitted together), in the check "the order-free admission refuses each planted marker by its own clause ...".
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff 6aee1e5b9277ca4291223fa50a1e3fd9221d8072`: `Architecture score: dS +0.0000 NULL`.
- Scoped gate, `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=6aee1e5b92 ./tests/run.sh`: `MODE: SCOPED -- 26 script(s) run, 11 scoped out.` at step head c4ff326f36: 25 green, `tests/doc_claims.py` red on the comment ratchet (four new sentences over 40 words); a4b933e87c rewrote them, and at the head `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` prints `ALL 449 checks PASSED`, `tests/finite_boundary.py` `ALL 127 FINITE BOUNDARY CHECKS PASSED`, `tests/structure.py` `STRUCTURE RATCHET PASSED` (the delta is docstrings and comments only).

## Red checks

none

## Forward-carry

- Parts 1 and 2 write markers this admission constrains: `days_seen/#` is admitted only with `quarter_days_seen/#` marked too; `peaks/peaks/#` only zipped with `peak_days` and with `peaks/closed_peaks/#` marked. Control: the `ORDER_FREE_ALONE` lines of `tests/finite_boundary.py`, re-run at the part's merge base. The destination is this group's own later parts, and the tree enforces it: a lone marker on any of those lists fails the check "every order_free marker store.DOMAINS declares is admitted". Carry: dismissed: enforced in the tree by the admission check
- duty-ledger-leaves (design-review note): the `pump_duty` leaves R11-OUTSIDE-DUTY-LEDGER-KEPT's design adds are swept by `_A6_CELL_SPENT`'s cell check at that group's merge base; any it finds spent is sorted by this group's rule (design.md section 2: a pair takes `whole=`, a container is never the record). Part 0 edits no `pump_duty` declaration, so nothing here measures them yet. Carry: R11-OUTSIDE-DUTY-LEDGER-KEPT
- survivor-dup-control and promises-positional (design-review notes) are closed in this diff: the "ring with a copy" control and clause (c) with its `accuracy/promises/*/room/#` control. Carry: dismissed: closed in this pull request

## Friction

- carry_audit.GROUP_TOK: contradiction: `tools/audit/carry_audit.py` reads a destination token only as `[A-Z][A-Z0-9]*(-[A-Z0-9]+)+`, so `Carry: R11-SEAM-store-cells` (the form design.md and its verdict use) routes nothing; 44 groups of the round-11 roster at `handoff/audit-r11-roster` have a lowercase letter in their name, `jq` over `wave-r11-groups.json`. Carry: R11-CARRY-PREDICT
