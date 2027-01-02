The heat-loss experiment keeps one fit (the declared-plant slab fit) and prices its night in the weather. The one-state regression that only the test harness entered, its interval helper and the routing flag `_slab_fit_used` leave `sysid.py`.

Behaviour changes:
- The candidate and sizing plants step with the interval's wind and rain, through the declared house's sensitivity (#5475). The coordinator hands over the weather now.
- One prior SD of half of what told wind and rain add to the loss joins the told half-width. On the default sensitivity a night with about 3 m/s wind or more, or heavy rain, cannot be vouched for: the armed experiment waits for calmer weather (the press is not spent). This is the scope's "price the forecast's error in the told half-width". A sheltered house in wind no longer adopts at all; the base adopted it correctly there. A calm night is unchanged.
- From the live reviews: the sizing plant takes the house's own sensitivity on one zone; heavy rain is priced by its effect, which levels off from 2 mm/h; a night only the weather refuses keeps the experiment armed and says why.
- The removed fit's two settings (`sensor_drift_prior_c_per_h`, `thermal_mass_prior`) are gone with it.
- One zone group: the capacity and the slabs are read from the zones the dynamics run (carry: one-zone experiment size). One group of radiators was handed a floor slab and lost every armed night (main has this too).
- A run that declared no plant publishes "no declared plant to fit on". No production path reaches it.

Findings:
- #5475 (D7-s2-01): met.
- #5136 (D2-s4-71): the COP is not priced. The fit books heat at the COP the plan divides by, so a COP error is carried into UA and cancels in the planned draw: with +-20 % the admitted UA is off by 17 %, while correcting UA alone would leave the planned draw off by 20 %. Pricing +-20 % would put every unmetered install past the bar. Only the field's comment is corrected.
- #5452 (D7-s3-07): only `_slab_fit_used`. The thermal model's `_step_*` figures belong to R13-STEP-INPUT's record. `EmitterLearning._last_separable`, the four `CONF_` names and the write-only metric are in no group's files and remain.
- Carry (60 or 120 minute interval skips sweep levels): does not reproduce; all five levels are held at 30, 60 and 120, because the experiment runs at 30-minute updates.
- Carry (probe past 05:00 at 120 minutes): does not reproduce; last command 03:00 armed at 23:00, 04:30 armed at 01:00.

Removed checks, by name (all died with the one-state fit, except: the fold check on sample intervals stays as `sysid slab series`; the recovery of loss and capacity is covered by the ridge ensemble and the windy-night checks; the one-group size pins now read the group's mass):

```
## tests/features.py removed 40 added 4
-  it identifies something
-  a fit with no samples fails cleanly
-  a fit outside the plausible (tau, UA) box is refused, not reported done
-  the default plant passes the arm-time identifiability gate
-  the production sequence (declared plant) never enters identify()
-  the no-plant harness path still reaches identify()
-  known UA, C and gains are recovered together
-  the old no-intercept fit really was biased on this data
-  an implausible fitted gain rejects the experiment instead of adopting it
-  a 40-seed 0.10 degC ensemble: the worst-window noise gate engages
-  the ensemble's UA bias p90 is inside 15 % (pre-fix production: +54 %)
-  raw uncorrected OLS on the same rows is far worse (the comparator)
-  a window whose noise swamps the excursion is refused outright
-  a clean default-protocol experiment is adoptable (gate can open)
-  a noisy experiment's confidence is discounted, not just its bias
-  the unbiasedness null: a noise-free window recovers UA exactly
-  a clean sensor is still adopted (the gate stays open at the low end)
-  the comparator: a plain fit on the drifting rows IS biased
-  a 0.10 °C/h drifting sensor no longer biases the identified UA
-  the drift is identified as such, not absorbed into the house
-  drift buys no confidence: the excursion it fakes is not identifiability
-  widening the comfort bound cannot lower a finished experiment's confidence
-  an experiment run under a lifted bound is still adoptable
-  #779: first-order identify still admits 2 of the 64 two-state cells
-  null: 6.0 kW thermal via real step() completes rows=7 at conf 0.445 matching identify() on the STEP+RELAX samples (sysid_bias.py plant)
-  perturbation: 0.3 x nameplate (6 kW el, COP 3, no sizer) completes
-  mis-recorded settle 3 kW as 0 kW biases clean UA (#325 trap)
-  the same 3 kW settle hour recorded correctly stays unbiased
-  including the settle hour keeps a clean sensor unbiased (#325 guard)
-  sigma->0 recovers d exactly on both arms
-  0.02 C noise + 0.10 C/h drift is not adopted: the ridge had shrunk d into UA
-  the same 0.02 C noise with no drift stays adoptable (null)
-  noise-free 0.10 C/h drift is still identified, not refused
-  armed without a plant the fit is still the one-state regression (null control: the slab fit does not run ungated, so gate-refused presets keep the #942 refusals)
-  #1308: at 0.10 C/h of sensor drift no fit the adoption gate accepts leaves the shipped +-10 % UA band
-  #1308 null control: with NO drift the same gate still adopts, and every adopted fit is inside the band -- the discount is not a blanket refusal
-  the run's nearly collinear fit takes the two-column fallback and ends on its own verdict, not a swallowed exception
-  the identified heat loss is close to the truth
-  the identified capacity is close to the truth
-  confidence is reported
+  a run that declared no plant publishes a refusal by name, not a figure
+  perturbation: 0.3 x nameplate (6 kW el, COP 3, no sizer) runs to the end
+  armed without a plant nothing is fitted (null control: the slab fit does not run ungated)
+  the run that declared no plant ends on its own verdict, not a swallowed exception
## tests/guard_pins.py removed 30 added 0
-  b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d)
-  f6016f6a one-state UA half-width covariance branch (D3-wave-f6016f6adb9683a8)
-  identify fits six samples
-  identify drops 1e-3 h interval
-  identify keeps 2.0 h interval
-  identify fits five intervals
-  identify refuses four intervals
-  identify floors thermal_mass_prior
-  identify clamps k_hat at zero
-  identify skips zero-interval triple
-  identify uses three-triple noise
-  identify admits sigma2 tie
-  identify refuses rank-1 fallback
-  identify completes rank-2 fallback
-  501a5e7c drift subtracted from gains (D3-wave-501a5e7cda702183)
-  20cde104 gains 2.0 kW edge admitted (D3-wave-20cde1046cbd5681)
-  6cfdb101 gains -0.5 kW edge admitted (D3-wave-6cfdb101dc87a6ea)
-  d2032309 negative gains clip to zero (D3-wave-d203230963349f60)
-  5654f855 excursion drift-corrected (D3-wave-5654f855fcc27724)
-  4593852c tau 0.1 h edge admitted (D3-wave-4593852cf3862b3c)
-  784e3629 UA 5.0 edge admitted (D3-wave-784e362919d88a92)
-  4593852c/784e3629 line: tau 200 h edge admitted
-  4593852c/784e3629 line: UA 0.01 edge admitted
-  a5b06d89 drift at prior skips settle check (D3-wave-a5b06d898bf0ba03)
-  c51115b0 settle dT 1e-6 skips settle check (D3-wave-c51115b0104a8bf5)
-  7e1c5191 zero UA variance is a zero half-width
-  8ea824b2 a 1e-6 h gap is no second difference
-  f030484a noise exactly a ninth of the spread is admitted
-  9174794d drift span tempers the confidence
-  0eeb79b8 heat-sink settle UA of 0 is skipped
## tests/dst_checks.py removed 1 added 0
-  sysid identify: samples straddling the fold fit as the same instants labelled in UTC
## tests/features_model.py removed 1 added 3
-  ... and a house of one group is sized as the one zone it is
+  ... and a house of one group is sized on the group's mass, which its dynamics run
+  the coordinator hands the experiment the weather now
+  #5475: a windy, rainy night fits the house's own calm-air loss, as a calm one does ({})
## tests/replay.py removed 0 added 1
+  _size_step_power
```
Added since that list: checks for wind sensitivity in sizing, one group of radiators, told-wrong weather, heavy rain, waiting for calm weather.

## Night findings of 2 January (the group's carry)

- A breeze ends the armed experiment with no reason named: fixed, it waits and names the weather.
- Heavy rain priced at nothing: fixed, with checks at 4 and 6 mm/h.
- Dead leftovers of the removed fit: fixed (the two settings, comments, README).
- `docs/how-it-works.md` silent on wind: fixed.
- Snow counts as rain in the experiment: Carry: dismissed: the passive heat-loss learner and the hybrid replay read the same raw precipitation, so the two writers of the scale agree.
- `_valve_regulates` judges in still air (two floors behind a valve at its curve in wind): Carry: dismissed: the night is still refused before any step, only with the interval's reason in place of the valve's.
- A one-zone house behind a valve at its curve gets the whole experiment for nothing: Carry: dismissed: the base does the same and the fit refuses the answer, so nothing wrong is adopted.
- A single zone group stored with an exposure factor other than 1 is fitted in the whole wind: Carry: dismissed: the zone form does not offer the factor.

## Head

3a84845095448f065625ecbc9e44b2faadc3a968

Group R13-SYSID-ONE-FIT (ADR-R13-006). Branch `handoff-wip/r13-sysid-one-fit`, on `handoff-wip/r13-step-kernel-wip` at 4f22da566f81. The `coordinator.py` edits are commits of their own.

## Mutation proof

Each of these went red with its fix absent, and passes at the head:
- `a house whose wind sensitivity is ... is sized on it` / `the step is sized on the house's own wind sensitivity`
- `one zone group of radiators is handed no slab`
- `a house the wind does not reach, told 8 m/s` and `full rain told on a calm, dry night` (no weather term in the told half-width)
- `heavy rain told on a dry night is priced past where its effect levels off` at 4.0 and 6.0 mm/h
- `a night the weather alone keeps from adoption waits for a calmer one` (abort in place of waiting)
- `... null control: a night a calm sky would refuse too is not waited for` (`and` turned to `or` in the condition)

`mutation_table.py --scope changed --pin-killed` pinned all nine new sites; `--max 0` passes.

## Null control

Calm nights, all 360 building presets, base against head: every field of the sweep's record is identical (155 admitted at both). In 5 m/s wind the base admitted 114 fits, 104 of them more than 10 % off; the head admits none. One zone group with equal group and floor mass (slab): same capacity, step and fit.

## Figures

none (the sweep numbers come from the audit round's harnesses, which are not in the tree; they are stored on the result ref)

## Architecture score

`tools/audit/archscore/score.py --diff origin/handoff-wip/r13-step-kernel-wip`: dS +0.2572 IMPROVES (`literal_clone_copies` 97 to 81). No `duplication_copies` or `params_over_10` rise. Structure budgets: recorded, every moved row down.

## Red checks

none

## Forward-carry

The unmet parts of #5452 are named above. Carry: #5452

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
