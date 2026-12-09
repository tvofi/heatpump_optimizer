# R11-OUTSIDE-DHW-APPROACH-LEARNER: a hot-water approach learned per install raises the hot-water leg minimum

Designer seat, round 1. Base and `origin/main`: 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab. No predecessor (`After: none`). The finding is design note d3 of `design/R11-OUTSIDE-DHW-SHORT-CHARGE` round 1 (8cb0174e2be380ca5107a9e03574a3d76d2821e9, Notes, item d3): "A learned approach (supply passing tank after a hot-water entry) needs a series of supply, tank and power at 1 min or finer ... Ask for it on #3805 before any learner." The series is the outside contributor Bankaifan's recording (#3529, comment 7556716141), cut into a fixture by R11-OUTSIDE-RUNS-RESIDUE carry 3, pull request 4205, at 9ef50ff9e7e36206d02df7e21ecf256c8b716e8f (fixture blob d2e52dbe22, harness blob 6fcc869012, the same at a7d1bacd4a23f8c9972ca2cf02699dac2c248862). Both files are unmerged; they are read at 9ef50ff9e7e3. Credit Bankaifan and #3529 by name in every commit and the body. **No finder harness: outside report.** The judge-free evidence is the harness re-run below. The learner is a new feature. The owner ruled on 2026-12-09 that it is a group of its own (the brief). Whether to build it is decided at design review, before any fixer.

## 1. The measurement

`python3 -I dev/audit/harnesses/dhw_short_charge.py series dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json` at 9ef50ff9e7e3. The approach is the minutes from a hot-water entry to the first supply reading above the tank reading in force.

| entry | from | minutes | supply / tank at entry | approach |
|---|---|---|---|---|
| 12-05 06:52 | running heating | 44.1 | 31.4 / 45.9 | 14.5 |
| 12-05 09:44 | stop | 34.8 | 25.9 / 42.7 | 15.5 |
| 12-05 10:39 | stop | 1.5 | 25.2 / 44.6 | never (censored at 1.5) |
| 12-05 12:01 | running heating | 37.1 | 31.0 / 44.6 | 1.5 |
| 12-06 23:35 | running heating | 39.0 | 36.3 / 45.2 | 7.0 |
| 12-07 12:51 | running heating | 3.0 | 30.2 / 48.9 | never (censored at 3.0; not planned, #4205 body) |

**Null (from the harness):** the supply reads below the tank at all six entries, so no approach is 0 by construction. **What it means for the plan:** under the configured default `DEFAULT_MODE_LEG_MIN_MINUTES` (10), a split step's hot-water leg can end before the supply passes the tank on 2 of the 4 passed charges (14.5, 15.5). The rule below publishes the median of the passed approaches, 10.75 min, on this install. That raises the minimum by 0.75 min. **One install, four passes, one from a stop.** The effect on cost and comfort on this install is small and is not measured here. The fixer measures it (section 5). The reviewer weighs a small, bounded gain against a new learner (section 2).

## 2. The shape, and what loses

**Chosen:** a per-install median of measured approaches **raises** the hot-water leg minimum that `duty_legs.entry_rule` (`duty_legs.py:103`) reads. It never lowers it, it is capped by `leg_minimum` at `LEG_MIN_MAX_MINUTES` (one step), and it never raises a configured 0. The learned value applies only to legs the leg rule already places, so it changes no level, store program or step count.

Losers:
- **Derate the credit of a charge's first minutes** (`_dhw_plan_temps`, `_StoreProgram._rise`). Refused in round 1 of the short-charge design (section 2 (a)). Run age would have to become kernel state at two sites plus `duty_legs`. Below-tank supply still heats the lower store, which a top sensor does not show. That case is item n2 of carry 33de40d6, still unmeasured.
- **Lower the minimum when the approach is short** (12:01's 1.5). The user's configured value is a floor the user chose. The learner adds evidence for raising it only.
- **A config toggle for the learner.** It adds a field and three translations for a value bounded inside `[configured, 15]`. Configured 0 already turns minimum legs off. This one is for the owner to weigh.
- **Learner state in `DutySwitchLearner` or `dhw_learning.DhwProfileLearner`.** `module_excess_loc` has zero headroom, and `duty_switch.py` and `duty_legs.py` are each over the module limit (`tests/structure.py`). `DhwProfileLearner` never hears a mode write. So the pure learner is a new module, which carries no excess, and only the wiring lines land in over-limit files.
- **Split estimates for entries from a stop and from running heating.** One pass from a stop cannot support its own median. Each sample stores what it was entered from, so a later group can split without a store migration.

## 3. Seam, interfaces, data flow

**Owner: `custom_components/heatpump_optimizer/duty_switch.py`.** It hears every hot-water entry the integration writes (`note_mode_write`, `duty_switch.py:517`, `rec.leg`). It owns the pump's store (`record_for`, `duty_switch.py:494`). Its `_fields` (`duty_switch.py:691`) is the one writer of the minimum that both readers get. The arithmetic goes in a new module of pure functions (named in prose here; the brief linter refuses a symbol not yet in the tree), called by `duty_switch.py` only. `tests/seam_map.json` maps coordinator methods only, so no entry is owed. **Callers only:** `pump_arbiter.py` (`_switch_context` at `pump_arbiter.py:1717` gains two readings), `duty_legs.py` (`entry_rule` gains one argument), `optimizer.py` (`_leg_rule`, `optimizer.py:295`; one `OptimizationConfig` field next to `duty_leg_stopped`).

**Changes.**
1. `SwitchContext` (`duty_switch.py:110`) gains a supply reading and a tank reading, default `None`. `_switch_context` reads them each tick (`_TICK`, 1 min, `pump_arbiter.py:263`). Supply uses `reader.read(CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)`, as `flow_lift.py:86` does, `None` unless `ok`. Tank uses `inp.state.dhw_temperature`.
2. **Episode.** At `note_mode_write`, an entry to `pump_mode.MODE_DHW` opens an in-memory episode. It records the entry time, from stop or running (`running_signal.running_now(rec.signal) is False`), and the supply and tank at entry. It opens only if the record is loaded, `ctx.void_cause()` is `None`, both readings are present, and the supply is below the tank. At each `note_pass` (`duty_switch.py:527`), the first pass reading supply above tank closes it as passed, with minutes since entry. A pass whose void cause is set drops it. A mode write leaving hot water first closes it as censored at its duration. The leg record is kept in memory only, so a restart drops an open episode.
3. **Samples and estimate.** The store keeps the last 10 samples (minutes, passed or censored, entered-from) under one new key of the duty-switch record, which `stored_record`/`from_record` read. A missing or malformed key reads empty, so `STORE_VERSION` stays 1. A censored sample is kept if its duration is at least `LEG_MIN_MAX_MINUTES`, counted as that value. A shorter censored sample is tallied and left out, because it says nothing about a minimum it fell short of. The estimate is the median of the kept samples once there are at least 3, and 0 before that.
4. **One write, both readers.** `_fields` latches the estimate on the record beside `solve_stopped` and writes it as a new `OptimizationConfig` field, default 0.0. `entry_rule(split, cfg, before, stopped, approach)` sets `dhw_min = leg_minimum(max(c, approach) if c > 0 else 0)`, with `c = cfg.mode_leg_dhw_min_minutes`. `duty_switch.leg_rule` (`duty_switch.py:565`) passes the record's latched value. `optimizer._leg_rule` passes the config's. The arbiter therefore serves the legs the planner priced, as the short-charge group's stopped flag does.
5. **Surface.** `starts_attributes` (`duty_switch.py:556`) adds the estimate and the kept-sample count, so the value the plan uses is visible.

```
pump_arbiter._switch_context ─ supply, tank ─> SwitchContext
pump_arbiter (mode write) ─> duty_switch.note_mode_write ─ hot water ─> episode open
pump_arbiter (tick) ─> duty_switch.note_pass ─ supply > tank | leave | void ─> sample ─> store
duty_switch._fields ─ median(kept) ─> rec latch ─> duty_switch.leg_rule ─┐
                                  └─> OptimizationConfig ─> optimizer._leg_rule ─┤
                         duty_legs.entry_rule(..., approach) ─ dhw_min = max(c, approach) ─> LegRule
```

**Invariants.**
- With fewer than 3 kept samples, or `c` = 0, every `LegRule` equals today's.
- The estimate only raises `dhw_min` and stays in `[c, LEG_MIN_MAX_MINUTES]`.
- `heat_min`, levels, the store program and run counts are untouched.
- Arbiter and planner read one latched value per solve.
- No sample is taken from a write the integration did not make, nor under a void cause.
- An unreadable store reads empty, which gives today's behaviour.

## 4. Sibling sites and the D12 matrix

`git grep -n "entry_rule(\|mode_leg_dhw_min_minutes\|note_mode_write(\|_switch_context(\|SwitchContext(\|stored_record\|from_record\|starts_attributes" -- custom_components` at the base. Each hit is covered by section 3, or is a translation or config-flow string whose meaning is unchanged (the configured value stays the floor). The fixer re-runs it under `tests/` (`features.py`, `features_plan.py` build `LegRule` and call `entry_rule` positionally; a defaulted argument keeps them valid). Class checks traced to their tail: `running_now` (settled, pending, never fed), the supply reader's `ok` (stale past `INPUT_MAX_AGE_MINUTES`, unit), `dhw_temperature` `None`, and `ctx.void_cause`. `N-comment-style` applies to every touched module.

| D12 cell (`tools/audit/enumerate.py d12-cells`) | behaviour | test |
|---|---|---|
| reference: `pump_duty_mode=control`, mode, supply and DHW temp present | learns; raises after 3 kept | fixture agreement + rule test |
| `CONF_DHW_TEMP_ENTITY=absent` (no DHW, or no tank sensor) | no episode; minimum = configured | null |
| `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY=absent` | no episode | null |
| `CONF_HEAT_PUMP_MODE_ENTITY=absent`, or read-only mode slot | no mode write lands; no episode | null |
| `pump_duty_mode=observe` / `off` | `plan_control` false, so void; no episode | null |
| `CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY` / `CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY=present`, lit | `electric_heat` void drops the episode | void test |
| `compressor_modulation=on_off` / `modulating` / `auto` | same episode rule; leg rule already reads both | rule test per value |
| `CONF_BUFFER_TANK_TEMP_ENTITY=present` | supply is the pump's leaving water, upstream of the buffer; unchanged reading | reference rule with buffer config |
| `mixing_valve_mode` any; `CONF_MIXING_VALVE_*` | space side downstream of the supply sensor; not reached | not reached: no read |
| `climate=summer_cool` | a cooling write is not `MODE_DHW`; no episode | null |
| `two_zone_mode`, `emitter` | not read by the leg rule or the episode | not reached |
| configured `mode_leg_dhw_min_minutes` = 0 | stays 0 whatever was learned | null |

**Null control (owner order):** an empty store, the goldens' state, gives `approach` 0 and every `LegRule` equal to today's. `python3 tests/env_drift.py --all` must read byte-identical, with no claim.

## 5. Evidence, by file (tests homed by `dev/audit/harnesses/features_freeze.py --seam`)

- **Fixture:** if #4205 has merged, read it from main. Otherwise add the same two blobs (d2e52dbe22, 6fcc869012). Identical adds merge clean.
- **Failing test first:** resample the fixture's six charges on the 1-min tick and drive the pure episode functions. The published estimate is the median of the four passes, within one tick of `series`' column (agreement test against `dhw_short_charge.py series`). The rule from `entry_rule` with that estimate and `c` 10 serves a split step's hot-water leg its value. At the base there is no estimate, so the leg is 10.
- **Parity test:** the latched value in `_fields`, read by `duty_switch.leg_rule` and by `optimizer._leg_rule`, gives equal `LegRule`s.
- **Null tests:** two samples, `c` = 0, a censored 1.5, a void cause, supply at or above tank at entry, an absent reading, and an old store without the key. Each leaves the rule equal to today's.
- **Harness at both ends:** `series` at base and head is unchanged (it reads data). Add a `learned` subcommand that prints the estimate the head's functions give on the fixture. Its perturbation is the fixture with the two passes above 10 removed, which must move the estimate from 10.75 to 0 (two kept samples, under the gate of 3); with only the 15.5 pass removed it must move to 7.0.
- **Effect:** `tests/stress.py` solve time at base and head; cost and leg minutes on the fixture's install config at `c` 10 against the learned 10.75, reported, not asserted.
- **Mutation targets:** the raise-only `max`; the `c > 0` guard; the 3-sample gate; the censored keep at the cap; the supply-above-tank close; the void drop; the entry guard (supply below tank); the arbiter's and the planner's argument (the parity test kills each).

## 6. Files, position, carries

Files: `duty_switch.py`, `duty_legs.py`, `optimizer.py`, `pump_arbiter.py`, the new learner module, and tests. Size M. Hot files: all four. The CMD 1 inbox note lists open #4067, #4148, #4154, #4179, #4183, #4201, #4202 and #4206 on `optimizer.py`. Cut from main and expect merge-order conflicts in `OptimizationConfig`. Serial position: none required (`After: none`). Revalidate if R11-OUTSIDE-RUNS-RESIDUE (#4205) merges first: it edits `duty_legs.py` `_mode_runs`, not `entry_rule`. **Ratchet:** every line in `duty_switch.py`, `duty_legs.py`, `optimizer.py` and `pump_arbiter.py` moves `module_excess_loc` (zero headroom). Pay in the same files, or stop and ask the owner before the push. The new module must be put in a measured closure (`tests/closures.json`) or the gate forces FULL. No p1/p2 split.

## Notes for the fixer

- A charge the pump enters by itself (12-07 12:51) is never sampled: no configured input reads the duty a combined mode serves (#4205 body). Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item a1)
- Item n2 (a top sensor lagging heat delivered lower in the store) bounds what "supply above tank" means. The learner measures the approach to the sensor, not to delivered heat. Say so in the attribute's doc. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item a2)
- Whether a learner worth 0.75 min on the evidence install is wanted, and whether it needs its own toggle: for the design reviewer and the owner, before dispatch. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item a3)

Seat tokens: the harness reports none for this seat.
