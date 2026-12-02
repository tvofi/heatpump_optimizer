# R11-SEAM-store-cells — architect note (designer), note 3

Revises note 2 (90bc2e5536) against `design-verdict/R11-SEAM-store-cells` at 95b706950f: point 1 is answered in §3 Part 0 (the admission criterion), point 2 in §3 Part 0 (zipped siblings) and the dropped fixer note; §2 and parts 1–7 are unchanged. The design ref's tip before this note, 314a313f5b, is a note written without that verdict and is withdrawn by this one.

Base 4a08b5f060f92ac203d9de0300dcf4c541545906 (origin/main). Predecessor
R11-OUTSIDE-START-APPROACH, pull request 3907, unmerged; read at its head
909299b612adf9f952d08214bdfc8059e2be335a. Its store.py diff declares the new
accuracy draw/approach/*  cells cell-only and adds no entry to `_A6_CELL_SPENT`;
part 2 re-measures them at its own merge base.

## 1. The measurement (first step)

Enumerator: `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`, line
`RESULT domain_cell_spent`, at the base; the per-label cost is `_a6_whole_cost`.
To see *which* leaves a label costs, the designer ran a scratch copy that records,
per label, the changed leaf paths and how many are gone (never committed). The
mechanism column below is from that run; figures in `## Figures`.

| store (loader) | mechanism measured |
|---|---|
| ledger (`_async_load_ledger`, ledger.py, price_tiles.py) | fuse_advisor and month_reports/* dropped whole by one admission; score_day/* not installed on any bad field; ledger/months/* dropped whole by `_clean_month`; price_tiles days/# drops its row and shifts the list; overrides/* drops the sibling override |
| price_model | days_seen/# is str()-cast, never validated: a bad day sorts into a neighbour's place |
| accuracy (accuracy.py, comfort_learning.py, tariff.py, defrost.py, draw_range.py) | samples/#/t and lead_pending drop their row; comfort learned_weight/evidence/overrides reset the learner *and its history*; configured_weight keys the learner; comfort history/#/* holds a wrong-type cell live (the cost counted is that cell's own child leaf); defrost bins reset their parallel bin; peaks window_* reset the window's accumulators; peaks/peaks/# drops its label and shifts; draw/idle/# is dropped alone and the list shifts |
| thermal_learning (`_load_scalar_learners`, `_apply_learner_payloads`) | capacity_envelope, freq_map, cop_baseline_measured: a bad half drops its [value, count] pair; flow_bias drops to the inert learner (2 fields); measured_cop drops the measurement |
| dhw_draws (`async_load_draws`) | a bad event is dropped alone; the later events shift up a place |
| manual_plan | the plan is discarded whole |
| pump_duty (`load_record`) | a bad value drops its [value, at] pair |
| dhw_legionella | a bad last_attempt drops last_attempt_peak |
| away (`restore_override`) | an unreadable migrated_helpers re-runs the helper migration, overwriting active and return_time |
| debug (debugger.py `_kept`/`_repair`) | a snapshot row is dropped whole |

## 2. The rule (the design)

**A store's record is the smallest set of leaves that state one fact together:
the set its writer emits in one constructor and its reader only ever reads
together.** Five shapes occur in these stores: a *pair or row* (value with its
count, time or label), a *key and what it keys* (a configuration, a day, a
month, a stored weight the options must match), a *computed result* recomputed
at its next run, a *user command* executed as given or not at all, and an
*estimator's state* (a learned value with its evidence). A field's loss may cost
its own record — then its declaration takes `whole=` naming that record and why
its members are joint — and nothing outside it. **A container of records**
(a ring, a list of days, a map of buckets, a month book, a set of overrides, a
history) **is never itself the record**: a cost that crosses a record boundary
is the loader's to fix. **Position in an order-free container is not a leaf's
identity**: an event dropped alone from a sample ring keeps its neighbours, though
they move.

Per store, the rule sorts as follows (the per-field verdicts are the fixer's):
- **ledger**: record = one billed line (kwh with sek), one meta mean (sum with
  count), one price-tile day row, one fuse-advisor computation, a month report's
  reconciling set (`restate_total`'s inputs) with its month key, score_day's day
  key with its accumulator pairs. A month book, the overrides map, the days list,
  and the report fields no reconciliation reads (compressor_starts) are containers
  or independent: loader fix.
- **price_model**: days_seen is an order-free set of day keys; each day is its own
  record: the loader drops an unparseable day alone.
- **accuracy**: record = a sample row, a lead triple, a defrost bin across its
  parallel grids, the open peak window's accumulators, a peak with its label,
  the comfort estimator (learned_weight, evidence, overrides) keyed by the stored
  configured weight. Comfort history and last_update are not the estimator: the
  loader keeps them; history rows are each a record, validated and dropped alone.
- **thermal_learning**: every finding here is a pair, the measurement, or the flow
  estimator: `whole=` throughout, no loader edit, the reason citing the dropping
  code (`_learned_pair`, `QuarantiningStore` for cop_baseline_measured).
- **dhw_draws**, accuracy draw/idle: order-free rings, no record wider than the
  event.
- **manual_plan**: a user command; `whole=`.
- **pump_duty**, **dhw_legionella**: pairs; `whole=`.
- **away**: migrated_helpers only gates a one-time migration and is not part of
  the override's fact: the loader must not let it cost active or return_time.
- **debug**: a snapshot row (t, cycle, data); `whole=` like `_CYCLE_ROW`.

## 3. Shape

- **Part 0 (new, the sweep)**: tests/finite_boundary.py and store.py only.
  - *Declaration.* `Domain` gains an order-free reason, a sibling of `whole`
    (named in prose here: it does not exist yet). The reason names the consumer
    that reads the list as a multiset (a percentile, median, mean or ranking).
  - *Admission, by declaration, never by `_a6_grid`'s shape test.* The sweep
    refuses the marker on any declaration that (a) is not a flat terminal list,
    one `#` and that the last path segment (a `#/#` grid indexes a coordinate:
    defrost bins, sweep levels, price-model shapes); (b) carries a `whole=`
    reason (a jointly normalised or hour-indexed grid: `model/shapes/#/#`,
    `internal_gains_profile/#`); or (c) is a fixed-index row, which store.py
    declares per index (`/0`, `/1`), so the marker cannot be written there.
    The four rings the rule calls order-free (`accuracy/draw/idle/#`,
    `peaks/peaks/#`, `reservoirs/*/#`) and the day set `days_seen/#` pass (a)
    and (b) at the base; string lists are covered the same way, since admission
    reads the declaration, not the element type.
  - *Zipped siblings.* A marked list whose loader pairs it by index with another
    list names that partner in its reason; the sweep then compares the two as
    one multiset of index-zipped tuples, before and after, and refuses the
    marker on the partner alone. At the base this is `peaks/peaks/#` with
    `peaks/peak_days/#` (`_stored_peaks` in
    `custom_components/heatpump_optimizer/tariff.py`, `PeakTracker` slices
    `peak_days` to `len(peaks)`); `peaks/closed_peaks/#` is unzipped.
  - *Comparison.* `_a6_whole_cost` counts, for a marked list (or zipped pair),
    the multiset difference of element subtrees with multiplicity, instead of
    per-index paths; every other path is compared as today.
  - *Controls, all at the base, each red if its clause is deleted:* (1) the
    marker planted on `defrost/factors/#/#`, a real positional grid that is
    cell-only at the base, is refused by (a); (2) planted on `model/shapes/#/#`
    and on `internal_gains_profile/#`, refused by (b); (3) a planted loader that
    drops the whole reservoir still costs every element; (4) a planted loader
    that drops the bad element and duplicates a neighbour costs one (the
    multiplicity, `_a6_lost`'s survivor shape); (5) a planted peaks loader that
    drops peak i and label j (i different from j) costs under the tuple
    comparison, and the same marker without the partner named is refused;
    (6) the domain arm's null control (`round-trips unchanged`) still passes.
- **Interfaces**: Part 0 adds the order-free field to `Domain` (store.py), a
  declaration only, read by the sweep. No signature changes in parts 1–7;
  payload keys unchanged (no migration of the peaks pair); a loader only keeps more. Declarations gain `whole=` reasons in store.py.
- **Data flow** (each part): Store.async_load → `QuarantiningStore` scrub →
  module parser → coordinator install. The fix moves the drop from the
  container's parser to the record's.
- **Invariant kept**: no bad value is held live (the domain arm's `refused=0`);
  end state `_A6_CELL_SPENT` holds no entry whose cost crosses a record.

## 4. Alternatives

- **`whole=` on the ring fields** (dhw_draws, draw/idle, days lists): lost — the
  reason would restate the cost (the shift) instead of an intent, which the brief
  refuses, and would license a future loader that drops the whole ring.
- **Placeholders keeping ring positions**: lost — every consumer of a sample ring
  (`_stored_idle`, the draws reservoir) would have to skip a sentinel, coupling a
  persistence artefact into the statistics.
- **Excluding the probed path's descendants from the cost**: lost for comfort
  history — the cost is real evidence that the loader holds a wrong-type cell
  live; validating the row fixes the defect, the exclusion would hide it.

## 5. Sibling sites

Command: the cell refusal lines `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py | grep -E '^  (CELL|COST)'`
and the table keys of `_A6_CELL_SPENT`, grouped by the prefix before the colon.
Every store in `LOADERS` without an entry (energy, snapshots, boost, notifier,
dhw_profile, duty_switch, off_restore, room_history, fault_log) is out of scope:
it spends no cell-only declaration. The existing `whole=` reasons (`COST` lines)
are out of scope; any that restates a cost rather than an intent is a finding for
its store's owner, not this group.

## 6. Evidence, by part (one pull request each)

Finder's harness for every part: tests/finite_boundary.py, `RESULT domain_cell_spent`
falling by the part's entries, `domain_cell_refused=0`, `domain_whole_unused=0`.
- **0 sweep**: failing test first = controls (1)–(5) above, red at the base
  (no marker exists, so the rings still cost their shift); mutation proof on
  each admission clause (a), (b), the zipped-tuple comparison and the
  multiplicity count in `_a6_whole_cost`.
- **1 money**: failing test per loader changed (a seed with one bad line in a
  two-line month: the other line kept; one bad override: the sibling kept; a bad
  score_day accumulator: the day key and other pairs kept; an unparseable
  days_seen day: the rest kept). Mutation targets: `_clean_month`,
  price_tiles.py restore, the score_day install in `_async_load_ledger`,
  price_model.py restore of days_seen.
- **2 accuracy**: comfort (history and last_update survive an estimator reset;
  a bad history row is dropped alone), peaks label pairing. Mutation targets:
  comfort_learning.py `from_dict`, `_stored_peaks`.
- **3 thermal + draws**: `whole=` only for thermal; draws needs part 0 only.
- **4 manual_plan**, **5 pump_duty + legionella**, **7 debug**: `whole=` only, no
  loader edit, no mutation owed.
- **6 away**: failing test: a stored override with a non-bool migrated_helpers keeps
  active and return_time. Mutation target: `restore_override`.
- **Null control, every part**: each field given `whole=` keeps its measured cost
  (its `COST` line equals the removed entry's figure); a loader fix's entry is
  deleted, never left at a lower figure.
No golden moves: the store loaders feed no solver fixture; neither claim file is
touched.

## 7. Hot files and order

After R11-OUTSIDE-START-APPROACH (3907: accuracy.py, coordinator.py, store.py).
Part 5 waits for 3998 and 4006 (pump_arbiter.py). R11-OUTSIDE-DUTY-LEDGER-KEPT
edits tests/finite_boundary.py and store.py: whichever merges first, rebase.
Order: part 0 first (no coordinator.py; parts 1–3 rely on it); 4–7 and the draws
half of 3 run beside it while the coordinator slot is taken; then 1, 2, 3.
Carries owed: none received beyond the brief's Carry 0; none produced.

## Notes for the fixer

- The figures are the base's; a part re-measures at its merge base, and an entry
  whose cost changed under a predecessor is re-sorted by the rule, not by the
  figure. Carry: R11-SEAM-store-cells
- debug:snapshots/#/* labels belong to the debug store's own snapshot list
  (debugger.py `_kept`), not to the snapshots store. Carry: R11-SEAM-store-cells
- R11-OUTSIDE-DUTY-LEDGER-KEPT's design adds `pump_duty` leaves to the store's
  declarations; any the sweep finds spent at part 5's merge base falls under
  this rule. Carry: R11-SEAM-store-cells
- `_stored_learner` (coordinator.py) applies a scalar before its sample count
  parses: a bad count leaves the value installed beside its old count. Not a
  sweep cost; measure before acting in part 3. Carry: R11-SEAM-store-cells
- comfort history rows: the probe `[1]` survives the load today; the row
  validation is the defect fix, its `whole=` row reason the declaration.
  Carry: R11-SEAM-store-cells

## Figures

At 4a08b5f060, `domain_cell_spent=86`, `domain_cell_fields=208`,
`domain_whole_fields=78`. Entries per store (`_A6_CELL_SPENT` keys by the prefix before the colon,
enumerator in section 5): ledger 36, accuracy 24, thermal_learning 13,
manual_plan 4, debug 3, dhw_draws 2, away 1, dhw_legionella 1, price_model 1,
pump_duty 1. The per-field sort is the fixer's, re-derived by the rule at each
part's merge base; no tally is carried as a target.
