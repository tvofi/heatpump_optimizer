# Design: R11-MUTPIN-coordinator — classify every unpinned mutation site in coordinator.py

Base: `8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a` (= `origin/main`; no predecessor, `After: none`). Revision 2, on top of `ab54bcc5`, answering `design-verdict/r11-mutpin-coordinator` at `bb09c074` (`Design review: revise ab54bcc5 harness`); §0 maps each point to its change.

## 0. Answers to the verdict at bb09c074
- Revise (1), 9584 GUARD_OFF: reclassified **E → K** (§4). Re-read against Home Assistant, not `tests/harness.py`: `homeassistant-2025.6.0` wheel, `homeassistant/core.py:2145-2152`, `StateMachine.get` is `self._states_data.get(entity_id) or self._states_data.get(entity_id.lower())`, so `get(None)` raises `AttributeError`. `_resolve_away` (`coordinator.py:9610` at base) passes `config.presence_entity`, default None (`away.py:70`; `entry_config.py:135` `away_presence_entity = _entity_slot()`, None for any falsy stored value). Under the mutant every install without a presence sensor raises out of `_resolve_away` each cycle. The killing check is in §4; the D12 row "presence sensor absent" is in §6; the projection is 43 killed / 53 in scope, 10 equivalent, 0 gap (§4).
- Fixer note 9931-reason: the reason in §4 now states the real bound, `0 < idx < len(trajectory)` (`coordinator.py:9935`), and the survivor_triage row carries that text.
- Fixer note fake-vs-ha: every equivalence reason in §4 is argued against Home Assistant's `hass.states` and the production readers, not the test fakes. 8914 re-checked that way: see its row.
 Kit: `seats/coordinator` at `3148e34b06c1c68dd838adcfb264f02527948b36`, drained at `004f30d3f5`.

## 1. Re-measure at base (scope)
Enumerator: `inventory()` over `custom_components/heatpump_optimizer/coordinator.py` filtered by `unpinned_sites(load_budgets(), ...)` from `tests/mutation_table.py` (the per-operator view is `python3 tests/mutation_table.py --list <KIND>`). At base it prints 53 unpinned sites = the kit's 7 kills + 46 survivors. `git diff 004f30d3f5 8a9c9a5e -- coordinator.py` touches no site line (it shifts lines by −2 past line 3424, already reflected in the brief's triage keys); every anchor and `old` text is unchanged, so **all 53 are in scope, none moved, none pinned by another PR**. The 7 register rows in `tests/mutation_survivors.json` are 7 of the 46.

## 2. Owning seam
Production owner: `coordinator.py` (methods' seams per `tests/seam_map.json`); this group changes **one** production line (site 10187, §4) and otherwise only tests and the ledger. Test owner: `tests/guard_pins.py`, the established survivor-pin driver, which already drives coordinator.py and holds four of the drained pins; its measured pool cost is 7.1 s against `tests/features.py`'s 939.7 s (kit `pool_seconds.json`), so each `mutant_run.py --spec` proof costs seconds, not quarter-hours.

## 3. Shape
- Land the drained pins: extract `seats/coordinator` and from `tests/` run `mutation_table.apply_drained(<dir>, <HEAD>, mutation_table.drain_changed(<dir>/head contents, <HEAD>))`. Expected: 7 `killed_by` rows (drivers `tests/guard_pins.py` ×5, `tests/typing_ruler.py`, `tests/entities.py`, `tests/features.py` as recorded), none dropped.
- Add one killing check per (K) site below to `tests/guard_pins.py`, each calling the coordinator method on a harness coordinator and asserting the behaviour the mutant breaks (never re-computing the production formula). Record each under `killed_by`.
- Record each (E) site as `survivor_triage` `equivalent` with the reason in §4, by hand, one row per anchor.
- Remove the 7 register rows as `tests/entities.py`'s survivor-register check requires once the sites carry dispositions.
No interface, payload key or entity attribute changes.

## 4. Per-site classification (base line, operator → mutant: verdict, the separating input or the equivalence reason)
Two mutants sharing one line share one ledger anchor; a `killed_by` row covers both, so **both mutants on such a line are proven killed** (`mutation_table.py --anchor`).
- 2497 CMP `<=`: **E** — at `now_s == starts[0]` both return `trajectory[0]`: the mutant via the head branch (0 ≤ 900), the original via `covering_index`, which covers `starts[0]` with index 0.
- 4362 CMP `<=`: **K** — `dhw_inlet_reference = 39.0` returns litres. 4362 GUARD_OFF: **K** — inlet 39.5 returns `{}`.
- 4367 CMP `>=`: **K** — `shower_flow_lpm = 0` gives no `shower_minutes` (mutant divides by zero).
- 4491 CLAMP_DROP: **K** — a plan with timestamps under a 0-minute step does not raise (mutant: ZeroDivisionError).
- 5040 CLAMP_DROP: **K** — `compute_cop` stubbed to 0.5: rise uses COP 1.0.
- 5045 CMP `<`: **K** — tank capacity exactly 1e-6 returns None.
- 5119 GUARD_OFF: **E** — on this path the probe already read the entity as present and non-numeric; `read_state` at `UNBOUNDED` sets a problem only with `text is None` (`_begin`) and `_age_gate` cannot go stale with no limit; `parse_bool(None)` reads `"none"`, in neither token table and not finite, so returns None, the original's value.
- 5191 CMP `>=`: **K** — an all-zero external-heat forecast returns None.
- 5314 CMP `<`: **K** — modelled COP exactly 0.1 returns the modelled refusal. 5314 GUARD_OFF: **K** — 0.05 returns it.
- 5654 GUARD_OFF: **K** — a NaN residual leaves the open-window CUSUM's statistic finite and unchanged (mutant feeds NaN to it).
- 5789 GUARD_OFF: **K** — a NaN residual emits no "too large to be a heat loss error" record (mutant reports a non-finite residual as oversized); state is equal either way, so the check is on the log record, and the body says so.
- 7232 CMP `<=`: **E** — the extra padded element is past `n_steps`; every series is sliced `[:n_steps]` before use, and the humidity overlay indexes below `n_steps`.
- 7247 CLAMP_DROP: **K** — Open-Meteo humidity 120 lands as 100.
- 7449 CLAMP_DROP (register): **K** — displace above the configured maximum publishes the maximum.
- 7517 GUARD_OFF: **K** — smart-write with no valve write entity calls no service.
- 8228 GUARD_OFF: **K** — an empty month returns None.
- 8531 GUARD_OFF: **K** — an event with no new state changes no tracker and does not raise.
- 8550 CMP ×2: **K** — two samples at the same instant, and two exactly 900 s apart, each fold with the original's spacing rule.
- 8603 CMP `<=`: **K** — tank exactly at the DHW minimum, rooms warm: not a floor hold.
- 8718 GUARD_OFF: **K** — no fuse: advisor state untouched, no simulate call.
- 8771 CMP `>=`: **E** — at `breach == 0.0`, `max(0.0, min(0.0, d))` is 0.0 for every numeric `d`.
- 8800 CMP `<`: **K** — `now` equal to the outage-hold end with a cold tank: not held.
- 8897 CMP `<`: **E** — `damp = 1.0 - trust()`, `trust()` clipped to [0, 1]; near 1e-9 the subtraction is exact (Sterbenz) and a multiple of 2^-53, and 1e-9 is not one (measured: `(1e-9/2**-53).is_integer()` is False), so equality is unreachable.
- 8899 CLAMP_DROP: **K** — a 0.5-minute step yields the 1-minute margins.
- 8914 GUARD_OFF: **E** — re-argued against the production reader, not a fake. `indoor_humidity_entity` is `_entity_slot()` (`entry_config.py:154`), parsed by `_entity` (`entry_config.py:86-88`) to None exactly when the stored value is falsy. Under the mutant `InputReader._begin` (`inputs.py:1115`) gets `entity_id=None` and falls back to `config.get(CONF_INDOOR_HUMIDITY_ENTITY)`, which is that same falsy stored value (`EntryConfig.__getitem__` reads `raw`). A non-string becomes None (`inputs.py:1119-1120`), and `""` stays `""`, so `if not entity_id` (`inputs.py:1135`) sets `not_configured` and returns **before** `hass.states.get` is reached. HA's `None.lower()` path is never hit. The reading is not ok, the value is None, and the method returns None, the original's value. The reader is built and dropped inside the call, and its `InputHealth` is per-instance, so no state outlives it.
- 9131 CMP ×2: **K** — capacity exactly 1e-6, and `dt_h` exactly 1e-6, each leave the aperture accumulator untouched.
- 9135 CMP `<`: **K** — solar gain stubbed to exactly 1e-6: untouched.
- 9147 CMP ×2: **K** — exactly `SOLAR_APERTURE_MIN_SAMPLES` samples move the scale; and with `SOLAR_APERTURE_ALPHA` patched to 0 and a seeded variance of exactly 1e-6 the scale stays put.
- 9584 GUARD_OFF: **K** (was E; the verdict at bb09c074) — under the mutant `self.hass.states.get(None)` runs, and Home Assistant's `StateMachine.get` calls `entity_id.lower()` on a miss, so it raises `AttributeError` where the original returns `(None, {})`. Killing check in `tests/guard_pins.py`: a harness coordinator whose `hass.states` is a stub keeping HA's `get` contract (it records each call and evaluates `self._data.get(entity_id) or self._data.get(entity_id.lower())`). `_entity_state(None)` must return `(None, {})` and record no lookup. A second assertion drives `_resolve_away` with no presence entity configured and checks it completes. The `.lower()` stub is HA's own line, not the production formula under test. The spec's NULL mutant must survive, and the check must fail under GUARD_OFF with the `AttributeError`.
- 9666 GUARD_OFF: **E** — `_weather_forecast` is only ever a list (initialised `[]`, assigned plausible-row lists); an empty one leaves `best` None and returns None.
- 9931 GUARD_OFF: **E** — `dhw_temp_trajectory` is always a list (`optimizer.py:2681/4082`), defaulting to `[]`. The lead loop's bound is `0 < idx < len(trajectory)` (`coordinator.py:9935`), and `len([]) == 0` leaves that range empty, so nothing is filed either way.
- 9935 CMP ×2: **K** — called with `dt_h = 3.0` (lead 1 h rounds to index 0) files nothing for that lead; a trajectory of length equal to a lead's index does not raise.
- 9966 GUARD_OFF: **E** — `plan_promise` returns None when `len(room) - 1 < 1`, and the lead loop files nothing on an empty trajectory.
- 9974 CMP ×2: **K** — as 9935, with a 180-minute step and a short trajectory.
- 10005 CLAMP_DROP: **K** — a 0.5-minute step reads the step the 1-minute floor gives.
- 10010 CLAMP_DROP: **K** — a trajectory shorter than the interval returns its last value.
- 10187 CMP ×2 (one anchor): `kwh >= 0` is **equivalent** (every extra cost needs `kwh > 0`, so `len(costs) > 1` implies it) while `len(costs) >= 1` is **killable** (one cost, `kwh > 0`: no `cheapest`). The ledger cannot hold both verdicts on one anchor, and a `killed_by` row would print `PIN NOT REPRODUCED` on every nightly that re-draws it. **Design: delete the redundant conjunct**, leaving `if len(costs) > 1:` (behaviour identical by the implication above), and pin its single CMP site with the one-cost check.
- 10245 GUARD_OFF: **K** — a roll that closes no month schedules no ledger save.

Projected: 36 killed of the 46 survivors (one of the 10187 pair is removed, not killed), plus the 7 drained → **43 killed / 53 in scope, 10 equivalent, 0 gap**. After the 10187 edit the scope is 52 sites (43 killed, 9 equivalent). The fixer reports the measured figure, not this projection.

## 5. Alternatives (each lost on the code)
- Checks in `tests/features.py` (owns most of these methods by reference count): lost on cost, 939.7 s per proof run against 7.1 s, and every pin re-driven nightly at that price.
- 10187 kept as written, `killed_by` on the shared anchor: lost, the nightly re-verification reports the equivalent mutant as not reproduced forever. `survivor_triage equivalent` on the anchor: lost, it would also cover the killable mutant.
- Config-bound clamps (4491, 8899, 10005) as equivalent because the options flow never offers such a step: lost, the method separates them for any `OptimizationConfig`, so "no observable behaviour separates" is false.

## 6. Sibling sites
The enumerator in §1 is the whole universe; all 53 are classified above. New sites the 10187 edit creates: one CMP_BOUND, pinned in this PR.
D12 (null control: unconfigured keys behave as before, goldens byte-identical — production diff is one line proved equivalent): each check states the setup row it runs — DHW present (4362, 4367, 8603, 8800, 9935), DHW absent (9931), buffer vs DHW tank (5040, 5045), mixing valve smart-write without write entity (7517), ECL110 surface (7449), external-heat entity configured (5119), indoor-humidity sensor absent (8914), presence sensor absent (9584: `away_presence_entity` unset, the default, so `_entity_state(None)` returns `(None, {})` with no state-machine lookup and `_resolve_away` completes; presence sensor present is the same check's control and must still read the entity), capacity tariff on (8550), fuse absent (8718), single- and two-zone sensor trajectory (9974, 10010), solar-aperture learning on (9131–9147). Cooling, zones beyond two, emitters: no site reaches them.

## 7. Evidence plan (by file)
- `tests/guard_pins.py`: each new check passes on unmutated base (null control) and fails under its mutant: `tools/audit/seat/mutant_run.py --spec` per site, the spec's NULL mutant surviving; double-site lines via `mutation_table.py --anchor`.
- `tests/mutation_ledger/killed_by/` and `survivor_triage/`: 43 + 9 rows; `tests/mutation_survivors.json`: 7 rows removed.
- Round notes: run the vacuous probe (`proto/vacuous-probe`) against the body and answer each rule line; prepr scoped only (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`); the `## Red checks` line reads `tests / mutation`.
- Goldens: none move (no value-bearing path changes); no claim file touched.

## 8. Hot files, serial position, carries
Hot: `tests/guard_pins.py` (sibling R11-MUTPIN groups may append to it: rebase, re-run steps 2–8), `coordinator.py` one line in `_contract_comparison`. No `after` edges. No p1/p2 split: the ledger rows are data, no grader registration. Carries: none owed or received.
