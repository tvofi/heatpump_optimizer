# R11-OUTSIDE-DHW-APPROACH-LEARNER: a hot-water approach learned per install raises the hot-water leg minimum

Designer seat, round 3, answering `Design review: revise 6f46d7e576d074329ddbdbcf206f843c698a15e6 architecture-unsound` (design-verdict d2a5d915560f43c51498d413442bffb0c599e915). Base and `origin/main`: 44bcd608243a2333aecde2f6be61460c67f2bc58. `git diff --stat 2c2d7a2dc317927abbe5e605516b101bfb0b6943 44bcd608243a2333aecde2f6be61460c67f2bc58 -- custom_components` prints nothing, so every production `path:line` below is unchanged since rounds 1 and 2.

**Round-3 answers.** Revise point 1 (the gate undoes the raise): changed. The passed-sample requirement now gates only the first raise; a persisted raised flag lifts it (section 3 items 5-6), the invariant is restated so it holds as written, and section 5's censoring test and harness perturbation run the window until no fixture pass is left. Carry r4 (on-change stamp): changed, section 3 item 3. Carry r5 (eviction lowers): documented as intended in section 3 item 6 and pinned in section 5. No predecessor (`After: none`). The finding is design note d3 of `design/R11-OUTSIDE-DHW-SHORT-CHARGE` round 1 (8cb0174e2be380ca5107a9e03574a3d76d2821e9, item d3). The evidence is the outside contributor Bankaifan's 60 s series (#3529, comment 7556716141), cut by pull request 4205 at 9ef50ff9e7e36206d02df7e21ecf256c8b716e8f (fixture blob d2e52dbe22, harness blob 6fcc869012). #4205 is unmerged at the base (`git merge-base --is-ancestor 9ef50ff9e7e3 origin/main` fails). Credit Bankaifan and #3529 by name in every commit and the body. **No finder harness: outside report**; the evidence is the harness re-run in section 1.

**Owner decision pending (verdict, item a3):** whether a learner worth 0.75 min on the one evidence install is built at all, and whether it has its own toggle. No fixer dispatches before that ruling is quoted on a verdict.

## 1. The measurement

`python3 -I dev/audit/harnesses/dhw_short_charge.py series dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json` at 9ef50ff9e7e3. Approach: minutes from a hot-water entry to the first supply reading above the tank reading in force.

| entry | from | minutes | supply / tank at entry | approach |
|---|---|---|---|---|
| 12-05 06:52 | running heating | 44.1 | 31.4 / 45.9 | 14.5 |
| 12-05 09:44 | stop | 34.8 | 25.9 / 42.7 | 15.5 |
| 12-05 10:39 | stop | 1.5 | 25.2 / 44.6 | censored at 1.5, below the 10 served |
| 12-05 12:01 | running heating | 37.1 | 31.0 / 44.6 | 1.5 |
| 12-06 23:35 | running heating | 39.0 | 36.3 / 45.2 | 7.0 |
| 12-07 12:51 | running heating | 3.0 | 30.2 / 48.9 | pump-entered, not sampled (#4205 body) |

Null (harness): supply reads below the tank at all six entries. Under `DEFAULT_MODE_LEG_MIN_MINUTES` (10), a split step's hot-water leg can end before the pass on 2 of the 4 passed charges. The estimator of section 3 gives 10.75 min here, a raise of 0.75 min. One install, four passes, one from a stop.

## 2. The shape, and what loses

**Chosen:** a per-install product-limit median of measured approaches **raises** the hot-water leg minimum that `duty_legs.entry_rule` (`duty_legs.py:103`) reads. It never lowers it, is capped by `leg_minimum` at `LEG_MIN_MAX_MINUTES` (`duty_legs.py:42`, one plan step), never raises a configured 0, and is 0 on a combi store. It changes no level, store program or step count.

Losers (unchanged from round 1 except the estimator):
- **Derate the credit of a charge's first minutes** (`_dhw_plan_temps`, `_StoreProgram._rise`): refused in round 1 of the short-charge design; run age would become kernel state at two sites plus `duty_legs`, and item n2 of carry 33de40d6 is unmeasured.
- **Lower the minimum when the approach is short**: the configured value is a floor the user chose.
- **A config toggle**: a field and three translations for a value bounded in `[configured, 15]`; configured 0 already turns minimum legs off. Owner item a3.
- **State in `DutySwitchLearner` or `dhw_learning.DhwProfileLearner`**: `module_excess_loc` has zero headroom and both host files are over the module limit; `DhwProfileLearner` never hears a mode write. The pure functions go in a new module.
- **Median over passes only, dropping censored legs (round 1)**: refused by the verdict, point 2. A leg the arbiter ends at the learned minimum before the pass is dropped while every shorter pass is kept, so the estimate drifts down and undoes its own raise.
- **Median over passes plus censored-at-duration**: reads a lower bound as an exact value. With passes {1.5, 7, 14.5, 15.5} and one leg censored at 10.75 it gives 10.75; the product-limit median gives 14.5, because a leg still short of the tank at 10.75 is evidence the approach exceeds 10.75. Censored-at-duration cannot rise from censored evidence at all.

## 3. Seam, interfaces, data flow

**Owner: `custom_components/heatpump_optimizer/duty_switch.py`.** It hears every hot-water entry the integration writes (`note_mode_write`, `duty_switch.py:517`), owns the pump's store (`record_for`, `duty_switch.py:494`), and its `_fields` (`duty_switch.py:691`) is the one writer of the minimum both readers get. The arithmetic is a new module of pure functions (named in prose; the brief linter refuses a symbol not in the tree), called by `duty_switch.py` only. `tests/seam_map.json` maps coordinator methods only, so no entry is owed. **Callers only:** `pump_arbiter.py` (`_switch_context`, `pump_arbiter.py:1717`, fills three new fields), `duty_legs.py` (`entry_rule` gains one argument), `optimizer.py` (`_leg_rule`, `optimizer.py:295`; one `OptimizationConfig` field beside `duty_leg_stopped`).

**Changes.**
1. **Context.** `SwitchContext` (`duty_switch.py:110`) gains: the supply value and its source age (`InputReading.value`, `age_minutes`, `inputs.py:111`; `reader.read(CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)` as `flow_lift.py:86` does, `None` unless `ok`); the tank value `inp.state.dhw_temperature` with its reading's age; whether each of the two sources has been seen polling (item 3); and a combi flag from `inp.params.combi_tank_active` (`pump_arbiter.py:351`, `thermal_model.py:317`). All default to `None`/`False`, so every existing constructor is unchanged. Both temperatures come through `InputReader.read`, which converts to °C (`inputs.py:890-915`).
2. **Episode open.** At `note_mode_write`, an entry to `pump_mode.MODE_DHW` opens an in-memory episode when: the record is loaded; the configured `mode_leg_dhw_min_minutes` is above 0 (at 0 every leg would be "served" 0 and kept, and the learned value has no reader); the combi flag is false; the episode void set (item 4) is clear; supply and tank are both present; supply is below tank. It records the entry time, entered-from (`running_signal.running_now(rec.signal) is False` = stop), and the **minimum served**: the record's latched hot-water minimum (item 6) at the write.
3. **Episode close.** At each `note_pass` (`duty_switch.py:527`; `_TICK` 1 min, `pump_arbiter.py:263`) each of the two readings gets an **effective stamp**, and the comparison's stamp is the later of the two. A source seen polling (`inputs.source_polls`, `inputs.py:328`: `last_reported` moved past `last_updated`) is stamped `when - age_minutes`, the stamp `state_stamp` (`inputs.py:243`) takes. A source never seen polling reports only on change, so its held value is current at the tick within its report threshold, and it is stamped `when` (carry r4); its age measures stillness, which is why `INPUT_ON_CHANGE_MAX_AGE_MINUTES` holds the supply at `inf` (`const.py:1931`) and the reading stays `ok`. The arbiter fills the two polling flags in `SwitchContext` beside the values, with the reader's `hass` as owner. A comparison stamped at or before the entry is not a close, whatever its values (carry r1). The first comparison stamped after entry with supply above the tank closes the episode **passed**, at that stamp minus entry. The entry guard (supply below tank at entry, item 2) means a pre-entry supply value can only read above the tank if the tank reading fell since; that crossing is stamped by the tank's report, so it closes at the tank's stamp rather than waiting for the next supply report. A mode write leaving hot water closes it **censored** at its duration. A pass with the episode void set active drops it. A restart drops an open episode (the leg record is memory only).
4. **Episode void set (carry r2).** The episode reads the context's own fields, not `void_cause` (`duty_switch.py:143-151`): supply off, not plan control, defrost, disinfection, boost, electric heat, fault. It **excludes** `feedback_loop`. That cause is `loop_moved` (`pump_arbiter.py:1728`): the power-feedback loop sent a space-side target. A hot-water leg's supply is not driven by the space target, so voiding on it would void every hot-water episode while the loop runs. `void_cause` and the space learner are unchanged. The attribute's doc states the exclusion; a test pins it (section 5).
5. **Samples.** The store keeps, under one new key of the duty-switch record read by `stored_record`/`from_record`, the last 10 kept samples (minutes, passed or censored, entered-from) and a **raised flag**: set the first time item 6's estimate is above 0, never cleared by the window; a missing or malformed key reads as no samples and flag clear, so `STORE_VERSION` stays 1. A **censored sample is kept as a lower bound when its duration is at least the minimum served at its entry** (verdict point 2); a shorter one ended for a reason other than the minimum and is tallied, not kept.
6. **Estimate.** Product-limit (Kaplan-Meier) median over the kept samples, passes as events and censored as right-censored at their duration. Let S step down at each pass time. The estimate is the first pass time t with S(t) < 0.5; where S(t) = 0.5 exactly and a later pass exists, the midpoint of t and the next pass time; where S never falls below 0.5 (or reaches exactly 0.5 at its last pass), the largest kept duration, a lower bound. Gate: at least 3 kept samples, and, **while the raised flag is clear**, at least 1 of them passed; otherwise 0. Capped at `LEG_MIN_MAX_MINUTES`. The pass requirement exists so that a run of short-ended legs on a fresh install cannot raise from censored evidence alone; once the install has raised on a measured pass, an all-censored window is the evidence the learner exists for (legs cut at the learned minimum before the supply passed), and the product-limit fallback reads it as the lower bound it is. Values: fixture passes {1.5, 7, 14.5, 15.5} give 10.75 (S = 0.5 at 7, midpoint with 14.5); dropping 15.5 gives 7.0; plus one leg censored at 10.75 gives 14.5; passes {1.5, 7} plus three legs censored at 10.75 give 10.75. The verdict's run, from the fixture appending legs censored at 10.75 to the window of 10, with the cap: 10.75, 14.5 (×6), 15.0, 10.75 (×7 to the 14th append); with the flag ignored the same run reaches 0 at the 10th append, the defect point 1 names. Appending legs censored at the minimum served each time instead: 10.75, 14.5, 14.5, then 15.0 to the 14th append (0 from the 10th without the flag). Computed by the round-3 script in the appendix.
   **Why the latch, not a floor kept while no pass is in the window:** a floor holds a value after the evidence for it has left the window, which carry r5 rules out (eviction of a long pass must be able to lower the estimate), and it is a second number beside the estimator; the flag changes only which samples may count, and the estimate stays one product-limit median.
   **Eviction lowers by design (carry r5):** the window drops its oldest sample on each append, and dropping a long pass lowers the median (the run above: 15.0 to 10.75 when 15.5 leaves). The attribute's doc says the estimate adapts to the last 10 legs and is not monotone over time.
7. **One write, both readers.** `_fields` latches the estimate on the record beside `solve_stopped`, as 0 when the last context's combi flag was set, and writes it as a new `OptimizationConfig` field, default 0.0. `entry_rule(split, cfg, before, stopped, approach=0.0)` sets `dhw_min = leg_minimum(max(c, approach)) if c > 0 else 0`, `c = cfg.mode_leg_dhw_min_minutes`. `duty_switch.leg_rule` (`duty_switch.py:565`) passes the latch, `optimizer._leg_rule` the config field; arbiter and planner read one value per solve.
8. **Surface.** `starts_attributes` (`duty_switch.py:556`) adds the estimate, the kept count and the short-censored tally.

```
pump_arbiter._switch_context ─ supply+age, tank, combi ─> SwitchContext
pump_arbiter (mode write) ─> duty_switch.note_mode_write ─ MODE_DHW, not combi, supply<tank ─> episode(entry, from, served_min)
pump_arbiter (tick) ─> duty_switch.note_pass ─ stamp>entry & supply>tank | leave | void ─> sample ─> store(10)
duty_switch._fields ─ KM median (0 if combi/gate) ─> rec latch ─> duty_switch.leg_rule ─┐
                                    └─> OptimizationConfig ─> optimizer._leg_rule ─────┤
                         duty_legs.entry_rule(..., approach) ─ dhw_min = max(c, approach) ─> LegRule
```

**Invariants.** Below the gate, with `c` = 0, or on a combi store, every `LegRule` equals today's. The estimate only raises `dhw_min` and stays in `[c, LEG_MIN_MAX_MINUTES]`. Adding a censored sample at or above the minimum served at its entry, with no sample evicted, never lowers the estimate (it enlarges the risk set before it, and can only satisfy the 3-sample gate, never fail it). After the first raise, while the window holds no pass, the estimate is the largest kept duration, so it is at least the minimum served at the newest kept leg's entry: the learner never undoes its raise through legs it cut. Only eviction lowers it (carry r5). `heat_min`, levels, the store program and run counts are untouched. No sample from a write the integration did not make, under the episode void set, or from a reading stamped at or before entry. An unreadable store reads empty.

## 4. Sibling sites and the D12 matrix

Sibling command: `git grep -n "entry_rule(\|mode_leg_dhw_min_minutes\|note_mode_write(\|_switch_context(\|SwitchContext(\|stored_record\|from_record\|starts_attributes\|void_cause(" -- custom_components tests`. Each hit is covered by section 3, a positional `LegRule`/`entry_rule` builder in `tests/` that a defaulted argument keeps valid, or a translation string whose meaning is unchanged. Class checks traced to their tail: `running_now` (settled, pending, never fed), the supply reading's `ok` and `age_minutes` (stale past `INPUT_MAX_AGE_MINUTES`, unit), `dhw_temperature` `None`, `combi_tank_active`, and the episode void set.

Axes from `python3 -I tools/audit/enumerate.py d12-cells`. Each row is a test unless marked not reached.

| D12 cell | tank side read as `dhw_temperature` | behaviour | test |
|---|---|---|---|
| reference: `pump_duty_mode=control`, mode, supply, DHW temp present, combi off | the potable tank probe (`coordinator.py` `tank_levels`, non-combi branch) | learns; raises after the gate | fixture agreement + rule test |
| combi enabled but `combi_tank_active` false (no buffer store, or coil active) | potable tank probe, as reference | as reference | rule test with combi flag false |
| `combi_tank=internal_coil` | the buffer store, buffer probe first (`coordinator.py` `combi_tank_seed`) | no episode; latch 0; minimum = configured. Supply above store is the approach to the store both legs charge, and the hot-water plan is a feasibility repair, never a scored candidate (`optimizer.py:473-478`) | null |
| `combi_tank=tank_in_tank` | as internal_coil | as internal_coil | null |
| `combi_tank=external_station` | the buffer store; potable volume 0 (`const.py:1061`), so no potable tank exists to pass | as internal_coil | null |
| combi turned on with samples stored | — | latch 0 while combi; samples kept for a later turn-off | null |
| `CONF_DHW_TEMP_ENTITY=absent` (non-combi) | none | no episode; minimum = configured | null |
| `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY=absent` | — | no episode | null |
| supply reporting every 5 min (on change or slow poll) | — | close at the first reading stamped after entry above tank; never before the 1-min close, at most one period after | 5-min series test (carry r1) |
| supply reading stamped before entry above tank | — | not a close | stamp test |
| supply reporting only on change (never seen polling), idle past its polling limit | — | reading stays `ok` (on-change limit `inf`); stamped at the tick; closes at its first post-entry report above tank | stamp test, on-change case (carry r4) |
| DHW temp reporting only on change, falling below a held supply value | potable tank probe | closes at the tank's stamp | stamp test, on-change case |
| `CONF_HEAT_PUMP_MODE_ENTITY=absent`, or read-only mode slot | — | no write lands; no episode | null |
| `pump_duty_mode=observe` / `off` | — | `plan_control` false; no episode | null |
| `CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY` / `CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY=present`, lit | — | episode dropped | void test |
| power-feedback loop moved (`loop_moved`) | — | episode kept | feedback test (carry r2) |
| `compressor_modulation=on_off` / `modulating` / `auto` | — | same episode rule | rule test per value |
| `CONF_BUFFER_TANK_TEMP_ENTITY=present`, combi off | potable tank probe; the buffer probe is not read | as reference | reference with buffer config |
| `temperature_unit` in °C/C/degC | — | identity | reference |
| `temperature_unit` in °F/F/degF/K, supply and DHW in different units | — | both converted to °C by `InputReader.read`; same episodes as all-°C | unit test: supply degF, DHW degC, and K |
| `layout=no_valve` / `single_tank_valve` / `two_tank_4way` / `valve_upper_direct_slab` / `slab_shunt` | — | not reached: the `TOPOLOGY_*` key (`const.py:426-434`) is a space-side valve layout; `git grep -n "TOPOLOGY\|topology" -- custom_components/heatpump_optimizer/duty_legs.py custom_components/heatpump_optimizer/duty_switch.py custom_components/heatpump_optimizer/pump_arbiter.py custom_components/heatpump_optimizer/pump_mode.py` prints nothing, and `tank_levels` reads no layout | not reached |
| `mixing_valve_mode` any; `CONF_MIXING_VALVE_*` | — | space side downstream of the supply sensor | not reached |
| `climate=summer_cool` | — | a cooling write is not `MODE_DHW` | null |
| `two_zone_mode`, `emitter` | — | not read by the leg rule or the episode | not reached |
| configured `mode_leg_dhw_min_minutes` = 0 | — | no episode opens; stays 0; stored samples and flag untouched | null |
| raised flag set, window holds no pass | — | estimate = largest kept duration, >= the minimum served at the newest kept entry | censoring test |

**Null control (owner order):** an empty store, the goldens' state, gives approach 0 and every `LegRule` equal to today's; `python3 tests/env_drift.py --all` byte-identical, no claim.

## 5. Evidence, by file (tests homed by `dev/audit/harnesses/features_freeze.py --seam`)

- **Fixture:** from main if #4205 has merged; otherwise the same two blobs (d2e52dbe22, 6fcc869012), which merge clean.
- **Failing test first:** resample the fixture's charges on the 1-min tick and drive the pure episode and estimate functions; the estimate is 10.75 (agreement with `dhw_short_charge.py series`, within one tick), and `entry_rule` with it and `c` 10 serves a split step's hot-water leg 10.75. At the base the leg is 10.
- **Censoring test (round-2 point 2, round-3 point 1):** from the fixture's estimate, append legs censored at 10.75 for 14 appends, past the point every fixture pass has left the window of 10; assert the estimate is >= 10.75 at every step and equals section 3 item 6's sequence; repeat appending at the minimum served each time. A second case clears the raised flag on the same run and asserts 0 at the 10th append (the gate's own control). A leg censored below its served minimum is tallied, not kept, and leaves the estimate unchanged. A store written without the flag reads clear.
- **Eviction test (carry r5):** the run above's 15.0 to 10.75 step when the 15.5 pass is evicted, asserted as a fall, so the doc's "not monotone over time" is pinned rather than read as a defect.
- **Round-3 script (appendix):** the product-limit function and the two runs above, as the fixer's starting oracle for the values; the fixer's tests compute against the production module, never re-implement it (`tests/README.md`).
- **Estimator table test:** the four values of section 3 item 6.
- **Stamp test (carries r1, r4):** the fixture's supply resampled at 5-min sample-and-hold as a polling source; each passed approach is at least the 1-min one and at most 5 min more. A polling reading stamped before the entry with supply above tank does not close. On-change case: the supply reports only when it moves, so it is stamped at the tick; the crossing at its first post-entry report closes there, and a tank reading that falls below a held supply value closes at the tank's stamp. A source first seen polling mid-episode switches stamping at that tick.
- **Feedback test (carry r2):** an episode with `loop_moved` set closes passed; with electric heat lit it is dropped; `void_cause` returns `feedback_loop` as before.
- **Combi tests:** one per `COMBI_TANK_PRESETS` key, each with combi active: no episode, latch 0, `LegRule` equal to today's; combi enabled but inactive behaves as reference.
- **Unit test:** supply in degF and in K, DHW in degC, through `InputReader.read`; same samples as all-°C.
- **Parity test:** the latch read by `duty_switch.leg_rule` and by `optimizer._leg_rule` gives equal `LegRule`s.
- **Null tests:** below the gate, `c` = 0, supply at or above tank at entry, an absent reading, an old store without the key; each `LegRule` equals today's.
- **Harness at both ends:** `series` unchanged at base and head. Add a `learned` subcommand printing the head's estimate on the fixture. Perturbations: remove the two passes above 10, estimate moves 10.75 to 0 (gate: two kept); remove only 15.5, it moves to 7.0; add one leg censored at 10.75, it moves to 14.5; `learned --append-censored 10.75 --count 14` prints section 3 item 6's sequence, never below 10.75, and with `--no-latch` reaches 0 at the 10th append.
- **Effect (carry r3):** `tests/stress.py` solve time at base and head; on the fixture's install config at `c` 10 against the learned 10.75, report cost, and the leg minutes delivered with supply above the tank per charge. Reported, not asserted. An approach equal to the leg minimum ends the leg as supply passes the tank, so the median still leaves about half the measured charges ending before it; the body states that share.
- **Mutation targets:** the raise-only `max`; the `c > 0` guard; the gate (3 kept, 1 passed) and its raised-flag lift; the flag's set and its persistence; the polling/on-change stamp choice and the later-of-two stamp; the censored keep at the served minimum; the KM step and the midpoint; the cap; the supply-above-tank close; the stamp-after-entry guard; the episode void set and its `feedback_loop` exclusion; the combi gate at open and at latch; the entry guard (supply below tank); the arbiter's and the planner's argument (the parity test kills each).

## 6. Files, position, carries

Files: `duty_switch.py`, `duty_legs.py`, `optimizer.py`, `pump_arbiter.py`, the new module, and tests. Size M. Hot files: all four; open pull requests on `optimizer.py` conflict in `OptimizationConfig` by merge order. Serial position: none (`After: none`). Revalidate if #4205 merges first: it edits `duty_legs.py` `_mode_runs`, not `entry_rule`. **Ratchet:** every line in the four host files moves `module_excess_loc` (zero headroom). Pay in the same files, or stop and ask the owner before the push. The new module goes in a measured closure (`tests/closures.json`) or the gate forces FULL. No p1/p2 split.

## Notes for the fixer

- A charge the pump enters by itself (12-07 12:51) is never sampled: no configured input reads the duty a combined mode serves (#4205 body). Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item a1)
- The learner measures the approach to the tank sensor, not to delivered heat (item n2 of carry 33de40d6); the attribute's doc says so. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item a2)
- Whether the learner is built, and whether it has a toggle: owner, before dispatch. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item a3)
- Verdict carries r1 (source stamp), r2 (`feedback_loop` excluded from the episode void set) and r3 (minutes above tank in the effect report) are designed in section 3 items 3-4 and section 5. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (items r1, r2, r3)
- Round-2 carries r4 (on-change stamp) and r5 (eviction lowers, intended) are designed in section 3 items 3 and 6 and pinned in section 5. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (items r4, r5)
- Once raised, an install whose legs are always cut at the learned minimum before the pass climbs to the cap (section 3 item 6, the served run), one plan step; the effect report states the climb's leg minutes. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item r6)
- D12 gap outside scope: a combi store gets no learned approach. Learning one needs a series in which a hot-water leg on a combi store is a scored candidate, which `optimizer.py:473-478` rules out today. Carry: dismissed: no combi hot-water leg is priced as a candidate, so a learned combi minimum has no reader
- D12 gap outside scope: a temperature unit outside `TEMPERATURE_UNIT_TO_C` is adopted raw by `InputReader.read` (`inputs.py:896-903`), so a supply and a tank in different unknown units compare wrongly here as in every other supply/tank comparison. Carry: dismissed: a reader-wide behaviour the reader's docstring records, not reached only by this change

Seat tokens: the harness reports none for this seat.

## Appendix: round-3 oracle script (design only, never merged)

```python
def km(s):  # s: [(minutes, passed)]
    S = 1.0; ts = sorted({t for t, p in s if p})
    for i, t in enumerate(ts):
        S *= 1 - sum(1 for u, p in s if p and u == t) / sum(1 for u, _ in s if u >= t)
        if S < 0.5 - 1e-12: return t
        if abs(S - 0.5) < 1e-12 and i + 1 < len(ts): return (t + ts[i + 1]) / 2
    return max(t for t, _ in s)
def est(s, raised, cap=15.0):
    if len(s) < 3 or (not raised and not any(p for _, p in s)): return 0.0
    return min(km(s), cap)
w = [(14.5, 1), (15.5, 1), (1.5, 1), (7.0, 1)]  # fixture passes, entry order
for latch in (False, True):
    for at in ("10.75", "served"):
        win = list(w); e = est(win, False); raised = e > 0; seq = [e]
        for _ in range(14):
            win = (win + [(10.75 if at == "10.75" else max(10, e), 0)])[-10:]
            e = est(win, raised if latch else False); raised = raised or e > 0; seq.append(e)
        print("latch" if latch else "gate", at, seq)
```
