"""D17-s1 c3b_rescue: do recorded hot-water rescues (booster switch-ons) outlive a restart?

METRIC (--summer is the finding's arm; the default 6 h arms overstate the loss, the --half-hour winter arm loses none): rescue events held by the coordinator before and after a restart, one booster switch-on per day
for 5 days, in a house with no power meter (the house the option's help says it is for).
KEY: coord._immersion_events after the stores are reloaded, and the planned DHW energy with
immersion_feedback_enabled on.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/c3b_rescue.py
NULL CONTROL: booster never on: 0 before, 0 after. PERTURBATION: --save (the learned store saved right after each
cycle): lost falls to 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from datetime import timedelta
from concurrent.futures import ProcessPoolExecutor

def arm(boost, save, feedback, days=5, per_day=4, wobble=False, outdoor=None):
    base = {"dhw_temp_entity": "sensor.dhw", "immersion_feedback_enabled": feedback}
    st0 = {"sensor.dhw": "42.0", "binary_sensor.sig": "off", **({"sensor.outdoor": outdoor} if outdoor else {})}
    res, e = asyncio.run(rig.save_option("entities_pump", "heat_pump_dhw_booster_entity", "binary_sensor.sig", rig.BASE_DATA, base))
    assert e.options.get("heat_pump_dhw_booster_entity"), res
    from homeassistant.helpers import storage; storage._reset_store_disk()
    h, c = rig.build_coord(e, st0); track = []
    if outdoor: c._weather_forecast = [{**w, "temperature": float(outdoor)} for w in c._weather_forecast]
    for i in range(days * per_day):
        t = rig.NOW + timedelta(hours=24 / per_day * i); rig.dt_util.freeze(t)
        c._prices = rig.prices(t)
        for k, v in {**rig.BASE_STATES, **st0, **({"sensor.indoor": str(round(21 + 0.4 * ((i % 7) - 3) / 3, 2)), "sensor.dhw": str(48 - (i % 12) * 0.5)} if wobble else {}), "binary_sensor.sig": "on" if boost and i % per_day in range(1, 1 + max(1, per_day // 24)) else "off"}.items():
            h.states.set(k, rig.as_state(k, v, t))
        d = rig.run_cycles(c, 1)
        if save: asyncio.run(c._learned.async_save())
        track.append((len(c._immersion_events), storage.SAVE_COUNTS.get("heatpump_optimizer_d17s1_thermal_learning", 0)))
    before, m0 = list(c._immersion_events), c._immersion_dhw_margin(t)
    h2, c2 = rig.build_coord(e, st0, now=t)
    m1 = c2._immersion_dhw_margin(t)
    d2 = rig.run_cycles(c2, 1)
    return len(before), len(c2._immersion_events), (m0, m1), track[-1], round(sum(d["horizon"]["dhw_power"]), 2), round(sum(d2["horizon"]["dhw_power"]), 2), round(max(x for x in d["horizon"]["dhw_temp"] if x), 2), round(max(x for x in d2["horizon"]["dhw_temp"] if x), 2)

ARMS = {"daily_fb": (True, False, True), "daily_nofb": (True, False, False), "never_fb": (False, False, True), "daily_fb_saved": (True, True, True)}
if "--summer" in sys.argv:  # the shipped cadence at 18 C outside: the heat-loss learner has no sample to save on
    ARMS = {"summer_fb": (True, False, True, 3, 48, True, "18"), "summer_fb_saved": (True, True, True, 3, 48, True, "18"), "mild12_fb": (True, False, True, 3, 48, True, "12")}
if "--half-hour" in sys.argv:  # the shipped 30-min cadence with moving rooms and tank, so the other learners sample too
    ARMS = {"halfhour_fb": (True, False, True, 3, 48, True), "halfhour_never": (False, False, True, 3, 48, True)}
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: rs = list(ex.map(arm, *zip(*ARMS.values())))
    for n, r in zip(ARMS, rs):
        print(n, r); print(f"RESULT rescues_before_{n}={r[0]} count"); print(f"RESULT ready_margin_after_restart_{n}={r[2][1]} C (before {r[2][0]})"); print(f"RESULT rescues_lost_{n}={r[0]-r[1]} count")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
