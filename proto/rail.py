"""Today's rail against the plan it follows: the heat the plan gives the rooms in slots
where space_pump_should_run stops the water. Reads the power schedules pump.py saved.
python3 rail.py <dir>, from the repository root."""
import sys
sys.argv, folder = ["pump.py"], sys.argv[1]
src = open(__file__.replace("rail.py", "pump.py")).read().replace("main(*sys.argv[1:4])", "")
exec(src)
from heatpump_optimizer.pump_schedule import space_pump_should_run, zone_temps
for name in CASES:
    two, tank, room, closes, litres, shift, ua = CASES[name]
    opt, p = build(two, litres, ua); m = opt.model
    wx = list(weather("winter_cold", datetime(2026, 3, 10))); wx[0] = wx[0] + shift
    power, on_t = np.load(f"{folder}/{name}.npy"), p.comfort_ceiling if closes else OPEN
    def walk(follow):
        s = ThermalState(room_temperature=room, slab_temperature=room + 1, outdoor_temperature=float(wx[0][0]),
                         upper_floor_temperature=room, lower_floor_temperature=room, buffer_tank_temperature=float(tank))
        off, lost, temps, tanks = 0, 0.0, [], []
        for i in range(N):
            heat = power > 0.05
            on, _ = space_pump_should_run(plan_heat_now=bool(heat[i]), plan_heat_next=bool(heat[min(i + 1, N - 1)]), curve_driven=False,
                                          zone_temps=zone_temps(s, two), floor_temp=20.0, outdoor_temp=float(wx[0][i]))
            m._step_emitter_kwh = 0.0
            kw = dict(wind_speed=wx[1][i], precipitation=wx[2][i], solar_radiation=wx[3][i], dt_hours=DT)
            before = s.buffer_tank_temperature
            nxt = m.simulate_step(s, power[i], wx[0][i], valve_target=on_t, **kw)
            still = m.simulate_step(s, power[i], wx[0][i], valve_target=OFF, **kw)
            if not on:
                off += 1; lost += (still.buffer_tank_temperature - nxt.buffer_tank_temperature) * litres * 1.163e-3
            s = still if follow and not on else nxt
            temps.append(min(zone_temps(s, two))); tanks.append(s.buffer_tank_temperature)
        return off * DT, lost, min(temps), tanks[-1]
    plan, real = walk(False), walk(True)
    print(f"{name:13s} rail stops {plan[0]:4.1f} h of the planned day, in which the plan draws {plan[1]:5.1f} kWh from the tank; "
          f"coldest zone planned {plan[2]:.2f} C, with the rail {real[2]:.2f} C; tank at the end {plan[3]:.1f} / {real[3]:.1f} C")
