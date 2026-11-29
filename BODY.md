**Release defect, v10.1.3 to v10.1.9: the Grid peak-tariff options page cannot be saved untouched on an install whose stored measurement window is not an int.** Nightly `nightly-ha (stable)` and `nightly-ha (2025.2.0)` have failed `a5:pages_ok [raised=['grid:InvalidData']]` on every schedule since 2026-11-23 (45091355082 through 46208530028), on both cores, so no Home Assistant release caused it.

**A second release defect, built here as the same invariant (item 4): since c2e92006d3e (2026-09-10, so v10.1.2 to v10.1.9), an untouched Comfort save replaces a stored weekend or holiday comfort value with the weekday value.**

Cause: 90c577f1f8 (`number_repairs`, first released in v10.1.3) parses `peak_tariff_window_minutes` with `finite_float`, so the migration stores a text window `'60'` as `60.0`. The grid page renders the window's select default as `str(stored)`: `'60.0'`, which is not one of the select's options `['15', '60']`. Real Home Assistant refuses it ("value must be one of ['15', '60']", measured on 2026.9.3), so an untouched Save of the page is `InvalidData`, against the page's own invariant (`_StoredValuesAlwaysFit`: a page can never be blocked by a value already on disk). Reach: the options save has stored an int since 2026-08-22 (#14), the DSO catalog writes ints, and no service writes the key, so an install reaches the defect only by holding a text or float window when it migrates; the nightly seed holds the select's text default, and every install that migrated with one holds `60.0` today and migrates no further.

Fix, both halves:
1. `entry_config.py`: the window parses as whole minutes (`_whole`), as the grid save stores it, so the migration now stores `'60'` as `60`.
2. `grid_fee.py`: `peak_window_shown` renders any stored whole number as its option text, and anything else as the default, so installs already holding `60.0` are unblocked without a second migration. It and `PEAK_WINDOW_OPTIONS` live in the peak-tariff module, and `config_flow.py`'s grid row calls them through its existing `grid_fee` import, so `config_flow.py` (past `MODULE_LOC_LIMIT`) moves by no line and `module_excess_loc` stays at its budget.
3. `tests/nightly_ha.py`: `option_resubmit` posts a `_Computed` row as the form shows it, as the frontend does; it had posted the stored value, which a select refuses once the value is an int.
4. The same invariant on the Comfort page (found while census-reading the `_Computed` rows, built here as the same seam): the eight weekend and holiday rows showed a value computed from the weekday key even when their own key was stored, so an untouched Comfort save replaced a stored weekend 20.5 with the weekday's 21.0. Present since c2e92006d3e (2026-09-10), so in every release from v10.1.2 (measured) to v10.1.9. Each row now reads its own stored key first and follows the weekday only while unstored, which `_omit_unstored_computed` already assumes. `config_flow.py` moves by no line (eight rows edited in place).

Alternatives that lost: (b) alone leaves every `60.0` install blocked; (a) alone makes the grid save move the stored bytes (`60.0` to `60`) on every migrated seed, which `a5:byte_unchanged` reads as a moved setting.

## Head

`5c8f751960096018b0be30ffe5295b8a767abe40`, on the PR head `a378e8d806` (github-actions[bot] `ci: pin killed mutants`, kept: its pin of `grid_fee.py/peak_window_shown.RETURN_DEL`), which follows `22fe4b9e65` (delivery row) and `eb6a06bab5` (merge of origin/main `456613c0cf`) over `7732abdd97` (the grid window) and `c142c86d65` (the Comfort rows). `5c8f751960` repairs the review block at `22fe4b9e`: the stored-window loop now checks the option each stored value shows, not only that the untouched submit is accepted.

## Mutation proof

`tests/config_flow_steps.py`'s new section `options: the nightly seed after migration saves every page untouched`, run alone (driver `run_section.py`, scratch; the whole script is the gate's):
- M1 the window parse back to `finite_float`: `FAIL the migration stores the window as the whole number the grid page's save stores [stored 60.0]`
- M2 the renderer (`grid_fee.peak_window_shown`) back to `str(current.get(...))`: 5 FAIL, `a stored window 60.0 / 15.0 / 45 / nan / True shows a grid page whose untouched submit is accepted`
- M4 the harness posts the stored value again: `FAIL every options page's shown schema accepts the a5 resubmit of the migrated entry [refused ["grid: ..."]]`
- M3 (the renderer's bool guard dropped) survived: `True` renders `'1'`, no option, so the default shows either way; the guard was redundant and is deleted, not pinned.
- The renderer's whole-number normalisation (`grid_fee.py:118`, `shown = str(int(minutes)) if minutes.is_integer() else ""` mutated to `shown = str(stored)`; the reviewer's M3), whole `tests/config_flow_steps.py` at `5c8f751960`: mutant `2 of 756 checks FAILED`, `FAIL a stored window 15.0 shows the option '15' [shown '60']` and `FAIL a stored window '15.0' shows the option '15' [shown '60']`, rc 1; unmutated `ALL 756 checks PASSED`, rc 0. At `22fe4b9e` this mutant survived (746 of 746): the loop checked only that the untouched submit was accepted, which the default also passes. The expected option per stored value is written out in the test (`60.0`/`60` -> `'60'`, `15.0`/`'15'`/`'15.0'` -> `'15'`, `45`/`nan`/`True`/`None` -> the default `'60'`), not derived from the renderer.

The Comfort rows, section `options: a stored weekend or holiday value survives an untouched Comfort save` run alone (driver `mutate_weekend.sh`, scratch): one mutant per row, that row alone back to `cur.get(<weekday key>, <default>)`; all eight KILLED, each by `FAIL the Comfort page shows each stored weekend and holiday value, and an untouched save keeps it` naming that row's key (e.g. `{'holiday_day_end_hour': (21, 22, 22)}`, stored/shown/saved).

## Null control

- origin/main `b34a7a2386`, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `7 of 744 checks FAILED`, all seven in the new section (every other check passes); this head: the section 16 of 16, the existing `nightly_a5_resubmits_fit_every_page` 5 of 5.
- In the section: the pre-migration seed passes (`precondition: the seed stores the window as text and the migration rewrites it`), and a posted `'60.0'` is still refused (`null control: the grid schema refuses a posted window that is not one of its options`), so the read can refuse.
- The Comfort rows at origin/main: `FAIL the Comfort page shows each stored weekend and holiday value, and an untouched save keeps it [(stored, shown, saved) {'comfort_temp_day_weekend': (20.5, 21.0, 21.0), 'comfort_temp_night_weekend': (20.0, 19.5, 19.5), 'day_start_hour_weekend': (9, 7, 7), ...}]`, all eight rows. In the section: an unstored weekend row still shows the weekday value and the save stores no weekend key (`null control: an unstored weekend row shows the weekday value and the save stores none`), so the read tells a stored row from an unstored one.
- Real Home Assistant 2026.9.3 `SelectSelector(options=['15','60'])`: `'60'` accepted; `60`, `60.0` `expected str`; `'60.0'` `value must be one of ['15', '60']`.

## Figures

- Census of the class (step 8): `_OPTION_FIELDS` rows whose widget is a `SelectSelector` and whose key is in `number_repairs`' `_DEFAULTED_NUMBERS` set: 1 of 19 select rows, `grid peak_tariff_window_minutes` (closed here). Control through the same predicate: 96 `NumberSelector` rows on repairable keys. Command: `select_census.py` (scratch), over `config_flow._OPTION_FIELDS` and `fields(entry_config.EntryConfig)`.
- Scope: `python3 tests/closure.py select --files <the five files>`: `MODE: SCOPED -- 29 script(s) run, 6 scoped out`.
- `5c8f751960`: `tests/config_flow_steps.py` `ALL 756 checks PASSED` (746 at `22fe4b9e`, plus nine shown-option checks and the `'15.0'` row's submit check). At the first cut: `tests/structure.py` rc 0 (`module_excess_loc` at its budget; the first cut, with the renderer in `config_flow.py`, read `FAIL module_excess_loc 21619 > 21598 (+21)`, paid by the move); `tests/doc_claims.py` `ALL 445 checks PASSED`.
- The scoped `tests/run.sh` on this box, at the first cut: 12 of 29 scripts concluded, then stopped for machine load (load average 105, swap 2.3 of 3 GB): ok `env_drift.py --claims-only` and `--all`, `closure.py selftest`, `validate.py`, `edge.py`, `backtest.py`, `arch_score_head.py`, `boost_drift_replay.py`, `plan_view.py`, `card_drift.mjs`; red `optimality.py` (`one|summer_negative|shoulder: a recorded claim still has a gap`, the arm64-only stale claim its source records) and `card.mjs` (node `JavaScript heap out of memory`, the box). Neither reads a line this diff moves; CI's gate is the authority for the rest.

## Red checks

none at this head. The red it repairs is Nightly `nightly-ha` (not required). Cheaper detector: `tests/config_flow_steps.py`'s a5 sweep already applied every page's shown schema in the PR gate, but over a fresh stub entry no migration touched, so 90c577f1f8's PR could not see it; the new section drives the production `async_migrate_entry` over the nightly's own seed, in the PR gate, for the seconds one migration and 25 page renders cost.
- `tests / mutation` at 7732abdd974a: red by construction on the 1 site(s) under `## Unpinned sites`; mutation-autofix pinned that site at `a378e8d806` (`ci: pin killed mutants`), so it is expected green at this head; not re-read here.

## Unpinned sites

- `custom_components/heatpump_optimizer/grid_fee.py:118 RETURN_DEL`: killed; pinned by mutation-autofix at `a378e8d806` (`grid_fee.py/peak_window_shown.RETURN_DEL.c828efc7.json`). With the return deleted, the section `options: the nightly seed after migration saves every page untouched` fails 10 of 16 checks, starting with `FAIL every options page's shown schema accepts the a5 resubmit of the migrated entry`.
- `grid_fee.py:118` whole-number normalisation (`str(stored)` mutant, the review block at `22fe4b9e`): killed at `5c8f751960` by `FAIL a stored window 15.0 shows the option '15' [shown '60']` (evidence under `## Mutation proof`); not in the ledger, so the nightly ledger pins it at its first draw if the mutation operator draws it.

## Forward-carry

none

## Friction

none
