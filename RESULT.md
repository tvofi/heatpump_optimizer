INCOMPLETE
# c-learn-evidence: R13-SEAM-LEARN-EVIDENCE read from the home's side

Head f6467bbbfc (41318d0ff5 read whole, then the difference to it), base 59395ad308; origin/main was not run. The first reviewer's L1 to L10 are not repeated. "Run" means a probe, "by lines" means read only. The group's own tests were neither read nor run.

## Findings

**1. Blocking for the claim that #5132 is closed. Run on the delivered cycle, both trees. Not yet sent to the builder.**
Who: a house with a heat counter that also counts hot water and an entity that names the pump's mode or duty, when a hot-water charge starts and ends between two reads.
What happens: `watch_plant` hands both changes to `ModeDwell.hear` (heat_energy.py:230, new in this group), so the charge is a hot-water stretch and no longer an unseen one. The guard for a late counter asks for unseen stretches only (`_fold_dhw_step`, :763 to :776). Heat that the counter shows one read late falls in a window of pure heating and is booked whole as space heat; heat shown on time is split by hours, not by what each duty gave. `span_heat` (:446) returns a figure and the house learner folds it.
What should happen: the span is refused, as on the base.
+8 C outdoors, reads every 30 min, three charges a day of 20 min at 5 kW, 8 days, true loss scale 1:

| tree, counter | spans folded | off by over 0.3 kWh | largest excess, kWh | space heat read / true, kWh | learned scale |
|---|---|---|---|---|---|
| head, on time | 191 | 24 | 0.37 | 336.8 / 328.3 | 1.034 |
| head, 30 min late | 191 | 25 | 1.10 | 352.9 / 328.3 | 1.037 |
| base, on time | 167 | 0 | 0.01 | 299.5 / 299.6 | 0.976 |
| base, 30 min late | 167 | 1 | 0.01 | 298.6 / 299.6 | 0.976 |
| null control: no charge (41318d0ff5 and base alike) | 191 | 0 | 0.01 | 342.6 / 342.6 | 0.998 |

30 min late over 24 days: 73 of 575 spans off, scale 1.040 (41318d0ff5); base 1 of 503, 0.978. At -1 C over 2 days: 7 of 47 off, 0.66 kWh at most (41318d0ff5); base 1 of 41. Against the house without charges the loss is learned about 4 % too high, on the base about 2 % too low: small in this house, but these are the spans #5132 was to keep out.
At the meter alone (41318d0ff5, probe not on this ref), one hour with a 20 min charge at 6 kW: true 1.33 kW, read 1.78 on time and 3.11 one read late; the base refuses both.
The finder's h72: the base admits the late span at 2.0 kW, the head no longer does. With the mode entity's two changes handed over first (h72_heard.py, HEARD=1) the head stops at the harness's null control, the span with the counter on time: it is no longer refused as blended_duty. The figures of those two spans were not seen.
Show it, in an export of the tree: `OUT=8 PYTHONPATH=tests:tests/hastub python3 short_charge.py 8 20 3 0,30`, with fixer_harness.py from probe/pre-t-review-r13-learn-evidence beside it.
Remedy: a heard hot-water stretch within the counter's lateness refuses the span for space heat as an unseen one does.

**2. Note. Run on the loader's own rule, not on a whole restart; the base keeps the map too.**
Who: a house where the integration sets the compressor's frequency and whose power meter is replaced.
What happens: `freq_map`, the kW per Hz learned on that meter, has no row in `fabric_learning.LEARNERS`. `without_swapped` drops the COP scale and keeps the map, and `_command_frequency` writes by it. Old meter 20 % low, new one right, a compressor drawing 0.035 kW per Hz: 1.5 kW asked gives 53.6 Hz, which draws 1.88 kW; 2.0 kW gives 71.4 Hz and 2.50 kW. Each later sample closes a tenth of the gap in its own tenth of the range.
What should happen: the map starts again, as docs/how-it-works.md now says of every learner fitted on a replaced sensor. A replaced frequency sensor has the same gap, by lines. Show it: `python3 freqmap.py`, the same way.

## Not settled (by lines, no run)
3. A moved sensor that keeps its name (#5372): the guide sends the person to the heat loss reset, and `_void` touches only the house loss, its gains moments and the zone ratios. Solar aperture, heat curve and room band learned at the old place stay; a sensor with a new name voids them.
4. A house whose indoor temperature is the mean of a list of rooms: the list is in no row, so an exchanged room thermometer resets nothing. How the list is configured was not read.
5. Coming home while Home Assistant is down (#5349): after the restart the away state starts as not away, so no edge is seen and hot-water promises made for the empty house would be scored. Whether pending promises survive a restart was not read.
6. Snapshots from before the update carry no ids for the newly listed sensors, and an absent id counts as unchanged: the manual restore can bring back values learned on a meter replaced since. The automatic rollback no longer takes them (`rollback_target` asks for a judged day).
7. After a meter swap the kept store has no COP scale but still its 40 samples; `_stored_learner`, which reads the pair, was not read.

## Followed and found right, by lines
- `watch_plant` is registered at construction and released on a failed setup and on shutdown, per entry, so a reload is not left deaf; its events run on the loop.
- Away set by service, switch or date changes the override only; `_resolve_away` sees the edge and voids the hot-water promises.
- First day after v12.0.0: ids absent in the old store void nothing and are adopted at the next save. Without a power reading the unplanned-charge rule is the old one.
- A restored snapshot loses swapped evidence by its own ids; the factory reset covers every thermal row and the frequency map.
- A short drop of the connection (L10): what stood for under 5 % of a sample no longer counts. Comfort weight learning reads no lower floor value, so #5375's fault is not there.

## The roster's findings and carries: what answers each at the head, by lines
- #5175 `Attribution.by` tank with the pump running. #5098 `declared_modulation` is not False in `probe_install`; the old `clamp_planned_levels` setting not tried. #5412 `sensors_unsound`. #5373 `loss_trust`, 0.3 an hour. #5347 `Stood` and `watch_plant`. #5374 the outdoor sensor in the defrost settlement. #5375 the lower floor sensor in `track_comfort`. #5349 the away edge, see 5. #5372 the guide, see 3.
- Not closed: #5132, finding 1. Closed with a gap: #5120, finding 2. Not checked: #4749, #4750.
- Carries built: humidity's age limit of 1.5 h; the resting draw of 0.3 kW for an idle plan only, its harness not run. No answer found: point N12 of the combi-layered design verdict.
- Moved by the design: unknown gains to R13-LEARNER-LAWS; one reading a cycle, the COP slope's default and unconfirmed self-modulating readings to R13-COP-LEARNER; removed code to R12-SIMPLIFY-P11; the valve shift's false reading and the two-emitter floor to R13-EMITTER-KNOWN.

Left: sending finding 1 to the builder; whether a test fails without each point above; seven of the eight homes hour by hour (only the one-zone house with counter, mode entity and tank was run, without restart, missing sensor or a person's change); points 3 to 7; #4749, #4750 and N12; the resting-draw harness; further sibling places.
