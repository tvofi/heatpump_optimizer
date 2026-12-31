# D2-s4, audit round 13: estimators (D2.M5)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Scope: all 29 M5 cells; 29 examined.

## Method

Each identity is executed against the production learner on synthetic plants whose truth is known. The harnesses are seeded and carry their own perturbation switch. No timing number is reported.

The COP finding rests on a plant that draws the electrical level it is asked for. How many installs behave so was not measured, and the learned kW-per-Hz map of a frequency-controlled pump, which may absorb part of the gain, was not simulated.

## Findings

### D2-s4-01 (high, N-confounded-learner): A 2 % gain between ask and metered draw walks the COP scale to its clamp when the draw follows the ask

On an install with a power meter and no heat meter whose pump draws the electrical level the plan asks for, a constant 2-10 % gain between ask and meter drives cop_scale to 1.6 or 0.5 (true 1.0) in all 15 cells.

The fold's target is the current scale times asked/drawn. If the draw does not answer the scale, that quotient never returns to 1, so the target has no fixed point. MeasuredCop._judge_ratio folds it without the scale probe: draw_range.ask_evidence reads 'follows' from the electrical ask, which is this plant, and a departure within COP_ASK_TOLERANCE folds in any other evidence state but 'ignored'. ScaleProbe, built to tell a heat-led draw from a power-led one, runs only where that evidence is unobtainable.

- Number: 23.26 (amplification of the reading's log error, worst cell (gain 0.98: scale 1.600, reading says 1.020))
- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/cop_walk.py`
- Perturbation: --gain1: every ask-to-meter gain set to 1 -> 0.00 in all four plant/install groups
- Null control: heat-following plant, same five gains: scale = 1/gain, amplification 1.00 in every cell
- Range over 15 cells: 4.46 to 23.26; mean without the most favourable: 10.84
- Property: A learned COP scale answers a constant ask-to-draw gain g with at most 1/g, whether or not the draw answers the scale
- Seams: `grep -nE '_judge_ratio|ask_evidence\(|cop_evidence\(' custom_components/heatpump_optimizer/*.py`
- Fix scope: MeasuredCop._judge_ratio/_admits: do not take 'the draw follows the electrical ask' as proof that it follows the heat ask; require ScaleProbe's verdict there too, or give the fold a fixed point

### D2-s4-02 (medium, new): Tank standby learners read a coarse sensor's quiet decay as up to 7.7 (1 C step: 10) times the true loss

With no draw at all, a tank probe that reports in 0.5 C steps teaches a standby rate 0.97 to 7.7 times the true one, and one in 1 C steps 2.0 to 10 times; a continuous reading teaches 1.00.

StandbyCooling.async_learn and fabric_learning.fold_buffer_cooling drop an interval whose rate is under the minimum, so every interval in which the reading did not move is discarded, while the interval in which it steps is kept and divided by one cycle's hours. The kept samples are the decay's jumps without its pauses. The rate is published as dhw_cooling_rate and sets the plan's tank loss and the standby part taken off each learned draw.

- Number: 3.36 (mean learned/true rate, 0.5 C step (6 cells); 5.61 at 1 C step)
- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/standby_quantised.py`
- Perturbation: --count-flat: an interval whose reading did not fall folds as a zero rate -> 0.98 at 0.5 C step; 0.74 at 1 C step
- Null control: the same decay read without steps or noise: ratio 1.00 in 6 of 6 cells
- Range over 6 cells: 0.97 to 7.66; mean without the most favourable: 2.5
- Property: A standby-loss estimate from a quantised reading of a pure decay is unbiased in the reading's step: an unchanged reading is evidence of a small loss, not no evidence
- Seams: `grep -nE 'COOLING_RATE_MIN|def fold_buffer_cooling|time_constant = ' custom_components/heatpump_optimizer/*.py`
- Fix scope: Both cooling folds: measure from the last change of the reading, or over a window long enough to hold several steps, instead of one cycle

### D2-s4-03 (medium, P2): Learned emitter strength survives the replacement of every sensor it was learned from

An emitter strength taught as 2.04 (true 1.0) through an outlet probe reading 5 K low is still published to the plan as 2.04 after that probe, the indoor, the outdoor or the buffer sensor is replaced by another entity.

fabric_learning.SENSOR_LEARNERS names what each sensor's change voids. emitter_output is in no row, and the valve-outlet and house-supply keys, its main reading, are no rows at all, so without_swapped leaves it in the store and _load_folds publishes it. The one-year forgetting half-life then holds it.

- Number: 2.042 (published emitter_output scale at the reload after the outlet probe changed (true 1.0))
- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/covariate_moved.py`
- Perturbation: --row: emitter_output added to the indoor, outdoor, buffer, valve-outlet and house-supply rows of SENSOR_LEARNERS -> 1.0
- Null control: the same house through an honest probe teaches 1.003; after the swap on a true probe the stale scale reads 1.278 at 30, 1.158 at 60 and 1.054 at 180 days
- Property: Every stored learner is voided when any sensor its observation reads is pointed at another entity
- Seams: `grep -nE 'reader.read\(CONF_[A-Z_]*TEMP_ENTITY|SENSOR_LEARNERS' custom_components/heatpump_optimizer/*.py`
- Fix scope: Add emitter_output (and emitter_evidence) to the rows of the sensors build_cycle_sample reads, with rows for the outlet and house-supply keys

### D2-s4-04 (medium, new): A pump held at a minimum above the configured one teaches the solve a top of 24-30 % of its real top

Twelve ceiling-commanded experiment intervals held by the load at a running minimum 1.2-1.5 times the configured one set solve_band().max_kw to 1.2-1.5 kW for a 5 kW pump, while the window has no learned floor.

at_running_floor refuses a censored draw against the floor in force. That is the configured minimum until 48 run-asked pairs have taught a floor, so a draw 20 % above a mis-set minimum passes as ceiling evidence. ceiling_contradicted cannot see it, because every sample sits at the same level; its docstring states that blind spot for draws held at the load. The experiment runs only up to 10 C outdoors.

- Number: 0.239 (solve_band max_kw / true top, lowest cell (6 of 24 censored cells under 0.85))
- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/draw_censored.py`
- Perturbation: --tol 0.6: the running-floor test refuses draws up to 1.6 x the configured minimum -> 1.0
- Null control: uncensored draws at 5 kW: ratio 1.0; the 12 cells whose configured minimum is right within 15 % narrow nothing
- Range over 6 cells: 0.239 to 0.301; mean without the most favourable: 0.272
- Property: A learned top never falls below a draw the experiment could not observe because the load censored it
- Seams: `grep -nE 'at_running_floor\(|observe_ceiling\(|learned_max_kw\(' custom_components/heatpump_optimizer/*.py`
- Fix scope: draw_range: do not book a ceiling-store median as the top before the running floor is itself learned, or while the store's samples are all at one load level

### D2-s4-05 (low, P1): A stored 'nan' tank cooling rate passes the clamp and is published to the plan

StandbyCooling.load with cooling_rate 'nan' publishes dhw_cooling_rate = nan, where 27 of 28 other zero-evidence, clamp and stored-value checks hold.

np.clip keeps a NaN and StandbyCooling.apply has no finite check, unlike ThermalLearning's setters (_refuses_non_finite). No organic writer of a NaN was found: this needs a corrupt or hand-edited store.

- Number: 1 (stored values that leave a learner's bounds, of 28 checks)
- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/clamps.py`
- Perturbation: --guard: apply refuses a non-finite rate -> 0
- Property: No learner's stored value publishes a non-finite or out-of-bounds correction
- Seams: `grep -nE 'np.clip\(|_refuses_non_finite' custom_components/heatpump_optimizer/*learning.py`
- Fix scope: StandbyCooling.apply: refuse a non-finite rate

## Non-findings

- sysid-bias (white, quantised 0.1 C, drifting): the adoption gate admits no fit more than 10 % off: 180 noisy fits, bias p5/p95 -16.6/+69.4 (white), -10.2/+44.3 (quantised), -14.7/+84.6 % (drifting); admitted 2/5/0, worst 5.3 %; 30 noise-free fits: 18 admitted, worst 3.1 %. With --bar 10 the gate admits 21 (white) and 12 (quantised) fits over 10 %. The 'tight' house (225 h time constant) is refused in every arm (`sysid_bias.py`)
- learner-clamps, zero evidence and on the clamp: neutral start, bounded, and leaves the clamp on opposite evidence: 27 of 28 checks hold; the exception is D2-s4-05 (`clamps.py`)
- cross-covariate, house heat loss: driven with the COP learner under white, quantised and drifting error it stays near truth 1.0: 0.987-1.005 white, 0.995 quantised, 0.966-1.123 drifting (1.123 with the outdoor sensor drifting +2 K over 45 days); the COP scale of the drifting-power arms (1.600) is D2-s4-01 (`learners_together.py`)
- power-entity-own-estimate: an estimated power entity feeds no measured-COP baseline and no capacity curve: baseline samples 200 metered, 0 estimated; capacity buckets 1, 0. The COP scale still learns from it (1.333 in both arms), so the listed identity does not hold for the scale: InstallCapability.cop_sample quotes an owner ruling of 2026-11-07 that retains it (`own_estimate.py`)
- covariate-moved, tank: another hot-water sensor voids the profile, draws and cooling rate: _other_tank True; the stored record is not used (`covariate_moved.py`)
- covariate-moved, indoor/outdoor/pump supply: every learner reading them but the emitter strength is voided: house scale, gains, COP scale, capacity and flow bias: 0 retained; emitter retained is D2-s4-03 (`covariate_moved.py`)
- tank-fall-after-charge: a charge the plan flagged books no draw, for all three combi tank types: 0 of 30 cells over 5 % per type, worst 1.0 % (cadence 5-60 min, dip 2-8 K) (`tank_dip.py`)
- tank-fall-after-charge, unflagged charge without a heat counter: the dip is booked as a draw; the UnflaggedCharge docstring states that such a fall books as it does without the counter, and nothing in the readings tells it from a draw that triggers a charge: 25 of 30 cells over 5 %, worst 92 % of the dip, the same for all three types (`tank_dip.py`)
- draw-range-censored, uncensored samples and a configured minimum right within 15 %: the top is not narrowed: ratio 1.0 uncensored; 0 of 12 censored cells narrowed (`draw_censored.py`)
- booked-against-metered: booked space heat equals an independent balance of the followed plant, and a month's booked space energy equals the meter: booked/delivered 1.0000-1.0001 in 10 of 10 cells (3 followed days each); 30 days of intervals through _record_accuracy: ledger/meter 1.0. slab_shunt is not selectable and resolves to single_tank_valve (`booked_metered.py`)
- white noise of 0.05 C on a tank probe biases the standby rate low, by the learner's stated lower-envelope design: 0.59-0.85 of the true rate (`standby_quantised.py`)

Harness gap found and closed: `booked_metered.py` first read 2 % more heat booked than delivered on valve houses. Its still-air balance run held a hotter tank than the plan, at an honestly lower COP; each side is now priced at its own tank.

## Coverage

sysid-bias: sysid_bias.py; learner-clamps: clamps.py; cross-covariate: learners_together.py, cop_walk.py; power-entity-own-estimate: own_estimate.py, learners_together.py; covariate-moved: covariate_moved.py; tank-fall-after-charge: tank_dip.py; draw-range-censored: draw_censored.py; booked-against-metered: booked_metered.py (its delivery arm samples 3 followed 24 h plans per cell in place of a 30-day closed loop, since a valve solve takes 6-18 s; its ledger arm is a full 30 days; the two slab_shunt cells resolve to single_tank_valve). Added identity: standby_quantised.py. Known open D2-s3-06 lies in tariff.py and was not met.

## Harnesses

- `dev/audit/rounds/round13/D2/s4/_coord.py`
- `dev/audit/rounds/round13/D2/s4/_pin.py`
- `dev/audit/rounds/round13/D2/s4/booked_metered.py`
- `dev/audit/rounds/round13/D2/s4/clamps.py`
- `dev/audit/rounds/round13/D2/s4/cop_walk.py`
- `dev/audit/rounds/round13/D2/s4/covariate_moved.py`
- `dev/audit/rounds/round13/D2/s4/draw_censored.py`
- `dev/audit/rounds/round13/D2/s4/learners_together.py`
- `dev/audit/rounds/round13/D2/s4/own_estimate.py`
- `dev/audit/rounds/round13/D2/s4/standby_quantised.py`
- `dev/audit/rounds/round13/D2/s4/sysid_bias.py`
- `dev/audit/rounds/round13/D2/s4/tank_dip.py`

## Unfinished

Nothing.

## Leads

None.

## Exposure

None.
