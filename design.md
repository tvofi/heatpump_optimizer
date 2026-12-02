# R11-SEAM-store-cells — design note (architect note, extended)

Base: `4a08b5f060f92ac203d9de0300dcf4c541545906` (origin/main at dispatch). Predecessor R11-OUTSIDE-START-APPROACH, pull request 3907, open at head `909299b612adf9f952d08214bdfc8059e2be335a`: it adds the accuracy store's `draw/approach` declarations (`config/#` with a `whole=`) and touches no loader this note relies on; re-measure after it merges. Owning seam: persisted store (roster `seam`). Finding: carry 0 of the brief (#3714 item 8b287256), harness `tests/finite_boundary.py` (domain arm).

## 1. The measurement

Enumerator: `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (line `RESULT domain_cell_spent`; `RESULT domain_cell_refused` reads zero, so `_A6_CELL_SPENT` matches the base exactly). Per store, from the table: `python3 -c "import re,collections;s=open('tests/finite_boundary.py').read();b=s[s.index('_A6_CELL_SPENT = {'):];b=b[:b.index('}')];print(collections.Counter(re.findall(r'\"(\w+):',b)))"`. Figures at base in `## Figures`.

How the sweep prices a cell (`_a6_whole_cost`): the count of the store's other leaf paths whose value differs after one bad value round-trips through the real loader and saver. Two consequences the rule must respect:
- a **record dropped whole** costs its own sibling leaves (a pair costs 1, a reading of three costs 2);
- an **item dropped from a sequence** costs every successor whose index shifted, though no value was lost. Measured at base: `reservoirs/evening` seeded with three items costs 2, `reservoirs/morning` and `days_seen` with two cost 1 (`tests/finite_boundary.py` seeds, `_a6_sampled` probes first and last cells).

## 2. The rule (one statement, applied per store)

**A record is the unit one update path writes from one observation or one submission, bound by an invariant between its fields.** A bad cell may cost its record; it may never cost a sibling record.

- **Invalidates its record → `whole=`**, when the field is (a) one half of a value and the count or weight it was accumulated with, (b) a reading and the instant or context it was taken in, (c) the key a record was learned under (precedent: `draw/config/#`, `_DRAW_KEY` in `custom_components/heatpump_optimizer/store.py`), or (d) one cell of a single submission or evaluation (a manual plan, a fuse advice, a closed month's receipt whose totals reconcile its lines). The `whole=` text names that invariant, never the cost. Its measured cost must be at most the record's own other leaves (plus successor shift where the record sits in a sequence).
- **Costs only itself → the loader owes the fix**, when the cost reaches a sibling record: an independent line, day, override key, log row, cross-day counter or migration marker dropped or rewritten with the bad cell's record. The fix narrows the loader's drop to the record; any remaining cost then falls under the bullet above.
- **Sequence close-up**: an independent item dropped alone from an order-free collection (sample reservoir, day set, peak list) is the record-level drop. Its residual cost is index shift; it takes a `whole=` naming the collection as order-free ("a bad sample leaves the reservoir; the rest close up"). Where order carries meaning (time-ordered rows) the same reason names the order key.

Per store, the rule's reading (verdicts per field are the fixer's, from a printed before/after diff of the round-trip):

| store (part) | record | expected loader-owed cases at base |
|---|---|---|
| ledger (1) | a month line's `kwh`+`sek`; a meta `sum`+`count`; one month report; one score day; one fuse advice; one tile day; one override key | `_clean_month` in `custom_components/heatpump_optimizer/ledger.py` drops the whole month for one bad line or meta leaf; `restore` in `custom_components/heatpump_optimizer/price_tiles.py` admits `overrides` as one fragment; the score-day load in `_async_load_ledger` drops `free_streak` with the day book (#908 keeps the streak apart from the day) |
| price_model (1) | one day of `days_seen` | confirm the mechanism first: `restore` / `_newest_days` in `custom_components/heatpump_optimizer/price_model.py` coerce with `str()`; cost 1 matches a two-item shift |
| accuracy (2) | one sample row; one pending lead; a defrost bucket's ratio+count; a peak window (key with its accumulators); the comfort estimator (weights, evidence, overrides) | `ComfortLearner.from_dict` (`custom_components/heatpump_optimizer/comfort_learning.py`) returns a fresh learner, dropping `history` and `last_update` with the estimator |
| thermal_learning, dhw_draws (3) | each `[value,count]` row; `flow_bias` pair; `measured_cop` reading | none expected beyond `whole=`; reservoirs are sequence close-up (`DrawStats.from_dict`, `custom_components/heatpump_optimizer/dhw_draws.py`) |
| manual_plan (4) | the submitted plan (expiry and both channels) | none expected; note `_async_load_manual_plan` saves `{}` after a refused plan |
| pump_duty, dhw_legionella (5) | a written slot's value+instant; an attempt and its peak | none expected |
| away (6) | the override window (`active`, `return_time`) | `migrated_helpers` is a one-shot marker, not part of the window: a falsy bad value re-runs `_migrate_helpers` and rewrites the window |
| debug (7) | one snapshot (`t`,`cycle`,`data`) | none expected (`_repair` in `custom_components/heatpump_optimizer/debugger.py` drops one snapshot) |

## 3. Shape

No interface, payload key or entity attribute changes. Per part: the loader's drop site narrows (loader-owed fields), `store.DOMAINS` gains `whole=` reasons (record fields), and each field that no longer costs a leaf loses its `_A6_CELL_SPENT` entry in the same commit. Flow before: bad cell → parse raises or validates a block → block (sibling records) discarded. After: bad cell → its record discarded → siblings installed. Invariant kept: the healthy rich seed round-trips unchanged (sweep null check); nothing out of domain is held live.

Fix sites go in the parser modules (`ledger.py`, `price_tiles.py`, `comfort_learning.py`, `away.py`), not in coordinator.py, except where the drop lives in a coordinator loader (score day): `coordinator_loc` sits under the structural ratchet.

## 4. Alternatives

- **Compare sequences by value in the sweep**, so close-up costs nothing: lost because it changes the instrument this group is measured by (the brief refuses shrinking the table through the sweep), and a value comparison would also hide a real reorder.
- **`whole=` on every entry** (86 reasons, no loader edit): lost because the ledger month, tile overrides, comfort history and away marker costs reach sibling records; the reason would restate the cost.
- **Loader keeps every neighbour, no `whole=`**: lost for pairs and readings — installing a count without its value, or a COP without its instant, installs a statistic no update wrote.

## 5. Sibling sites

Enumerated by the sweep itself: every store in `LOADERS` (`tests/finite_boundary.py`) with a cell-only field whose cost is nonzero is in the table; the per-store command above lists them. Stores in `LOADERS` with no entry (energy, dhw_profile, boost, duty_switch, notifier, off_restore, room_history, fault_log) are out of scope: no cell-only field costs a leaf. `snapshots` is skipped by the sweep by design (its learner leaves alias the stores measured here).

## 6. Evidence, by part

- **Failing test first**, per changed loader: the bad cell planted in a seed with a sibling record, asserting the sibling installed (in the loader module's own test script as `tests/closures.json` maps it, or a new check in `tests/finite_boundary.py`), red at base, green after.
- **Finder's harness at both ends**: `RESULT domain_cell_spent` and `domain_cell_refused` at the part's merge base and head; the table shrinks only by deleted entries whose field reads cost 0 (else the sweep refuses them as stale).
- **Null control**: each field given `whole=` keeps its measured cost (`COST` lines of the run; the sweep's "every whole= declaration is used" check), and the healthy-seed round-trip check stays green.
- **Mutation proof** per changed loader: revert the narrowed drop (e.g. restore the month-level try in `_clean_month`) and the failing test plus `domain_cell_refused` go red.
- **Goldens**: none expected (loaders, not solver); a moving fixture is claimed per `claim-files.md`.

## 7. Hot files and serial position

After R11-OUTSIDE-START-APPROACH (3907: accuracy.py, coordinator.py, store.py). Part 5 waits for 3998 and 4006 (pump_arbiter.py; the slot parse is `load_record` in `custom_components/heatpump_optimizer/arbiter_record.py`). R11-OUTSIDE-DUTY-LEDGER-KEPT edits `tests/finite_boundary.py` and store.py: rebase on whichever lands first. Every part edits `store.py` and `tests/finite_boundary.py` in disjoint key ranges; serialise merges, rebase each on the last. Parts 5, 6, 7 and the draws half of 3 touch no coordinator.py. Modules not named in the brief that parts edit: `price_tiles.py`, `comfort_learning.py`, `tariff.py`, `defrost.py`, `dhw_draws.py`, `arbiter_record.py` (each in its loader's seam). No p1/p2 split known.

## Notes for the fixer

- `_stored_learner` in coordinator.py applies a scalar before its sample count parses, so a bad count leaves a value installed beside its old count; not a sweep cost, a split pair; measure before acting. Carry: R11-SEAM-store-cells
- `restore_override` in away.py reads `migrated_helpers` with `bool()`: a truthy bad value skips migration, a falsy one re-runs it; the verdict must cover both. Carry: R11-SEAM-store-cells
- `_stored_fuse_advisor`'s caller was not traced at design time; confirm it is the ledger load path before placing its `whole=`. Carry: R11-SEAM-store-cells

## Figures

At base, `RESULT domain_cell_spent=86`, `domain_cell_refused=0`, `domain_whole_fields=78`, `domain_cell_fields=208`. Per store: ledger 36, accuracy 24, thermal_learning 13, manual_plan 4, debug 3, dhw_draws 2, away 1, dhw_legionella 1, price_model 1, pump_duty 1.
