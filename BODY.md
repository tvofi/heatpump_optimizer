Fixes the money and tariff pricing seams (group `R12-SEAM-money-tariff`), and with this head the block `class-open` of the review of `b779d7ff06125550829c748155dcf24762bde539`: the refused-price-row warning (#4502) repeated on both scenario reads of every update cycle.

Closes #4653, Closes #4663, Closes #4659, Closes #4692, Closes #4665, Closes #4439, Closes #4725, Closes #4489, Closes #4502.

This head, over `b779d7ff06`:

- Merges `origin/main` `ed93672c04138000de371b57df5c5c09f228bab3`. One conflict, in `tests/guard_pins.py`'s `main()`: both pin blocks stay.
- `scenario_savings._entity_price_check` and `_resolve_entity_price` hand `log_held` an owner and a latch key each. The owner is the config entry, the one the main feed's `pull_prices` call uses. It is a required keyword from `coordinator` through `scenario_offer` to `scenario_savings`, so a caller that forgets it raises instead of logging every cycle.
- Two scenario keys, both apart from the main feed's `implausible_price_rows`: the rows are judged as published and again after the currency factor, and under one key each judgement clears what the other raised.
- `tests/entities.py` gains `R12 N-log-flood barrier owners`, which refuses a latched log call with a missing, `None` or throwaway owner. The R10 barrier trusts `log_held` and could not see one.
- `grid_fee.FeeRule.coverage` and `_segment_covered_seconds` take elapsed seconds from `drift.utc_elapsed_seconds`. Main's new `P2 owners: elapsed_seconds_owner` rule (R12-SEAM-kernel-time) refuses both sites, and the merge raised no text conflict there.
- `tools/audit/product_reads.py` lists `price_model` in `HOLD_MODULES`: the module has held a `log_held` site since this PR.

## Re-cut

Replaces the round 6 text. Every figure below names the head it was taken at.

## Head

`f51da01d7341e4b34f786e310b3f320f4aa41e08` is `b412deb6` with #4909's `30cde02f` (one comment split) merged in by the repository's merge drivers, with no hand resolution.

`b412deb6308edc172671324c68ea7ce0201dc0e9` is `bf5d14ad` with #4909's fix `ab8f1d38` merged in by the repository's merge drivers, with no hand resolution.

`bf5d14ad4974c87196276ca2c7076dc10850ffee` is the merge5 head with nzone-schema's `dba91e16` merged in by the repository's merge drivers, with no hand resolution.

`a310eb6b9237bfab7ce911ee8d650629a278d17a`

One merge on `7ab0ecbfde0587eee69868e72da4867e4eb9759b`: #4858's new head `a105b98f710ae1b668334268a5dfdd42686d2e19`, which adds #4908's `1a9285d3d9af805f185e58afab0afbb2e6dfa2af`. No hunk was resolved by hand; `tests/closures.json` and `tests/structure_budgets.json` were resolved by the ledger merge driver, and the merged tree measures exactly those values. Every other line this change adds or removes is the same before and after the merge. Structure rows here, none above main: `class_excess_loc` 16115, `max_class_loc` 7264, `module_excess_loc` 21266, `in_function_copies` 4.

The head before, `7ab0ecbfde0587eee69868e72da4867e4eb9759b`: one merge on `b78926586bb6afa28a597de5492095993d20be1a`: #4858's `65379a9f5dfe4ba7e7ef00e3d256c970414e343d`, which holds #4845, #4880, #4879 and #4909 (R12-EVAL-regret-installs) on main `29be5a78490e575a46c17cc2798f3d868a6f12c8`, now the merge base. #4854's rebuild and #4855 come with it; #4878 and #4859 are on main. Merge this after all of them; until then this diff against main carries their changes too. Two places were resolved by hand:

- `price_model.py`, `prices_from_tibber_payload`: #4858 turns the row loop into one comprehension and this diff passes the rows through `_keep_plausible_rows`. The comprehension builds the rows and the filter reads its result, as before.
- `tests/features_surface.py`: each side had appended a section at the end; both are kept, #4502 first and D6-s6-01 after it.

`coordinator.py` merged without a conflict; the capacity curve's cap keeps #4859's `power_for_heat_kw` with this diff's COP. `tests/closures.json` and `tests/structure_budgets.json` were resolved by the ledger merge driver. Structure rows on the merged tree, none above main or either parent (in brackets, `b78926586b` and #4858): `class_excess_loc` 16127 (16172, 16159), `max_class_loc` 7264 (7326, 7290), `module_excess_loc` 21279 (21319, 21298), `in_function_copies` 4 (4, 6).

The head before, `b78926586bb6afa28a597de5492095993d20be1a`:

It stands, in this merge order, on `handoff/r12-fix-4854-rebuild3-a` (`96442c2172`, which replaces #4854), #4855 (`b1ba6677b1`), #4878 (`db35ec77`) and #4859 (`c8e0dd05`): merge it after all four. #4876 is on main. Five merges on the reviewed head `bf9422e6b2e7f93b3161f231a8523943483e6e47`: `d1ef5a7add`, `ff96729efb`, `4d0e69705f` (the first two pull requests), `76bca83d60` (#4878, no conflict) and `b78926586b` (#4859).

- `coordinator.py`, the capacity curve's cap, against #4859: this diff's COP, read at the curve's own 3 degree bin, goes into #4859's `power_for_heat_kw(model.params, cop_i, float(entry[0]))`, which divides the heat by it. The old call, which was handed heat per COP, is gone.
- `coordinator.py`, `_known_prices_for`: this diff's delegation to `price_model.known_prices_for` stays. #4872 had meanwhile changed the body this diff moved: a row is read through its own `total`, not through `_raw_value`'s fallbacks (#4687). The moved body takes that line. Neither side of the conflict taken alone keeps both changes.
- `tests/features_cycle.py` keeps both sides' sections; `HOLD_MODULES` of `tools/audit/product_reads.py` is the union of both lists.
- `dev/audit/config/class_ratchet.json` holds what #4876 (`dc840245bf`) and #4878 (`db35ec77`) record: every class entry equals one of theirs, except `N-staleness`, which is #4855's 14.

The production patch id moves from `bfe324074f265e14` to `9085aa7263e6f721` (`git diff <base> <head> -- custom_components | git patch-id --stable`, base `c5f7feb5d6` before; `96442c2172` to `d1ef5a7add` after, where #4872's line comes in). The changed lines differ only in that function: the removed body is #4872's, and the added one reads `total` and says so.

Structure rows on the merged tree, none above either parent: `class_excess_loc` 16172 (`76bca83d60` 16251, #4859 16227), `max_class_loc` 7326 (7327, 7380), `module_excess_loc` 21319 (21400, 21371). `in_function_copies` is 4 (7, 7).

What follows describes the head before this merge, `bf9422e6b2`.

Two merges and one test commit on the reviewed head `2d2ca932db863a4ad218389e55808f2145f02cb9`:

- `48b49260def405667f0bb7c206fccb33c0660846` merges #4878's final head `feae23286e690b65e753cc9f2f0a34cee622cc12`. One conflict, the `measured_at` line of `dev/audit/config/class_ratchet.json`: #4878's value `0607c41b14` stays. All 27 classes of both sides are in the file; `P1` stays at 75.
- `43f8dba9a39b3a437bbcbbbee368910bae017a53` merges origin/main `c5f7feb5d66f9d74a1dc840311f0cd9e0764348d`. One conflict, in `tests/features_surface.py`: this PR's `#4502` block and main's `#4480` block both stay, in that order.
- `bf9422e6b2e7f93b3161f231a8523943483e6e47` answers two reds of that merge, no production line:
  - `tests/entities.py`, `R12 N-log-flood barrier owners`: main's `store.py` latches on `self._issue_hass`, a spelling the census did not list. It is the store's required `hass` argument, bound once in `__init__`, so the list names it. The census then refuses nothing over 85 calls, and refuses a planted `None` in the same call.
  - `tests/doc_claims.py`, the comment ratchet: a sentence over 40 words in `tests/harness_headers.py`, from #4888's commits that this branch carries. It takes the wording of #4888's head.

No numeric row of any `*_budgets.json` is above origin/main's or the reviewed head's. `class_excess_loc` is 16294, main's reduction and this PR's together. #4870, #4876 and #4878 come first in the merge order.

The runs on that head are under `### At bf9422e6b2`. The other figures were taken at the earlier heads they name, or at `2ac6510a6fa4ad7638102fa55eebd1ab5d1e1192`.

## Review answers

To the verdict at `probe/pre-4809-b779d7ff`:

- Blocking finding 1, the unlatched scenario warning: fixed here as a class, see `## Figures`. Carry: dismissed: fixed here
- Prior finding 1, `_keep_plausible_rows` on the scenario path: the same fix. Carry: dismissed: fixed here
- Prior findings 2, 3 and 4: resolved in the verdict. Carry: dismissed: resolved already
- Note `ci-pending`: that head's run then went red on `governance / instrument-self-tests`, answered under `## Red checks`. Carry: dismissed: answered here
- Note `inherited-red`, `tests/class_ratchet.py` on `N-swallowed-failure`: that script exits 0 on this merge with main. Carry: dismissed: green here
- Note `crash-kill`, the `_fetch_tibber_prices GUARD_OFF c2e79d53` pin dying on the stub: unchanged. Carry: dismissed: killed, stub detail only
- Note `barrier-blind-spot`: closed by `R12 N-log-flood barrier owners`. Carry: dismissed: fixed here

## Mutation proof

At `b78926586b`, `known_prices_for` read back to `_raw_value(entry)`: the `#4687` check of `tests/features_plan.py` turns red (`got=[1.25, 9.99]`), 1 of 391.

Each edit alone in a scratch export of the tree, driven by the new `#4502` block of `tests/features_surface.py` and by the owner census of `tests/entities.py`:

| edit | repeated-cycle checks | owner census |
|---|---|---|
| none | pass | pass |
| `_entity_price_check` passes no owner (the fix's revert) | 2 of 2 fail | refuses it |
| `_resolve_entity_price` passes no owner (the fix's revert) | 1 of 2 fails | refuses it |
| both scenario judgements under one key | 2 of 2 fail | pass |
| the published judgement under the main feed's key | 1 of 2 fails | pass |
| `coordinator._record_accuracy` passes `owner=None` | pass | refuses it |
| a comment-only edit | pass | pass |

Against the unfixed merge `0d57b250282` the census refuses exactly the verdict's two seams, `scenario_savings.py` `_entity_price_check` and `_resolve_entity_price`.

`python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 1 --timeout 300 --scripts tests/guard_pins.py,tests/features_surface.py`: `PIN KILLED: 3 pinned, 0 left unpinned`; the comment-only control survived both scripts.

## Null control

- A clean scenario price series: 0 records over 24 cycles before and after the fix, and at `origin/main`.
- `tests/features_surface.py` holds a main-feed latch on the same owner through a scenario spell: it is still held afterwards, and the scenario logs its own WARNING and INFO.
- The census's planted module: a caller naming its owner at each relay is accepted; seven others (no owner, `None`, `None` by position, a defaulted relay, `self if r else None`, `object()`, a relay passed as a value) are refused.

## Figures

At this head, against origin/main `29be5a78490e575a46c17cc2798f3d868a6f12c8`, 2026-12-24, each exit 0:

- `python3 tests/structure.py`: every row at its budget.
- `python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=24 void=1 failed=0`.
- `python3 tests/closure.py no-copies` and `python3 tests/env_drift.py --claims-only 29be5a78`.
- The D5 and D6 unit count: D5 `s2` 4227 of 4500.
- `python3 tests/features_surface.py` at `7ab0ecbfde`, the file merged by hand there: `ALL 910 FEATURE CHECKS (surface) PASSED`; not repeated here.
- No other suite was run here after the merge; the rest is left to a cloud run and to CI.

At `b78926586b`, 40 scripts:

- `python3 tests/arch_score.py`: exit 0, `ALL 280 ARCHITECTURE SCORE CHECKS PASSED`
- `python3 tests/arch_score_head.py`: exit 0, `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `python3 tests/assistant.py`: exit 0, `ALL 174 assistant checks PASSED`
- `python3 tests/backtest.py`: exit 0, `ALL 25 BACKTEST CHECKS PASSED`
- `python3 tests/block_duty.py`: exit 0, `ALL 285 BLOCK DUTY CHECKS PASSED`
- `python3 tests/boost_drift_replay.py`: exit 0, `ALL 46 BOOST DRIFT CHECKS PASSED`
- `python3 tests/boost_duration.py`: exit 0, `ALL 72 BOOST DURATION CHECKS PASSED`
- `node tests/card.mjs`: exit 0, `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs`: exit 0
- `python3 tests/class_ratchet.py`: exit 0, `RESULT classes=27 controls_run=24 void=1 failed=0`
- `python3 tests/config_flow_steps.py`: exit 0, `ALL 1041 checks PASSED`
- `python3 tests/cycle_lane.py`: exit 0, `ALL 25 checks PASSED`
- `python3 tests/debug_collect.py`: exit 0, `ALL 201 DEBUG COLLECT CHECKS PASSED`
- `python3 tests/deployment_shape.py`: exit 0, `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `python3 tests/doc_claims.py`: exit 0, `ALL 478 checks PASSED`
- `python3 tests/edge.py`: exit 0
- `python3 tests/entities.py`: exit 0, `ALL 3295 ENTITY CHECKS PASSED`
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all b1ba6677b1`: exit 0
- `python3 tests/features.py`: exit 0, `ALL 6487 FEATURE CHECKS PASSED`
- `python3 tests/features_actuation.py`: exit 0, `ALL 227 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `python3 tests/features_cycle.py`: exit 0, `ALL 17 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 tests/features_dhw.py`: exit 0, `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED`
- `python3 tests/features_inputs.py`: exit 0, `ALL 207 FEATURE CHECKS (inputs) PASSED`
- `python3 tests/features_model.py`: exit 0, `ALL 438 FEATURE CHECKS (MODEL SEAM) PASSED`
- `python3 tests/features_plan.py`: exit 0, `ALL 391 FEATURE CHECKS (PLAN SEAM) PASSED`
- `python3 tests/features_surface.py`: exit 0, `ALL 872 FEATURE CHECKS (surface) PASSED`
- `python3 tests/finite_boundary.py`: exit 0, `ALL 153 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/frontend.py`: exit 0, `ALL FRONTEND CHECKS PASSED`
- `python3 tests/golden.py`: exit 0
- `python3 tests/guard_pins.py`: exit 0, `ALL 647 GUARD PIN CHECKS PASSED`
- `python3 tests/manual_plan.py`: exit 0, `ALL 174 manual plan checks PASSED`
- `node tests/md_tables.mjs`: exit 0
- `python3 tests/open_meteo.py`: exit 0, `ALL OPEN-METEO CHECKS PASSED`
- `python3 tests/optimality.py`: exit 0, `ALL 97 OPTIMALITY CHECKS PASSED`
- `python3 tests/plan_view.py`: exit 0
- `python3 tests/solar_alignment.py`: exit 0, `ALL SOLAR ALIGNMENT CHECKS PASSED`
- `python3 tests/structure.py`: exit 0, `STRUCTURE RATCHET PASSED`
- `python3 tests/typing_ruler.py`: exit 0, `ALL 12 typing-ruler source checks PASSED`
- `python3 tests/validate.py`: exit 0
- `python3 tests/wood_advisor.py`: exit 0, `ALL 38 wood-advisor checks PASSED`
- `tests/stress.py` and `tests/harness_headers.py` are not run here: both bound CPU cost and need the machine to themselves. They are left to CI.
- The diff selects `MODE: FULL`; the scripts above are the ones #4854's and #4855's diffs select, and the rest is left to CI.

At the earlier heads named under `## Head`:

### At `bf9422e6b2`

With `PYTHONPATH=tests/hastub`, up to five at a time, `tests/stress.py` alone, against origin/main `c5f7feb5d6`:

- `python3 tests/structure.py`: exit 0, 29s.
- `python3 tests/features_surface.py`: exit 0, 96s.
- `python3 tests/env_drift.py --claims-only origin/main`: exit 0, 0s.
- `python3 dev/audit/harnesses/features_freeze.py --check`: exit 0, 34s.
- `python3 tests/closure.py selftest`: exit 0, 6s.
- `python3 tests/class_ratchet.py`: exit 0, 154s.
- `python3 tests/closure.py no-copies`: exit 0, 18s.
- `python3 tests/guard_pins.py`: exit 0, 17s.
- `python3 tests/features_inputs.py`: exit 0, 44s.
- `python3 tests/layout.py`: exit 0, 10s.
- `python3 tests/features_model.py`: exit 0, 53s.
- `python3 tests/typing_ruler.py`: exit 0, 33s.
- `python3 tools/pr/ci_predict.py --base origin/main`: exit 0, 73s.
- `python3 tools/audit/archscore/score.py --diff origin/main`: exit 0, 99s.
- `python3 tests/config_flow_steps.py`: exit 0, 37s.
- `python3 tests/env_drift.py --all origin/main`: exit 0, 342s.
- `python3 tests/features_cycle.py`: exit 0, 1s.
- `python3 tests/features_dhw.py`: exit 0, 1s.
- `python3 tests/features_actuation.py`: exit 0, 5s.
- `python3 tests/manual_plan.py`: exit 0, 8s.
- `python3 tests/finite_boundary.py`: exit 0, 143s.
- `python3 tests/validate.py`: exit 0, 40s.
- `python3 -I tools/audit/product_reads.py --self-test`: exit 0, 17s.
- `python3 tests/features_plan.py`: exit 0, 846s.
- `python3 tests/edge.py`: exit 0, 56s.
- `python3 tests/entities.py`: exit 0, 1381s.
- `python3 tests/features.py`: exit 0, 1253s.
- `python3 tests/optimality.py`: exit 0, 312s.
- `python3 tests/backtest.py`: exit 0, 104s.
- `python3 tests/deployment_shape.py`: exit 0, 4s.
- `python3 tests/plan_view.py`: exit 0, 1s.
- `python3 tests/doc_claims.py`: exit 0, 467s.
- `python3 tests/golden.py`: exit 0, 216s.
- `node tests/card_drift.mjs`: exit 0, 6s.
- `python3 tests/assistant.py`: exit 0, 4s.
- `python3 tests/block_duty.py`: exit 0, 14s.
- `python3 tests/boost_duration.py`: exit 0, 1s.
- `node tests/card.mjs`: exit 0, 166s.
- `python3 tests/boost_drift_replay.py`: exit 0, 251s.
- `python3 tests/solar_alignment.py`: exit 0, 1s.
- `python3 tests/wood_advisor.py`: exit 0, 1s.
- `python3 tests/debug_collect.py`: exit 0, 1s.
- `python3 tests/cycle_lane.py`: exit 0, 165s.
- `python3 tests/stress.py`: exit 0, 743s.
- `python3 tests/harness_headers.py`: exit 0, 183s.
- on plain origin/main `c5f7feb5d6`, `python3 tests/golden.py`: exit 0, 209s.
- on plain origin/main `c5f7feb5d6`, `python3 tests/doc_claims.py`: exit 0, 447s.
- `tests/entities.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, `tests/structure.py`, `tests/env_drift.py --claims-only` and `ci_predict.py` ran at the head, as did the card, `boost_*`, `block_duty`, `assistant`, `cycle_lane`, `solar_alignment`, `wood_advisor`, `debug_collect`, `stress` and `harness_headers` scripts; the others ran at the main merge `43f8dba9a3`, which differs from it in one allow-list entry and one comment.
- `tests/class_ratchet.py` ends `RESULT classes=27 controls_run=24 void=1 failed=0`, each class at its recorded count.
- `tests/stress.py` ends `ALL 136 STRESS CHECKS PASSED`: the sweep is 67.34x reference CPU against 68.54x, 1.0078x of main's on the same box.
- The score run reads `Architecture score: dS +1.9183 IMPROVES`.
- `python3 tests/closure.py select --diff <merge base>` reads `MODE: FULL`, because `.github/workflows/nightly.yml` differs from main. The scripts not listed here were not run at this head.
- The cloud run `ciproxy/4809-5a7fd4e2` failed `tests/golden.py` and `tests/doc_claims.py` at `5a7fd4e22427`; its log is not in the tree. Here `tests/golden.py` passes on this branch and on main. `tests/doc_claims.py` failed one check, the comment ratchet named under `## Head`, and passes now. The texts `'_BlockFloorCoord' object has no attribute 'entry'` and `Singular matrix` are printed by `tests/features.py`, which exits 0.

### At the earlier heads

- Records over 24 half-hour cycles, each reading the scenario through `pending_scenario_field` and `grid_view_bundle`, 24 hourly rows of which one is refused. A one-off probe, not in the tree; the same shape runs in `tests/features_surface.py`:

  | input | `origin/main` `ed93672c04` | merge without the fix `0d57b250282` | this head |
  |---|---|---|---|
  | one row at 5000 | 0 WARNING | 48 | 1 |
  | one row at 900, currency factor 10 | 0 | 48 | 1 |
  | one row at 5000, currency factor 0.001 | 0 | 48 | 1 |
  | no such row (null control) | 0 | 0 | 0 |

  The scenario price is the same in all three trees. `origin/main` logs nothing because it has no bound on a price row.
- The class, enumerated by `_r12_latch_owners` in `tests/entities.py`: every call in the package to `log_held`, `async_call_held` or a function relaying its own owner parameter to them. 82 calls, to those two and 15 relays. Two had no owner before the fix; all 82 now name the coordinator, the config entry, `hass`, a store object, or a relay's own `owner`. One reads `getattr(self, 'entry', None)` (`coordinator._pv_forecast`): the entry is set in `__init__`, so the default serves only a test double.
- `FeeRule.coverage` before and after the `drift.utc_elapsed_seconds` edit: 12000 seeded intervals over naive, UTC and five IANA zones around their 2026 offset changes, five rules each, 9733 intervals with a partial value: the same digest of the exact floats. One quarter costs 6.0 us after, 7.4 us before, on a loaded box: no slower.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +1.7154 IMPROVES`. With the coordinator itself as the owner it read `WORSENS (inadmissible: coord_footprint 2514->2596)`, which is why the entry is.
- `python3 -I tools/audit/product_reads.py --self-test`: `SELF-TEST passed (87 arms)`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against ed93672c0413`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. No golden claim; `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched.
- `python3 tests/closure.py select --diff ed93672c04138000de371b57df5c5c09f228bab3`: `MODE: SCOPED -- 38 script(s) run, 6 scoped out.` The runs, with `PYTHONPATH=tests/hastub`:
  - `python3 tests/arch_score_head.py`: exit 0, 89s.
  - `python3 tests/assistant.py`: exit 0, 4s.
  - `python3 tests/backtest.py`: exit 0, 85s.
  - `python3 tests/block_duty.py`: exit 0, 13s.
  - `python3 tests/boost_drift_replay.py`: exit 0, 275s.
  - `python3 tests/boost_duration.py`: exit 0, 1s.
  - `node tests/card.mjs`: exit 0, 189s.
  - `node tests/card_drift.mjs`: exit 0, 4s.
  - `python3 tests/class_ratchet.py`: exit 0, 91s.
  - `python3 tests/config_flow_steps.py`: exit 0, 36s.
  - `python3 tests/cycle_lane.py`: exit 0, 210s.
  - `python3 tests/debug_collect.py`: exit 0, 1s.
  - `python3 tests/deployment_shape.py`: exit 0, 2s.
  - `python3 tests/doc_claims.py`: exit 0, 251s.
  - `python3 tests/edge.py`: exit 0, 46s.
  - `python3 tests/entities.py`: exit 0, 1409s.
  - `python3 tests/env_drift.py`: exit 0, 147s.
  - `python3 tests/features.py`: exit 0, 1133s.
  - `python3 tests/features_actuation.py`: exit 0, 6s.
  - `python3 tests/features_cycle.py`: exit 0, 1s.
  - `python3 tests/features_dhw.py`: exit 0, 2s.
  - `python3 tests/features_inputs.py`: exit 0, 37s.
  - `python3 tests/features_model.py`: exit 0, 34s.
  - `python3 tests/features_plan.py`: exit 0, 754s.
  - `python3 tests/features_surface.py`: exit 0, 73s.
  - `python3 tests/finite_boundary.py`: exit 0, 163s.
  - `python3 tests/guard_pins.py`: exit 0, 11s.
  - `python3 tests/harness_headers.py`: exit 0, 188s.
  - `python3 tests/manual_plan.py`: exit 0, 7s.
  - `python3 tests/optimality.py`: exit 0, 240s.
  - `python3 tests/plan_view.py`: exit 0, 1s.
  - `python3 tests/solar_alignment.py`: exit 0, 1s.
  - `python3 tests/stress.py`: exit 0, 669s.
  - `python3 tests/structure.py`: exit 0, 37s.
  - `python3 tests/typing_ruler.py`: exit 0, 26s.
  - `python3 tests/validate.py`: exit 0, 33s.
  - `python3 tests/wood_advisor.py`: exit 0, 1s.
  - `tests/golden.py` is not run: drift mode checks its fixtures through `tests/env_drift.py --all`, against `ed93672c04`. The two scripts that measure the machine, `tests/harness_headers.py` and `tests/stress.py`, ran alone.
- `python3 tests/stress.py`, solver CPU of the whole sweep against its 68.54x budget, four runs alone on one box, alternating trees:

  | run | this head | `origin/main` `ed93672c04` |
  |---|---|---|
  | first | 66.77x | 65.90x |
  | second | 66.30x | 66.68x |

  The two ranges overlap, so the diff costs no measurable solver time; the script's own scenario-by-scenario comparison reads a median 0.954x and 0.984x of main's. The 71.38x read at `b779d7ff06` in the cloud test is a box difference: this box reads both trees under the budget. The head passes all 133 checks in both runs. Main alone fails 7, each `no baseline was captured`: there `origin/main` is the commit under test.

A persistent bad row that is still there after the entry reloads logs at DEBUG, not WARNING, because the entry keeps its latch. The main feed's warning already behaves so.

## Architecture score

- coord_footprint: 2505 here, below main's 2509 and #4858's 2515, mostly because `_known_prices_for` hands its loop to `price_model`. Measured with the score's own counter; the whole score was not run at this head.

## Red checks

- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880, #4879, regret-installs and #4858): `governance / wave-script`, `governance / policy-docs`, `arch-score / arch-score`, `tests / closures`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`, and `gate` where one of them was red. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at commits of #4845, #4855 and #4907: it reports a failed nightly lane of main, not these changes, and is not a required check.
- At #4908's own `a12036a4` and `1a9285d3`, which this head holds: `arch-score / arch-score` (its body lacked a line for `coord_footprint`), `tests / replay` (one cycle-cost bound, read there as runner noise) and `tests / mutation` (unpinned sites that `mutation-autofix` pins). Each is answered in #4908's own `## Red checks`; none is raised by this change.
- `tests / mutation`, until #4909 and #4908 are on main: this diff carries their 109 unpinned sites, listed under `## Unpinned sites`. None is a line of this change. Cheaper detector: `tools/pr/ci_predict.py`.
- `tests/class_ratchet.py`: was red at `885689e75a`, `N-stale-step-actuation` 27 above its recorded 26. Main reads 25 and #4855 alone 26; the two seams the merge of #4855 with #4872 added were `_grid_view` and `_freq_view`. Neither writes to a device: the enumerator joins an undecided call by its bare name, and its path from `InputReader.read` ran through `whatif.steady_pair`'s callback parameter `build` to the optimizer's `build`. `b4f2483208` renames that parameter `make_job`; the class reads 26, both views reach no write, and every caller passes it by position. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/n_stale_step_actuation.py` on the merge of the two.
- `governance / instrument-self-tests` (run `51354582282`, job `158670628362`, at `b779d7ff06`): `tools/audit/product_reads.py --self-test` failed `every module with a log_held site in d16-writes is in HOLD_MODULES: got ['price_model'], want []`. Cause: this PR gave `price_model` its first `log_held` site and did not list the module. Reproduced here before the edit, green after. Cheaper detector: that self-test, 4 s here; run it on any diff that adds a `log_held` import.
- `gate` (earlier heads: red because a check below was. At `b779d7ff06`, run `51354590433`, job `158680799709`): `run(s) [51354582282] at this head are still being judged; their gate decides`. It failed on the run above being unfinished, not on a check of its own. No cheaper detector exists: it reads another run's state.
- `tests / fast` (`tests/entities.py`), found here before any CI run: the merge without the `grid_fee.py` edit fails `P2 owners: elapsed_seconds_owner` (`SEAM ['grid_fee.py:211 in FeeRule.coverage', 'grid_fee.py:239 in _segment_covered_seconds']`) and the P2 null-control check with it. Fixed as above; both pass in the run listed under `## Figures`. Cheaper detector: the P2 owners block of `tests/entities.py`, about a minute into that script, after any merge of main.

Reds on this PR's earlier heads, each green in the last CI run at `b779d7ff06` unless said otherwise:

- `tests / fast (3.14, 1/4)` (`tests/entities.py`, at `24dbb3def6`, `5d68aa9b07` and `8b2ac2127f`): `R10 N-log-flood barrier` on `_keep_plausible_rows`, `P2 owners: peak_tie_rule` on `_tie_blend`, and the P2 null control. The warning went through `log_held` and the tie band got its one owner. Cheaper detector: those checks sit in `tests/entities.py`; run it before the handoff.
- `tests / fast (3.14, 2/4)`: at `24dbb3def6` `tests/class_ratchet.py`, `P1: seams_flagged=52 above its recorded 51`; at `5d68aa9b07` `tests/guard_pins.py`, `R11-MUTPIN-coordinator ff55e496 the power fold's spacing bounds`; at `0b5224e682` `tests/entities.py`, `null control (laundering)`, the frozen `tests/features.py` having shrunk below its recorded `lines`. All three scripts exit 0 here. Cheaper detector: the first two scripts, under two minutes together, and `wc -l tests/features.py` against `tests/features_frozen_budgets.json`.
- `tests / fast (3.14, 3/4)` (`tests/features.py`, at `24dbb3def6`, `5d68aa9b07` and `8b2ac2127f`): the `#216` recovery and `#2233` empty-days checks ran on an unfrozen clock against the new `covers_now`. They now run under a frozen one. Cheaper detector: `tools/audit/seat/features_block.py` on those two blocks.
- `tests / fast (3.14, 4/4)` (`tests/card_drift.mjs`, at `24dbb3def6` only): `FAIL: 8178ae9f363a has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. That commit does hold the file, so the runner's read of it failed; why is not known. No cheaper detector exists for a failed read on a runner; the script exits 0 here.
- `tests / mutation` (every head from `24dbb3def6` to `ffe2a716c7`) and `tests / mutation-autofix` (`8b2ac2127f`, `097cb2dfce`): added sites without a pin, 76 at the most, and survivors. All are pinned. Cheaper detector: `tests/mutation_table.py --pin-killed --scripts <the seam's fast script>` before the handoff, minutes.
- `governance / wave-script` (at `ffe2a716c7`): the job took graders from a base newer than the pin commit it ran on. That is the likely cause, not an observed one; `tools/policy/agreement.mjs` was ok on both trees alone. Cheaper detector: that command on the merged tree, seconds.
- `pr-contract / pr-contract` (at `ffe2a716c7`): the body named an older head. Cheaper detector: `prepr.sh --body-check`.
- `tests / replay` (at `8b2ac2127f`): `synthetic-dhw-only.json: cycle_cost` read 2.33x against 2.27x on one runner class, while another PR read 2.26x there. A later profile put this PR's functions at 0.14% of that cycle. No cheaper detector exists for runner variance at that budget.
- `tests / typing` (at `24dbb3def6`): one `no-any-return`. Cheaper detector: `tests/typing_ruler.py --mypy`, seconds.
- `tests / nightly-status` (`24dbb3def6` to `8b2ac2127f`): not required, and reads main's scheduled runs, not this diff. No PR-side detector exists.

## Approval

Not given, and none is asked for here: this change edits no policy file. Its diff against main shows `dev/governance/dimensions/D15.md` only because #4909 (regret-installs) is not on main yet. That edit is #4909's own and waits for the owner's approving review there; it is gone from this diff once #4909 is merged.

## Forward-carry

`none`

## Friction

`none`

## Unpinned sites

None of these is a line of this change: they are the sites of #4909 and #4908, which this head holds, against main `29be5a78`, with their lines at this head. Each is answered in its own pull request's body and leaves this diff once that is merged.

- `custom_components/heatpump_optimizer/coordinator.py:1666 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1710 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6275 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6275 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7079 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:737 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:837 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:851 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:21 CONST` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:66 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:70 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:76 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:78 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:82 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:84 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:89 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:93 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:99 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:104 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:110 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:112 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:119 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:121 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:138 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:141 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:143 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:148 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:153 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:160 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:171 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:194 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:195 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:198 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:201 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:239 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:242 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:248 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:249 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:254 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:259 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:260 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:270 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:274 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:283 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 BOOLOP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:288 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:293 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:294 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:297 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:298 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:301 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:310 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 CMP_BOUND*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:334 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:343 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:353 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:359 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:362 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:385 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:387 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 CMP_BOUND` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 RETURN_DEL` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:539 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:543 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 CLAMP_DROP*2` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 GUARD_OFF` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:548 CLAMP_DROP` (#4909's): killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2235 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2244 GUARD_OFF` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 CLAMP_DROP*3` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:3695 GUARD_OFF` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL` (#4908's): pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2` (#4908's): pinned by mutation-autofix

This change's own sites: none unpinned. `python3 tools/pr/ci_predict.py --base origin/main` listed no unpinned and no stale pin at `bf9422e6b2`; at this head its mutation part lists the 109 above and nothing else. The three lines that head edits (`apply_price_adjustments`, `pending_scenario_field`, `resolve_live_price`, each `RETURN_DEL`) are pinned afresh and their stale pins removed.

Sites the diff against main adds, listed from the predictor at this head:

- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:658 CLAMP_DROP`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:658 RETURN_DEL`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2233 RETURN_DEL`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2242 GUARD_OFF`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2244 CLAMP_DROP*3`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:2244 RETURN_DEL`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/thermal_model.py:3693 GUARD_OFF`: of #4908, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: of R12-NZONE-SCHEMA, which this head contains; pinned by `mutation-autofix` where a check kills it, a survivor goes to the coordinator.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
