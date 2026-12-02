Owner order (tvofi, 2026-12-02): triage the mutation survivors and write killing tests. This is the first batch of the brief's priority modules: every unpinned site that the latest nightly mutation-ledger shards reported alive in `optimizer.py`, `coordinator.py`, `thermal_model.py`, `dhw_planner.py` and `sensor.py`. `sysid.py` reported none. It has no production diff.

- **Survivor set.** I read the set from the four `mutation-ledger (1..4)` job logs of Nightly run 46784374957 (2026-12-02 01:05 UTC, head 590abfb4). Rule: every `UNPINNED <file>:<line> <KIND> -- lives` line (`SURVIVOR_LINE` in `tests/mutation_table.py`), deduplicated. That gives 40 sites, 16 of them in the modules above.
- **Re-measured, not carried.** Each site was re-mapped to 7c9ffb60 by its source text and confirmed `UNPINNED` there by `python3 tests/mutation_table.py --list <KIND>`. All 40 were still unpinned.
- **Instrument note.** The run's artifact zips were refused by the agent proxy (blob host not allowed). The job logs carry the same survivor lines.

Per site, either a killing check in `tests/guard_pins.py` (it is in every target module's closure) or a `survivor_triage` row:

| anchor | disposition |
|---|---|
| `optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CMP_BOUND b65ba388` | killed: no heat loss earns no solar reduction |
| `optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND dd84d80c` | killed: an empty floor-bound set breaches by 0 |
| `optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND bafde796` | triage `equivalent` |
| `coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override CMP_BOUND 03186ecd` | killed: a 30 C flue probe is not a fire |
| `coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 440ee7e3` | killed: a stale probe warns once per outage |
| `coordinator.py:HeatPumpOptimizerCoordinator._track_curve_comfort CMP_BOUND e00915fb` | killed (both sites): a miss with no bias applied leaves the comfortable days |
| `coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast GUARD_OFF 4fdd8846` | killed: the inverter meter replaces the current PV step |
| `thermal_model.py:_valve_two_zone_delivery CMP_BOUND 4f3bbbac` | killed: unbacked tanks deliver nothing |
| `thermal_model.py:ThermalParameters.buffer_tank_heat_loss_coefficient GUARD_OFF 0486e863` | killed: the memo serves a repeated read |
| `thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 6428a6b2` | killed: an idle valved lane raises no floating-point warning |
| `thermal_model.py:ThermalModel._simulate_step_two_zone CMP_BOUND 5b813303` | triage `equivalent` |
| `thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 8291ce8c` | triage `gap` |
| `dhw_planner.py:DhwPlanner._build_dhw_requirements GUARD_OFF d5301036` | triage `equivalent` |
| `dhw_planner.py:DhwPlanner._dhw_legionella_ceilings GUARD_OFF b8ab8111` | triage `equivalent` |
| `sensor.py:CurrentSetpointSensor.extra_state_attributes RETURN_DEL fc97300a` | triage `equivalent` |
| `sensor.py:OutdoorTempSensor.native_value RETURN_DEL d7923b87` | triage `equivalent` |

Not in the nightly's list but killed by the same pin: `_external_heat_override RETURN_DEL 03186ecd` already carried a `tests/features.py` row, which `--normalize` keeps.

**Decisions.**
- **`d5301036` triaged, not killed.** I first wrote a blocked-DHW pin, but `mutation_table.py --anchor` read it alive against `d5301036`. The method's second `if blocked:` (`d5301036#2`) zeroes the schedule after every path that can add energy. A digest of all `DhwPlan` fields, the returned array and the planner's and optimizer's plain-valued attributes was identical under the mutant. `d5301036#2` itself is already killed by `tests/features.py`, so the pin was dropped rather than added as a second killer of a pinned site.
- **`6428a6b2` is pinned by a warning, not a value.** The mutant's 0/0 changes no number, because `np.where` selects the 1.0 arm. It does emit a `RuntimeWarning`, which Home Assistant logs: its bootstrap calls `logging.captureWarnings(True)` (homeassistant 2026.11.3, /opt/hpo/venv-ha). The pin encodes that design choice: the batch is warning-free on an idle lane.
- **`8291ce8c` is `gap`, not `equivalent`.** The arithmetic differs only for a sub-step under 1e-6 h. No probe found an input that separates it; the row records the probes.

Out of this batch: the other 24 nightly survivors (`config_flow.py`, `dhw_learning.py`, `external_heat.py`, `dhw_schedule.py`, `open_meteo.py`, `wood_fuel.py`, `accuracy.py`, `away.py`, `battery.py`, `binary_sensor.py`, `diagnosis.py`, `drift.py`, `freq_control.py`, `power_guard.py`, `price_model.py`) are the brief's "then the rest" and stay unpinned at this head.

## Head

6233e14da5921f0f566026f50262d0ff29de0a78, merge base 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c (origin/main tip at 2026-12-02T22:53:20Z).

## Mutation proof

The branch adds no production line, so `prepr.sh`'s diff mutant arm has nothing to draw. The proof is per survivor anchor.

**Before and after, per anchor.** `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor "<anchor>" --scripts tests/guard_pins.py`, in a worktree at 7c9ffb60 and at this head.
- At 7c9ffb60, every killed anchor above reads `tests/guard_pins.py: LAZY AND NEVER RUN -- every mutant run of it was green`, so it is alive. The exception is `e00915fb`, whose `margin < 0.0` site was already killed by the existing `D3-wave-c7054b2e` pin; its `bias <= 0.0` site was alive.
- At this head, each reads `killed by tests/guard_pins.py: <file>:<line> <KIND>`, both `e00915fb` sites included.
- Every triaged anchor reads `LAZY AND NEVER RUN` at this head, so it is still alive against the new checks.

**Ledger rows.** The `killed_by` rows were written by `mutation_table.pin_entry`/`row_text`. Each was measured on a `git archive HEAD` copy with that one site's `old` line replaced by its `new`, run through `mutation_table.run_script`. Every mutated run is `rc=1 failed>=1` against an unmutated `rc=0 failed=0`. The checks going red are:
- b65ba388: `R11-D3-mutant-survivors b65ba388 no heat loss earns no solar reduction`
- dd84d80c: `R11-D3-mutant-survivors dd84d80c an empty floor-bound set breaches by 0`
- 03186ecd: `R11-D3-mutant-survivors 03186ecd a 30 C flue probe is not a fire`
- 440ee7e3: `R11-D3-mutant-survivors 440ee7e3 a stale probe warns once per outage`
- e00915fb: `R11-D3-mutant-survivors e00915fb a miss with no bias leaves the comfortable days`. The `margin < 0.0` site also reddens `R11-D3-PINS-fabric D3-wave-c7054b2e...` (failed=2).
- 4fdd8846: `R11-D3-mutant-survivors 4fdd8846 the inverter meter replaces the current PV step`
- 4f3bbbac: `R11-D3-mutant-survivors 4f3bbbac unbacked tanks deliver nothing`
- 0486e863: `R11-D3-mutant-survivors 0486e863 the buffer UA is memoised on its inputs`
- 6428a6b2: `R11-D3-mutant-survivors 6428a6b2 an idle valved lane raises no floating-point warning`

**Triage evidence.**
- `d5301036`: `tools/audit/seat/mutant_run.py --in-place` over the field digest printed `SURVIVED NULL` and `SURVIVED d5301036`.
- `8291ce8c`: the same driver over scalar/batch bitwise-parity probes at `dt_hours` 0, 1e-7, 1e-8 and 1e-9 printed `SURVIVED` for every probe. The warning probe (`6428a6b2`) on the same spec printed `KILLED`, which is that run's positive control.

## Null control

- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 396 GUARD PIN CHECKS PASSED` at this head, and `ALL 387 GUARD PIN CHECKS PASSED` at 7c9ffb60. Every new check passes on the unmutated tree.
- Each new check also carries its own null arm: the input one step off the boundary (30.5 C against 30.0 C; a 10 K-colder house against no heat loss; an unblocked/backed store; an unmetered PV step; a changed cooling rate). That arm would read the same if the check were vacuous.
- Every `--anchor` run in which a mutant went red at this head (10 runs, one per killed anchor) printed `null control custom_components/heatpump_optimizer/coordinator.py:395 NULL_COMMENT survived tests/guard_pins.py`. The tool runs the null control only once a mutant run is red, so the all-green runs at 7c9ffb60 defer it.

## Figures

- unpinned sites 1115 at 7c9ffb60, 1098 at 6233e14d: `python3 tests/mutation_table.py` (its `unpinned site(s) of 8742 candidate sites` line; the ratchet base it names is 7c9ffb60). The difference of 17 is 10 killed sites (nine anchors, `e00915fb` holding two) plus 7 triaged single-site anchors.
- nightly survivors 40, 16 in this batch's modules: the `UNPINNED ... -- lives` lines of `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<id>/logs` for jobs 143130443444, 143130443512, 143130443488 and 143130443412, deduplicated. This excludes the one `null control ... survived every driver` line, which is not a site.
- gate scope `MODE: SCOPED -- 3 script(s) run, 35 scoped out` (doc_claims.py, entities.py, guard_pins.py): `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`.
- guard pin checks 387 at 7c9ffb60, 396 at 6233e14d: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`.

## Red checks

none

## Forward-carry

none

## Friction

- frugal-routing: cost: the session's inline-search guard (5 operations per prompt) refused reading the code under triage three times, and each read went through a subagent. Carry: dismissed: a harness setting outside this repository, not a repository rule.
- nightly-artifacts: unenforced: the brief says to read survivor lists from the nightly artifacts, but `actions/artifacts/<id>/zip` redirects to a blob host the agent proxy refuses. The job logs carry the same `UNPINNED ... -- lives` lines and were used instead. Carry: dismissed: the cloud environment's network policy, owned by the environment, not this repository.
