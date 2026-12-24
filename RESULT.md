VERDICT: FAIL

head=cbe3bc063faac9239888da3220a78621c710dead
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
brief: ciproxy-batchc-cbe3bc06-b (batch C, is it code-final?)
setup: PYTHONPATH=tests/hastub python3 -c 'import sys; sys.path.insert(0, "tests"); import layout, homeassistant' -> rc=0
merge driver: python3 tests/env_drift.py --install-merge-driver -> already-installed

Planned commands (all run, whole, side by side; PYTHONPATH=tests/hastub; python3 not -I):

features_cycle rc=0
features_dhw rc=0
features_inputs rc=0
class_ratchet rc=0
features_surface rc=0
features_actuation rc=0
features_model rc=1
features_plan rc=0
features rc=0
doc_claims rc=0

Failed script: features_model (rc=1)

No line containing FAIL was printed. The run stopped at an import error before the script's own count line, so there is no end count.

Cause: tests/features_model.py line 10867 does `from profiles import HousePlant as _XiPlant`. tests/profiles.py does not define HousePlant at the head (cbe3bc0) or at main (4230235). The name is used at tests/features_model.py lines 7384, 7400, 7436, 7691 and 10867, and is absent from tests/profiles.py at both commits. The failure is in the batch's own test code, not the environment.

Last 40 lines of logs/features_model.log (the log is in the work folder, not in the repository):

    | Learned cop_baseline_measured starts again: its temperature sensor changed
    | Learned cop_health_cusum_measured starts again: its temperature sensor changed
    | Learned capacity_envelope starts again: its temperature sensor changed
    | Learned flow_bias starts again: its temperature sensor changed
    | Learned house_heat_loss_scale reset to the configuration: its temperature sensor changed
    | Learned lower_floor_loss_ratio reset to the configuration: its temperature sensor changed
    |     ok   the outdoor-sensor lead: another outdoor entity empties the heat-loss scale learned from the old one; null controls, a restart or the same entity saved again, and one unavailable, empty nothing
    |     ok   D6-s1-88: the longest sample is 1.5 h up to a 72 min interval and 1.25 intervals above it, over the floor a site names
    |     ok   ... a cycle five seconds over its interval is one sample for the house learner, the slab, the wood tank's rate, the settlement and the heat meter's span at every interval up to 120 min; null control, at 30 min each limit stands where it did (1 h for the wood tank, 1.5 h, 2 h for the settlement), and a four-hour gap is refused
    |     ok   ... the accuracy pairing takes up to the longer of 2 h and 1.25 intervals, and no re-run minutes later
    |     ok   ... nine minutes and 1.5 h themselves are samples, a zero-length gap replays nothing
    |     ok   ... and the next room temperature is the plan's one interval ahead, a step at least
    |     ok   ... the flow bias folds it too; null control, neither a gap nor a re-run four minutes later
    |     ok   ... and the accuracy record, with the energy it books, settles that cycle's prediction; null control, not a gap's
    |     ok   ... a boost cancelled inside one cycle, or run for 18 minutes, keeps the learners frozen for the longest sample at the interval, forecast and once ended alike; null control, a two-hour one's tail is longer and the same at every interval
    |     ok   ... and the hybrid source's settlement replays that cycle too; null control, not a gap
    |     ok   ... a span of no length replays nothing; null control, a minute does
    | Update gap of 151 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 113 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 91 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 91 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 115 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    |     ok   ... a restart inside one long cycle is no outage: at 120 min a save up to 150 min old opens no recovery window; null controls, past 1.25 intervals, past 90 min at 72 min and under, and after four hours it does, and with recovery off none does
    |     ok   ... a defrost window of an experiment's half-hour cycle, and the configured one that closes at its start, teach the derate; null control, a stub, a short window outside an experiment and one three intervals long do not
    |     ok   #4666: a drift fit whose error is not finite widens nothing; null control, a fit that explains the night does
    |     ok   the ECL110 state subscription asks for the configured quality of service
    |     ok   D7-s2-01: a night whose heat was not metered is adopted at a weight of at most 0.5; null control, a metered one at 1.0, and a wide interval's own lower weight stands either way
    |     ok   ... a fit is metered where every heating sample was, the relax's zero needing no meter; one estimated sample leaves it unmetered, a faint one too
    |     ok   D3-s1-03: the told half-width of the #4564 night is 0.0266 unmetered and 0.0192 metered, within 5 %, which a COP prior or an outdoor prior halved or doubled leaves
    |     ok   #4666: a drift whose F is exactly the 95 % bar widens nothing; null control, a hair above it, the whole intercept difference
    | 
    | -- D6-s1-88, D6-s11-10: an experiment runs on its own interval, never longer than the configured one
    | Traceback (most recent call last):
    |   File "tests/features_model.py", line 10867, in <module>
    |     from profiles import HousePlant as _XiPlant  # noqa: E402
    |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | ImportError: cannot import name 'HousePlant' from 'profiles' (tests/profiles.py)

features script ends: "ALL 6488 FEATURE CHECKS PASSED" (rc=0).

NOT RUN: none. Each planned command ran; the only failed command is features_model (rc=1).
