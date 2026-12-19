"""D7 step M2 -- sysid plant: UA bias per preset, production fit vs first-order vs two-exponential,
and whether the production adoption gate admits each biased fit.

Metric (one line): ua_bias_pct = 100*(fitted UA / true plant UA - 1) for one noise-free nightly
experiment driven through production sysid:SystemIdentification.step on a ThermalModel.simulate_step
plant; admit = sysid:adoption_decision(result, declared params).admit. Key: the UA the production
fit returns in SysIdResult.heat_loss_kw_per_c (what adoption_decision scales), never an input.

Arms per preset (tests/stress.py BUILDINGS: light_new, heavy_old, typical_slab, via presets.derive):
  prod   -- the production path (_finish -> identify_slab, slab pair trusted from the declaration)
  first  -- SystemIdentification.identify() on the same samples (the first-order regression)
  twoexp -- the two-state rollout (production _simulate_slab_path) with the slab pair FREE
            (5 params: log UA, log C_r, G, log C_s, log k_s) -- the two-exponential fit.
Plant grid: the true house's slab pair is the declaration's times (cs_mult, ks_mult), in
  {1 (null control), 0.5, 2} x {1, 0.5, 2} -- presets set starting values only (presets.py docstring),
  so the house differing from the declared slab is the ordinary case.

Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M2/m2_plant.py
Options: --cells null  (only the plant==declaration arm) ; --cells onset (slab x1.25/x1.5) ; --truth-substeps N ; --noise SIGMA (room reading noise, degC, seed 0)
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (deterministic, noise-free; counts exact, pct +-0.05):
  full grid:   prod_admitted_over_10pct=3 (heavy_old cs2/ks2 +12.67, typical_slab cs2/ks1 +13.62, cs2/ks0.5 +13.93),
               prod_admitted_bias_outside_own_interval=5, loo_drop_worst_over_10pct=2, armed_then_refused=7,
               presets_with_zero_predictor_hold=3 of 3; first-order arm refused ("implausible signs") in every cell.
  --cells onset: prod_admitted_over_10pct=2 (typical_slab cs1.5/ks1 +12.32, cs1.5/ks1.5 +18.90).
  --cells null --truth-substeps 3 (truth == the fit's own rollout): bias 0.00 on heavy_old and typical_slab,
               prod_admitted_over_10pct=0; armed_then_refused=1 (typical_slab: predicted 7.9 pct, gate 11.4 pct).
Perturbations (one-line production edits, revert after):
  P1 sysid.py:616 SLAB_PAIR_PRIOR_LOG_SD = 0.1 -> 0.3: full grid over_10pct 3 -> 1, outside_own_interval 5 -> 3;
     onset over_10pct 2 -> 0.
  P2 sysid.py:1248 `else 0.0` -> `else max(ua0 * (baseline - outdoor) - g, 0.0)`: null/substeps-3 armed_then_refused
     1 -> 0 (typical_slab predicted 7.9 -> 14 pct, refused before the step); full grid armed_then_refused 7 -> 3.
Keys: over_10pct counts SysIdResult.heat_loss_kw_per_c vs the truth plant's UA where adoption_decision admits;
  armed_then_refused counts nights whose recorded _declared_night_halfwidth <= the bar yet adoption_decision refuses.
Machine: linux container, python3, numpy/scipy as installed.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import argparse
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import harness  # noqa: F401,E402  (path + HA stubs)
import numpy as np  # noqa: E402

from heatpump_optimizer import presets  # noqa: E402
from heatpump_optimizer import sysid as S  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from profiles import house as _house  # noqa: E402
from stress import BUILDINGS  # noqa: E402

UTC = timezone.utc
a_twoexp_iter = 60
TRUTH_SUBSTEPS = 1
NOW = datetime(2026, 1, 15, 23, 0, tzinfo=UTC)


def declared(name):
    cfg = _house(two_zone=False, dhw=False)
    d = presets.derive(BUILDINGS[name])
    d.pop("heating_response_hours", None)
    cfg.update(d)
    p = ThermalParameters.from_config(cfg)
    p.two_zone_enabled = False
    return p


_PREDICTED = []
_orig_declared = S._declared_night_halfwidth


def _recording_declared(*args, **kw):
    hw = _orig_declared(*args, **kw)
    _PREDICTED.append(hw)
    return hw


S._declared_night_halfwidth = _recording_declared  # observe the arm-time predictor; value unchanged


def run(name, cs_mult, ks_mult, noise, rng):
    _PREDICTED.clear()
    decl = declared(name)
    truth = declared(name)
    truth.slab_thermal_mass *= cs_mult
    truth.slab_heat_transfer *= ks_mult
    model = ThermalModel(truth)
    ua_true = float(truth.heat_loss_coefficient * truth.house_heat_loss_scale)
    gains = float(truth.internal_gains)
    sid = S.SystemIdentification(S.SysIdConfig(min_days_between_runs=0.0))
    assert sid.arm(NOW, plant=decl), sid.result.reason
    outdoor = 2.0
    ks = float(truth.slab_heat_transfer)
    q_hold = max(ua_true * (20.0 - outdoor) - gains, 0.0)
    cop = max(model.compute_cop(outdoor), 0.1)
    state = ThermalState(room_temperature=20.0, slab_temperature=20.0 + q_hold / ks,
                         outdoor_temperature=outdoor)
    # settle the truth plant on hold power for 24 h so the night starts at its own equilibrium
    for _ in range(96):
        state = model.simulate_step(state, electrical_power=q_hold / cop, outdoor_temp=outdoor, dt_hours=0.25)
    prices = np.full(48, 0.40)
    prices[0] = 0.01
    when = NOW
    house = S.HousePlant.of_params(decl)
    for _ in range(96):
        reading = state.room_temperature + (rng.normal(0.0, noise) if noise else 0.0)
        override = sid.step(now=when, room_temp=reading, outdoor_temp=outdoor, price=0.40,
                            price_horizon=prices, learner_samples=0,
                            max_power_kw=float(decl.max_electrical_power), cop=cop,
                            plan_power_kw=(0.0 if sid.phase in ("step", "relax") else q_hold / cop),
                            house=house)
        if sid.phase in ("done", "aborted", "idle"):
            break
        power = q_hold / cop if override is None else max(float(override), 0.0)
        for _k in range(TRUTH_SUBSTEPS):
            state = model.simulate_step(state, electrical_power=power, outdoor_temp=outdoor,
                                        dt_hours=0.25 / TRUTH_SUBSTEPS)
        when += timedelta(minutes=15)
    prod = sid.result
    if sid.phase != "done":
        return {"ua_true": ua_true, "phase": sid.phase, "refused": prod.reason}
    first = sid.identify()
    out = {"ua_true": ua_true, "phase": sid.phase}
    for arm, res in (("prod", prod), ("first", first)):
        dec = S.adoption_decision(res, decl)
        ua = res.heat_loss_kw_per_c
        hw = S.slab_ua_adoption_halfwidth(res.ua_profile_halfwidth, res.ua_prior_halfwidth,
                                          res.ua_told_halfwidth, res.ua_noise_halfwidth)
        terms = tuple(100 * np.expm1(v) if v is not None else float("nan") for v in (
            res.ua_profile_halfwidth, res.ua_prior_halfwidth, res.ua_told_halfwidth, res.ua_noise_halfwidth))
        out[arm] = dict(completed=res.completed, reason=res.reason, terms=terms,
                        predicted=(100 * np.expm1(_PREDICTED[-1]) if _PREDICTED else float("nan")),
                        bias=(100 * (ua / ua_true - 1) if ua else float("nan")),
                        hw_pct=(100 * np.expm1(hw) if hw is not None else float("nan")),
                        admit=dec.admit, why=dec.reason, weight=dec.weight)
    # two-exponential: the production rollout with the slab pair FREE (scales m, t on the declared
    # pair), the production ridge and the production LM solver -- five parameters instead of three.
    series = S._slab_series(sid._usable_samples())
    told = S._told_path_error(series, (float(decl.slab_thermal_mass), float(decl.slab_heat_transfer)), None)
    prior_g = sid.config.gains_prior_kw

    def resid5(x):
        r = S._ridged(told(float(np.exp(x[3])), float(np.exp(x[4]))), prior_g, S.SLAB_INTERCEPT_PRIOR_SD_KW)
        return r(x[:3])

    ua0, cr0 = sid._slab_prior
    best_x, best_c = None, float("inf")
    for m in (1 / 3, 1.0, 3.0):
        x0 = np.array([np.log(ua0), np.log(cr0 * m), prior_g, 0.0, 0.0])
        x, c = S._lm_solve(resid5, x0, max_iter=a_twoexp_iter)
        if np.all(np.isfinite(x)) and c < best_c:
            best_x, best_c = x, c
    out["twoexp"] = dict(
        bias=100 * (np.exp(best_x[0]) / ua_true - 1) if best_x is not None else float("nan"),
        cs_ratio=float(np.exp(best_x[3]) / cs_mult) if best_x is not None else float("nan"),
        ks_ratio=float(np.exp(best_x[4]) / ks_mult) if best_x is not None else float("nan"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default="grid")
    ap.add_argument("--noise", type=float, default=0.0)
    ap.add_argument("--no-prefit-gate", action="store_true",
                    help="harness instrument: stub SystemIdentification._unadoptable to None so a night the "
                         "arm-time predictor refuses still runs, to read the fit it would have produced")
    ap.add_argument("--truth-substeps", type=int, default=1,
                    help="integrate the truth plant in N equal sub-steps per 15-min sample")
    a = ap.parse_args()
    global TRUTH_SUBSTEPS
    TRUTH_SUBSTEPS = a.truth_substeps
    if a.no_prefit_gate:
        S.SystemIdentification._unadoptable = lambda self, *args, **kw: None
    t0p, t0t = time.process_time(), time.thread_time()
    grid = [(1.0, 1.0)] if a.cells == "null" else [(1.25, 1.0), (1.5, 1.0), (1.25, 1.25), (1.5, 1.5)] if a.cells == "onset" else [
        (1.0, 1.0), (0.5, 1.0), (2.0, 1.0), (1.0, 0.5), (1.0, 2.0), (0.5, 0.5), (2.0, 2.0), (0.5, 2.0), (2.0, 0.5)]
    admitted_over_bar = 0
    worst = 0.0
    admitted = []
    armed_then_refused = []
    zero_hold = 0
    for name in BUILDINGS:
        # The arm-time predictor's settle power (sysid._declared_night_halfwidth's hold), read through
        # the same production calls it makes, against the declared plant's steady-state hold.
        d = declared(name)
        ua0, cr0 = float(d.heat_loss_coefficient * d.house_heat_loss_scale), float(d.room_thermal_mass)
        g = S.SysIdConfig().gains_prior_kw
        mdl = S._candidate_model(ua0, cr0, g, float(d.slab_thermal_mass), float(d.slab_heat_transfer), None)
        held = S._held_state(mdl, 20.0, 2.0)
        r0, r1 = (S._valve_drive(mdl, held, q, 2.0, S.SYSID_ROLLOUT_STEP_HOURS).upper_floor_temperature
                  for q in (0.0, 1.0))
        hold = (20.0 - r0) / (r1 - r0) if abs(r1 - r0) > 1e-12 else 0.0
        zero_hold += hold == 0.0
        print(f"RESULT {name}_predictor_hold_kw={hold:.3f} kW steady_state_hold={max(ua0 * 18.0 - g, 0.0):.3f} kW "
              f"r1_minus_r0={r1 - r0:.3e} C")
        for cs, ks in grid:
            t1 = time.process_time()
            o = run(name, cs, ks, a.noise, np.random.default_rng(0))
            print(f"# cell cpu {time.process_time() - t1:.1f} s", flush=True)
            tag = f"{name}_cs{cs:g}_ks{ks:g}"
            if "refused" in o:
                print(f"# {tag}: phase={o['phase']} refused before the fit: {o['refused']}")
                print(f"RESULT {tag}_prod_refused_prefit=1 admit=0")
                continue
            p, f, t = o["prod"], o["first"], o["twoexp"]
            print(f"# {tag}: phase={o['phase']} prod[{p['reason']}|{p['why']}] first[{f['reason']}|{f['why']}]")
            print(f"RESULT {tag}_prod_bias={p['bias']:.2f} pct admit={int(p['admit'])} hw={p['hw_pct']:.1f} pct weight={p['weight']:.3f}")
            print(f"RESULT {tag}_prod_predicted_hw={p['predicted']:.1f} pct gate_terms(profile,prior,told,noise)="
                  + ",".join(f"{v:.2f}" for v in p["terms"]) + " pct")
            if p["predicted"] <= 10.0 and not p["admit"]:
                armed_then_refused.append(tag)
            print(f"RESULT {tag}_first_bias={f['bias']:.2f} pct admit={int(f['admit'])} hw={f['hw_pct']:.1f} pct")
            print(f"RESULT {tag}_twoexp_bias={t['bias']:.2f} pct cs_fit/true={t['cs_ratio']:.2f} ks_fit/true={t['ks_ratio']:.2f}")
            if p["admit"] and abs(p["bias"]) > 10.0:
                admitted_over_bar += 1
            if p["admit"]:
                worst = max(worst, abs(p["bias"]))
                admitted.append((abs(p["bias"]), tag, abs(p["bias"]) - p["hw_pct"]))
    print(f"RESULT presets_with_zero_predictor_hold={zero_hold} of {len(BUILDINGS)}")
    print(f"RESULT armed_then_refused={len(armed_then_refused)} cells ({' '.join(armed_then_refused)})")
    print(f"RESULT prod_admitted_over_10pct={admitted_over_bar} cells")
    print(f"RESULT prod_worst_admitted_abs_bias={worst:.2f} pct")
    outside = sum(1 for _b, _t, excess in admitted if excess > 0)
    print(f"RESULT prod_admitted_bias_outside_own_interval={outside} cells (|bias| > the gate's own half-width)")
    if admitted:
        admitted.sort()
        loo = admitted[:-1]
        print(f"RESULT prod_admitted_cells={len(admitted)} range_abs_bias={admitted[0][0]:.2f}..{admitted[-1][0]:.2f} pct")
        print(f"RESULT loo_drop_worst_over_10pct={sum(1 for b, _t, _e in loo if b > 10.0)} cells "
              f"worst_after_drop={loo[-1][0] if loo else 0.0:.2f} pct")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={pc / tc if tc > 0 else float('nan'):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
    except Exception:  # noqa: BLE001
        sw = "nan"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
