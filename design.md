# Design: R11-OWNER-HEAT-BLOCK — a chosen-length block panel on the card (heating, cooling, hot water)

Base: origin/main 17e6fb1fbbdddbabda1e9af9da61ba3a9fbcc85e (no predecessor handoff head; code read at this SHA). Revision 2 of cdc513e366, against the verdict at design-verdict/r11-owner-heat-block 5b542fcc33.
Evidence: owner report (tvofi, 2026-12-04): "add a group to the plan and start it, a third 2,4,6,8h panel on the card under the boosts that blocks heating (but does not disable any hold function like frost hold) for the chosen period and looks and works the same way as the boosts." No finder harness: owner report.
Rulings this revision applies, verbatim:
- R-A (owner, tvofi, 2026-12-04): "It should block cooling and dhw as well". Supersedes the earlier "space heating only, not DHW" ruling.
- R-B (orchestrator inbox 805af5ecac, ruling 1): "A hold or protection, frost hold included, overrides the block only while it acts; the block resumes afterwards if its period has not expired".
- R-C (ruling 3): "The block is open to all users like boost/set_boost; WITHDRAW brief item (e) admin-only service registration".

## 1. Owning seam

`custom_components/heatpump_optimizer/boost.py` owns the change: `BoostState.blocked`, `_set_blocked`, `set_block`, `_zero_blocked`, `block_release_reason`, `release_blocked`, the hold-off verdict and the boost Store. Callers only, each consulting a boost.py predicate at one site: `switch.py` (`TimedDutySwitch`), `services.py` (`handle_set_boost`), `pump_arbiter.py` (`_without_block`, `step_supply`; its apply's `release_blocked` call goes), `coordinator.py` (`_write_supply`'s gate chain gains one link; `BoostOverlay` is built with two more numbers), `store.py` (the "boost" Domain lines) and the card `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`BoostStrip`). The solver is not touched (A2). One owner.

## 2. Shape

**What one press does.** The panel is a general block: one press blocks every channel the entry has, space (heating and cooling) and DHW, for the same period; on a tankless entry (`has_hot_water` false) that is the space channel alone. Cancel clears both. Mechanism: the existing per-channel slot `BoostState.blocked`, written for each channel with the same expiry and length. No parallel state.

**State (boost.py).** `BoostState` gains a per-channel block length beside `blocked`, the mirror of `length` for `until`; absent means two hours. Start, extend and the clock-step hold reuse the boost's arithmetic (`started`, `length_of`, `extend`, `_expire_one`) as helpers over an (expiry map, length map) pair, not copies. Bounds are the boost's (`BOOST_MIN`..`BOOST_MAX`, `length_refused`); extension capped at `BOOST_MAX` from each channel's own start. `BLOCK_HOURS = 2` stays the switches' default.

**Full block.** A new boost.py predicate: every channel the entry has is blocked and in force (live, not held off, section 3). It is true for a panel block, and equally for both switches on, or the space switch on a tankless entry (one mechanism). Under a full block `_zero_blocked` writes the off row's values on the action copy (`coordinator.py`'s MODE_OFF row: power 0, `power_normalized` 0, `setpoint` the min temp, `displace_value` the ECL displace minimum, `heat_pump_on` false, mode "idle"); `BoostOverlay` carries the min temp and displace minimum for this. `step_supply` returns false under a full block, before its boost test (later press wins, so a boost and a block never share a channel). **The `heat_pump_on` invariant moves for the full block only**: the docstring's reason (a single-channel block must not switch the supply off for one duty) does not apply when no duty is left, and without the move a supply-switch-only or ECL install has no write that a block suppresses (verdict point 1). A single-channel block keeps it: space block zeroes `power`/`power_normalized` and writes the off row's `setpoint` and `displace_value` (the keys only space heat reads); DHW block zeroes `dhw_power`/`dhw_heating_active` as today.

**Cooling arm.** The optimizer never commands cooling: `cooling_mode` makes the arbiter hand off, and `supply_hold.supply_write` writes the switch in neither direction while the mode reads cooling. So the only write that stops cooling is the supply switch. `_write_supply`'s chain gains a block link, owned by boost.py, placed inside `supply_hold.hold_supply` (min run/pause still apply), `frost_hold.gate` and `fault_hold.gate` (both still override): under a full block it yields OFF even where `supply_write` yielded None for cooling, and records in the boost Store a marker that the block wrote OFF over cooling. When the full block leaves force (expiry, cancel, a hold-off) while the marker stands, the link yields ON once through the same chain; the marker clears when that write lands. It is persisted, because in a cooling season nothing else would ever write the switch back after a restart. Stale plan, MODE_OFF and unload already hand the switch back through `pump_arbiter`'s SUPPLY consumer registered with `off_restore` (stale=True); the block adds nothing there. No supply switch configured: this integration has no write that stops cooling; the panel row says so in a line (new L key), and the D12 matrix names it.

**Store.** `block_<channel>: {"until": …, "hours": h}`, `hours` only when not 2 h, and the cooling marker; `store.py` declares `block_dhw/hours`, `block_space/hours` as `Domain("real", 0.25, c.BOOST_MAX_HOURS)` and the marker as a bool. A 2 h block stores the bytes it stores today. `restore` holds a block to its own length from now.

**Service (R-C: open).** `set_boost` stays registered with `hass.services.async_register` beside mode, away and boost; `tests/features_surface.py`'s admin and registered counts do not change. It gains `block: bool` (default false) and the channel value `all`, accepted only with `block: true` (otherwise refused, translated error). `{channel: all, block: true, duration}` starts the general block; `extend` adds to every live channel's block; `active: false` clears both. `{channel: space|dhw, block: true}` without a length is the switch's 2 h press; a duration or extend on a single channel is refused with a translated error, so no single-channel chosen length is added. `_boost_minutes` refuses out-of-range lengths with `boost_invalid_duration` (wording becomes "a boost or block lasts…" in en, sv, de).

**Switches (coexistence).** `block_space` and `block_dhw` stay per-channel 2 h switches over the same slots. A switch press during a panel block re-sets its channel to now + 2 h (later press wins, today's rule); switch off clears its channel only. Each switch publishes the `started_at`/`finishes_at`/`duration` window while its block is live and `block_release` (meaning now: held off) while held off; off, it publishes what it does today.

**Card.** `BoostStrip` draws a third row under the two boost rows, titled as a general block (en "Block", subtitle naming heating, cooling and hot water; hot water omitted when the entry has no DHW block switch). Same pills (`BOOST_PILL_HOURS`), pending "starting" state and 15 s timeout, running/expiring body, countdown and bar, +1 h (`BOOST_EXTEND_MIN`, disabled within an hour of `BOOST_MAX_MIN`), Stop, refusal path (`serviceFailureText`). It reads both block switches `BOOST_ROWS` resolves: running while either is live, countdown to the later expiry, a line naming the channel not blocked when only one is (after a switch-off), a "held off: <reason>" line per channel, and the no-supply-switch cooling line. Its calls send `{channel: "all", block: true, …}`. Drawn when the space block switch exists; `show_boost: false` hides it with the strip.

**Action honesty.** Under a block in force, `space_reason` and `dhw_reason` take a new block reason code beside `REASON_BOOST` in `payload.py` (named in prose until it exists), so the settlement and Heat Pump Action do not book heat the pump was told not to make.

### Data flow

```
pill ─ set_boost{all,block,duration} ─▶ handle_set_boost ─▶ boost.press(set_block) ─▶ blocked/len[space,dhw] ─▶ persist
cycle: _overlay_boost ─▶ boost.apply: expire ─▶ hold-off verdict (once, with hysteresis) ─▶ overlay/_zero_blocked(in force) ─▶ adopt
       _apply_action ─▶ pump_arbiter.apply ─▶ _without_block(in force) ─▶ desired ─▶ writes
       _cycle_on ─▶ step_supply (full block: false) ─▶ _write_supply: supply_write ▸ block link ▸ hold_supply ▸ frost gate ▸ fault gate ─▶ switch
```

## 3. Block and holds (R-B)

R-B is the authority: a hold or protection overrides the block for as long as it acts, and the block resumes while its period lasts; expiry is unchanged. Two kinds:
- **Downstream holds**, acting after the block on the same writes, override with no change: frost hold, fault hold, supply hold. They are not hold-off reasons.
- **Hold-off reasons** (`block_release_reason`'s floors): the channel's block is held off, not popped. `release_blocked` becomes the hold-off verdict, computed once per cycle in `boost.apply` from `_floor_snap` and kept on `BoostState`, unpersisted; `pump_arbiter` reads it instead of recomputing. `set_block` accepts a press under a live floor (shown held off).

**Hysteresis (verdict point 2).** At the base neither floor has any: `_space_floor` is a bare `room <= floor + margin`, `block_cold_lease` a bare `outdoor < COLD_RAIL_C and room < planned`, and the plan, which does not see the block, keeps planning heat, so under resume semantics a cold block would toggle each 15 min cycle. The verdict owns the cure, beside `block_release_reason`: a channel held off stays held off for at least 60 min and resumes only when its reason's test fails by a resume margin: room floor and cold lease 0.5 K above their room threshold (or outdoor 1 K above `COLD_RAIL_C`), tank 2 K above `dhw_min_temp`; legionella, disinfection, sysid and stale resume when their flag clears. Worst case: one resume per hour per channel, and the supply min run/pause damps the switch further.

| hold / protection | space (heat, cool) | DHW |
|---|---|---|
| frost_hold.py | `gate` forces the supply on past a full block; `_served` serves space at `_hold_floor_c` past `_without_block`. Docstring line "there is no separate frost-protection feature" is replaced by one naming frost_hold.py. | — |
| fault_hold.py | gates the supply and suspends the arbiter; acts over the block link | same |
| supply_hold.py | min run/pause bound the block link's OFF and ON; `no_cooling_circuit`'s return-heating unchanged | same |
| room floor (`RELEASE_ROOM`) | hold-off, resume +0.5 K | — |
| cold lease (`RELEASE_COLD`) | hold-off, resume per hysteresis | — |
| legionella, disinfection, tank (`RELEASE_LEGIONELLA`, `RELEASE_DISINFECTION`, `RELEASE_TANK`) | — (space stays blocked; no full block, so the supply runs for the DHW duty) | hold-off, resume per hysteresis |
| sysid.py (`RELEASE_SYSID`), stale plan (`RELEASE_STALE`) | hold-off | hold-off |
| comfort_floor.py, power_guard.py, external_heat.py and its override switch | plan-side; the block acts on the action after; override switch independent | same |
| defrost.py | read-side; the pump's own defrost is not commanded | — |
| cooling, pump_mode.py | blocked through the supply link (section 2); pump-mode `space_blocked`/`dhw_blocked` unchanged | cool+DHW modes stop with the supply |
| circulation.py | carry circulation-trace: the fixer traces `command`'s callers under a full block before tests | — |

Any hold-off on any channel ends the full block, so `heat_pump_on` returns to the plan's value for that cycle.

## 4. Interactions

- Boost vs block: later press wins per channel (kept); a panel press cancels both boosts, a cancelled space boost owes its settling tail (kept).
- Learners: a space block is frozen like a boost (present-in-`blocked` and in force freezes; its end calls `settle` with the block's start, the tail priced by `settle_tail`; deficit bounded by nameplate × length, the boost's bound). DHW channel: no new freeze; the fixer shows the DHW learners read the measured tank, which drifts honestly under a block.
- Plan, solver, chart: the solve does not see the block (A2); the chart is unchanged; `plan.space_blocked` keeps reading the pump-mode signal; the panel row shows the block.
- Restart: lengths and the cooling marker persisted; hold-off map recomputed at the first cycle (its 60 min minimum restarts).
- Clock steps: `_expire_one` holds each block to its own length from now.
- Expiry: `expire` pops at the next cycle; full block ends, so `step_supply` and the action return to the plan within one cycle, and the cooling link writes ON once.

## 5. Generalization (D12)

Each row is derived from the key its writer reads. "Full" = the panel, or every channel the entry has blocked.

| setup | full block suppresses | single-channel space block | still acts |
|---|---|---|---|
| supply switch only | switch OFF via `heat_pump_on`/`step_supply` and the block link | nothing on the switch (space power 0 only): named, unchanged | frost, fault, supply holds |
| ECL displace | publishes the displace minimum and `heat_pump_on` false (`async_publish_ecl110_command` reads both) | displace minimum | room floor, cold lease |
| setpoint writers | `setpoint` = min temp | same | as above |
| compressor frequency | `_commanded_power()` reads zeroed power | same | as above |
| duty control (Tuya fork, Modbus prefill models) | `_without_block` → idle row from `desired` | heating not served (the arbiter's set-point reads `setpoint` only when boosted) | frost row past the block |
| pump with own mode blocks | as its actuator path; pump-mode signals unchanged | same | same |
| DHW tank or combi | DHW duty dropped, `dhw_power` 0 | — | legionella, disinfection, tank |
| tankless (`has_hot_water` false) | space block alone is full; DHW slot dropped by `apply` (kept) | — | room, cold |
| buffer, mixing valve | follow power and setpoint above; fixer greps for a separate writer | same | — |
| external / wood heat | plan-side only | same | override switch |
| cooling-capable, supply switch | OFF over cooling, ON once at end | none (single-channel space block writes no switch; cooling continues) | supply min run/pause |
| cooling-capable, no supply switch | cannot stop cooling: panel line says so | — | — |
| room sensor absent | room floor cannot fire; cold lease counts an unknown room as below plan | same | cold lease |
| outdoor absent | cold lease false | same | frost hold (forecast) |
| supply/return probes, power absent | unaffected | same | — |

Built as a parametrised check in `tests/block_duty.py` over the existing setup fixtures; a row it cannot build is named, not skipped.

## 6. Alternatives

- A1 parallel block state, store key or service: duplicates expiry, clock-step and persistence; the slot and switches already exist. Lost. (The cooling marker is not a parallel block: it records the one write nothing else reverts.)
- A2 the solver sees the block: honest plan and fewer cold-lease hold-offs, but adds `optimizer.py` as a second owner and a solve input every cycle. Lost here; candidate for a later group.
- A3 block cooling by writing the mode select: the season is "the user's season, which no writer touches" (`cooling_mode`), and the select would need writing back. Lost to the supply link.
- A4 release semantics: contradicts R-B. Lost.

## 7. Sibling sites

`grep -rnE 'blocked|block_active|release_blocked|block_release_reason|_BLOCK_LEAD|BLOCK_HOURS|step_supply|_zero_blocked' custom_components/heatpump_optimizer/ --include=*.py | grep -vE 'dhw_blocked|space_blocked|mode_block'` — boost.py, switch.py, pump_arbiter.py (`_without_block`, `step_supply`, apply's `release_blocked`, the `block_active` stand-down check), services.py, coordinator.py (`_write_supply`). Each covered above. Class checks: `bugclasses.json`'s classes for boost.py's seam over the hold-off verdict (reads `arbiter_inputs`, staleness, room, outdoor, legionella due-in, tank window) and the block link (reads pump mode, the switch entity, the marker).

## 8. Evidence plan

Fixture: the `tests/block_duty.py` coordinator stub at a fixed `NOW`, extended with lengths, a cooling pump-mode reading and a tankless variant. Failing tests on today's code:
1. `tests/boost_duration.py`: `set_boost {channel: all, block: true, duration: 360}` blocks space and DHW to NOW+6h, both switch windows 6 h — fails (schema).
2. `tests/boost_duration.py`: `{channel: dhw, block: true, duration: 360}` refused (translated); `{channel: space, active: true}` without `block` and `channel: all` refused — fails (schema).
3. DHW arm, `tests/block_duty.py`: during a 6 h general block the action's `dhw_power` is 0 and `_without_block` drops DHW at +3 h; cancel clears both channels — fails (2 h lead, no `all`).
4. Cooling arm, `tests/block_duty.py`: pump mode cooling, supply switch on, general block → the chain yields OFF and the marker persists; at expiry the chain yields ON once; restart in between keeps the marker — fails (`supply_write` yields None in cooling).
5. Cooling, no supply switch: the switch attribute/card line reports cooling not blocked — fails.
6. Full block, supply-switch-only heating: `step_supply` false and `heat_pump_on` false; single-channel space block keeps `heat_pump_on` (invariant guard) — first fails.
7. ECL: a blocked step publishes the displace minimum (verdict point 1) — fails (plan's displace published).
8. Hold-off: room at floor during a 6 h block → held off, not popped; recovers +0.5 K after 60 min → zeroed again; at +6 h released — fails (popped).
9. Hysteresis: cold block, room oscillating ±0.1 K at the plan line for 4 h → at most one resume per 60 min — fails.
10. Frost hold latched during a full block → `_served` space and supply ON (guard; passes today on the single-channel path, fails for the full block until the link sits inside the frost gate).
11. Learner freeze inside a space block, tail after — fails.
12. `tests/card.mjs`: third row, pills 2/4/6/8, a pill sends `{channel: "all", block: true, duration: 240}`, countdown, +1 h, Stop, held-off line, one-channel line, cooling line, every new key in en, sv, de — fails.
Pins replaced, not deleted: `BLOCK_HOURS is 2` and `_BLOCK_LEAD` checks become the switches' default; `release_blocked` checks become held-off checks.
Mutation targets: in-force test in `_zero_blocked` and `_without_block`; the full-block predicate's channel set (tankless); `step_supply`'s block test; the block link's OFF-over-cooling and ON-once branches and marker clear; hysteresis margin and minimum; the lead in `_expire_one`; the `hours` write condition; `handle_set_boost`'s `all`/single-channel branches.
Null control: no block pressed → every action, attribute, store payload (a 2 h switch block stores today's bytes) and golden fixture byte-identical; `GOLDEN_MODE=drift` against the merge base shows none; `tests/golden/card_claimed_drift.txt` byte-identical unless a card golden with a block switch moves, then claimed with direction.

## 9. Text, hot files, serial position

Text: `strings.json`, `custom_components/heatpump_optimizer/translations/en.json`, `sv.json`, `de.json` (service field `block`, channel `all`, the block reason, the two refusals, `boost_invalid_duration` wording), `services.yaml`, `icons.json` (fixer confirms none new), `README.md`, `docs/dashboard-card.md` (the panel blocks heating, cooling and hot water; holds override while they act; no-supply-switch cooling limit), the card's L() dictionaries in en, sv, de.
Hot files: the card file, boost.py, services.py, pump_arbiter.py, coordinator.py, strings and translations. Serial position on the card file: this group first; R11-SEAM-product-text and R11-OWNER-LANGUAGES rebase onto its merge. Carries received: mode-idle-readers, circulation-trace (verdict). Owed: none. No decision: owner remains.

## Notes for the fixer

- Generalise the slot helpers; do not copy `extend`/`started` for blocks.
- Compute the hold-off verdict once per cycle in `boost.apply`; never persist it.
- Carry mode-idle-readers: trace every reader of action mode ("idle" under a block) and show none switches the supply except through the block link.
- The block link's ON must not fire when the marker is absent: a cooling season with no block writes nothing, as today.
- Name the reason code, the full-block predicate and the L keys in prose in any brief until they exist (`brief-citations.md`).
