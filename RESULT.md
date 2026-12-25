VERDICT: INCOMPLETE (stopped)

head=e0c7baf4370512a44e056419027df402feb91a89

Planned commands (PYTHONPATH=tests/hastub python3 tests/<name>.py):
- tests/features_model.py: rc=1 seconds=315
- tests/features_inputs.py: rc=0 seconds=60
- tests/features_surface.py: rc=0 seconds=104
- tests/features_dhw.py: NOT RUN

## tests/features_model.py rc=1: full FAIL lines with 3 lines after, last 40 lines of the log
    | (last 40 lines)
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    |   ok   ... a restart inside one long cycle is no outage: at 120 min a save up to 150 min old opens no recovery window; null controls, past 1.25 intervals, past 90 min at 72 min and under, and after four hours it does, and with recovery off none does
    |   ok   ... a defrost window of an experiment's half-hour cycle, and the configured one that closes at its start, teach the derate; null control, a stub, a short window outside an experiment and one three intervals long do not
    |   ok   #4666: a drift fit whose error is not finite widens nothing; null control, a fit that explains the night does
    |   ok   the ECL110 state subscription asks for the configured quality of service
    |   ok   D7-s2-01: a night whose heat was not metered is adopted at a weight of at most 0.5; null control, a metered one at 1.0, and a wide interval's own lower weight stands either way
    |   ok   ... a fit is metered where every heating sample was, the relax's zero needing no meter; one estimated sample leaves it unmetered, a faint one too
    |   ok   D3-s1-03: the told half-width of the #4564 night is 0.0266 unmetered and 0.0192 metered, within 5 %, which a COP prior or an outdoor prior halved or doubled leaves
    |   ok   #4666: a drift whose F is exactly the 95 % bar widens nothing; null control, a hair above it, the whole intercept difference
    |   ok   a tariff with no price, a negative one or no finite threshold bills nothing, plan by plan and in the batch
    |   ok   a priced tariff bills the windows over the threshold at their hour's factor, bit for bit alike in the batch
    | 
    | -- D6-s1-88, D6-s11-10: an experiment runs on its own interval, never longer than the configured one
    |   ok   D6-s1-88: at every interval from 10 to 120 min each of a sweep's five levels stands half an hour, the last one too, and it says five of five
    |   ok   ... a second sweep counts its own levels, not the first one's: cut after two, it says two
    |   ok   ... the interval in force is the longest of 10, 15 and 30 min not above the configured one, in the settle, the step and the relax alone; null control, armed, done, aborted and idle keep the configured one
    |   ok   ... the command an experiment ended on stands one interval of it, a re-run inside that included; null control, from then on, before any command, and by a clock set back, the configured interval holds
    |   ok   D6-s1-88: a probe commands the hours it was sized for, states them, and ends by the close of the cheap night at every interval; armed at 04:00 it waits and names the short night
    |   ok   ... the start gate asks each kind for its own fewest cycles: two are left at 02:30, enough for both, and a probe that needed three would wait while the sweep starts
    |   ok   ... a probe with exactly two cheap cycles left runs both
    |   ok   ... and a probe whose cheap hours shrank during the settle ends with that reason, unmissed
    |   ok   D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is aborted or is frozen; the published next update, the cut-off's cycle end and the quiet credit all say so, the credits sum to the time elapsed, and no next-room temperature is filed for a shortened cycle
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T04:01:10+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:50+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T04:01:00+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T02:00:40+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T05:01:00+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T03:00:40+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:55+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:55+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T02:00:35+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   ok   D6-s1-88, driven: the last command of every experiment kind stands half an hour like the others at 60, 90 and 120 min, so each commands as long as at 30 min, the null control, and none runs past the cheap night
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:50+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   ok   ... null control, at 30 min nothing shortens
    | 
    | -- R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp
    |   ok   a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
    | 
    | 3 of 663 FEATURE CHECKS (MODEL SEAM) FAILED

tests/features_inputs.py rc=0; FAIL lines in log: 0
tests/features_surface.py rc=0; FAIL lines in log: 0
Failing scripts: features_model
NOT RUN: features_dhw
