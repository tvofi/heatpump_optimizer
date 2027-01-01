"""D7.M2 -- the two-exponential reading of each preset's step response: its UA bias beside identify_slab's.

METRIC: dQ / fitted amplitude of a free two-exponential step response, over the house's true UA, - 1.
COMMAND (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_two_exponential.py [--ua 1.4]
EXPECT: long window |bias| < 1 %; the experiment's own 2 h step cannot place it (reported). BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
HOOKS: thermal_model:ThermalModel.simulate_step. PERTURBATION: --ua X scales the true house's loss: the fitted UA follows it.
"""
import sys, os, time
sys.argv, ARG = [sys.argv[0]], sys.argv[1:]
sys.path.insert(0, os.path.dirname(__file__))
from m2_sysid_presets import *


def two_exp(t, y):
    """Best A(1-e^-t/a)+B(1-e^-t/b) by a log grid over (a, b), linear in (A, B); returns A + B."""
    taus = np.geomspace(0.05, 400.0, 70); E = 1 - np.exp(-t[:, None] / taus[None, :]); best = (np.inf, 0.0)
    G = E.T @ E; r = E.T @ y; yy = y @ y
    for i in range(len(taus)):
        for j in range(i + 1, len(taus)):
            det = G[i, i] * G[j, j] - G[i, j] ** 2
            if det <= 1e-14 * G[i, i] * G[j, j]: continue
            a = (r[i] * G[j, j] - r[j] * G[i, j]) / det; b = (r[j] * G[i, i] - r[i] * G[i, j]) / det
            sse = yy - a * r[i] - b * r[j]
            if sse < best[0]: best = (sse, a + b)
    return best[1]


def main():
    ua = float(ARG[ARG.index("--ua") + 1]) if "--ua" in ARG else 1.0
    t0, c0 = time.process_time(), time.thread_time(); long, short, seen = [], [], set()
    for k, pr in presets():
        p = params_of(pr); p = replace(p, house_heat_loss_scale=p.house_heat_loss_scale * ua); m = ThermalModel(p); uat = S.HousePlant.of_params(params_of(pr)).ua * ua
        st, q0 = S._held_equilibrium(m, ROOM, OUT); house, st = opened_house(p, st); base = st.upper_floor_temperature if p.two_zone_enabled else st.room_temperature
        cap = S.HousePlant.of_params(p); hours = min(6 * ((cap.capacity or 0) + (cap.slab_mass or 0)) / uat, 1500.0); dt = max(0.25, hours / 1200); y = []
        for _ in range(int(hours / dt)):
            st = m.simulate_step(st, 0.0, OUT, dt_hours=dt, external_heat_kw=q0 + 1.0, house=house); y.append((st.upper_floor_temperature if p.two_zone_enabled else st.room_temperature) - base)
        y = np.array(y); t = np.arange(1, len(y) + 1) * dt; truth = y[-1]
        # On two zones the sensor zone's own gain is not 1/UA: the bias is what reading it so costs.
        long.append(1.0 / two_exp(t, y) / uat - 1); w = t <= 2.0
        short.append(1.0 / max(two_exp(t[w], y[w]), 1e-9) / uat - 1); seen.add(k)
        if "-v" in ARG: print(k, round(long[-1], 4), round(short[-1], 4), flush=True)
    keys = [k for k, _ in presets()]
    for lab, sel in (("one_zone", lambda k: "/1z/" in k), ("two_zone", lambda k: "/2z/" in k)):
        for nm, v in (("long", long), ("two_hour", short)):
            b = np.array([x for k, x in zip(keys, v) if sel(k)]) * 100
            print(f"RESULT {lab}_{nm}_presets={len(b)} count"); print(f"RESULT {lab}_{nm}_bias_median={np.median(b):.2f} %"); print(f"RESULT {lab}_{nm}_bias_max_abs={np.abs(b).max():.4g} %")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "?"))


if __name__ == "__main__":
    main()
