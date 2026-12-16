Design review: revise 1d7240111eec75c1ff5afcf6fc5c25f37e8dbde2 harness

Note 2 of at most 3. Reviewed from a detached worktree at 1d7240111e. Tree checks at base 7c4763c024: every symbol the note cites resolves there, and all 21 `_SLOTS` keys (topology.py:120) have a §7a row. Reference read at owner commit d34445d9a6: process-view-REFERENCE.md, process-view-PREWORK.md, process-view-prototype.js (`_runState`, `_dhwCharging`, `_flowModel` :817-935) and process-view-flow-test.js. Sibling designs read: r11-owner-two-tank-coupling-cop at 62a8dc6759 (approved), and r11-owner-flow-meter-heat at 2651b7376e (approved) with its p2. vacuous_probe does not apply because there is no code.

## Previous points (verdict 6c0067383e)

- 1 (two owners for the plumbing answers): resolved. design.md:9 and :43-52 now read the coupling group's keys and validity rule: offered on two_tank_4way only, refused elsewhere, a missing key reads as separate. This matches coupling design.md:34 and :116, and this group adds no key, service argument or editor.
- 2 (second copy of the DHW kind): resolved. design.md:10 and :31 derive combi, its type and the coil from the existing CONF_* keys, and alternative 5 (:108) records the refusal.
- 3 (consumption points): resolved. §7a covers every base slot and the predecessor's provisional keys. §7b maps place to part, and §7c gives the default, with a test and a perturbation (:236).

## Revise points

1. harness (step 4): design.md:155, C3's flow golden.
   - **Problem 1: the fixer cannot record it.** C3 is "pinned to the prototype's `_flowModel` outputs … the fixer records those once by running the owner's file". process-view-flow-test.js runs only inside the owner's live dashboard: it finds the custom element in `document` and uses its live `_hass`. Its `live` scenario is the owner's real states, so its output is install-specific and may not enter the tree.
   - **Problem 2: the outputs contradict the note's own §2 "Changed" list (:84-93).** The prototype uses:
     - house loop 0.25 kg/s (the note: design heat over cp·ΔT);
     - `upper_share` 0.6 (the note: `CONF_RADIATOR_POWER_FRACTION`);
     - 5 K (the note: `emitter_design_delta_t`);
     - the near_full spill (the note drops it);
     - the boiler loop from `rise` (the note drops it).

     The burning_hpA scenario depends on near_full and rise. So a correct re-derivation cannot equal the pinned outputs.
   - **Fix wanted:**
     - pin C3's flows on synthetic states, with expected values computed from the note's own stated rules;
     - claim prototype parity only on the scenarios where a measurement bypasses every changed estimate, and name them (e.g. dhw_B_meter: 24 L/min gives HP ṁ 0.4 kg/s on the B leg; valvepos_pump: f = 0.30);
     - drop `live`.

   C3's hydraulics assertions against REFERENCE.md's bullets are correct as written.
2. class-open (step 3, D12 buffer axis): design.md:28 and :126.
   - **Problem:** the drawing role comes from `buffer_is_store`. At the base (thermal_model.py:292) that is true only with a throttling valve and a volume ≥ `BUFFER_STORE_MIN_VOLUME` (const.py:1469, 100 L). So every no_valve install with a real buffer, which PREWORK §1 says is a pass-through tank, would be drawn as a header pipe. That draws a configured part as absent.
   - **Fix wanted:**
     - draw the vessel from the configured volume and presence. `buffer_is_store` then labels "store or not" and never removes the tank;
     - state the predicate for "absent" and for "small" (Carry 0 item 1 needs both);
     - give the matrix separate rows: store, small, absent, and large without a valve.
3. class-open (step 1 and step 5, the flow meter's place): design.md:197.
   - **Problem:** `flow_meter_entity` is pinned to "HP supply pipe" in every duty. At the base, const.py:1338-1341 places that meter past the DHW diverter on the space side by default, or before the diverter only with `CONF_HEAT_METER_SEES_DHW` on. The approved r11-owner-flow-meter-heat (b) keeps both places. With the default, the meter reads near zero while the pump charges DHW, so the B leg is pinned "measured" at ~0 while the HP runs. The same declaration covers `heat_pump_thermal_power_entity` (const.py:1365-1368) as the Q source for the assumed ṁ.
   - **Fix wanted:**
     - make the §7a part/port for both keys a function of `CONF_HEAT_METER_SEES_DHW`: the A leg when it is off, the common leg when it is on;
     - outside its leg, the value is not a measurement of that pipe;
     - add the flag as a D12 row with both levels, and as a C2 perturbation.

## Decisions

- Control (3)'s reference-notes question (`decision: owner` in note 1) is settled. Owner order 2026-12-16 20:24Z: "The owner has supplied the prototype … judge the note against process-view-prototype.js and REFERENCE.md; the owner wants the design to build on it, so control 3 can now be pinned against it." Copy no install-specific value; design.md:166 holds that.
- Packaging: the note recommends in-card (:102-107), so no owner ruling is owed before the fixer.
- Split: P1 is sized M (:16), so it is not split, per the orchestrator decision. The group total of M + L stays with the orchestrator, as before.
- Plumbing answers: R11-OWNER-TWO-TANK-COUPLING-COP (orchestrator decision), which the note follows.

## Notes for the fixer

- When the HP is on with no meter and no Q, the ṁ source is unstated. The prototype assumes 0.3 kg/s. At the base, the thermal power key is unset on most installs, so this is the common branch. State the rule (for example power × nominal COP over cp·`emitter_design_delta_t`, labelled assumed) and test it. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item hp-mdot-no-q)
- With `rise` and history dropped, the boiler loop ṁ while burning is unstated. The prototype uses (stored rise + wood draw)/(cp·10 K), clamped [0.05, 0.8]. Name the estimate and its label. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item boiler-loop-mdot)
- "design heat" (:88) needs its formula from `estimate` named once, so C2's assumed house loop is reproducible. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item design-heat-formula)

Seat tokens: reported in refs/heads/tokens/design-reviewer-r11-owner-setup-process-view after this push.
