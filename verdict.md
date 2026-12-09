Design review: approve 63bfcad54b7d97840add0bd627b1110f56eaddb3

Reviewed from a detached worktree at 63bfcad54b; base judged at fadeb8cda1 (production equal to 2d1d24a48c: `git diff --stat 2d1d24a48c fadeb8cda1 -- custom_components` lists manifest.json and the card's version line only). Round 2 of 3; the design ref did not move under the review.

Round-1 points (d7e2a83eb8), each checked against the tree at fadeb8cda1, not the note:
1. Emitter axis: answered. Rows for single-zone floor and radiators and two-zone at radiator_power_fraction 0, 0.4 and 1. The "same k as the floor twin" claim holds: valve_store.valve_ua (valve_store.py:31-37) is max_electrical_power x cop_nominal / emitter_design_delta_t and reads no emitter type; presets.py:227-238 differs only in the emitter store's mass and transfer.
2. Secondary heat: answered. External heat: single-zone thermal_power = pump + ext (thermal_model.py:3696) feeds _tank_bounded_draw's available term, not drawn; two-tank ext feeds avail_wood (thermal_model.py:2363); so k is unchanged while unbound and E relaxes the bound, as the row states. CONF_EXTERNAL_HEAT_ENTITY is the >30 fire flag (coordinator.py:5121-5124); PV feeds the production forecast only (coordinator.py:9571-9577); the DHW wood coil (dhw_coil_draw_reduction, thermal_model.py:2838) is called only at :4824, in the trajectory loop outside simulate_step (:3945-4071). Each unreached row names its pin.
3. Flow unit: answered. read_flow_kg_s (inputs.py:1336) and FLOW_UNIT_TO_KG_S (const.py:232) are the path; the eight units and one unlisted are pinned on the house key.
4. Buffer small: answered. _tank_bounded_draw's floor_temp is the zone fed, matching "at or above the coldest zone it feeds"; the shortfall stays in the ledger.

Notes dr-nsub, dr-provenance, dr-double and dr-lagcite are answered in the shape; dr-lagcite's re-cite resolves (sysid.py:456-457 "books the heat COMMANDED for the interval that begins at"; sysid.py:2282 `previous.power_kw`).

Steps 1, 2, 4 and 6 carry from round 1 (no production line moved between bases; the shape's seams are unchanged). Step 5: open design refs without an approving verdict were grepped for the hot symbols; only design/r11-outside-hybrid-source-p2 (verdict: revise d1c7944e9b) and design/r11-outside-thermal-price name simulate_step/_replay_step, the latter read-only (compute_cop at the throttled read). Neither claims the emitter-kW product, the house reader or SysIdSample.

Notes for the fixer (findings, not revise points):
- design/r11-outside-hybrid-source-p2 adds the step's source to the interval replay (`_replay_end_state` passes it to simulate_step) on the same coordinator path this part extends with the house-heat parameter. Whichever merges second rebases onto the other's parameter, and the "hybrid source on" matrix row must then be pinned through the replay, not only through simulate_step directly. Carry: R11-OWNER-FLOW-METER-HEAT-P2 (item dr2-replay-source)
- The note cites thermal_model.py:2270 for q_rad_from_buf; at the base that line is the `def _valve_two_zone_delivery` header. Cite by symbol or re-anchor at the fixer's merge base. Carry: R11-OWNER-FLOW-METER-HEAT-P2 (item dr2-cite2270)

Decisions routed:
- decision: owner. The stored does_not_follow latch on a newly measured-heat install (the note's "Decisions routed": keep today's ScaleProbe.reset rule, or restore the configured scale on that reset). Still open at this approve: no ruling is in dev/programme/RULINGS.md at fadeb8cda1. Per design-review.md, no fixer is dispatched before the owner's ruling is quoted on this verdict.

Round note (vacuous probe): not run; the design SHA carries no code and the brief says rerun nothing.

Seat tokens: the harness reports none for this seat.
