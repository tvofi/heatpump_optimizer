Parts 1 (money), 2 (accuracy), 3 (thermal and draws), 6 (away) and 7 (debug) of the approved store-cells design (note 3, e6977c1f00, revalidated by design/r11-seam-store-cells-loaders-p2 at 0e7fd595ac). Every `_A6_CELL_SPENT` entry is answered at this head: a cell-only declaration whose bad value cost other leaves now either names its record with `whole=`, marks its list `order_free` with the consumer that reads it as a multiset, or has a loader that keeps its neighbours. The table is empty. Its refusal stays: a cell-only field that costs any other leaf is refused, as a stale entry is.

Loader fixes (each drops the record, never the container):
- `ledger.py` `_clean_month`: a line (kWh with SEK) or a meta mean (sum with count) with a bad leaf is dropped alone, not its month (`_amount`, `_mean`). Before, one bad line quarantined the whole month's book.
- `ledger.py` `stored_reports` (new; `coordinator._async_load_ledger` calls it): a receipt's reconciling set (`month`, `lines`, `reasons`, `total_kwh`, `reasons_reconcile`, which `freeze_month_report` derives together) is admitted as one record, and every other field alone. `total_sek` and `basis` are restated from the lines (`restate_total`), so a bad one costs nothing. Before, any bad field dropped the receipt.
- `driving_grade.py` `stored_book` (new; replaces the inline parse in `_async_load_ledger`): the day keys the book. An unreadable day keeps only the #908 free-day streak. The energy pair (kWh, SEK) and the spot clock (sum, hours) are each one record, read as the absent-data zeros when unreadable. The cheap side's share goes with the energy it splits. Before, any bad field dropped the book.
- `price_tiles.py` `_overrides`: each shadow-solve override is admitted alone. Before, one bad override dropped its sibling.
- `price_model.py` `is_iso_day`: a seen-day entry that is not `date.isoformat`'s text is dropped. Before, it was `str()`-coerced; `"x"` or `"2"` sorted after every ISO day, so `_newest_days` counted it among the newest and evicted a real day. The store's `day` domain kind calls the same predicate (`store.py` `_KINDS["day"]`), so the loader and the declaration cannot drift: the review at d2d0118e found the loader's `strptime` admitting a non-padded `2026-1-5` the domain refused, and the domain's `len == 10 and date.fromisoformat` admits an ISO week date `2026-W01-1` on Python 3.11+, which the loader refused. Both sort after every real day.
- `comfort_learning.py` `from_dict`: the override history and `last_update` are observations, not the estimator, and an estimator reset keeps them (an unreadable learned weight, evidence or override count, or a changed configured weight). A history row is validated (`_readable_row`: an aware stamp and four finite numbers, as `record_override` writes) and dropped alone. Before, a reset dropped the history, and a row with a wrong-type cell (the probe `[1]`) was held live.
- `away.py` `restore_override`: a present but unreadable `migrated_helpers` (null, a number, a list) still re-runs the one-off helper migration (its option cleanup), but the stored `active` and `return_time` are kept, not overwritten from the helpers. A truthy unreadable flag already skipped the migration, and that read is unchanged (`bool()`).

Declarations (store.py), each reason naming the record and the code that drops it:
- `whole=`: thermal `flow_bias` (`FlowCurveBias.from_dict`), the `measured_cop` reading (at, cop, dhw_temp), and the `capacity_envelope`, `freq_map` and `cop_baseline_measured` buckets (`_learned_pair`). The legacy unmeasured COP keys keep `unread=` and gain nothing.
- `whole=` also on: accuracy sample rows (`samples/#/t`), lead promises, defrost buckets across their parallel grids (`duty_events` stays cell-only and costs nothing), the peak window's accumulators, the comfort estimator and its key, comfort history rows, debug snapshots, ledger lines and means, the receipt's reconciling set, the contract comparison, the day-book pairs and day, the fuse advice (`_stored_fuse_advisor` admits it whole), and price-tile day rows.
- `order_free=`: `accuracy/draw/idle/#` (`DrawRange.idle_kw`, a median), `dhw_draws:reservoirs/*/#` (`DrawStats.quantile`), `peaks/peaks/#` zipped with `peak_days` and `peaks/closed_peaks/#` (`_billed_peak_kw` means a prefix of the list `_stored_peaks` re-ranks), and `days_seen/#` and `quarter_days_seen/#` (sets; `_newest_days` ranks by date). Each passes part 0's admission (`RESULT domain_order_free_refused=0`).

Alternatives. (1) For the receipt, admit each field alone, the reconciling set included. Lost: `reasons_reconcile` and `total_kwh` are derived from the lines and reasons by `freeze_month_report`, and a receipt missing a line would publish a reconciliation it no longer reconciles. The cost of a bad reconciling field is therefore the receipt, `compressor_starts` included (`COST ... month 10`). (2) For the day book, one record across all fields. Lost: the design reads the day as the key and each accumulator as a pair, and the #908 streak already loads without a day. (3) For price-tile day rows, a loader fix. None exists. `restore` already drops a bad day alone and keeps the other whole (a bad `sum` at index 0 or 1 leaves exactly the other day, measured through `_a6_roundtrip`). The 5-leaf cost at index 0 is the row's 2 other cells plus the kept row moving to index 0. Part 0's admission (a) refuses `order_free` on a non-terminal list (`days/#/day`), so the cost is declared `whole=` on the row. (4) `away`: run no migration on an unreadable flag. Lost: the flag gates the option cleanup too, and a store written before a completed migration would never clean its options. (5) For the comfort history on a changed configured weight, drop it with the estimator. Lost: note 3 section 2 rules history and `last_update` "not the estimator: the loader keeps them". The history rows are observations of overrides, not values learned against the old weight.

D12 combination matrix (design 0e7fd595ac section 3). The loaders read stored JSON only, never configuration, so each axis reaches them only through the subtree its writer leaves. A row is a pair of stored seeds: present (populated, one bad leaf) and absent (the subtree removed).

| part | subtree | populating cell | present row, pinned by | absent row, pinned by |
|---|---|---|---|---|
| 1 | ledger months | always (price source) | "ledger: a bad line ..." / "a bad meta mean ..." (`_a6_kept_arm`) | `_A6_ABSENT["ledger months"]` |
| 1 | month_reports | always | "receipt: a bad start count / comparison / reconciling line" | `_A6_ABSENT["month reports"]` |
| 1 | score_day | always | "book: a bad energy cell ..." / "a bad day ..." | `_A6_ABSENT["score day"]` |
| 1 | price_tiles overrides | comfort or target override set | "tiles: a bad override keeps its sibling" | `_A6_ABSENT["tile overrides"]` |
| 1 | fuse_advisor | fuse advisor ran | `COST ledger:fuse_advisor/* 8` (whole) | `_A6_ABSENT["fuse advice"]` |
| 1 | price_model days_seen | always | "price model: an unparseable day ...", "... a day the store's day domain refuses ...", "... a refused day evicts no real day from a full seen-set" | `_A6_ABSENT["days seen"]` |
| 2 | accuracy and dhw_accuracy samples, lead_pending | always / DHW present (CONF_DHW_TEMP_ENTITY) | `COST accuracy:{accuracy,dhw_accuracy}/samples/#/t 11`, `lead_pending/#/# 2` | the domain arm's round-trip null control |
| 2 | comfort | comfort learning has state | "comfort: an estimator reset keeps ..." / "a bad history row ..." | `_A6_ABSENT["comfort"]` |
| 2 | defrost bins | CONF_HEAT_PUMP_DEFROST_ENTITY present | `COST accuracy:defrost/*/#/#` 1 or 2 | round-trip null control |
| 2 | peaks, window | capacity tariff configured | `ORDER_FREE_COST peaks 0`, `peaks mispaired 1`; `COST accuracy:peaks/window_* 2-3` | round-trip null control |
| 2, 3 | draw/idle, dhw_draws reservoirs | always / DHW present | `ORDER_FREE_COST ring 0`, `ring dropped whole 2` | round-trip null control |
| 3 | thermal T1-T8 | design section 3 table, writers re-traced below | `COST thermal_learning:* 1` / `3` (measured_cop) | round-trip null control |
| 6 | away override | CONF_AWAY_PRESENCE_ENTITY | "away: an unreadable migration flag ..." | `_A6_ABSENT["away override"]` (the migration from helpers, unchanged) |
| 7 | debug snapshots | debug enabled | `COST debug:snapshots/#/* 2` | round-trip null control |

Writer trace of the thermal rows at this base (the design's section 3 asks the fixer to confirm or correct each):
- Confirmed: T1 (coordinator.py `_fold_flow_lift` returns on `coord._flow_bias.last_supply_c is None`; flow_lift.py reads CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), T2 (`is_throttling(...) and not params.two_zone_enabled`), T3 (`commanded < draw_range.power_floor_kw(...)`), T6b (`_cop_reference_curve`'s DHW branch alone returns the tank temperature), T8 (`_freq_mode` is `unconfigured` only when both frequency keys are absent; the fold returns on `_measured_power is None or _freq_fold_blocked(self)`).
- Corrected: T4. `MeasuredCop.record` is called in `_fold_cop_evidence` under `if measured:`. `_fold_measured_cop` reaches it, as do the held-row release and the counter-span path. `measured` is `cop_sample`'s result, and the `COP_REFUSED_NO_POWER` gate reads `self._measured_power is None and not heat_energy.meter_of(self).counter`.
- Corrected: T6. `_observe_cop_health` sits beside it, under the same `if measured:`. Its key comes through `_watch_lift(self, dhw_curve)` and `cop_law.baseline_key`, which appends `:dhw` for a DHW sample. A space sample on a flow-curve COP keys `:lift`, not `4`.
- Corrected: T7. `_fold_capacity_envelope` is called from `_fold_cop_evidence` after the `if measured:` block, with the gates the design names.
- The corrections move no row's present or absent seed: each row is a stored-JSON pair.

Unreached axes (buffer, secondary heat, mixing valve, emitters, zones, cooling): no loader here reads configuration. A `whole=`/`order_free=` declaration is metadata read only by the sweep.

Closes no issue. Carry 0 of this group (the `_A6_CELL_SPENT` table, #3714 item 8b287256) is closed by this pull request.

## Head

`59d12fde3182b71158d755c4fa791b85a6101cb7` answers ciproxy/4221-cb851ced (RESULT.md commit 65a46f25b8, main b35557330c, VERDICT: FAIL). `a0c735be8b` merges origin/main `975a8ee04d` into `cb851ced0d` (clean, no resolution). There, `tests/features.py` had 106388 lines against the 106383 that `tests/features_frozen_budgets.json` records. The branch adds no span to `tests/features.py`: it rewrote four existing checks in place (ledger leaf quarantine #1518, the price model's seen-sets, the ledger day book's non-numeric and non-finite rows), which added six lines. So there was nothing to move to a seam script. `fd89ca0adc` instead writes the same assertions, null controls and detail text in fewer lines. `59d12fde31` restores the untouched `_t3_lg_inf` fixture's layout so the file sits at 106383, the cap. Three lines under the cap, `tests/entities.py`'s `null control (laundering)` fails, because it appends a two-line span and expects that to be a raise on `lines`. No budget moves. The span manifest is unchanged. No production line changes.

Measured with `PYTHONPATH=tests/hastub python3 tests/entities.py`:
- at `a0c735be8b` (cb851ced merged with main): `4 of 2947 ENTITY CHECKS FAILED`. These are the freeze check and its three null controls (seam home, copy, copy aliases), each naming `106388 lines, above the 106383`.
- at `fd89ca0adc` (106380 lines): `1 of 2947 ENTITY CHECKS FAILED`, the `null control (laundering)` above.
- at `59d12fde31` (106383 lines): `ALL 2947 ENTITY CHECKS PASSED`.

`tests/features.py` at `fd89ca0adc`: `ALL 6462 FEATURE CHECKS PASSED`. At `59d12fde31`: `ALL 6462 FEATURE CHECKS PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/finite_boundary.py`: `PIN KILLED: nothing to pin`. `vacuous_probe.py`: `PASS -- rule A 0, B 0, C 0`. `tests/comment_ratchet.py`: `comment_ratchet: OK`. The resolution of the blocked review finding (`price_model.is_iso_day`, `3a451a6dbd`) is untouched.

`63983fe647f2eca14d4d534fd5fae617195c0c1d` merges the authored code head `b93482d32bc22562810b2f791ae3f41a293892bc` and then merges origin/main `6ece58f66e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`b93482d32bc22562810b2f791ae3f41a293892bc` folds the blocked handoff `3a451a6dbd` onto the live head `0d638331df` and origin/main `6ece58f66e` (both clean merges, no resolution), then: `e351bc5a9c` deletes main's `killed_by/price_model.py/_is_day.BOOLOP.c0323336` pin, whose line the branch replaced with `is_iso_day` (the `STALE PIN` CI PREDICT named on `ledger`); `b93482d32b` pins the 11 added sites by `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/finite_boundary.py` (11 pinned, 0 left unpinned, null control `away.py:55 NULL_COMMENT` survived), the new `price_model.py:499 BOOLOP` site among them. No production line changes after `3a451a6dbd`.

`3a451a6dbd1d3306aed51ce595860e324680230f` (on `d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f`, the head the review blocked; measured at origin/main `12c3eaaad8`, `date -u` 2026-12-10) clears the block `class-open: price_model._is_day admits a non-padded date the days_seen _DAY domain refuses`. `ce2d7b423c` adds the failing rows first; `a4cacf7c98` is the fix; `3a451a6dbd` deletes the mutation pin on the replaced line. The figures below marked a4cacf7c98 hold at `3a451a6dbd`, whose one further change is that ledger file. No merge of origin/main: `git merge-tree --write-tree origin/main HEAD` exits 0 at `a4cacf7c98`. Its alternatives, by `fixer.md` step 17: (1) the predicate in `const.py`, the package's dependency-free module, lost: `const.py` is past `MODULE_LOC_LIMIT`, and the helper moved `module_excess_loc` 21464 -> 21479 (`tests/structure.py` FAIL). (2) In `store.py`, lost: `price_model.py` is a model module and may not import the Home Assistant-bound store. (3) A new module for one function, lost: one more tracked file for 12 lines. `store.py` already imports `price_model`'s bounds, so the shared predicate adds no import edge.

`d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4221.md`. The authored code head is `e4df82b700685e414e1ca654298bbd1ab2c20a86`.

`cdaaf9472c5eb66952674d43d69baf8b7a9ea67f` re-keys 1 `## Unpinned sites` line(s) the main merge moved from `e4df82b700685e414e1ca654298bbd1ab2c20a86`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/coordinator.py:8102 GUARD_OFF -> custom_components/heatpump_optimizer/coordinator.py:8101 GUARD_OFF.

`cdaaf9472c5eb66952674d43d69baf8b7a9ea67f` merges origin/main `d30c3c1c4c` into the authored code head `e4df82b700685e414e1ca654298bbd1ab2c20a86` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`e4df82b700685e414e1ca654298bbd1ab2c20a86`, measured on merge base 44bcd608243a2333aecde2f6be61460c67f2bc58 (origin/main at `date -u` 2026-12-10T03:48Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 44bcd608243a2333aecde2f6be61460c67f2bc58...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'`:

- `PROOF custom_components/heatpump_optimizer/price_model.py:480 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (the `str()` coercion of `days_seen`)
- `PROOF custom_components/heatpump_optimizer/store.py:366 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (`draw/idle/#` unmarked)
- `PROOF custom_components/heatpump_optimizer/store.py:473 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (`capacity_envelope` cell-only)
- `PROOF custom_components/heatpump_optimizer/store.py:558 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (`reasons_reconcile` cell-only)

These four ran at bf49529663; the lines they revert are unchanged since.

Every other `LINE_REVERT` the diff draws (`vacuous_probe.py --spec-out`, 16 lines), run once each at a19f968897 with `mutant_run.py --spec <that file> --cmd '<same>' --report-only` after `SURVIVED NULL`:
- `custom_components/heatpump_optimizer/comfort_learning.py:257 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/comfort_learning.py:259 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/comfort_learning.py:260 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:291 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:595 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/store.py:476 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/store.py:555 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/store.py:564 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/store.py:565 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/store.py:566 LINE_REVERT`: KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/price_model.py:483 LINE_REVERT`: SURVIVED at a19f968897, whose kept arm planted a bad day in `days_seen` alone; 6c043c30e7 plants one in both sets, and the probe at 6c043c30e7 printed `PROOF price_model.py:483:LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `custom_components/heatpump_optimizer/store.py:577 LINE_REVERT`: SURVIVED at a19f968897, whose seed booked no cheap share, so the sweep never read the declaration; 6c043c30e7 seeds it, and the probe at 6c043c30e7 printed `PROOF store.py:577:LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `custom_components/heatpump_optimizer/store.py:563 LINE_REVERT`: SURVIVED, equivalent. The draw pairs the comment line the head added above the comparison declarations with the base's `"month_reports/*/contract_comparison/month": _MONTH`. The head's own `whole=` declaration of that key follows on the next line and overrides it in the dict literal. The revert of that declaration is `store.py:564`, KILLED.

After the main merge the two `ledger.py` lines above sit at 321 and 663. Re-run at `b93482d32b` with the probe command above, against the merge base `6ece58f66e`:
- `PROOF custom_components/heatpump_optimizer/ledger.py:321 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/ledger.py:663 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (the old `ledger.py:595` line)

The comfort and `ledger.py:595` (now `:663`) lines are restructured, not 1:1. Their revert names a local the head no longer binds, or unpacks a tuple, so the kill is an error, not the fix's reason. The reason-specific proofs for those fixes are the hand mutants below (`comfort-reset-drops-history`, `month-line-drops-month`).

`away.py:461` is no longer drawn: commit 9166eb8594 returned that line to its base text, after its `LINE_REVERT` survived at 27a31e37ff. `bool()` and `is True` agree on whether the migration runs for every flag the fix concerns. The fix is the restore branch, proven by `away-restore-dropped` below.

Hand mutants on added lines, with the same command and `--spec` (each restores the base behaviour of one loader fix or clears one declaration):

- `PROOF comfort-history-unvalidated: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (history rows kept on `isinstance(h, dict)` alone, the base filter)
- `PROOF comfort-reset-drops-history: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (an estimator reset returns a fresh learner)
- `PROOF receipt-admitted-whole: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (`admit(key, report)`)
- `PROOF month-line-drops-month: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (a month with a dropped entry returns None)
- `PROOF book-day-drops-streak: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF book-pair-drops-book: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tile-overrides-whole: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF snapshot-row-cell-only: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF peaks-unmarked: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF away-restore-dropped: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (the stored override not restored after a re-run migration)

All ten ran at a19f968897. Commits 6c043c30e7 and e4df82b700 then changed only `tests/finite_boundary.py`'s seed and its kept arm, adding rows; no row these mutants fail was removed.

Block round (d2d0118e -> a4cacf7c98), same command with `--diff d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f...HEAD`:

- `PROOF custom_components/heatpump_optimizer/price_model.py:499 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (`is_iso_day` returned to `_is_day`'s `strptime` predicate: the reviewer's loosened mutant)
- `PROOF custom_components/heatpump_optimizer/store.py:255 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit` (the store's day kind back to `len == 10 and date.fromisoformat`)
- `PROOF custom_components/heatpump_optimizer/price_model.py:499 RETURN_DEL: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `custom_components/heatpump_optimizer/store.py:59 LINE_REVERT`: the import line, reverted it drops `is_iso_day` from the import, so `store.py:255` raises `NameError`; killed for that reason, not the fix's. The reason-specific proof is `store.py:255` above.
- `price_model.py:480` and `:483` (`_is_day` -> `is_iso_day`): their revert names a function the head no longer defines; the proof is `price_model.py:499` above.

## Null control

- Block round, failing test first: at d2d0118e with this head's `tests/finite_boundary.py` (commit ce2d7b423c), `1 of 133 FINITE BOUNDARY CHECKS FAILED`, the kept arm's `wrong=` naming both new rows: `2026-1-5` kept in both seen-sets, and from a full seen-set of 90 real days `2025-01-01` evicted for `2026-1-5`. At a4cacf7c98: `ALL 134 FINITE BOUNDARY CHECKS PASSED`.

- Failing test first. With the production files at the base and this head's `tests/finite_boundary.py`, `_a6_kept_arm` prints `FAIL` on 12 of its 14 present rows. Two pass at the base by design. The receipt's reconciling-line row is the record's own control, failing a loader that keeps too much. The no-mapping receipt row pins the guard `stored_reports` carries over from the base's `isinstance(value, dict)`. At the head all 14 pass. The absent rows are byte-identical at the base and the head (`_A6_ABSENT`, the D12 null control: an install not populating a subtree loads as before).
- Each field given `whole=` keeps its measured cost. Every `COST` line at the head equals its removed `_A6_CELL_SPENT` entry, except where a loader fix lowered it: the comfort estimator 8 -> 2 (learned weight, evidence and count only), comfort history rows 1 -> 4 (the row, now dropped whole), ledger lines and means 3 -> 1, the day book 5 -> 1 (the spot pair), 3 (the energy pair with the cheap share it splits) or 6 (the day; the seed now books the cheap share, commit 6c043c30e7), the contract comparison 10 -> 2. Fields whose loader fix removed all cost became cell-only with cost 0: `away:migrated_helpers`, `price_model:days_seen/#`, `price_tiles/*/overrides/*`, `score_day/free_streak`, `month_reports/*/{compressor_starts,total_sek,basis/#}`, `peaks/peaks/#`, the draws rings.
- The healthy rich seed round-trips unchanged through every loader and saver at the head (check ok). No golden moves: `GOLDEN_MODE=drift` was not needed, and `tests/golden.py` passed in the scoped run. Neither claim file is touched.

## Figures

From `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (Arm 6), at the merge base and at the head:

- `RESULT domain_cell_spent`: 80 at the base, 0 at the head.
- `RESULT domain_whole_fields`: 91 and 161; `RESULT domain_cell_fields`: 202 and 134.
- `RESULT domain_fields`: 1458 and 1460; `RESULT domain_probes`: 1120 and 1124 (the seed's cheap-share pair).
- `RESULT domain_cell_refused`, `RESULT domain_whole_unused`, `RESULT domain_refused`, `RESULT domain_unreached`, `RESULT domain_order_free_refused`: 0 and 0 each.
- `RESULT domain_order_free_flat`: 15 and 15.
- `ALL 131 FINITE BOUNDARY CHECKS PASSED` at the base; `ALL 134 FINITE BOUNDARY CHECKS PASSED` at a4cacf7c98 (three checks added: the present rows and the absent rows of `_a6_kept_arm`, and the day rule's corpus). At a4cacf7c98 the Arm 6 figures above are unchanged from d2d0118e.
- The day rule's input domain (`fixer.md` step 8), `_kinds_arm` in `tests/finite_boundary.py`: `RESULT day_rule_corpus=33983 count`, every day 2000-01-01..2030-12-31 as `date.isoformat` writes it (11323) and each seventh day respelt 14 ways (non-padded, compact, slashed, padded with a space or newline, with a time, signed, ISO week, ordinal, full-width digits) plus 8 non-day values. `is_iso_day` admits exactly the writer's days and `in_domain(Domain("day"), v)` equals it on every value: check ok. Null control, the same generator judged by d2d0118e's two rules (a scratch copy of the arm's generator, not in the tree; the in-tree control is the `price_model.py:499` and `store.py:255` LINE_REVERT proofs above): `_is_day` disagrees on 3022 values (the non-padded spellings, first `2000-1-1`), the old store `day` rule on 1618 (the ISO week dates, first `1999-W52-6`).
- The block's seam enumeration. The class: a stored day the `day` domain refuses costs a record other than its own. The rule: every path declared `day` in `store.DOMAINS` (`_DAY`, `_DAY0`, `_DS_DAY` and their `_replace`s), each loader traced to its use:
  - `price_model` `days_seen/#`, `quarter_days_seen/#`: ranked by text in `_newest_days`; closed in this diff (`is_iso_day`, the two new kept-arm rows).
  - `ledger` `score_day/day`, `price_tiles/*/days/#/day`, `duty_switch` `first_day`/`last_day`: read through the store's `admitted` (`coordinator._async_load_ledger`) or `date.fromisoformat`; `admitted` now applies `is_iso_day`. Already guarded.
  - `thermal_learning` `curve_learner/last_day`, `dhw_draws` `open_date`, `snapshots` `last_day`: compared for equality with today's day only; a refused day costs at most one extra fold of its own learner. No other record.
  - `energy` `since`: a display label, never compared. No other record.
  - `accuracy` `peaks/peak_days/#`: zipped with `peaks` and ranked by kW, never by the label; `order_free` declared (part 2). No other record.
  - `snapshots` `streak_started`: compared `>=` with a snapshot's day in `best_restore`; a refused day widens which snapshots are restore candidates and drops none. Outside this class (a selection, not a cost), unmeasured, so not carried (`finding-propagation.md`: an unverified observation is measured first or dropped).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. `max_class_loc`, `class_excess_loc` and `module_excess_loc` were re-recorded down (7588 -> 7574, 16929 -> 16914, 21479 -> 21465): the day-book parse and the receipt loader left the coordinator. The reason is in commit 038ebd2e2e's message.
- `python3 tools/audit/archscore/score.py --diff 44bcd608243a2333aecde2f6be61460c67f2bc58`: `Architecture score: dS +0.0012 IMPROVES` (`coord_footprint 2478 -> 2476`), at a4cacf7c98; `--diff d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f`: `dS +0.0000 NULL`.
- `python3 tests/structure.py` at a4cacf7c98: STRUCTURE RATCHET PASSED.
- Scope, `python3 tests/closure.py select --diff 44bcd608243a2333aecde2f6be61460c67f2bc58`: `MODE: SCOPED -- 29 script(s) run, 11 scoped out.` Each of the 29 was run with `PYTHONPATH=tests/hastub` (exit 0 each) except `tests/guard_pins.py`. It exits 1 at this head and identically at the merge base (`KeyError: 'Buffer tank: 35 L'` in `_topology_pins`), in a file and code path this diff does not touch. `tests/features.py`: `ALL 6462 FEATURE CHECKS PASSED` after four checks were moved to the record rule (commit a19f968897). `tests/typing_ruler.py`: all passed after commit bf49529663.

## Unpinned sites

At `b93482d32b` the 11 sites still unpinned after the main merge (`away.py:456/465`, `coordinator.py:8107`, `driving_grade.py:92`, `ledger.py:309/328/754/757`, `price_model.py:499`, `price_tiles.py:313/315`, the line numbers of this head) carry a `killed_by` pin written by `mutation_table.py --pin-killed --base origin/main --scripts tests/finite_boundary.py`, not by `mutation-autofix`. The list below is the earlier hand proof, at the line numbers of its own head.

Each site `prepr.sh` step 6d lists was mutated by hand (GUARD_OFF: the guard never taken; BOOLOP: `and` to `or`; RETURN_DEL: the return replaced by `pass`; CMP_BOUND: `>=` to `>`; CLAMP_DROP: the `max(0, ...)` removed). The 19 ran with `mutant_run.py --spec <file> --cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py' --report-only` at 824e7033a8, each run after `SURVIVED NULL`:

- `custom_components/heatpump_optimizer/away.py:456 BOOLOP`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/away.py:465 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/comfort_learning.py:260 CLAMP_DROP`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/comfort_learning.py:273 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/coordinator.py:8101 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/driving_grade.py:81 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/driving_grade.py:89 RETURN_DEL`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/driving_grade.py:92 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:279 CMP_BOUND`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:279 RETURN_DEL`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:298 RETURN_DEL`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:686 GUARD_OFF`: pinned by `mutation-autofix`; SURVIVED at 824e7033a8 (no row planted a receipt that is no mapping), KILLED by tests/finite_boundary.py at e4df82b700, whose kept arm adds that row
- `custom_components/heatpump_optimizer/ledger.py:689 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:690 BOOLOP`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/ledger.py:692 RETURN_DEL`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/price_model.py:499 BOOLOP`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py at 3a451a6dbd (`mutant_run.py --probe --diff d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f...HEAD --spec` with the `and` of `is_iso_day` as `or`: `PROOF is-iso-day-boolop: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`)
- `custom_components/heatpump_optimizer/price_tiles.py:313 GUARD_OFF`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/price_tiles.py:315 RETURN_DEL`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py
- `custom_components/heatpump_optimizer/price_tiles.py:329 BOOLOP`: pinned by `mutation-autofix`; KILLED by tests/finite_boundary.py

## Red checks

- `tests / closures`: prepr marks it red, by the owner's ruling, because its closures step was skipped (`PREPR_SKIP_CLOSURES=1`), not because a closure measured wrong. The head at `59d12fde31` only rewords four existing checks inside `tests/features.py`. It adds no file, no import and no call edge, so no closure can move. `closures-autofix` is the detector that covers the pull request; nothing further to build.

- `tests / mutation`: predicted red by `prepr.sh`'s step 6d at 6c043c30e7, and again on `ledger` when `3a451a6dbd` was folded onto origin/main `6ece58f66e` (`STALE PIN price_model.py:_is_day BOOLOP c0323336`, main's pin on the line this branch replaced). Cured at `b93482d32b`: e351bc5a9c deletes that pin, and b93482d32b pins the 11 added sites (`## Head`). Scoped `prepr.sh` at `b93482d32b` prints `CI PREDICT: no closures, fast, governance or instrument red predicted against 6ece58f66ebf`. The cheaper detector exists and ran before the handoff: `tools/pr/ci_predict.py` inside `prepr.sh` (30 s, standing cost per prepr run). Nothing further to build.

- `governance / instrument-self-tests`: a merge-base red, the owner-only canary and the self-tests outside `tools/audit/seat/`, cured on main by #4209; this diff does not reach it. Not owed.

## Forward-carry

none

## Friction

- prepr-closures: cost: the scoped prepr runs with `PREPR_SKIP_CLOSURES=1` under the owner's ruling (triage s6-batch194 P616), so it predicts `tests / closures` red and the body answers it. Carry: dismissed: the ruling's own cost, covered by closures-autofix

- features-freeze: cost: the `null control (laundering)` check in `tests/entities.py` assumes the live `tests/features.py` sits within one line of its frozen `lines`. A head that nets the file two or more lines below the cap fails that check, although the freeze itself passes. This head therefore stops at the cap rather than below it. Carry: dismissed: no rule is broken at this head. The check reads the cap and the live file, not a fixed figure, so a re-record down moves both together.

- frugal-routing: cost: the session's inline-read budget (5 operations per prompt) refused reading this seat's own scratch logs and running `tests/structure.py`'s report, so each was re-run through a subagent; it bears on no repository rule. Carry: dismissed: a session plugin outside the repository

- pin-killed: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` at a4cacf7c98 first refused the stale pin `killed_by/store.py/@module.BOOLOP.5a80543e` (the replaced day rule), deleted in 3a451a6dbd; its re-run was stopped by this environment's 30-minute background limit before it finished (the all-driver run's `tests/features.py` baseline alone took 883 s). The run restricted with `--scripts tests/finite_boundary.py`, the one driver that kills every site, finished in minutes and pinned all 11 (b93482d32b). Carry: dismissed: `--scripts` already narrows the run; no instrument is missing

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


