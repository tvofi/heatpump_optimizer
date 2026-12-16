Design review: approve 200aab2d1628ebaebf9aedc92adff010028306b7

Note 3 of at most 3. Reviewed from a detached worktree at 200aab2d16. Delta read: `git diff 1d7240111e..200aab2d16` (design.md only). Tree checks were at code SHA 7c4763c024: every CONF_*/const symbol the note cites resolves in const.py. thermal_model.py has `buffer_is_store` (:292), `cop_nominal_floored` (:717), `emitter_design_delta_t_floored` (:722), and `flow_target_for_indoor` with design_power = max_electrical_power·cop_nominal_floored (:3392). The card has `CARD_TOKENS` (:7483, `--hpo-heat` :7501, `--hpo-series-<key>` :7518), `SETUP_BADGE_GLYPH` (:5649), `.status-pill` tones (:7683-7709), `.dlg-tabs` (:8190), `.setup-*` tiers 13/600, 12, 11, strokes 1/1.5/1.8/3.5 (:8206-8292, :8375), the darkMode read (:18712), and zero `@keyframes`/`animation`. STRINGS keys `setup.not_configured`, `setup.assign`, `setup.buffer_too_small`, `replay.measured` and `advisor.estimated` exist in all six languages (en sv de fi nb da). vacuous_probe does not apply because there is no code.

## Previous points (verdict ebec17cb64)

- 1 (harness, C3 flow golden): resolved. design.md:219-224 pins the flows on synthetic states, with expected values from §2a. Parity is claimed only for dhw_B_meter (flag on) and future_slots, and `live` and `valvepos_pump` are dropped.
- 2 (class-open, buffer drawn absent): resolved. design.md:31-35 draws the vessel from volume and presence and makes `buffer_is_store` a label only. §5 has four rows (:173-176), and the perturbation is at :200.
- 3 (class-open, meter place): resolved. `plant.meter_leg` (:50) follows `CONF_HEAT_METER_SEES_DHW` (const.py:1337-1340, :1369-1370). §7a (:273-274) gives both keys the leg rule, §5 has both levels (:181), and the C2 perturbation is at :215.
- Notes hp-mdot-no-q, boiler-loop-mdot and design-heat-formula: answered at :12-14 and :82-86, using the tree's own design power (thermal_model.py:3392).

## Owner ruling 2026-12-16 21:17Z (visual language), checked against §2b and control (4)

- §2b (:91-139) takes colour, type, icons, spacing, motion and wording only from the card's tokens, setup-page rules and STRINGS.
- It deletes the prototype's look: TEMP_STOPS, lamps, pictorial equipment and Swedish literals (alternative 7, :154). The prototype supplies only the flow model and part semantics (:3, :73-89).
- The temperature ramp is derived from two existing tokens. I measured its non-text contrast against `--hpo-surface` at 11 samples per theme:
  - light 3.87–4.63;
  - dark 4.20–5.49.

  Every sample clears D4 P2's 3:1, midpoints included.
- Control (4) (:225-242) enforces the ruling. It has an allow-list generated from `CARD_TOKENS`, and three perturbations: a prototype colour, a 2.5 stroke, and the literal "Värmepump".
- Privacy (:257) keeps every install-specific value out.

## Sibling designs

- r11-owner-two-tank-coupling-cop and r11-owner-flow-meter-heat: unchanged since ebec17cb64. This note reads the coupling keys and the meter flag, and writes neither.
- design/R11-OWNER-CARD-EXTERNAL-HEAT (6ed233f99c) is the only other open card design. It names no setup page, badge, pill or motion, so the two claim no common seam.

## Decisions

- Packaging: in-card (:146-151). No owner ruling is owed before the fixer.
- Split of M + L: the orchestrator decides (:23), as before.
- The plumbing keys belong to R11-OWNER-TWO-TANK-COUPLING-COP (orchestrator decision). The order is `after:` both predecessors (:262).

## Notes for the fixer

- design.md:121 and :124 contradict each other. A measured overlay is "solid", but motion is "stroke-dashoffset on the existing dash pattern", so a measured flow, the most trustworthy one, would never animate. The brief orders animation proportional to ṁ on every flowing segment.
  - Keep the estimate distinction inside the card's grammar without making the moving pattern carry it. For example, the reading's label carries measured/assumed/calculated, and every flowing overlay moves on one card dash.
  - Add a C2/(4) assertion that a measured segment with |ṁ| ≥ 0.01 animates. Perturbation: a static solid measured overlay turns it red.

  Carry: R11-OWNER-SETUP-PROCESS-VIEW (item measured-overlay-motion)
- The rationale at design.md:32 misreads quick_setup.py:24-27. There, "no" means "not a store" and leaves the shipped 35 L default (`DEFAULT_BUFFER_TANK_VOLUME`; entry_config.py:270), while the model still simulates a 35 L tank.
  - The "absent" predicate stays as "nothing configured", with the caption "no buffer configured" and never "no buffer".
  - The P1-a rows include a fresh install whose building page wrote 35 L, which reads as small.

  Carry: R11-OWNER-SETUP-PROCESS-VIEW (item buffer-absent-semantics)
- `.status-pill` is HTML with a `::before` dot (card.js:7683-7709), so it cannot enter the SVG as it stands. Draw the in-SVG pill from the same tone tokens (`--hpo-ok`/`-bg`, `--hpo-warn`/`-bg`, `--hpo-crit`/`-bg`), so control (4)'s allow-list still passes, or place it in HTML beside the SVG. Do not add a new tone. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item svg-status-pill)
- Run the ramp contrast check in control (4) over sampled ramp values, not only the endpoints (:233). Carry: R11-OWNER-SETUP-PROCESS-VIEW (item ramp-contrast-samples)

Seat tokens: the harness reports no count to this seat.
