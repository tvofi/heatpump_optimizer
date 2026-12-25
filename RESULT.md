head=f2af59f1f91d7da1d55335eae35f699adf68cf78
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tests/features_plan.py rc=0 seconds=871
tests/features_model.py rc=1 seconds=147

FAIL lines (tests/features_model.py), each with the 3 lines after it:
    | 1690:  FAIL D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is aborted or is frozen; the published next update, the cut-off's cycle end and the quiet credit all say so, the credits sum to the time elapsed, and no next-room temperature is filed for a shortened cycle  [{'finish': ({29.999926733333332, 29.999940533333334, 29.999939083333334, 29.9999313, 29.9999434, 29.9999426, 29.999943, 29.99994195, 29.99994395, 29.999934466666666, 29.999942066666666}, 36, 1.0, 1, 119.99993718333333, 13), 'abort': ({29.999943966666667, 29.999933283333334, 29.999938866666664}, 18, 1.0, 3, 119.9999427, 7), 'freeze': ({29.999945766666666, 29.999934399999997, 29.999944333333335}, 18, 1.0, 3, 119.99994163333334, 7)}]
    | 1691-heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T04:01:09.954151+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | 1692-heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:49.970230+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | 1693-heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T04:00:59.960606+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | --
    | 1700:  FAIL D6-s1-88, driven: the last command of every experiment kind stands half an hour like the others at 60, 90 and 120 min, so each commands as long as at 30 min, the null control, and none runs past the cheap night  [{(30, 'fit'): (8, [29.999937266666667], True), (30, 'ceiling_probe'): (4, [29.999942433333334], True), (30, 'power_sweep'): (4, [29.999943066666667], True), (60, 'fit'): (8, [29.999935333333333], True), (60, 'ceiling_probe'): (4, [29.999942733333334], True), (60, 'power_sweep'): (4, [29.999943766666668], True), (90, 'fit'): (8, [29.999937016666667], True), (90, 'ceiling_probe'): (4, [29.999943666666663], True), (90, 'power_sweep'): (4, [29.999943133333332], True), (120, 'fit'): (8, [29.999935983333334], True), (120, 'ceiling_probe'): (4, [29.999943033333334], True), (120, 'power_sweep'): (4, [29.99994301666667], True)}]
    | 1701-heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:49.968659+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | 1702:  FAIL ... null control, at 30 min nothing shortens  [({29.999945516666667, 29.999937466666665, 29.99994245, 29.9999432, 29.999943116666667, 29.999941766666666, 29.99993775, 29.999942866666668, 29.9999431, 29.99993711666667, 29.9999068}, 45, 1.0, 15, 29.99994301666667, 16)]
    | 1703-
    | 1704-3 of 639 FEATURE CHECKS (MODEL SEAM) FAILED

Last 40 lines of tests/features_model.py:
    | Update gap of 151 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 113 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 91 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 91 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 115 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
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
    |   FAIL D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is aborted or is frozen; the published next update, the cut-off's cycle end and the quiet credit all say so, the credits sum to the time elapsed, and no next-room temperature is filed for a shortened cycle  [{'finish': ({29.999926733333332, 29.999940533333334, 29.999939083333334, 29.9999313, 29.9999434, 29.9999426, 29.999943, 29.99994195, 29.99994395, 29.999934466666666, 29.999942066666666}, 36, 1.0, 1, 119.99993718333333, 13), 'abort': ({29.999943966666667, 29.999933283333334, 29.999938866666664}, 18, 1.0, 3, 119.9999427, 7), 'freeze': ({29.999945766666666, 29.999934399999997, 29.999944333333335}, 18, 1.0, 3, 119.99994163333334, 7)}]
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T04:01:09.954151+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:49.970230+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T04:00:59.960606+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T02:00:39.974928+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T05:00:59.961908+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T03:00:39.975247+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:54.963677+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:54.964757+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T02:00:34.979175+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   FAIL D6-s1-88, driven: the last command of every experiment kind stands half an hour like the others at 60, 90 and 120 min, so each commands as long as at 30 min, the null control, and none runs past the cheap night  [{(30, 'fit'): (8, [29.999937266666667], True), (30, 'ceiling_probe'): (4, [29.999942433333334], True), (30, 'power_sweep'): (4, [29.999943066666667], True), (60, 'fit'): (8, [29.999935333333333], True), (60, 'ceiling_probe'): (4, [29.999942733333334], True), (60, 'power_sweep'): (4, [29.999943766666668], True), (90, 'fit'): (8, [29.999937016666667], True), (90, 'ceiling_probe'): (4, [29.999943666666663], True), (90, 'power_sweep'): (4, [29.999943133333332], True), (120, 'fit'): (8, [29.999935983333334], True), (120, 'ceiling_probe'): (4, [29.999943033333334], True), (120, 'power_sweep'): (4, [29.99994301666667], True)}]
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:49.968659+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   FAIL ... null control, at 30 min nothing shortens  [({29.999945516666667, 29.999937466666665, 29.99994245, 29.9999432, 29.999943116666667, 29.999941766666666, 29.99993775, 29.999942866666668, 29.9999431, 29.99993711666667, 29.9999068}, 45, 1.0, 15, 29.99994301666667, 16)]
    | 
    | 3 of 639 FEATURE CHECKS (MODEL SEAM) FAILED

VERDICT: FAIL
