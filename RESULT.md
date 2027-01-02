INCOMPLETE
# Second reader from the home's side: R13-SEAM-READINGS at 044abdd3fafb (main 33fe6194ce6a)

No blocking finding. Everything below was read line by line; no probe and no test of mine has run.

## Findings, by weight
1. Note, proven by the path. A left-over price entity still prices the scenario savings. Who: a home on Tibber that kept the price entity it had before, with the scenario savings on. scenario_offer.py:457 hands on `cfg.price_entity` without asking `price_source`; :593-598 fills each hour in which the integration's own price sensor has no statistics with that entity's number, times VAT plus surcharge, with no look at its currency and an unknown unit taken as it stands; from there it goes into the month's savings (scenario_savings.py:518). It should be used only where `price_feed(cfg)` names an entity. D12-s2-71 asks for it itself: "review scenario_offer.py:457,474 for the same gating". New with the branch: slot_use.py:51 says nothing stands on the slot, so the notice about that entity's unit is gone while the backfill still reads it.
   The file is the same on main and on the branch: main has it too.
   The other line it names, :474 (the fee entity), is harmless: `current_fee` takes the entity's value in the entity mode alone (grid_fee.py:350-355).
2. Not settled, one look decides. The rating of a stove for which nobody typed one. room_source.py:273 fills an empty rating from the kind's preset, and :660 now lets any rating above 0 bound the planned heat alone (main: the larger of rating and release). If a stored kind's preset is above 0, every such household is bounded by it, while the comment at :659 and the check at features_inputs.py:7755 (which sets the rating by hand) say its own release bounds it. The presets, copied from the file at this push:
      _PRESETS: Mapping[str, _Preset] = {
          "masonry": _Preset(True, tau_h=10.0, firing_kwh=30.0, burn_hours=2.0, surface_coeff=0.08, rated_kw=0.0),
          "stove": _Preset(True, tau_h=1.5, firing_kwh=8.0, burn_hours=1.5, surface_coeff=0.08, rated_kw=0.0),
          "fireplace": _Preset(True, tau_h=0.5, firing_kwh=5.0, burn_hours=1.5, surface_coeff=0.08, rated_kw=0.0),
          "other-stored": _Preset(True, tau_h=4.0, firing_kwh=15.0, burn_hours=1.5, surface_coeff=0.08, rated_kw=0.0),
          "air-to-air": _instant(factor=3.0, rated_kw=2.0),
          "electric-panel": _instant(),
          "other-instant": _instant(),
      }
3. Note, asked for by D1-s2-03 itself. A valve's target entity that is away for one cycle: coordinator.py:4291-4294 hands the plan the configured target at once, where main kept the last one read. Where the configured one is 0 the readers take the comfort ceiling (valve_store.py:974, 1243, 1263; optimizer.py:4990), so a home that picked the entity and typed no number is planned with a valve open to the ceiling for as long as the entity is away. Not run: how far the plan moves.
   The default, copied from const.py at this push: DEFAULT_MIXING_VALVE_TARGET: Final = 0.0  # °C
4. Suspicion, not settled. Hot water off here while the pump makes it on its own: slot_use.py:60 silences a dead tank probe unless a fire is watched, and duty_switch.py:643 and :924 read the same probe. Whether that code runs with hot water off was not followed. The first reviewer's drawn houses moved no field, in two cycles without a solve.

## The 14 findings: the check of each in tests/features_inputs.py, read and not run
- D1-s2-02 :6403 and :7637; D1-s3-75 :7609, with the page and the meter after it; D12-s2-71 :7452 (its scenario half is finding 1); D12-s2-73 :7465; D14-s3-02 :7555; D17-s1-03 :7708; D17-s1-72 :7755 (see 2); D2-s1-73 :7693; D2-s2-78 :7596; D1-s2-03 and D7-s3-79 have theirs beside these.
- By the values they assert, each would fail on main's behaviour. D7-s3-10 (:7741) pins what was right before too: a duplicate taken away. No mutation was run.
- D12-s2-72 and D17-s1-73: the checks were not looked up. The roster gives the group no carry.

## Followed and found right, by reading
- The learners' freeze does not ask the slot table (`_freeze_facts` and `_reading_ok` use `health.readings`), nor does the watch for a returning sensor (inputs.py:1736-1740): a wrong row can hide a notice, not let a dead sensor teach or delay its return.
- Two floors and zone groups: the later slab seed changes nothing but the signals it asks. `update_slab_from_return_temp` takes the return reading and the slab's own estimate only, and `seed` judges against the room temperature set earlier in the same cycle.
- Zone groups: ratios and house loss learn only from groups read at both ends, so the first day's step from a carried to a measured temperature is not taught.
- The price row and `entity_priced` ask the same field with the same default, so an old entry gets one answer from both.
- Mean draw: a closing read of None keeps the mean when half the cycle was metered; the learners still skip that interval.
- Instant room sources: taking away their cap changes nothing, the cap was never below the release.
- A known zero for the store learner in a hot-water run is safe in a mixed tank: `_cycle_stop_and_refused` refuses there.
- The 150 kW limit on lists with sunrise and sunset stamps: a row of 150 Wh must last under 3.6 s to pass it.
- `InputReader(` is built only inside `entry_reader`; every production caller hands a clock.

Left: the walk of eight homes (start, hot-water run, lost sensor, its return, restart, own change, first day after v12.0.0) was written and never ran; the two values under 2 and 3 want a reader; suspicion 4; the checks of D12-s2-72 and D17-s1-73; whether anything v12.0.0 stored from a reading now refused must be cleared; the siblings among direct state reads, listed and not followed.
