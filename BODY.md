## Head

Round-3 repair at `fad7d3b7a6d3e9ec8c94762115f7e05ff27befd9` on PR head `17db6a51b635834519a1437046e80c81289e56db`, for the cloud CI stand-in's `VERDICT: FAIL` at `refs/heads/ciproxy/4295-17db6a51` (that head merged with main `ed8258cbcf`). Repairs:

1. **`tests/features.py`'s hot-water start-gap recorder reads by name** (`_hd_record`). Part 4 appended `source_price` to `_start_gap_cost`'s parameters, so the recorder's positional `a[-1]`/`a[-2]` read took `source_price` (`None`) as the end settlement and `end_cost` as the bound. That broke two checks. "the hot-water path hands the start the house's end settlement, not the tank-inclusive one" failed (`end handed None`). "the hot-water path bounds the start debit by the space reference's cost, not the tank's" kept passing, but it was reading `end_cost` and no longer read the argument it names (mutant C in `## Figures`). The recorder now binds the call to `_start_gap_cost`'s own signature (`inspect.signature(...).bind`) and reads `space_baseline_cost` and `end_cost` by name. Production is unchanged: `_settle_horizon` already hands `house_end` as `end_cost`. `tests/features.py` stays at the 106242 lines that `tests/features_frozen_budgets.json` freezes, because the change reuses the module's `inspect` import and binds inline. Rejected alternative: making `source_price` keyword-only in production. The positional recorder would have read the right arguments again, but only until the next appended positional parameter.
The PR head moved from `17db6a51` to `54d16dea010ca4121027f7112309cb813813400e` (`ci: merge main`, github-actions) during this pass. This head descends from `17db6a51`, so the delta to review is `git diff 17db6a51b635834519a1437046e80c81289e56db fad7d3b7a6d3e9ec8c94762115f7e05ff27befd9`. `git merge-tree --write-tree 54d16dea HEAD` is clean (tree `0114340cdb`), and the merged `tests/features.py` holds 106242 lines against the freeze's 106242.

2. **The self-test read-set drift** (`Refuse a self-test read set the committed table misses`) is main's, not this diff's, so `tools/ci/selftest_closures.json` is left as it is. Every read the committed table misses is outside this diff, and main's own table misses the same reads (`## Figures`, self-test drift). Extending the table here would put a gate file (`GATE_FILES`) in this pull request for main's reads. The `selftest-absorb` workflow is the actor that commits main's reads (`tools/ci/selftest_scope.py` docstring, THE BOT'S HALF).

The earlier head note follows, unchanged.

### Round-2 head note

`17db6a51b635834519a1437046e80c81289e56db` merges the authored code head `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d`.

Repair of `Fix review: blocked 22e34a8a6be641447278d393af11df094dd1ad3b` (round 2, the same two defects as round 1 at `72302d37`). The PR head was still `22e34a8a6be641447278d393af11df094dd1ad3b` when this pass started (pulls API, 2026-12-16), so nothing was merged in. Work started from `bf1dec4fff` (that head plus a stalled seat's draft test) and ends at `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d`, merge base `0e8b08c803ef52abd07145d24cd256e893284219`. `git merge-tree --write-tree origin/main HEAD` exits 0 against main `b07ba1e0a4`, measured 2026-12-16T08:15Z, so no merge is owed. Repairs:

1. **The month's hybrid fuel no longer depends on the fabric learners' gates** (`coordinator.py`, `hybrid_source.py`). `_observe_hybrid_interval` still replays the fabric interval for the freeze rows, with their fail-closed semantics unchanged. It also writes `Observed.settled`, the interval the settlement closes. That is the fabric replay where the fabric interval closed under the same source (`settled_step == step`). Otherwise `_hybrid_replayed` runs `_settlement_span`: the span from the last house sample to now, at the commanded space power the settlement already falls back to (`_planned_split`). The source is the one the settlement opened with (`hybrid_source.settlement_step(pending)`), not the t_1 flags, cooling state or `observed().reading`. `_accumulate_energy` reads it through `hybrid_source.take_settled`, which clears it, so each replay is booked once and a cycle that replays nothing books nothing. What each interval kind now books:
   - **A space interval the fabric gates close**: unchanged, the fabric replay. The control `A1` reads the same at both ends, `fuel_sek 2.72`, `savings_sek -1.97`.
   - **Hot water, a short refresh, an unread or unavailable meter, before the first solve** (`A2`, `B2`, `D`, `C2`): the settlement span is replayed under the source. The source heats space whether or not the pump's interval was a clean fabric sample, so its fuel is the same replay the clean interval gets.
   - **The switch disabled, cooling started, or the boiler turned on after the interval opened** (`C1`, `C3`, `C4`): replayed under the source the interval opened with, the same interval-start capture that already prices it (`hybrid_reason`, `hybrid_cost`).
   - **Disabled, off or cooling when the interval opened**: basis only, no fuel (unchanged).
   - **Manual, unknown or stale availability when the interval opened, or available with no price**: unpriced hours, which state no saving. The source may have heated with nothing to model or price it, so this is a real unpriced interval. It is the null control below.
   - **No opening sample, a span past `HOUSE_LOSS_MAX_SAMPLE_HOURS`, or a replay that raised**: unpriced hours. The source's heat is unknown there, and the rule is that missing input refuses rather than guesses.
2. **The start gap is valued at the source's price, as the end is** (`optimizer.py` `_start_gap_cost`, `_settle_horizon`). `_settle_horizon` passes `end_price(...)` to `_start_gap_cost`, which passes it to both of its `_deferred_energy_cost` calls. A cold or matched start can therefore no longer book a saving above the thermostat's bill on a cheap unlimited source. This repair makes true the statement that the refill cap keeps positive predicted savings within the baseline when an auxiliary boiler covers heating (round 1's body, item 2); it was false at `22e34a8a`. `source_price=None` leaves the arithmetic as before.
3. **The tank's share is priced as without the source** (`optimizer.py` `_deferred_energy_cost`). With `include_dhw` and a `source_price`, the cap now applies to the house's share alone: the dhw-inclusive cost, less the house's uncapped cost, plus the house's capped cost. The space source never heats the tank. Taking the cap inside the helper, rather than at the call site, keeps the `include_dhw=True` call in `_settle_horizon` as it was and gives every caller the same rule.
4. **Tests.** The `tests/features_plan.py` P4 check that pinned "a zero total gap leaves the dhw-inclusive cost uncapped" is rewritten to the new rule (the house share is capped alone). The draft check from `bf1dec4fff` is kept, with its provenance corrected to `22e34a8a`. `tests/features_surface.py`'s synthetic loop check now feeds `settled=` as well. A new check drives every probe arm through `_update_current_state()` and `_record_accuracy()`.
5. **Budgets** raised under mandate 7761231887 (`## Raise justification`); `tests/seam_map.json` maps `coordinator._hybrid_replayed` and `coordinator._settlement_span` to `learning`, beside `_observe_hybrid_interval`.

This change implements Part 4 of the approved `design/r11-outside-hybrid-source` design for `#4001` (Credit: Markus8510): planned hybrid fuel (`_planned_fuel_sek(h, source_kw)`, `valve_store.source_planned_sek`), the refill cap at the active source's price (`valve_store.cap_deferred_cost`, `_deferred_energy_cost`, `_start_gap_cost`, `_settle_horizon`), the settled snapshot and hybrid month basis (`pending_settlement`, `settled_snapshot`, `HYBRID_FUEL_BASIS_META`, `SavingsMonth.saving_hybrid_cost`), and the card's hybrid notes and D7 wood+hybrid pin (`tests/config_flow_steps.py`).

## Mutation proof

Each line is `python3 tools/audit/seat/mutant_run.py --probe --diff <base>...HEAD --mutant '<site>' --cmd '<check>'` at `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d`. `PLAN` is `env PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/features_plan.py --plan hybrid.plan`, where `hybrid.plan` names the two spans `R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 ...` and `R11-OUTSIDE-HYBRID-SOURCE-P4 part 4 ...`. `SURF` is `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`.

- At `ec7bedf1e0` (the coordinator sites and `settlement_step`; `coordinator.py` last changed here):
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:3595 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:5814 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:10071 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `--diff bf1dec4fff...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:10074 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `--diff bf1dec4fff...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:5816 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `--diff bf1dec4fff...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/hybrid_source.py:196 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- At `450596958d` (`optimizer.py` is byte-identical at the handoff head):
  - `--diff bf1dec4fff...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:6508 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `--diff bf1dec4fff...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:6361 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:6505 CONST_SWAP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- At `ecfb0fb5ba` (the vacuous probe's rule C sites; `ledger.py` and `optimizer.py` are byte-identical at the handoff head):
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd SURF`: `PROOF custom_components/heatpump_optimizer/ledger.py:638 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:62 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:3274 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:3275 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:5808 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
  - `--diff $(git merge-base origin/main HEAD)...HEAD --cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:6068 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `optimizer.py:6068 LINE_REVERT` read `SURVIVED` under `dev/audit/harnesses/r11_outside_hybrid_source.py` alone; the plan spans' PROOF above is its killing check.
- What the repair's sites kill: `_settle_horizon`'s `source_price` to `_start_gap_cost` (6508: the cold or matched start over the baseline); `_deferred_energy_cost`'s house-share guard (6361: the tank share clipped, the balance rule); the `include_dhw=True` call round 1 found unpinned (6505: no tank share); `_accumulate_energy` reading the settled replay (10074: the real-cycle arms locked); `_async_learn_interval` passing the opening sample (5814, 5816: no settlement span); and `settlement_step`'s guard (196: a useless replay, pinned by value).

## Null control

- **Defect 1 (the unpriced control)**: through the same real cycle, a source available with no price (`hybrid_source_cost: None`, no cost entity) books `('not_counted', None, None)` at both ends. The clean space month `A1` books `('estimated', -1.97, 2.72)` at both ends, the round-1 figures (`fuel_sek={'hybrid': 2.72} savings_sek=-1.97`).
- **Defect 2 (no source, or the cost off)**: `source_price` is `None`, and every changed branch is skipped. `dev/audit/harnesses/r11_outside_hybrid_source.py` reads `part4 planned cost=off: fuel_cost={} source_fuel_cost=None predicted_savings=-8.7891` at both `bf1dec4fff` and `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d`. Had the start gap moved without a source, this figure would differ. The tank share without the source reads `1.2416025918335976` at both ends.
- **Goldens (D12, installs not setting the keys)**: `python3 tests/env_drift.py 0e8b08c803` prints `NO UNCLAIMED DRIFT: 5 scenario(s) checked against 0e8b08c803ef52abd07145d24cd256e893284219` and `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`. `node tests/card_drift.mjs` (after `tests/plan_view.py`) prints `card_drift: identical in all 50 states`. No claim file is touched.
- **Failing first**: each new or rewritten check was run with `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d`'s test files over `bf1dec4fff`'s production. `tests/features_surface.py` fails `1 of 695` with every non-control arm `not_counted`. The `tests/features_plan.py` hybrid spans fail `2 of 18`: `over={18.0: (152.99..., 99.71...), 21.0: (109.92..., 99.71...)} tank=(0.058..., 1.2416...)`, and the rewritten balance check, `bal=(-3.3353, -3.3353, ...)`. The base copy drops only the synthetic loop's new `settled=` keyword, which the base's `Observed` lacks.

## D12 combination matrix

Axes this repair reaches: hybrid source (unconfigured, priced, available unpriced) x DHW present x wood furnace x cooling. Buffer, mixing valve, zones and emitters are unchanged by this pass: the settlement span reuses `FabricInterval` and `_replay_step` as the fabric replay does.

| row | behaviour | tested by | null control |
|---|---|---|---|
| hybrid unconfigured (any DHW, wood, cooling) | `settlement_step` is `None` (not `offered`), no settlement replay, snapshot `{}`; `source_price` is `None`, settlement as before | `features_surface.py` P4 `{}` snapshots; `features_plan.py` `sh_off`; harness `cost=off` | goldens byte-identical (`env_drift.py`, `card_drift.mjs`) |
| hybrid priced, no DHW interval | every interval kind replayed (arms A1-D) | new real-cycle check | `A1` unchanged at both ends |
| hybrid priced, DHW interval | arm `A2` books `estimated`; the tank's end share is uncapped (`tank=(1.2416..., 1.2416...)`) | new real-cycle check; draft check's tank share; rewritten balance check | tank share equals the no-source share within 1e-9 |
| hybrid available, unpriced | unpriced hours, `not_counted`; `end_price` is `None`, so no cap | `null_unpriced` arm; `features_surface.py` P4 `nocost` checks | same row at both ends |
| hybrid + wood furnace | refused by D7 (`offered` False): snapshot `{}`, no settlement replay; the wood-only settlement is uncapped | `features_surface.py` `_HS_P4_WOOD_BOTH`; `features_plan.py` `sh_wood == sh_off` | unchanged |
| hybrid + cooling | opened in cooling: basis only; cooling after open: replayed under the opening source (`C3`) | new real-cycle check `C3`; `features_surface.py` P4 `cooling` | unchanged |

## Figures

Round-3 figures, measured 2026-12-16, origin/main `cf6702ac89`:

- **The features.py failure, reproduced.** `PYTHONPATH=tests/hastub python3 tests/features.py` on `17db6a51` merged with origin/main `cf6702ac89` (local merge `7fb081bcfa`, no conflict): `1 of 6489 FEATURE CHECKS FAILED`. The one `FAIL` line is "the hot-water path hands the start the house's end settlement, not the tank-inclusive one  [end handed None, settled before it [(False, 29.81133087046825), (True, 30.81133087046825)]]". Main since the merge base touches neither `custom_components/` nor `tests/features.py` except `95f7606904` (solar forecast option, two-zone learner), so the cause is this PR's appended `source_price` parameter.
- **The block, before and after.** Command: `python3 tools/audit/seat/features_block.py --prelude 'exec(open("P").read())' "# On the hot-water path the reference's cost includes the tank's" "# #2492 (2): a summer house that starts above its comfort"`, where P is written by `--emit-prelude` on the same markers. With `tests/features.py` at `17db6a51`: `1 of 2 FEATURES BLOCK FAILED` (`end handed None`). At `fad7d3b7`: `ALL 2 FEATURES BLOCK PASSED`.
- **Mutation proof, each mutant applied by hand to `optimizer.py` and the block re-run:**
  - Mutant A, `_settle_horizon` passing `end` (tank-inclusive) instead of `house_end` as `end_cost`: the fixed recorder fails "hands the start the house's end settlement" (`end handed 30.81133087046825`).
  - Mutant C, the hot-water solve's `_settle_horizon` call passing `baseline_cost` (tank-inclusive) instead of `float(paid_cost_of(baseline_power))`: the fixed recorder fails "bounds the start debit by the space reference's cost" (`bounds [124.86905340293521] baseline_cost 124.86905340293521`). Null control: with `17db6a51`'s positional recorder, the same mutant C passes that bound check, because the recorder read `end_cost` there.
  - Mutant B, passing `house_end` as `space_baseline_cost`: survives. The bound check's predicate `0 < bound < baseline_cost - 0.01` also holds at the house's end cost (`29.81` against `124.87`). That predicate is main's and this diff does not change it. Carry 4 in `## Forward-carry` records it.
- **The features freeze.** `tests/entities.py`'s check "tests/features.py keeps the freeze" refused the first form of this repair (`tests/features.py has 106245 lines, above the 106242 tests/features_frozen_budgets.json records`). At `fad7d3b7` it reads `ok`, and `wc -l < tests/features.py` prints `106242`.
- **Self-test drift.** Rule: the steps whose `dirs` or `probes` in `tools/ci/selftest_closures.json` hold a path this diff adds or deletes (`git diff --name-status 0e8b08c8...17db6a51`, status not `M`). They are `dependency-graph-census`, `policy-lint-mutants`, `prepr` and `self-tests-outside-seat`. Each was traced with `python3 -I tools/ci/selftest_scope.py record --step <id> --out <file>` on the merged tree `7fb081bcfa` (`0 failed [], 0 broken trace(s)`). Every read the trace adds to the committed table:
  - `dependency-graph-census`: dirs `dev/audit/rounds/round11/REINTAKE`;
  - `policy-lint-mutants`: probes `dev/audit/rounds/round11/REINTAKE/.gitattributes`;
  - `prepr`: dirs `dev/audit/rounds/round11/REINTAKE`;
  - `self-tests-outside-seat`: dirs `tools/merge`.

  None is a path or directory of this diff. `REINTAKE` is on origin/main and absent at the merge base and at `17db6a51`; `tools/merge` is unchanged by the diff. Null control: origin/main `cf6702ac89`'s own table, byte-identical to the merged tree's, misses all four (`MISSING at origin/main`). Had the diff added a read, its path would have printed as `PR-DIFF` in the same comparison. Unmeasured: the other 79 selected steps, whose dirs and probes hold no path this diff adds or deletes.
- **Delta gate.** `python3 tests/closure.py select --diff 17db6a51`: `MODE: SCOPED -- 3 script(s) run` (`doc_claims.py`, `entities.py`, `features.py`). Results at `fad7d3b7`, each run as `PYTHONPATH=tests/hastub python3 tests/<script>`: `features.py` `ALL 6489 FEATURE CHECKS PASSED`, `entities.py` `ALL 3104 ENTITY CHECKS PASSED`, `doc_claims.py` `ALL 473 checks PASSED`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `node tools/policy/brief_lint.mjs`: rc 0. The vacuous probe (round note): `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0`.

### Round-2 figures

Measured at `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d` and at `bf1dec4fff`, 2026-12-16.

- The finder's probe (`git show origin/review/4295:evidence/repro_probes.py`, run per section, `PYTHONPATH=tests/hastub:tests:custom_components`). Its asserts state the defect, so at the head they fail where the defect is gone.
  - At `bf1dec4fff` (start), identical to the reviewer's `repro_probes_22e34a8a.log`:
    - `[A1_after_clean_space_interval] obs_interval=(5.440624999999999, 2.6062499999999993) fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[A2_after_DHW_interval] obs_interval=None fuel_sek={'hybrid': 2.72} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[A3_after_4_clean_intervals_still_poisoned] obs_interval=(5.440624999999997, 2.7713338702351757) fuel_sek={'hybrid': 13.6} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[B1_before_short_refresh] obs_interval=(5.440624999999999, 2.6062499999999993) fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[B2_after_5min_refresh] obs_interval=None fuel_sek={'hybrid': 2.72} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.08333333333333333, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[C1_before_disable] obs_interval=(5.440624999999999, 2.6062499999999993) fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[C1_after_disable_between_t0_t1] obs_interval=None fuel_sek={'hybrid': 2.72} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[C2_before_first_solve_observed_reading_None] obs_interval=None fuel_sek=None savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[C3_cooling_starts_between_t0_t1] obs_interval=None fuel_sek={'hybrid': 2.72} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[C4_boiler_turned_on_since_last_solve] obs_interval=None fuel_sek=None savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[D_power_sensor_unavailable_1_interval] obs_interval=None fuel_sek={'hybrid': 2.72} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1} basis={'sum': 1.0, 'count': 1}`
    - `[cold_start_18C] baseline_cost=99.7145 predicted_cost=0.0000 fuel_cost={'hybrid': 8.06328200305339} deferred_cost=-61.3410 predicted_savings=152.9923 (exceeds_baseline=True) he_cap=-2.4756 he_uncap=-49.2036 sg_inferred=58.8655`
    - `[matched_start_21C] baseline_cost=99.7145 predicted_cost=0.0000 fuel_cost={'hybrid': 7.098833838024509} deferred_cost=-17.3066 predicted_savings=109.9223 (exceeds_baseline=True) he_cap=-1.4137 he_uncap=-28.0992 sg_inferred=15.8929`
    - `[warm_start_22.5C] baseline_cost=99.7145 predicted_cost=0.0000 fuel_cost={'hybrid': 6.616609755510071} deferred_cost=5.0537 predicted_savings=88.0443 (exceeds_baseline=False) he_cap=-0.5398 he_uncap=-10.7290 sg_inferred=-5.5935`
    - `[DHW 55C vs 45C, identical house] dhw_uncap=3.1273 SEK, dhw_cap_at_space_boiler_0.05=0.1160 SEK`
  - At `ec7bedf1e0e2d5d0ada1aabceb1e9635b5423d7d`:
    - `[A1_after_clean_space_interval] obs_interval=(5.440624999999999, 2.6062499999999993) fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[A2_after_DHW_interval] obs_interval=None fuel_sek={'hybrid': 5.44} savings_sek=-3.94 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[A3_after_4_clean_intervals_still_poisoned] obs_interval=(5.440624999999997, 2.7713338702351757) fuel_sek={'hybrid': 16.32} savings_sek=-13.7 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[B1_before_short_refresh] obs_interval=(5.440624999999999, 2.6062499999999993) fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[B2_after_5min_refresh] obs_interval=None fuel_sek={'hybrid': 3.63} savings_sek=-2.63 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[C1_before_disable] obs_interval=(5.440624999999999, 2.6062499999999993) fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[C1_after_disable_between_t0_t1] obs_interval=None fuel_sek={'hybrid': 5.44} savings_sek=-3.94 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[C2_before_first_solve_observed_reading_None] obs_interval=None fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[C3_cooling_starts_between_t0_t1] obs_interval=None fuel_sek={'hybrid': 5.44} savings_sek=-3.94 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[C4_boiler_turned_on_since_last_solve] obs_interval=None fuel_sek={'hybrid': 2.68} savings_sek=-1.18 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[D_power_sensor_unavailable_1_interval] obs_interval=None fuel_sek={'hybrid': 5.44} savings_sek=-3.94 saving_hybrid_cost=estimated unpriced_hrs=None basis={'sum': 1.0, 'count': 1}`
    - `[cold_start_18C] baseline_cost=99.7145 predicted_cost=0.0000 fuel_cost={'hybrid': 8.06328200305339} deferred_cost=-3.0916 predicted_savings=94.7428 (exceeds_baseline=False) he_cap=-2.4756 he_uncap=-49.2036 sg_inferred=0.6160`
    - `[matched_start_21C] baseline_cost=99.7145 predicted_cost=0.0000 fuel_cost={'hybrid': 7.098833838024509} deferred_cost=-1.5276 predicted_savings=94.1433 (exceeds_baseline=False) he_cap=-1.4137 he_uncap=-28.0992 sg_inferred=0.1139`
    - `[warm_start_22.5C] baseline_cost=99.7145 predicted_cost=0.0000 fuel_cost={'hybrid': 6.616609755510071} deferred_cost=-0.4026 predicted_savings=93.5005 (exceeds_baseline=False) he_cap=-0.5398 he_uncap=-10.7290 sg_inferred=-0.1372`
    - `[DHW 55C vs 45C, identical house] dhw_uncap=3.1273 SEK, dhw_cap_at_space_boiler_0.05=3.1273 SEK`
- `dev/audit/harnesses/r11_outside_hybrid_source.py`: rc 0 at both ends. `cost=off` reads `-8.7891` at both. `cost=0.0` moves `39.4761 -> 38.0092` and `cost=0.3` moves `11.7879 -> 11.3992`: the start gap is now valued at the source's price. `cost=1.0` reads `-9.0382` at both, since a dear source caps nothing.
- `tests/features_surface.py`: `ALL 695 FEATURE CHECKS (surface) PASSED` at the head; `1 of 695 FEATURE CHECKS (surface) FAILED` with the head's tests over the base's production.
- `tests/case_select.py run tests/features_plan.py --plan hybrid.plan`: `ALL 18 FEATURE CHECKS (PLAN SEAM) PASSED` at the head; `2 of 18` failed over the base's production.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, after the recorded raise.
- `python3 tests/comment_ratchet.py`: `comment_ratchet: OK` (`long_units_base=2261 long_units_head=2261`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/archscore/score.py --diff bf1dec4fff`: `Architecture score: dS -0.0058 WORSENS (inadmissible: coord_footprint 2485->2495)`.
- `python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`. It was red at `ecfb0fb5ba`, with three new errors in the settlement replay, two `arg-type` and one `no-any-return`; `ec7bedf1e0` typed them.
- `bash tools/audit/seat/cloud-setup.sh --kernels <check>`, for the plan spans (`PLAN`) and for `tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, both checks, at `450596958d`; `optimizer.py` is unchanged since then.
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 0e8b08c803ef`, plus `15 unpinned site(s)` (`## Unpinned sites`). At `90d8f132a7` it had predicted `3 predicted red(s) on ledger`: three stale `killed_by` pins on lines this repair rewrote (`_observe_hybrid_interval` BOOLOP/GUARD_OFF `859d5af0`, `source_step` CMP_BOUND `9e484360`), deleted by hand in `ecfb0fb5ba`.
- `python3 tests/closure.py select --diff 0e8b08c803`: `MODE: SCOPED -- 38 script(s) run, 3 scoped out`.
- `vacuous_probe.py` (`proto/vacuous-probe`) over this body: `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)`. Its first run, before the rule C reverts were taken, read `FAIL ... C 9`.

## Raise justification

Mandate 7761231887 (scope `all`, to 2027-01-15T06:14Z). `tests/structure.py --record --allow-regression=...` raised `class_excess_loc 16585 -> 16611`, `module_excess_loc 21564 -> 21594` and `seam_cut_total 415 -> 416`, the reason in the commit message; typing the replay then re-recorded the first two down, to `16610` and `21593`, so the net raise is `+25`, `+29` and `+1`. What the raise buys: one replay, at the edge it belongs to, of each settled interval the fabric gates do not close (`_hybrid_replayed`, `_settlement_span`), and the settlement's read of its own interval-start capture (`coord._pending_prediction`, the `learning` seam's one new attribute pair).

Payments tried: the settlement span at the commanded space power; `take_settled` out of the coordinator class; the list-built house-share cap and the one-expression settled step (taken); an opening-source side table, plan-scheduled fuel, and leaving the interval unbooked (rejected), each below.


- **Taken**: `_settlement_span` uses the commanded space power, not `_interval_space_power()`: no meter read, and it is the fallback the settlement's own energy line already uses. `seam_cut_total` read 416 before and after this payment, so it does not pay the seam row.
- **Taken**: `hybrid_source.take_settled` moves the clear-after-read out of the coordinator class.
- **Taken**: the house-share cap is built as one list over `(None, source_price)` instead of a nested function, and the settled-step branch is one conditional expression.
- Measured together by `python3 tests/structure.py`, the three taken payments moved `class_excess_loc 16620 -> 16611`, `max_class_loc 7486 -> 7485` (within budget) and `module_excess_loc 21603 -> 21594`.
- **Rejected**: capturing the opening source in a `hybrid_source` side table at `_record_accuracy`. It removes the seam pair, but it would add lines and keep a second copy of the interval-start capture that the pending dict already holds, a copy that can disagree with the one the settlement books.
- **Rejected**: booking a non-observed interval's fuel from the plan's `source_kw_schedule`. It is smaller, but it books zero where the plan had no source and the boiler ran (`C4`), which understates the fuel and overstates the saving.
- **Rejected**: leaving a non-observed interval unbooked and unlocked. That is a guess (zero) in the direction that overstates the saving.

Architecture score: dS -0.0058 WORSENS (`python3 tools/audit/archscore/score.py --diff 0e8b08c803`, inadmissible on `coord_footprint 2485 -> 2495`, explained under `## Architecture score`)

## Architecture score

- `coord_footprint` 2485 -> 2495: the settlement needs a replay of each settled interval the fabric learners' gates drop (`_hybrid_replayed`, `_settlement_span`). That replay runs on the coordinator's worker through `_await_off_loop`, which only coordinator-handed functions reach; the alternatives that add no coordinator statements are recorded under `## Raise justification`, with why each lost.

## Red checks

- Cloud CI stand-in `refs/heads/ciproxy/4295-17db6a51`, `tests/features.py`: caused by this PR (the positional recorder) and repaired at `fad7d3b7` (`## Head` item 1).
- Cloud CI stand-in, the self-test drift step `Refuse a self-test read set the committed table misses`: main's, not this PR's (`## Figures`, self-test drift). The step runs only where `SELFTEST_TRACE` is set, so no pull-request check carries it, and `instrument-self-tests` reads success at `17db6a51`. Main's drift step records these reads as `ABSORB OWED`, and the `selftest-absorb` workflow commits them (`tools/ci/selftest_scope.py`, THE BOT'S HALF).
- `budget-raise-gate / budget-raise-gate`: red by design until the raise is approved at the head. `tests/structure_budgets.json` raises `class_excess_loc`, `module_excess_loc` and `seam_cut_total`, and prepr reads the merged tree's `class_excess_loc` as `16588 -> 16610`. Under mandate 7761231887 (scope `all`), `## Raise justification` carries the payments tried and the `Architecture score: dS` line the gate reads. Cheaper detector: none is owed. `python3 tests/structure.py` already refuses the growth locally, before any push, at a standing cost of about 40 s per run, and it refused here; the gate exists to hold the raise for an approval, not to detect it.
- `tests / mutation`: predicted red. `tests/mutation_table.py` refuses on the 15 diff-added sites with no ledger pin, each under `## Unpinned sites`. `mutation-autofix` pins `custom_components/` sites after the push, and this seat's `--pin-killed` hit its time bound before a verdict (`## Friction`). Cheaper detector: none further is owed. `tools/pr/ci_predict.py` and prepr already list the sites locally, in about 15 s, and listed them here before the handoff.
- No other owed check has run at this head. `python3 tools/audit/seat/merge_train.py owed-reds` names none red on this PR, and CI at `22e34a8a` read `GREEN ... red: none` (`merge_train.py classify`, the dispatcher's read). `arch-score` passes on a rise that `## Architecture score` explains (`tools/audit/archscore/gate.py`).

## Unpinned sites

Every site `python3 tools/pr/ci_predict.py --base origin/main` lists (15) at `fad7d3b7a6d3e9ec8c94762115f7e05ff27befd9` merged with origin/main `9c6f6d93eb` (re-taken in round 3; the merge moves `coordinator.py`'s sites by 3 lines). This round's diff adds no production line. `tests/mutation_table.py --pin-killed --base origin/main` drew 17 mutants over 35 closures and reached its 3500 s bound before any verdict, so none is pinned here (`## Friction`):

- custom_components/heatpump_optimizer/coordinator.py:1076 BOOLOP: the settled replay's reuse of the fabric replay (`interval is not None and settled_step == step`); not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/coordinator.py:1084 GUARD_OFF: `_hybrid_replayed`'s no-step/no-interval return; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/coordinator.py:1093 RETURN_DEL: `_hybrid_replayed`'s `except` arm's `return None`; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/coordinator.py:1100 CMP_BOUND*2: `_settlement_span`'s `0.0 < dt_h <= HOUSE_LOSS_MAX_SAMPLE_HOURS` bounds; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/coordinator.py:1100 GUARD_OFF: `_settlement_span`'s refusal without an opening or outside the window; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/coordinator.py:1102 RETURN_DEL: `_settlement_span`'s span; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/hybrid_source.py:148 RETURN_DEL: `take_settled`'s return; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/hybrid_source.py:188 RETURN_DEL: `source_step`'s step, now `_available_step(config)`; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/hybrid_source.py:194 GUARD_OFF: `settlement_step`'s refusal where not offered or no pending; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/hybrid_source.py:196 GUARD_OFF: `settlement_step`'s unavailable/unpriced skip; killed by `tests/features_surface.py` (PROOF above, not yet a ledger pin); left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/hybrid_source.py:198 RETURN_DEL: `settlement_step`'s step; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/hybrid_source.py:204 CMP_BOUND*2: `_available_step`'s `> 0.0` capacity and hold bounds, moved unchanged out of `source_step`; main's pin of the old line (`source_step.CMP_BOUND.9e484360`, killed by `tests/features_model.py`) was deleted here as stale; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/optimizer.py:6361 BOOLOP: the house-share guard's `and`; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/optimizer.py:6361 GUARD_OFF: the house-share guard; killed by `tests/features_plan.py` (PROOF above, not yet a ledger pin); left for `mutation-autofix` (its lane mutates `custom_components/`).
- custom_components/heatpump_optimizer/optimizer.py:6365 RETURN_DEL: the house-share return; not run here; left for `mutation-autofix` (its lane mutates `custom_components/`).

## Forward-carry

- Carry 4: The bound check "the hot-water path bounds the start debit by the space reference's cost, not the tank's" (`tests/features.py`, main's predicate) does not tell `space_baseline_cost` from `end_cost`: mutant B survives it (`## Figures`). Since this repair it reads the named argument and kills the tank-inclusive mutant C that the check is named for. Carry: dismissed: the residual mutant swaps two named arguments of one private call, and narrowing the predicate needs the space reference's cost, which no public output of the solve carries
- Carry 0: From `r11-owner-wood-cost-saving` (`1199c51d`): planned fuel enters `_planned_fuel_sek`, settled heat/cost enter `fuel`, unpriced hours book as `hybrid_unpriced_hours`, the refill cap uses the supplier price (`valve_store.cap_deferred_cost`), `HYBRID_FUEL_BASIS_META` separates hybrid months, and `tests/config_flow_steps.py` pins D7's wood+hybrid refusal (`w6a`). Carry: dismissed: closed by this diff
- Carry 1: From `#4067` (`r11-owner-wood-cost-saving-4067-conflict`, `733abed6`): the same Part 4 plug-in and D7 wood+hybrid pin, implemented at this head. Carry: dismissed: closed by this diff
- Carry 2: From `r11-outside-hybrid-source-p2` (`2acc8dde`): `tests/config_flow_steps.py` pins the hybrid D7 refusal with the wood group (`p2-w6a`), and `www/heatpump-optimizer-card.js` renders hybrid fuel savings notes and badges (`p2-card`). Carry: dismissed: closed by this diff
- Carry 3: From `#4202` (`r11-outside-hybrid-source-p2-conflict`, `6c34322b`): `_planned_fuel_sek(h, source_kw)` records planned `fuel_cost['hybrid'] == source_fuel_cost` and subtracts it from `predicted_savings` on both the space-only and DHW paths, keeping `predicted_cost` electricity only. Carry: dismissed: closed by this diff

## Friction

- ci-autofix: cost: this round's diff is `tests/features.py` alone, and it adds no production site. `tests/mutation_table.py --pin-killed --base origin/main` was not re-run, because round 2's run of it reached the seat's 3500 s bound with no verdict on these same 15 sites. Carry: dismissed: the lane pins `custom_components/` sites after the push
- ci-autofix: cost: the cloud CI stand-in's self-test drift was traced step by step, about 1h 15m of `strace` on this seat (`prepr` alone took 1822.7 s), and found main's reads, not this diff's. Carry: dismissed: seat wall-clock only, the measurement is in `## Figures`
- gate-scoping: cost: the full scoped run (`MODE: SCOPED -- 38 script(s) run, 3 scoped out`) was stopped after `tests/arch_score.py` ran 16 minutes at about 2% CPU on this 2-vCPU seat. The hybrid scripts were run directly instead (`## Figures`), leaving the rest to CI per the owner's scoped-prepr ruling. Carry: dismissed: seat wall-clock limit, CI is the authority
- mutation: cost: the first `--probe` used an untracked span runner and read `VACUOUS ... rule A: killed by no tracked file`; it was re-run through the tracked `tests/case_select.py` span selector. Carry: dismissed: seat-local, corrected in this pass
- ci-autofix: cost: `tests/mutation_table.py --pin-killed --base origin/main` ran twice. The first run read `MUTATION TABLE INCONCLUSIVE` on a red `tests/typing_ruler.py` baseline, which this pass caused and then repaired. The second drew 17 mutants over 35 closures and hit the seat's 3500 s bound before any verdict, so nothing was pinned. The 15 sites `ci_predict.py` lists are under `## Unpinned sites` for `mutation-autofix`. Carry: dismissed: seat wall-clock bound, the lane pins `custom_components/` after the push

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

