"""An independent plant (no ThermalModel): one-minute steps, its own store, valve, emitters and rooms, with
parameters moved off the planner's by up to 15 %. Runs each saved plan under each pump rule.
python3 plant.py <dir of plans>, from the repository root. One planned day each; no re-planning."""
import sys, glob, os
folder, shard = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None; sys.argv = ["pump.py"]
exec(open(__file__.replace("plant.py", "pump.py")).read().replace("main(*sys.argv[1:4])", ""))
from heatpump_optimizer.pump_schedule import space_pump_should_run
MIN, SET, PRICE_END = 20.0, 23.0, None

def day(two, tank, room, litres, shift, ua, valve, power, wanted, rule, floor_share, seed):
    r = np.random.default_rng(seed); j = lambda x: x * (1 + r.uniform(-0.15, 0.15))
    pr = prices("winter_typical", datetime(2026, 3, 10)); out = weather("winter_cold", datetime(2026, 3, 10))[0] + shift
    c_tank, loss = litres * 1.163e-3, 0.004
    n = 2 if two else 1                       # rooms: air node; the last one on a slab
    c_air = [j(4.0 / n)] * n; ua_out = [j(0.16 / n)] * n; c_slab, k_slab = j(6.0), j(0.6)
    ua_rad, ua_flr = j(ua * (1 - floor_share)), j(ua * floor_share)
    T, S, B = [room] * n, room + 1.0, float(tank); dt = 1 / 60
    on, age, under, peak, kwh, starts, stopped, off_target = True, 99, 0.0, 0.0, 0.0, 0, 0.0, 0.0; peak = max(T)
    for k in range(N * 15):
        i = min(k // 15, N - 1); q = float(power[i]); heat = power > 0.05
        model_draw = ua * max(0.0, B - 23.0)  # what the model says the circuits take
        rail, _ = space_pump_should_run(plan_heat_now=bool(heat[i]), plan_heat_next=bool(heat[min(i + 1, N - 1)]), curve_driven=False,
                                        zone_temps=T, floor_temp=MIN, outdoor_temp=float(out[i]))
        want = {"always": True, "today": rail, "rail+draw": rail or model_draw > 0.05,
                "planned": bool(wanted[i]) or min(T) < MIN + 0.3,
                "guarded": (bool(wanted[i]) and max(T) < SET - 0.2) or min(T) < MIN + 0.3}[rule]
        age += 1
        if want != on and (age >= 30 or want): starts += int(want); on, age = want, 0
        ask = max(T) + 12 * (SET - max(T)) + 2.0          # room-controlled valve
        flow = {"3way": min(B, ask), "4way": B - 4.0}[valve] if on else -99.0
        q_rad, q_flr = ua_rad * max(0, flow - T[0]), ua_flr * max(0, flow - S)
        cop = 3.4 + 0.05 * out[i] - 0.03 * (B - 40)
        B += (q * cop - q_rad - q_flr - loss * (B - 18)) * dt / c_tank
        q_s = k_slab * (S - T[-1]); S += (q_flr - q_s) * dt / c_slab
        for z in range(n):
            gain = (q_rad if z == 0 else 0) + (q_s if z == n - 1 else 0) + 0.3 / n + (0.25 * (T[1 - z] - T[z]) if n == 2 else 0)
            T[z] += (gain - ua_out[z] * (T[z] - out[i])) * dt / c_air[z]
        under += dt * (min(T) < MIN - 0.1); peak = max(peak, max(T)); kwh += q * dt * float(pr[i]); stopped += dt * (not on); off_target += dt * float(np.mean([abs(t - 21.0) for t in T]))
    held = c_tank * (B - 23) + c_slab * (S - 21) + sum(c * (t - 21) for c, t in zip(c_air, T))   # end heat, all stores
    return under, max(0.0, peak - SET), kwh - held / 3.2 * float(np.mean(pr)), kwh - held / 4.0 * float(np.percentile(pr, 25)), starts, stopped, off_target

def mean(name, valve, floor_share, rule, level):
    two, tank, room, _, litres, shift, ua = CASES[name]
    plan = np.load(f"{folder}/{name}.{level}.npz")
    return np.mean([day(two, tank, room, litres, shift, ua, valve, plan["power"], plan["mask"], rule, floor_share, s) for s in range(4)], axis=0)

LEVELS = ("on", "21.5", "22.5")
def best(name, margin=0.10):
    """Today's rule, known to the plan, unless another mask scores better by the margin."""
    s = {l: float(np.load(f"{folder}/{name}.{l}.npz")["score"]) for l in ("today",) + LEVELS}
    other = min(LEVELS, key=s.get)
    return other if s[other] < s["today"] * (1 - margin) else "today"
print("plant valve, planner belief (open: 4-way, shut: 3-way), zones, start, floor share | under-minimum h, overshoot over 23 C, cost (end heat at mean price, COP 3.2), cost (at the cheap quarter, COP 4), pump starts, h stopped, Kh off target")
for name in [c for i, c in enumerate(CASES) if shard is None or i % 4 == shard]:
    for valve in ("3way", "4way"):
        for fs in (0.0, 1.0) if not CASES[name][0] else (0.7,):
            pick = best(name)
            rows = [("driven", mean(name, valve, fs, "always", "on")), ("today", mean(name, valve, fs, "today", "on")),
                    ("draw", mean(name, valve, fs, "rail+draw", "on")), ("after", mean(name, valve, fs, "guarded", pick))]
            print(f"{valve} {name:12s} {fs:.1f} pick {pick:5s} | " + " | ".join(
                f"{lab} " + " ".join(f"{x:5.2f}" for x in v) for lab, v in rows), flush=True)
