"""D7.M2 -- the sysid experiment on every building preset, driven end to end.

METRIC: fitted UA / the simulated house's true calm-air UA - 1, and whether
  sysid.adoption_decision admits that fit. KEY: the delivered SysIdResult and
  AdoptionDecision, never an input.
COMMAND (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py run --arms calm,wind5 --shard 0/3 --out FILE
  ... m2_sysid_presets.py summary FILE...
  ... m2_sysid_presets.py list        (the universe: one preset per line)
EXPECT: see REPORT.md. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU.
HOOKS: heatpump_optimizer.sysid:SystemIdentification.{arm,step,identify_slab}, sysid:adoption_decision;
  the house is thermal_model:ThermalModel.simulate_step at 1-min substeps.
PERTURBATION: --wind-blind gives the house wind_sensitivity=0 (the bias must vanish);
  --told-wind folds the night's wind factor into the fit's candidate (in memory).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, time, itertools, argparse, logging
sys.path[:0] = ["tests", "custom_components"]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import presets as P, sysid as S
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
from heatpump_optimizer.const import DEFAULT_OPTIMIZATION_INTERVAL, CONF_HEATED_AREA, CONF_UPPER_EMITTER, CONF_LOWER_EMITTER, CONF_TWO_ZONE_MODE
from heatpump_optimizer.emitters import opened_house
logging.disable(logging.CRITICAL)
OUT, ROOM = 0.0, 21.0
#: arm -> (true UA x, true slab mass x, true slab transfer x, wind m/s, rain mm/h)
ARMS = {"calm": (1, 1, 1, 0, 0), "ua07": (.7, 1, 1, 0, 0), "ua14": (1.4, 1, 1, 0, 0),
        "wind3": (1, 1, 1, 3, 0), "wind5": (1, 1, 1, 5, 0), "wind10": (1, 1, 1, 10, 0), "rain2": (1, 1, 1, 0, 2),
        "mass07": (1, .7, 1, 0, 0), "mass14": (1, 1.4, 1, 0, 0), "xfer07": (1, 1, .7, 0, 0), "xfer14": (1, 1, 1.4, 0, 0)}


def presets():
    for st, era, fo in itertools.product(P.STRUCTURES, P._ERA_LOSS_W_PER_M2K, P._FOUNDATION_ADJUST):
        for lo in P.EMITTERS:
            yield f"{st}/{era}/{fo}/1z/{lo}", P.BuildingPreset(structure=st, era=era, foundation=fo, lower_emitter=lo)
        for up, lo in itertools.product(P.EMITTERS, P.EMITTERS):
            yield f"{st}/{era}/{fo}/2z/{up}+{lo}", P.BuildingPreset(structure=st, era=era, foundation=fo, upper_emitter=up, lower_emitter=lo, two_zone=True)


def params_of(pr):
    p = ThermalParameters.from_config({CONF_HEATED_AREA: pr.heated_area_m2, CONF_UPPER_EMITTER: pr.upper_emitter,
        CONF_LOWER_EMITTER: pr.lower_emitter, CONF_TWO_ZONE_MODE: pr.two_zone, **P.derive(pr)})
    assert p.two_zone_enabled == pr.two_zone
    return p


def night(p, arm, wind_blind=False):
    ua, m, t, wind, rain = ARMS[arm]
    truth = replace(p, house_heat_loss_scale=p.house_heat_loss_scale * ua, slab_thermal_mass=p.slab_thermal_mass * m,
                    slab_heat_transfer=p.slab_heat_transfer * t, upper_slab_fit=(m, t))
    if wind_blind:
        truth = replace(truth, wind_sensitivity=0.0)
    model, told = ThermalModel(truth), ThermalModel(p)
    true_ua = S.HousePlant.of_params(truth).ua
    # The house was held against this night's weather before the experiment.
    factor = effective_factor(model, wind, rain)
    held_m = ThermalModel(replace(truth, house_heat_loss_scale=truth.house_heat_loss_scale * factor))
    state, hold = S._held_equilibrium(held_m, ROOM, OUT)
    house, state = opened_house(truth, state)
    ident = S.SystemIdentification(S.SysIdConfig())
    now = datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc)
    if not ident.arm(now, plant=p):
        return {"end": "not armed", "reason": str(ident.result.reason)}
    cop = float(told.compute_cop(OUT))
    hp = S.HousePlant.of_params(p)
    plan = hp.power_for_heat(max(cop, .1), max(hold, 0.0))
    cheap = np.linspace(0.5, 2.0, 96)
    for _ in range(60):
        dt_min = S.experiment_interval(DEFAULT_OPTIMIZATION_INTERVAL, ident.phase if ident.phase != S.PHASE_ARMED else S.PHASE_SETTLING)
        cmd = ident.step(now=now, room_temp=float(state.upper_floor_temperature if p.two_zone_enabled else state.room_temperature),
                         outdoor_temp=OUT, price=0.5, price_horizon=cheap, learner_samples=0,
                         max_power_kw=p.max_electrical_power, cop=cop, plan_power_kw=plan, house=hp)
        if not ident.active:
            break
        q = hp.delivered_heat(cop, plan if cmd is None else cmd)
        n = int(dt_min)
        for _i in range(n):
            state = model.simulate_step(state, 0.0, OUT, wind_speed=wind, precipitation=rain, dt_hours=1 / 60, external_heat_kw=q, house=house)
        now += timedelta(minutes=dt_min)
    r = ident.result
    if not r.completed:
        return {"end": "refused" if ident.phase == S.PHASE_DONE else ident.phase, "reason": str(r.reason)}
    d = S.adoption_decision(r, p)
    hw = S.slab_ua_adoption_halfwidth(r.ua_profile_halfwidth, r.ua_prior_halfwidth, r.ua_told_halfwidth, r.ua_noise_halfwidth)
    return {"end": "fit", "bias": r.heat_loss_kw_per_c / true_ua - 1, "hw": hw, "admit": d.admit, "weight": d.weight,
            "scale": d.scale, "true_scale": ua, "factor": factor, "slab_used": ident._slab_fit_used, "reason": d.reason}


def effective_factor(model, wind, rain):
    """The night's loss factor as the production model itself applies it."""
    if not (wind or rain):
        return 1.0
    p = model.params
    h = replace(p, wind_sensitivity=p.wind_sensitivity)
    m = ThermalModel(h)
    return float(m.effective_heat_loss_coefficient(1.0 / p.house_heat_loss_scale, wind, rain))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("cmd", choices=("run", "list", "summary")); a.add_argument("files", nargs="*")
    a.add_argument("--arms", default="calm"); a.add_argument("--shard", default="0/1"); a.add_argument("--out", default="")
    a.add_argument("--only", default=""); a.add_argument("--wind-blind", action="store_true"); a.add_argument("--told-wind", action="store_true")
    o = a.parse_args()
    if o.cmd == "list":
        for n, _ in presets():
            print(n)
        return
    if o.cmd == "summary":
        rows = list({(r["arm"], r["preset"]): r for f in o.files for r in map(json.loads, open(f))}.values())
        for arm in ARMS:
            R = [r for r in rows if r["arm"] == arm]
            if not R:
                continue
            fit = [r for r in R if r["end"] == "fit"]; ad = [r for r in fit if r["admit"]]
            b = np.array([r["bias"] for r in ad]) if ad else np.array([np.nan])
            out = sum(abs(np.log1p(r["bias"])) > r["hw"] for r in ad)
            print(f"RESULT {arm}_nights={len(R)} count"); print(f"RESULT {arm}_fitted={len(fit)} count"); print(f"RESULT {arm}_admitted={len(ad)} count")
            print(f"RESULT {arm}_admitted_bias_median={np.median(b)*100:.2f} %"); print(f"RESULT {arm}_admitted_bias_min={b.min()*100:.2f} %"); print(f"RESULT {arm}_admitted_bias_max={b.max()*100:.2f} %")
            print(f"RESULT {arm}_admitted_outside_own_interval={out} count")
            print(f"RESULT {arm}_admitted_over_10pct={sum(abs(r['bias'])>.10 for r in ad)} count")
            bl = np.array([r["weight"] * (r["scale"] - r["true_scale"]) for r in ad]) if ad else np.array([np.nan])
            print(f"RESULT {arm}_blended_scale_error_max={np.nanmax(np.abs(bl))*100:.2f} %"); print(f"RESULT {arm}_blended_scale_error_median={np.nanmedian(bl)*100:.2f} %")
            lo = sorted(b); print(f"RESULT {arm}_max_dropping_most_favourable={(lo[-2] if len(lo) > 1 else np.nan)*100:.2f} %")
            why = {}
            for r in R:
                if not r.get("admit"):
                    k = r["end"] + ": " + "".join(c for c in r["reason"] if not c.isdigit())[:90]; why[k] = why.get(k, 0) + 1
            print("   not admitted:", why)
        return
    if o.told_wind:
        real = S._candidate_model
        arm0 = o.arms.split(",")[0]
        def told(ua, *rest):
            tz = rest[-1]
            p = tz if tz is not None else ThermalParameters()
            f = effective_factor(ThermalModel(p), ARMS[arm0][3], ARMS[arm0][4])
            return real(ua * f, *rest)
        S._candidate_model = told
    i, n = map(int, o.shard.split("/"))
    done = set()
    if o.out and os.path.exists(o.out):
        done = {(r["arm"], r["preset"]) for r in map(json.loads, open(o.out))}
    f = open(o.out, "a") if o.out else sys.stdout
    t0, c0 = time.process_time(), time.thread_time()
    cells = [(arm, k, pr) for arm in o.arms.split(",") for k, pr in presets()]
    for j, (arm, k, pr) in enumerate(cells):
        if j % n != i or (arm, k) in done or (o.only and o.only not in k):
            continue
        t = time.time()
        r = {"arm": arm, "preset": k, **night(params_of(pr), arm, o.wind_blind), "s": 0}
        r["s"] = round(time.time() - t, 2)
        f.write(json.dumps(r) + "\n"); f.flush()
        if o.out:
            print(arm, k, r["end"], r.get("bias"), r.get("admit"), flush=True)
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "?"))


if __name__ == "__main__":
    main()
