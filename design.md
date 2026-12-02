# Design: R11-SEAM-store-cells — what a load admits

Base `4a08b5f060f92ac203d9de0300dcf4c541545906` (= `origin/main` when read). Predecessor
R11-OUTSIDE-START-APPROACH (#3907) has no handoff head; read at its PR head `909299b612adf9f952d08214bdfc8059e2be335a`:
it adds accuracy `draw/approach/*` declarations to `custom_components/heatpump_optimizer/store.py`, all
cell-only but `config/#`. Every part re-measures at its own merge base after #3907 lands.

## 1. The measurement (the first step)

Instrument: `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`, line `RESULT domain_cell_spent`,
held against `_A6_CELL_SPENT` by `_a6_cell_refusals`. Grouped by store with the enumerator in Figures.
To see *which* leaves a bad cell costs, the designer wrapped `_a6_whole_cost` (scratch, not committed) to
dump, per probe, the leaves that changed. Two facts from that dump drive the design:

- **The cost is positional.** `_a6_whole_cost` compares leaves by path, so a loader that drops one bad list
  element and keeps the rest still "costs" every later element, which has shifted one place. `_a6_lost`
  already counts survivors for the cell probe; the whole-cost probe does not. Re-counted by survivors,
  `accuracy/draw/idle/#`, `dhw_draws:reservoirs/*/#` and `price_model:days_seen/#` cost nothing,
  `peaks/peaks/#` costs only its `peak_days` partner, `price_tiles/.../days/#/*` only its own row.
- **Five entries are not a neighbour cost at all.** `accuracy:comfort/history/#/{t,delta_c,indoor_temp,planned_setpoint,relative_price}`
  record the probe's own wrong-typed value surviving: `ComfortLearner.from_dict`
  (`custom_components/heatpump_optimizer/comfort_learning.py`) keeps any dict row of `history` unvalidated,
  so `[1]` comes back as `history/0/delta_c/0`, which the probe counts as "another leaf". A type leak,
  hidden because the cell probe's out-of-domain check runs only the domain's own probes, not `_A6_WRONG`.

## 2. The rule (one, applied per store)

A record is the smallest stored object a parser accepts or refuses as a unit (a row, a pair, a sub-object).
A bad field **invalidates its record** — the load is right to drop it, and the field gets `whole=` stating
that intent — only when its siblings cannot be read correctly without it:

- **I, identity**: it places or keys the record (`t`, `day`, `month`, `at`, a slot's start/end, an expiry,
  a written-at stamp, a configuration key). A row with no time cannot be aged, ordered or matched.
- **C, coupling**: a sibling's meaning is defined against it (value/count, sum/count, a line's kwh/sek, a
  defrost bucket's duty/duty_counts/duty_events, a grid cell's count/factor, one computation's outputs).
- **A, actuation**: the record is one command to an actuator; a subset is a command nobody gave.

Otherwise (an independent reading or setting no sibling refers to) **its loss costs only itself**: the
loader owes a fix (drop or default the field, keep the record). Two bounds hold for every store:

- **B1.** `whole=` never licenses cost outside the smallest record meeting I/C/A. A cost into a sibling
  record or sub-object is the loader's fix even when the field is that record's identity.
- **B2.** A cost the positional count shows and the survivor count does not is the instrument's, fixed in
  the instrument (Part 0), never by a `whole=` reason.

A `whole=` reason names I, C or A in the record's own terms (as `_ARMED` and `_DRAW_KEY` do), never the
mechanism or the cost ("is dropped whole", "empties the ring" restate it).

### What the rule says per store (starting verdicts; the fixer owns them and re-measures)

| store (part) | record and what the rule implies |
|---|---|
| ledger (1) | `fuse_advisor`: one computation, C → `whole=` once the fixer shows the next advisor run re-derives it. `score_day`: `day` is I, kwh/sek/spot_sum/spot_h C; `free_streak` (#908) is independent → loader keeps it when the day's book is unreadable. `month_reports/<m>`: totals are restated on load (`_RESTATED`), so a bad `total_*` costs itself; `compressor_starts` and `reasons_reconcile` independent → loader; line kwh/sek C within the line. `ledger/months/<m>`: a line's kwh/sek and a meta's sum/count are C within that line/meta; `_clean_month` (`custom_components/heatpump_optimizer/ledger.py`) dropping the month is B1 → loader. `price_tiles` day rows: I+C within the row after Part 0; `overrides` pair: fixer decides I or independent. |
| price_model (1) | `days_seen/#`: B2 only; Part 0 retires the entry. |
| accuracy (2) | `samples/#/t`, `lead_pending/#/#` (both trackers): I, cost is the row → `whole=`. `defrost` counts↔factors and duty triples: C per bucket (`custom_components/heatpump_optimizer/defrost.py`). `peaks`: peak↔peak_day C; `window_key` I, sum/samples and weight/wsum C pairs; `window_factor` independent → its cost into the window is a loader fix (`custom_components/heatpump_optimizer/tariff.py`). `comfort`: `configured_weight` C (the learned weight is relative to it); learned_weight/evidence/overrides C among themselves; `history` is a sibling record of observations → B1 loader fix; `history/#/*` is the type leak above. `draw/idle/#`: B2. |
| thermal_learning (3) | `capacity_envelope`, `freq_map`, `cop_baseline_measured` entries are [value, count] → C. `flow_bias` bias_k/samples → C (`custom_components/heatpump_optimizer/flow_lift.py`). `measured_cop` → I (`at`) + C. All `whole=`. |
| dhw_draws (3) | `reservoirs/*/#`: B2 only. |
| manual_plan (4) | A: a plan is one owner command, a partial plan a different one → `whole=` for slots and `expires_at`; `created_at` is independent and must not be costed by them if separable. |
| pump_duty (5) | `written/<slot>/#` is [value, stamp] → I+A → `whole=` (`custom_components/heatpump_optimizer/arbiter_record.py`). |
| dhw_legionella (5) | `last_attempt_peak` is the peak of `last_attempt` → C → `whole=`. |
| away (6) | `migrated_helpers`: falsy re-runs the helper migration over `active`/`return_time`. If that can overwrite an owner change made after migration, loader fix (treat an unreadable flag as migrated); else C with that reason. |
| debug (7) | `snapshots/#` row: `t` I, `cycle`/`data` C with it → `whole=` naming the row's identity. |

## 3. Shape

No interface changes. Per field, one of: a `Domain(..., whole=<I/C/A reason>)` in `store.DOMAINS`
(owned by `custom_components/heatpump_optimizer/store.py`), or a parser change in the module that owns the
record; then the entry leaves `_A6_CELL_SPENT`. Flow, unchanged in shape:

```
coordinator._async_load_<store> ─▶ store (admitted, version) ─▶ <owner>.from_dict / parser ─▶ install
                                                              (fix lands here: refuse field, keep record)
tests/finite_boundary.py domain arm ─▶ roundtrip(seed with one bad cell) ─▶ survivors lost ─▶ _A6_CELL_SPENT
```

**Owning seam.** Each record's parser owns its rule; `store.py` owns only the declaration text; the
coordinator loaders only call, except where the coordinator itself is the parser (`score_day`,
`month_reports`, `fuse_advisor` in the ledger loader, seam `grid`; `capacity_envelope`/`cop_baseline_measured`
in `_async_load_thermal_learning`, seam `learning`). Parts follow the brief, one PR per loader group; Part 2
edits `comfort_learning.py`, `tariff.py`, `defrost.py` beside `accuracy.py`, all called only by
`_async_load_accuracy` (seam `core`) — one owner per record, so no split concern.

**Part 0 (new, first, tests only).** `_a6_whole_cost` counts survivors for list indices, as `_a6_lost`
does, and excludes leaves under the probed path (the probe's own value) — paired, in the same PR, with
the cell probe also running `_A6_WRONG` through its out-of-domain check, so the comfort leak turns red
rather than vanishing. Part 0 therefore carries the comfort `history` validation fix, or it lands with
Part 2; the fixer picks one and the other waits. Entries the survivor count zeroes are deleted.

Invariants kept: `domain_refused`, `domain_unreached`, `domain_whole_unused` stay at zero; no budget in
`tests/structure_budgets.json` is raised; no stored document changes shape or version.

## 4. Alternatives

- **`whole=` on all 86.** Lost: it licenses real neighbour loss (`free_streak`, a month report lost to a
  bad `compressor_starts`, comfort history), which is the defect; and the reasons would restate cost.
- **Generic quarantine in `store.py`** (admit strips any bad cell, parsers untouched). Lost: `store.py`
  would need each record's I/C/A knowledge, which its parser owns — two owners of one rule — and it would
  install half-records for identity and coupled fields.
- **Leave the instrument positional.** Lost: a loader that keeps its neighbours stays "spent", so B2
  entries could only leave by a `whole=` reason the rule forbids.

## 5. Sibling sites

Enumerator: the sweep itself — every cell-only field with a measured cost is in `_A6_CELL_SPENT` or
refused. Out of scope: the existing `whole=` reasons that restate cost (`_CYCLE_ROW`, `room_history`'s,
`fault_log`'s): their cost is licensed and measured; the bar applies to reasons this group writes.

## 6. Evidence, by file

- Failing test first: delete the entry from `_A6_CELL_SPENT` → `tests/finite_boundary.py` refuses
  "costs N other leaves, declared cell-only"; plus a direct test per changed loader in the part's own test
  script: one bad cell, every neighbour of the record kept.
- Finder's harness at both ends: the `RESULT domain_cell_spent` line before and after.
- Null control: a field given `whole=` keeps its measured cost (the "every whole= declaration is used"
  check stays green, `domain_whole_unused` zero).
- Mutation proof: revert each loader's keep-neighbour branch → the sweep refuses. Part 0: plant a loader
  that drops a neighbour row → survivor count still costs; plant a pass-through of `[1]` → refused.
- Goldens: none move (loaders only); both claim files byte-identical.

## 7. Hot files, order, carries

`tests/finite_boundary.py` is touched by every part and by R11-OUTSIDE-DUTY-LEDGER-KEPT; `store.py` by
most parts, #3907, #3998 and that group — parts run serially on those two files, rebasing each time.
Order: after #3907 (after-edge). Part 0 first. Then parts 5–7 and the draws half of 3 (no `coordinator.py`)
while the coordinator slot is taken; part 5 waits for #3998 and #4006. Carry received: R11-INTAKE-R10-RESIDUE
item 8b287256 (from #3714). Carry owed: none.

## Notes for the fixer

- #3907 adds cell-only `draw/approach/*` fields to the accuracy store; any it makes spent at merge is
  this group's under the same rule. Carry: R11-SEAM-store-cells
- `_a6_whole_cost` returns the full leaf count when the roundtrip raises or returns `None`; Part 0 must
  keep that branch. Carry: R11-SEAM-store-cells
- `migrated_helpers` is read through `bool()`, so `"x"` reads as migrated and only `None`/falsy re-runs
  the migration; probe both. Carry: R11-SEAM-store-cells

## Figures

At base 4a08b5f, `RESULT domain_cell_spent=86`; by store (enumerator: `python3 -c "import re,collections;s=open('tests/finite_boundary.py').read();b=s[s.index('_A6_CELL_SPENT = {'):];b=b[:b.index(chr(10)+'}')];print(collections.Counter(re.findall(r'\"(\w+):',b)))"`):
ledger 36, accuracy 24, thermal_learning 13, manual_plan 4, debug 3, dhw_draws 2, away 1, dhw_legionella 1,
price_model 1, pump_duty 1.
