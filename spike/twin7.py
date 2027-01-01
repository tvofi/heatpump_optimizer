"""What replaces D7/s2-twin/m3_learner_freeze.py for four of its rows: the delivered cycle asks its own freeze question here, none is written by hand.
NULL: the same house with the sensor read, or nobody away. COMMAND: PYTHONPATH=tests/hastub python3 twin7.py"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
from heatpump_optimizer.heat_curve import *  # noqa
from heatpump_optimizer import thermal_learning as T
C = M.C; seen = []
real = C.HeatPumpOptimizerCoordinator._settle_defrost
C.HeatPumpOptimizerCoordinator._settle_defrost = lambda self, *a, **k: (seen.append(1), real(self, *a, **k))[1]
for label, dead in (("read", False), ("dead", True)):
    r = M.Rig(); seen.clear(); put = r.put
    def p(t, put=put, r=r):
        put(t)
        if dead and r.i >= 4: r.co.hass.states.set("sensor.outdoor", M.FakeState("unavailable", last_updated=t))
    r.put = p
    for _ in range(4): r.cycle(); r.interval(r.hold())
    r.cycle(); r.interval(r.hold()); seen.clear()
    for _ in range(6): r.cycle(); r.interval(r.hold(), [("defrost", 10, 20)])
    print(f"TWIN7 outdoor {label}: defrost settlements in 6 cycles {len(seen)}")
two = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07}
for label, ent in (("read", "sensor.lower"), ("dead", "sensor.gone")):
    r = M.Rig(**two, lower_floor_temp_entity=ent, heating_curve_mode="ecl110", ecl110_displace_entity="number.d"); L = r.co._learned; hits = []
    for _ in range(3): r.cycle(); r.interval(r.hold())
    obs = type(L.curve_learner).observe; type(L.curve_learner).observe = lambda s, *a, **k: (hits.append(1), obs(s, *a, **k))[1]
    T.heat_curve.commanded, keep = (lambda *_: True), T.heat_curve.commanded
    try: L.track_comfort(r.t)
    finally: T.heat_curve.commanded = keep; type(L.curve_learner).observe = obs
    print(f"TWIN7 lower floor {label}: heat-curve samples {len(hits)}")
for label, away in (("home", False), ("leaving", True)):
    r = M.Rig()
    for _ in range(3): r.cycle(); r.interval(r.hold())
    for h in (1, 2, 3): r.co._dhw_accuracy.note_lead_prediction(r.t + timedelta(hours=h), 1.0, 50.0)
    if away: r.flags["away"] = "not_home"
    r.cycle(); print(f"TWIN7 {label}: hot-water promises from before still to be scored {len(r.co._dhw_accuracy.lead_pending)} of 3")
