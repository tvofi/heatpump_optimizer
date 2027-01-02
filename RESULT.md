Fix review: request-changes 3facc7a1c2a6aff5d9d1608a8fc09ffe2eee05d3

R13-COP-LEARNER, final review against 496db1b2b42b. Two findings to repair: one loses what homes learn today, one is a missing check. Probes, all mine or the earlier reviewer's, never the builder's: `probes/` (PYTHONPATH=custom_components:tests:tests/hastub:probes of the tree asked). Errors are the mean of |log(scale/true)|, main first.

## Blocking
**1. A pump that delivers its heating, beside hot water at a power of its own, loses its learned efficiency after the summer, for good.** No heat meter. In the summer the watch rightly finds the hot water an echo and puts the scale back. `PlanEcho.feed` keeps one mean and one finding for both duties, and voids the finding only once the share leaves it by 0.07 (more with scatter). Where heating at the configured scale stands within that band, it never does, and no interval folds again.
- `home13.py 100 112 OUT`, true 0.9, hot water 2.4 kW, 12 seeds: 0.015 and 0.105; 12 of 12 held all winter at 1.000 (main 0.88).
- `t50023.py`, true 0.8, the next winter 150 days long: 1.000 to its end (main 0.82).
- `p24_summer_after_a_winter.py own 0.6,2.0 0.8 0.05 2 60 4`, the earlier review's own: 2 of 4 end at 1.00 (main 0.80 to 0.82). At 12d788ac02de, the head that review read, 0 of 4: it came with the later rewrites. Over six powers 2 of 24.
- `own_homes.py 0 60 OUT`, settings drawn: 5 of 60 worse by more than 0.02, 2 of them for good.
It is a kind, not chance, so the rule of 24 December blocks it. The body's "a pump that delivers the heat learns exactly as before" is false for it.
Remedy, run as a prototype (`probes/cure.patch`): one watch for heating and one for hot water, chosen by the plan's split, not by `reference[1]`, which is False without a mode sensor. home13 0.002, t50023 0.82, the 60 homes 0.083 to 0.040 with none worse. One price: where both duties draw what they are asked, 0.061 here becomes 0.106 (main 0.356). Add home 13 as a check. Carry: R13-COP-LEARNER

**2. A line without a check.** With `self.measured_cop.echo.last = math.log(self.cop_scale)` (thermal_learning.py, after the fold) deleted, the group's section stays green. Held rows let out in one cycle then read as another hand's scale and restart the watch (`m7.py`: 5 of 9 houses, 0 at this head). Carry: R13-COP-LEARNER

## The questions asked
- **200 homes of my own draw (50000 to 50199), real coordinator:** power-led heating 0.523, 0.392, 0.356 to 0.048, 0.055, 0.061; no other kind's mean is worse by more than 0.002. Two homes worse by more than 0.02: 50023 (finding 1) and 50123 (first note).
- **Home 40 is chance.** Its settings under 40 seeds: 5 worse, 4 better, means 0.152 and 0.152. 120 on/off homes asked for the maximum 60 to 90 % of the time, half from a stored scale: 0 worse, 19 better. No cure needed.
- **The rooms while the loss is relearned** (`loss_loop.py`, real plan and learners, modelled slab, floor 19.0 by day and 18.5 at night): 0.0 K h under the floor in every run on both trees, so 18.7 C at night is above it. What is felt is warmth: 21.8 C for 20.8 at -7 C, 21.5 for 20.7 at 0 C, for one or two days. Not only homes with a wrong loss at the update: from a right loss it reaches 1.46 in three days beside a scale of 1.6, then 22.3 C. So it meets every home whose scale is thrown back.
- **Starting the loss over with the scale** takes the peak to 21.2 and 21.3 C at the same cost and is worth doing. The owning group has not been told: its roster entry names neither the watch nor this. Carry: R13-SEAM-LEARN-EVIDENCE
- **Null control of mine:** 18 homes with a right scale (on/off and modulating; power meter, heat meter, COP sensor), 25 days with restarts: stored data, scale path and interval power equal to the byte, but for the watch's own record. The 6 COP-sensor homes were given no reading and show only that nothing folds. 96 plans: equal to the byte.
- **Earlier probes at this head:** p5 (small grid) with a meter 0 of 36 own charges called outside heat (main 2), without one as main; p20, p21, p22 B as main; p22 A and p23 mended; p24 is finding 1.
- **Mutants:** eight of mine, seven killed, one is finding 2; a no-op stays green.
- **Whole at this head:** `doc_claims.py` 493 pass; `entities.py` 1 of 3533 red, the template arm, red on main too. VERSION, manifest, notes and goldens untouched. The gate and the mutation table were not run again.
- **Join with 8efefaa3be32** (its repair branch was not on origin), four conflicts. accuracy.py: their import lines, with `InstallCapability` added to `is_sunlit_interval, probe_install`. coordinator.py `_interval_space_power`: their `return 0.0 if ... at_rest(...) else None`, then this branch's `draw_with_element_kw(...)`. thermal_learning.py: keep `COP_REFUSED_OFF_ASK`, drop `utc_elapsed_seconds` from that import. features_model.py: both sections. Joined, features_model.py (1366) and structure.py pass; entities.py was not run there. Carry: R13-SEAM-LEARN-EVIDENCE

## Notes
- Home 50123 (on/off pump, flat heating asks, true 1.3) is worse in 16 of 20 seeds: 0.150 and 0.219. After the watch puts the scale back, main's heat-ask probe says "does not follow" and never asks again. Main does the same from a fresh winter start, 12 of 12 at 1.0; it does better here only because a summer had run its scale to 1.6. Carry: R13-LEARNER-LAWS

Decided in the owner's place: 50123 does not block, as v12.0.0 gives a new install of that kind the same 1.0. Finding 1 blocks, as v12.0.0 relearns there every winter.
Docs: a runaway scale returns to the configured one, an upside-down map is refused when saved, a tighter outside-heat limit after Yes | COP scale, learned COP, external heat, outside heat, COP map | none
