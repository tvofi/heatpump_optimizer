"""One solve of a winter day, without and with a held level, under caps on the pump's power; and what the loop holds on a slow meter."""
import copy
import dataclasses
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import r13_power_loop as h  # noqa: E402
from heatpump_optimizer import draw_range, fuse_advisor, power_loop, solve_record  # noqa: E402
from heatpump_optimizer.inputs import SetpointGrid  # noqa: E402

h.UNIT[0] = "flow"


def solve(setup, held, cap, wx="winter_mild", price="winter_moderate", hours=(0, 24)):
    cfg, params = h.build(setup)
    t = cfg["target_temperature"]
    out, wind, rain, sun = (x[:96] for x in h.weather(wx, h.START))
    band = solve_record.solve_band(draw_range.DrawRange(), params, cfg, h.START.timestamp(), held)
    opt = h.HeatPumpOptimizer(h.ThermalModel(dataclasses.replace(copy.deepcopy(params), **solve_record.band_fields(band))),
                              dataclasses.replace(h.solve_config(cfg), **solve_record.level_fields(band)))
    st = h.ThermalState(room_temperature=t, slab_temperature=t + 1, outdoor_temperature=float(out[0]), upper_floor_temperature=t,
                        lower_floor_temperature=t, dhw_temperature=52.0, buffer_tank_temperature=35.0)
    inp = h.solve_inputs(initial_state=st, prices=h.prices(price, h.START)[:96], outdoor_temps=out, wind_speeds=wind,
                         precipitation=rain, solar_radiation=sun, start_time=h.START)
    a, b = hours
    if cap:
        hod = np.arange(96) // 4
        on = (hod >= a) & (hod < b) if a < b else (hod >= a) | (hod < b)
        inp = dataclasses.replace(inp, limits=dataclasses.replace(inp.limits, power_caps_extra=np.where(on, cap, 99.0)))
    r = opt.optimize(inputs=dataclasses.replace(inp, compressor_running=True))
    sp, dh = np.asarray(r.power_schedule[:96]), np.asarray(r.dhw_power_schedule[:96])
    room = np.asarray(r.room_temp_trajectory)
    return sp, dh, room, r, params


if "solve" in sys.argv:
    for setup, wx, price in (("floor", "winter_mild", "winter_moderate"), ("radiators", "winter_mild", "winter_moderate"),
                             ("radiators_dhw", "winter_mild", "winter_moderate")):
        for cap, hours in ((None, (0, 24)), (3.0, (0, 24)), (2.5, (0, 24)), (2.5, (22, 6))):
            ref = None
            for held in (None, 3.2):
                sp, dh, room, r, params = solve(setup, held, cap, wx, price, hours)
                ref = room if ref is None else ref
                verdict = ""
                if cap:
                    answer = {"power_cap_breach_c": r.predictive_info.get("power_cap_breach_c", 0.0)}
                    verdict = f" breach {answer['power_cap_breach_c']:.2f} K feasible {fuse_advisor.fuse_advice(answer, '2026-01', 16, 10, cap, 'x')['feasible']}"
                print(f"{setup} cap {cap} {hours} held {held}: space {sp.sum() / 4:.1f} kWh in {(sp > 0.05).sum() / 4:.1f} h, lowest run level "
                      f"{sp[sp > 0.05].min() if (sp > 0.05).any() else 0:.2f}; tank {dh.sum() / 4:.1f} kWh at "
                      f"{sorted(set(np.round(dh[dh > 0.05], 1)))[:4]}; room min {room.min():.2f} end {room[-1]:.2f}{verdict}", flush=True)

if "meter" in sys.argv:
    # a run whose draw falls from 5.5 to 2.2 kW in ten minutes, on a plan of 2.0; the meter says so at once, or reports every N minutes
    for every in (1, 5, 10, 15, 20, 30):
        for phase in sorted({0, every // 2}):
            state, told, last = power_loop.LoopState(), {}, None
            for m in range(60):
                true = max(2.2, 5.5 - 0.33 * m)
                if last is None or (m + phase) % every == 0:
                    last, at = true, m
                p = power_loop.LoopPass(
                    now=h.START + timedelta(minutes=m), base_c=45.0, start_c=40.0, water_c=float(round(35.0 + 0.05 * m)), plan_kw=2.0, low_kw=0.8, draw_kw=last,
                    clear_c=20.0, lowest_c=20.0, least_c=None, highs_c=(55.0,), grid=SetpointGrid("°C", 1.0, 15.0, 60.0), delivers=True,
                    hyst_k=None, meter_age=timedelta(minutes=m - at), written_c=None)
                power_loop.step(state, p)
                got = state.held_kw(p.now)
                if got is not None:
                    told[m] = (round(got, 2), round(true, 2))
            first = min(told) if told else None
            print(f"meter every {every} min, offset {phase}: first held at minute {first}: (held, true draw) {told.get(first)}; "
                  f"minutes held over 15 % above the true draw {sum(a > 1.15 * b for a, b in told.values())}")
