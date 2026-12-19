STATUS: READY

# Pre-work for #4491 — lost pyranometer with no Open-Meteo holds the last irradiance

- Base SHA (origin/main when branched): `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34`
- Code head SHA measured: `2562ffbd24d63764dea15cf1d6d15a91392b26a1` (this file's commit sits on top and touches no code)
- Measured: 2026-12-19, Linux sandbox, `date -u` at write: Sat Dec 19 ~22:15 UTC
- Diff (three-dot from the base): `coordinator.py` 32 lines (net -2), `payload.py` +3/-2, `tests/features_inputs.py` +80/-2

## The fix

`coordinator.py:_update_current_state`, solar block. When a source is configured (the sensor
reading's `problem != "not_configured"`, or `self._open_meteo is not None`), the value is
recomputed every cycle: the sensor's `ok_value`, else Open-Meteo's `current_irradiance`,
else `None`. `self._solar_radiation` (what gets published) takes that value. `state.solar_radiation` takes `0.0` when
it is `None`, the unknown irradiance that `thermal_model.is_sunlit_interval` already reads as
no sun. An install with no source configured is untouched, so the 0.0 default and the goldens stay as they were.
Readers adjusted:
- `_build_data_dict`: `solar_heat_gain` is `None` when the irradiance is `None` (it is derived
  from the refused reading). The sensors go through `_PayloadNumberMixin` / `or 0.0` and already handle `None`.
- `_weather_series` no-forecast branch reads `_current_state.solar_radiation` (always a float)
  instead of the attribute, which can now be `None` (it would otherwise fill the solve's irradiance row with `None`).
- `payload.ThermalView.solar_radiation` / `solar_heat_gain` typed `float | None`.

Alternatives considered:
- Keeping `state.solar_radiation` as `None`: `ThermalState.solar_radiation` is a `float` fed to the model
  step everywhere, so widening it touches the model and its learners for no gain over the documented 0.0 convention.
- Resetting to 0.0 for the published value too, which is what the issue's perturbation does: that publishes a fabricated
  measurement of darkness. The issue's suggested fix (None, sensor unavailable) wins.
- Clearing for installs with no source: this would change every golden that publishes 0.0 with no source, which the
  D12 null control forbids, and no refused reading exists there.

## Harness, before and after

Harness: `$EXPORT/harnesses/dev/audit/rounds/round12pre/D1-k2/E/solar_holdover.py` from
`refs/heads/r12pre/find/D1-k2` @ `fb9314f0bc9a0f106a77e31480ad3aa04577e3be`, file sha1
`fe5e9dba3036284872c09f49d238d4c6d72cdecf`, copied to `dev/audit/rounds/round12pre/D1-k2/E/`
(untracked, excluded locally), run from the worktree root:

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/solar_holdover.py

| arm | base 346ae68de9 | head 2562ffbd24 |
|---|---|---|
| held_published_unavailable | 25 | 0 |
| sunlit_dark_unavailable | 25 | 0 |
| held_published_stale | 25 | 0 |
| sunlit_dark_stale | 25 | 0 |
| held_published_null (null control: the sensor reports 0 at night) | 0 | 0 |
| sunlit_dark_null (null control) | 0 | 0 |

Rule: count of 25 half-hourly dark cycles (18:00-06:00 UTC) after the sensor stops where
`data["solar_radiation"] == 650.0` and where `is_sunlit_interval(_current_state.solar_radiation)` is True.
thread_factor 1.000 at both ends; load1 0.89 at the base and 0.85 at the head.

## Failing test first

`tests/features_inputs.py`, section `#4491: a lost irradiance source clears the value derived from it, never holds it`
(3 checks). `tests/features.py` is frozen (`features_freeze.py`; `open_meteo` is an `inputs`-seam
module), so the checks go in the inputs seam script and `tests/features.py` is byte-identical to the base.

- With base production files (`git checkout 346ae68de9 -- coordinator.py payload.py`), this branch's test: `3 of 160 FEATURE CHECKS (inputs) FAILED`:
  published 650.0, gain 3.185, state 650.0; Open-Meteo silent gives 650.0; forecastless solve row [650.0, 650.0].
- At the head: `ALL 160 FEATURE CHECKS (inputs) PASSED`.

D12 rows the checks drive (the axes the diff reaches: sensor configured or not × sensor live or lost × Open-Meteo absent, answering or silent × forecast absent):
sensor lost with no Open-Meteo → None, state 0.0, gain None; sensor lost with Open-Meteo at 80 → 80/80; sensor lost with Open-Meteo silent → None/0.0;
live sensor → 650/650; no source → 0.0, gain 0.0 (the null row); lost sensor with no forecast → solve row [0.0, 0.0].
Not driven: no sensor with Open-Meteo configured but silent. It now publishes None where the base held the last Open-Meteo value. It is the same code path as "sensor lost, Open-Meteo silent".

## PROOF

`tools/audit/seat/mutant_run.py --probe --in-place --diff 346ae68de9...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`:

    PROOF custom_components/heatpump_optimizer/coordinator.py:7117 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit

Also PROOF on the fix's predicate and body: 6603 GUARD_OFF, 6605 GUARD_OFF, 6608 CONST_SWAP, 6604/6606/6607/6608 STMT_DEL,
3849 CONST_SWAP, 3849 STMT_DEL; 7113 and 7687 STMT_DEL are PROOF with a rule-C advisory (a neighbouring line).
By hand, with `tests/typing_ruler.py` as the killing check, all killed:
- `coordinator.py:3849 LINE_REVERT` (annotation `float`): mutant_run reports SURVIVED; typing census `by_code[assignment]` +1.
- `payload.py:850 STMT_DEL`: `typeddict-unknown-key` +1.
- `payload.py:851 STMT_DEL`: `typeddict-unknown-key` +1 and `call-overload` +1.
- Reverting the two `payload.py` lines to `float`: `typeddict-item` +2 (the red this branch first hit).
The copy-tree mode with `tests/features.py` as the command came back VACUOUS (rule B): features.py exits 1 in the archive copy. Not chased; the in-place runs above replace it.

## Tests run (local, `PYTHONPATH=tests/hastub`)

Scope: `python3 tests/closure.py select --diff 346ae68de9...` → `MODE: SCOPED -- 37 script(s) run, 6 scoped out`.
All green at the final code head, or at an earlier head where only test files changed afterwards:
features_inputs (160), entities (3238, at 2562ffbd24), features (6489, run before features.py was restored to base),
golden (`GOLDEN_MODE=drift GOLDEN_REF=346ae68de9`: NO UNCLAIMED DRIFT, 57 scenarios; NO STALE FIXTURE),
env_drift, guard_pins (606), finite_boundary (138), doc_claims (476), debug_collect (200), typing_ruler (9+12),
solar_alignment, arch_score_head (18), assistant, backtest, block_duty, boost_drift_replay, boost_duration,
config_flow_steps (1039), cycle_lane, deployment_shape, edge, features_actuation/cycle/dhw/model/surface/plan,
manual_plan, optimality (97), plan_view, validate, wood_advisor, card.mjs, card_drift.mjs.
Not run locally: `stress.py` (CI's mutation lane), `harness_headers.py` (needs the measuring lease), `structure.py` (see below).
The scoped set was taken before `payload.py` changed. The round-12 fixer re-runs `closure.py select` at the head.

`python3 tests/structure.py`: rc 2, **4 metrics IMPROVED and not recorded**, no violation:
class_excess_loc 16409→16407, max_class_loc 7439→7437, module_excess_loc 21492→21490, seam_cut_total 416→414.
`tools/audit/archscore/score.py --diff 346ae68de9`: `Architecture score: dS +0.0034 IMPROVES` (coord_footprint 2518→2512).

## Class enumeration (fixer.md step 8)

The issue's rule, run over `_update_current_state` (lines 6525-6737 at the head):
`awk 'NR>=s && NR<e && /if .*\.ok/' coordinator.py`. Seams it returns:
- 6549 outdoor: `elif` falls back to the forecast; with neither, the value is held from `replace(prior)`. Not dispositioned here (unverified candidate).
- 6561 floor return: `_floor_return_temp` is held, but marked by `reading_ok` (in READING_SOURCES). Already flagged.
- 6570 lower floor: has an `else`. Closed.
- 6581 mixing-valve target: held after the first read. The existing check in features.py pins only "unreadable leaves the default", before any read. Unverified candidate.
- 6614 DHW: `_dhw_temperature` is held and published through `data` (line ~7727). Unverified candidate.
- 6706, 6713: reads, not writes. Out of the class.
- Solar (6602, this diff): closed.
The three unverified candidates are not filed (CLAUDE.md: fix, verify, then file). The round-12 seat either verifies them with a harness or carries them by `finding-propagation.md`.

## What the round-12 fixer must still do to open the PR

1. Delete this `PREWORK.md` (an unclassified new file: `tests/entities.py` would refuse it as forcing FULL).
2. Record the 4 improved structure rows: `python3 tests/structure.py --record`, naming the rows in the **commit** message.
   This branch could not, because the pre-work seat may not edit `*_budgets.json`. These rows move down only; no raise is needed.
3. Re-take the scope at the head and run what it names, plus `prepr.sh` (`PREPR_SKIP_CLOSURES=1`), on a committed tree.
   Confirm CI's closure lane accepts the new section in `features_inputs.py`; it is an existing seam script, so `case_select` needs no new entry.
4. Write the body to `.github/PULL_REQUEST_TEMPLATE.md`: `Closes #4491`, the figures above re-stamped against the then `origin/main`, PROOF line, D12 rows, step-8 seams.
5. Disposition the three unverified seams above (outdoor, valve target, DHW): verify each with a harness or carry it, never file it unverified.
6. Root cause (`defect-root-cause.md`): this defect reached released versions, so the issue owes a **Root cause** section from a separate seat.
   This seat did not write it.
7. Hand off through `handoff/<topic>` + `seat/body_push.sh`, authored as `hpo-author` via `tools/pr/app_push.sh`.

No budget raise and no policy-file change is needed.
