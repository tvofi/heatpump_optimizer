# Design: R11-OWNER-HEAT-BLOCK — a chosen-length space-heat block panel on the card

Base: origin/main 17e6fb1fbbdddbabda1e9af9da61ba3a9fbcc85e (no predecessor handoff head; the code was read at this SHA).
Evidence: owner report, verbatim (tvofi, 2026-12-04): "add a group to the plan and start it, a third 2,4,6,8h panel on the card under the boosts that blocks heating (but does not disable any hold function like frost hold) for the chosen period and looks and works the same way as the boosts." No finder harness: owner report.

## 1. Owning seam

`custom_components/heatpump_optimizer/boost.py` owns the change: `BoostState.blocked`, `BoostState._set_blocked`, `set_block`, `_zero_blocked`, `block_release_reason`, `release_blocked` and the boost Store. Callers only: `switch.py` (`TimedDutySwitch`), `services.py` (`handle_set_boost`), `pump_arbiter.py` (`_without_block`, the `release_blocked` call in its apply, `block_cold_lease`), the card `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`BoostStrip`), and `store.py`'s "boost" declaration (one Domain line). The solver (`optimizer.py`) is not touched: see alternative A2. One owner; no split.

## 2. Shape

**State (boost.py).** `BoostState` gains a per-channel block length beside `blocked`, the mirror of `length` for `until`: absent means two hours. The block's start, length-of, extend and clock-step hold reuse the boost's arithmetic (`started`, `length_of`, `extend`, `_expire_one`) parameterised by slot, not copied: the fixer turns those three into helpers over an (expiry map, length map) pair and the boost calls them with `until/length`, the block with `blocked`/its length map. `_BLOCK_LEAD` stops being the lead; the per-channel length is. `BLOCK_HOURS = 2` stays as the switch's default (the switch is unchanged: a 2 h press). Bounds are the boost's: `BOOST_MIN` to `BOOST_MAX` (`length_refused`), extension capped at `BOOST_MAX` from the block's start. `_MAX_LEAD` is already `BOOST_MAX`, so the store admits an 8 h block today.

**Store.** `block_<channel>: {"until": …, "hours": h}`, `hours` written only when not 2 h, exactly as the boost's record. `store.py` "boost" declaration: one added comprehension line, `block_dhw/hours` and `block_space/hours`, `Domain("real", 0.25, c.BOOST_MAX_HOURS)`. A 2 h block stores the bytes it stores today. `restore` holds a stored block to its own restored length from now (replacing the `_BLOCK_LEAD` argument at boost.py's restore).

**Service.** `set_boost` gains `block: bool` (default false). `vol.Exclusive` on duration/extend stays. With `block: true`: `duration` starts a block that long, `extend` adds to the running block, `active: false` cancels it; `_boost_minutes` refuses out-of-range lengths with the same translated error (its message text gains no "boost" wording change: the key `boost_invalid_duration` is reused; en/sv/de message reads "a boost or block lasts…"). `handle_set_boost` calls `set_block(coord, channel, active, refresh=False, duration=…, extend=…)` through `boost.press`, so publish-then-actuate is the boost's. A DHW block on a tankless entry is refused as the DHW boost is (`boost_no_hot_water`). `set_block` gains `duration`/`extend` keyword arguments defaulting to today's 2 h.

**Switch.** `TimedDutySwitch.extra_state_attributes` for a block publishes the same `started_at`/`finishes_at`/`duration` window as a boost (from the generalised `_boost_window`) while the block is live, plus `block_release` while a floor holds it off (section 3). Off, it publishes what it does today (None, or `block_release`), so the null control holds.

**Card.** `BoostStrip` renders a third row, kind "block", channel space, under the two boost rows: same pills (`BOOST_PILL_HOURS`), same pending "starting" state and 15 s timeout, same running/expiring body, countdown and bar from the block switch's window, same +1 h (`BOOST_EXTEND_MIN`, disabled within an hour of `BOOST_MAX_MIN`) and Stop, same refusal path (`serviceFailureText` → `_refused`). The row reads the `_block_space` switch `BOOST_ROWS` already resolves; its calls send `{channel: "space", block: true, …}`. While the switch carries `block_release`, the row shows a line "held off: <reason>" (new L key). The row is drawn only when the block switch exists, and `show_boost: false` hides it with the strip. Today's `boost.blocked_space` line on the space boost row is kept (it says the boost row is pre-empted). New L keys (en, sv, de): the block row's title, its start label per pill, "held off" line; everything else reuses `boost.*`.

**Space only.** The owner's words are "blocks heating": the panel blocks the space channel only; DHW charges, legionella and disinfection run untouched. The DHW block stays the existing 2 h switch, and the service accepts `channel: dhw` with `block: true` because the mechanism is per channel (no card row). decision: owner — whether the panel also wants a DHW row; the default here is no.

**Cooling.** `_zero_blocked` zeroes the space channel's `power` whatever its sign, so a block pressed in cooling season stops cooling as well. The panel's label says heating. decision: owner — keep (one space channel, "block space duty") or make the block a no-op while the pump mode is cooling. Default: keep today's behaviour, labelled "Block space heating" as the switch is.

**Action honesty.** While the space block is in force and the DHW duty is not served, `_zero_blocked` also sets `action["mode"]` to `"idle"` when it reads a space-heating mode, and `space_reason` to a new `payload.py` reason code beside `REASON_BOOST` (prose name: the block reason), so the settlement and Heat Pump Action do not book or publish heating the pump was told not to do (#1499's rule for the boost, mirrored). `heat_pump_on` is never written: the invariant at `_zero_blocked`'s docstring holds unchanged — zeroing it would switch the supply off for one duty and defeat frost, fault and supply holds that act on that switch.

### Data flow

```
card pill ─ set_boost{block,duration} ─▶ services.handle_set_boost ─▶ boost.press(set_block) ─▶ BoostState.blocked/len ─▶ persist
cycle: coordinator._overlay_boost ─▶ boost.apply: expire ─▶ hold-off verdict ─▶ overlay/_zero_blocked(in force only) ─▶ adopt_action
       coordinator._apply_action ─▶ pump_arbiter.apply: same verdict ─▶ _without_block(in force only) ─▶ desired(served, frost) ─▶ writes
       _write_supply: fault_hold.gate · frost_hold.gate · supply_hold ─▶ supply switch (heat_pump_on untouched by the block)
```

## 3. Block and holds: the ruling

Today a safety floor **releases** a block: `release_blocked` pops it, and `set_block` refuses an on-press under a live floor. The owner asks that the block last "the chosen period" and "not disable any hold function". Release satisfies the second and breaks the first (a 0.3 K dip at 03:00 ends an 8 h block for good). **Ruling: a floor overrides the block for as long as it stands, and the block resumes when it clears; the period's expiry is unchanged.** `release_blocked` becomes the per-cycle hold-off verdict: an in-memory, unpersisted map channel → reason, recomputed in `boost.apply` and in `pump_arbiter`'s apply from the same `block_release_reason`; `_zero_blocked` and `_without_block` act only on a block that is live and not held off. `set_block` accepts the press under a live floor (shown held off), as a boost press is never refused by a floor. This changes the existing 2 h switch the same way (one mechanism); the switch's `block_release` attribute keeps its name and now means "held off now". Hysteresis: the verdict is per cycle (15 min) and each floor carries its own (room floor at `ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C`, cold lease at `COLD_RAIL_C` against the plan's room); a block resuming at the floor is the hold doing its job, not a defect.

Enumeration: `grep -rnE 'frost_hold|fault_hold|supply_hold|SPACE_PUMP_FLOOR_MARGIN_C|ECONOMY_ABSOLUTE_FLOOR|comfort_floor|power_guard|defrost|legionella|disinfection|sysid|external_heat|pump_mode|circulation|plan_stale|RELEASE_' custom_components/heatpump_optimizer/ --include=*.py -l`. Every actuator-side module runs after `boost.apply` (`_overlay_boost` precedes `_apply_action` in `coordinator.py`'s `_actuate_plan`).

| hold / protection | interaction under a space block |
|---|---|
| frost_hold.py | Unchanged, acts: `gate` keeps the supply on after the overlay; `pump_arbiter._served` serves space at `_hold_floor_c` past any block. Not a hold-off reason (it is already above the block). Moves: boost.py's docstring sentence "there is no separate frost-protection feature" is replaced by one naming frost_hold.py as acting past a block. |
| fault_hold.py | Unchanged: a latched fault suspends the arbiter pass and gates the supply; the block writes nothing of its own. |
| supply_hold.py | Unchanged: min run/pause act on supply writes, which the block does not change (`heat_pump_on` kept). Its cooling note reads pump-mode `space_blocked`, not the user block. |
| room safety floor (`RELEASE_ROOM`, pump floor margin) | Holds the block off while room ≤ floor + margin; resumes above. |
| cold lease (`RELEASE_COLD`, `block_cold_lease`) | Holds off while cold outdoors and the room below plan (unknown counts). |
| comfort_floor.py, power_guard.py | Plan-side (solve inputs); the block acts on the action after the solve; power_guard's cap and the block's zero compose (zero wins). |
| defrost.py | Read-side (frost band, derate); the pump's own defrost is not commanded. Unaffected. |
| legionella.py, disinfection.py (`RELEASE_LEGIONELLA`, `RELEASE_DISINFECTION`, `RELEASE_TANK`) | DHW channel; a space block does not touch them. They hold a DHW block off. |
| sysid.py (`RELEASE_SYSID`) | Experiment holds the block off; resumes after. |
| external_heat.py and its override switch | Plan-side; block zeroes on top; override switch independent. |
| cooling, pump_mode.py | See "Cooling" above (decision: owner). Pump-mode blocks (`pump_signals` `space_blocked`) are a different signal and unchanged. |
| circulation.py | Follows the served duty; the fixer traces `command`'s callers to their tail and states the blocked-space write (expected: as an idle step). |
| stale plan (`RELEASE_STALE`) | Holds off while stale. |

## 4. Interactions

- Block pressed on a running space boost, and boost pressed during a block: the later press wins (kept, `_set_blocked` and `set`); the cancelled boost owes its settling tail (kept).
- Learners: today a blocked interval is not frozen (no block reader in `space_learning_frozen`/`interval_boosted`), and the replay propagates from the plan's trajectory, so an 8 h block walks the heat-loss scale cold-side as two boost days walked it warm-side (#1935). The block is frozen like a boost: present-in-`blocked` freezes, its end calls `settle` with the block's start, the tail priced by `settle_tail` on the shared overlaid sum (a block's deficit is bounded by the plan's power over its length, ≤ nameplate × length, the boost's bound). The freeze reason reads the block's own string while a block is the live overlay. Null control: no block, no change.
- Duty ledger and settlement: the block reason code on `space_reason` (section 2).
- Plan, solver, chart: the solve does not see the block (A2); the plan chart is unchanged; the card's `plan.space_blocked` dimming keeps reading the pump-mode signal. The panel's own row is where the block is shown.
- Restart: block length persisted (section 2); the hold-off map is not persisted (recomputed at the first cycle).
- Clock steps: `_expire_one` holds a block to its own length from now.
- Expiry: `expire` at the next cycle pops it; `is_on` reads the instant, so control returns within one cycle.

## 5. Services registration (decision: owner)

`async_register_services` registers `set_boost` with `hass.services.async_register` (open), with mode, away and the boost; `tests/features_surface.py` pins eight admin services and sixteen registered. The orchestrator's brief asks for admin-only registration of this feature's service. A block reusing `set_boost` is an operational control beside the boost, and the `block_space` switch entity already lets every user block for 2 h: admin-only would refuse the panel to a user who can toggle the switch. decision: owner — open (default in this design: `set_boost` stays open, counts unchanged) or a separate admin-only `set_block` service (A3: admin count 8→9, registered 16→17, `tests/ha_contract.py` admin-gate section and `tests/features_surface.py` lists move). The fixer does not start the service half until the owner rules.

## 6. Generalization (D12)

The block acts at two places only — the action copy (`_zero_blocked`) and the arbiter's served duty (`_without_block`) — so every actuator path inherits it from there.

| setup | write suppressed | still acts |
|---|---|---|
| supply switch only | none on the switch (`heat_pump_on` kept); space power 0 so the step is idle in the plan's own terms | frost/fault/supply holds on the switch |
| setpoint / ECL displace | `displace_value` and `setpoint` follow the zeroed plan action; fixer pins the published displace at an idle step's value | room floor, cold lease |
| compressor frequency (`freq_control.py`) | frequency from `power_normalized` 0 | holds as above |
| duty control (Tuya fork / Modbus prefill models, `pump_arbiter`) | Heating mode not served: DHW-only or idle row; Modbus: space set-point lowered to the entity minimum (`FLOW_GATE_C`) | frost hold row past the block |
| pump with its own mode block | arbiter drops the duty either way; pump-mode `space_blocked` unchanged | same |
| DHW tank / combi / none (`has_hot_water`) | space only; DHW unaffected; tankless drops DHW blocks (kept) | legionella/disinfection |
| buffer tank, mixing valve | follow the zeroed space action; fixer confirms no separate writer by grep | — |
| external / wood heat | plan-side only | override switch |
| cooling-capable | see decision: owner | — |
| optional sensors absent: room | room floor cannot fire; cold lease counts unknown room as below plan, so cold weather holds off | cold lease |
| outdoor absent | cold lease false; frost hold uses forecast | frost hold |
| supply/return probes, power absent | unaffected (block reads none) | — |

The fixer builds this matrix as a parametrised check in `tests/block_duty.py` over the existing setup fixtures; a row it cannot build is named, not skipped.

## 7. Alternatives

- A1 a parallel block state/store key/service: two copies of expiry, clock-step and persistence arithmetic, which the store's lead and the switch would each have to read; the existing slot already persists and the switch already reads it. Lost.
- A2 the solver sees the block as a constraint (space power 0 on blocked steps): the plan chart and learners would be honest without a freeze, but it adds `optimizer.py` as a second owner, a new solve input on every cycle and a golden-input path; the solve re-runs from measured state each cycle, so overlay-only recovers after the block. Lost for this group; a candidate for a later group.
- A3 a separate admin-only `set_block` service: duplicates `handle_set_boost`'s targeting, tankless refusal and press path; kept only as the owner's option in section 5.
- A4 keep release semantics: contradicts "for the chosen period" (section 3). Lost.

## 8. Sibling sites

`grep -rnE 'blocked|block_active|release_blocked|block_release_reason|_BLOCK_LEAD|BLOCK_HOURS' custom_components/heatpump_optimizer/ --include=*.py | grep -vE 'dhw_blocked|space_blocked|mode_block'` — boost.py, switch.py, pump_arbiter.py (`_without_block`, its apply's `release_blocked`, the 1972 `block_active` check in the stand-down rule), services.py. Each is covered above. `space_blocked`/`dhw_blocked` (pump_signals) are a different signal: out of scope. Class checks: the fixer runs `bugclasses.json`'s classes for boost.py's seam over the new hold-off verdict call at both sites (it reads `arbiter_inputs` snapshot, plan staleness, room, outdoor, legionella due-in, tank window: each traced in `block_release_reason`).

## 9. Evidence plan

Synthetic fixture: the `tests/block_duty.py` coordinator stub with a fixed `NOW`, extended with a block length. Failing tests on today's code:
1. `tests/boost_duration.py`: `set_boost` with `block: true, duration: 360` holds the space block 6 h (`blocked[space] == NOW+6h`, switch window 6 h) — fails today (schema refuses `block`; `_BLOCK_LEAD` is 2 h).
2. `tests/block_duty.py`: a 6 h block restored after a restart keeps 6 h; clock stepped back holds 6 h, not 2 h — fails today (restore clamps to `_BLOCK_LEAD`).
3. `tests/block_duty.py`: room at floor during a 6 h block → the action's space power is the plan's (held off), switch still on; room recovers → zeroed again; at +6 h released — fails today (popped, never resumes).
4. `tests/block_duty.py`: frost hold latched during a block → `_served` is space and the supply write is on (passes today: a guard against regression, not a failing test).
5. Learner freeze: an interval inside a block reads frozen and a tail runs after — fails today.
6. `tests/card.mjs`: a third row under the two boost rows with pills 2/4/6/8; a pill sends `set_boost {channel: space, block: true, duration: 240}`; running block shows countdown, +1 h, Stop; held-off line; every new key in en, sv, de — fail today.
Pins replaced, not deleted: `tests/block_duty.py`'s `BLOCK_HOURS is 2` and `_BLOCK_LEAD` checks become the switch's default; the `release_blocked` checks become held-off checks.
Mutation targets: the hold-off verdict's in-force test in `_zero_blocked` and `_without_block`; the block length in `_expire_one`'s lead; restore's length; the `hours` write condition in `_store_payload`; the schema's `block` branch in `handle_set_boost`.
Null control: no block pressed → every published action, attribute, store payload (2 h block stores the same bytes) and golden fixture byte-identical; `GOLDEN_MODE=drift` against the merge base shows no drift, and `tests/golden/card_claimed_drift.txt` stays byte-identical unless the card golden of a block-switch entry moves, then claimed with direction.

## 10. Text, hot files, serial position

Text: `strings.json` and `custom_components/heatpump_optimizer/translations/en.json`, `sv.json`, `de.json` (service field `block`, the block reason, `boost_invalid_duration` wording), `services.yaml` (`set_boost` field), `icons.json` (none new expected; the fixer confirms), `README.md`, `docs/dashboard-card.md` (the panel, the held-off rule, space only), the card's L() dictionaries in en, sv, de.
Hot files: the card file, boost.py, services.py, strings.json and translations. Serial position on the card file: this group first, R11-SEAM-product-text and R11-OWNER-LANGUAGES after it (both not started; they rebase onto its merge). Carries owed: none received; three decision: owner items (DHW row, cooling, service registration) go to the owner with this note's handoff.

## Notes for the fixer

- Generalise the slot helpers; do not copy `extend`/`started` for blocks.
- The hold-off verdict must be computed once per site from the same snapshot that site already reads (`_floor_snap` in apply, `inp` in the arbiter); never persist it.
- `heat_pump_on` stays untouched; a test pins it at a blocked step.
- Name the reason code and L keys in prose in any brief until they exist (`brief-citations.md`).
