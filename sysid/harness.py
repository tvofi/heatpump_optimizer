"""Take-out measurement of four sysid.py adoption terms.

Run from the repository root (PYTHONPATH=tests/hastub):
    python <this file> run <tree> <outdir> <shard> <nshards> <seeds> <cadences-min>
    python <this file> summarise <outdir> <nshards>
The builder is tests/features.py `_r9p5_derived_night` (8 derived single-zone presets).
"""
import csv
import logging
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import numpy as np

COLS = ["arm", "case", "preset", "house", "cadence", "seed", "metered", "refused_pre", "ran",
        "completed", "admitted", "weight", "ua_err", "e_before", "e_after", "halfwidth",
        "reason"]
NOISE = (0.002, 0.01)


def cases(nseeds):
    """(case, {perturbation}, seed, metered)."""
    out = [("clean", {}, 0, False)]
    for sd in NOISE:
        out += [(f"noise{sd}", {"noise": sd}, s, False) for s in range(nseeds)]
    out += [(f"drift{d:+g}", {"drift": d}, 0, False) for d in (-0.02, -0.005, 0.005, 0.02)]
    cops = [(f"cop{c:+d}%", {"cop": c / 100}) for c in (-20, -10, -5, 5, 10, 20)]
    out += [(n, p, 0, False) for n, p in cops]
    out += [(f"out{o:+g}K", {"out": o}, 0, False) for o in (-1.0, -0.3, 0.3, 1.0)]
    out += [("metered_" + n, p, 0, True) for n, p in [("clean", {}), *cops]]
    return out


def run(tree, outdir, shard, nshards, nseeds, cadences):
    for d in ("tests", "tests/hastub", "custom_components"):
        sys.path.insert(0, os.path.join(os.path.abspath(tree), d))
    logging.disable(logging.CRITICAL)
    from profiles import house as grad_house
    from heatpump_optimizer import presets, sysid
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

    originals = {
        "T1": ("_slab_drift_bias_halfwidth", sysid._slab_drift_bias_halfwidth, lambda *a: 0.0),
        "T2": ("COP_PRIOR_LOG_SD", sysid.COP_PRIOR_LOG_SD, 0.0),
        "T3": ("OUTDOOR_BIAS_PRIOR_SD_K", sysid.OUTDOOR_BIAS_PRIOR_SD_K, 0.0),
        "T4": ("UNMETERED_WEIGHT_CAP", sysid.UNMETERED_WEIGHT_CAP, 1.0),
    }
    # T4 is read only by adoption_decision, so the no_T4 arm re-decides the all_in fit.
    arms = {"all_in": (), "no_T1": ("T1",), "no_T2": ("T2",), "no_T3": ("T3",),
            "all_out": ("T1", "T2", "T3", "T4")}

    def patch(out):
        for key, (name, keep, gone) in originals.items():
            setattr(sysid, name, gone if key in out else keep)

    night = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)

    def one(struct, era, true_ua, cadence_min, p, seed, metered):
        cfg = grad_house(two_zone=False, dhw=False)
        derived = presets.derive(presets.BuildingPreset(
            structure=struct, era=era, heated_area_m2=120,
            lower_emitter=presets.EMITTER_FLOOR))
        derived.pop("heating_response_hours", None)
        cfg.update(derived)
        decl = ThermalParameters.from_config(cfg)
        decl.two_zone_enabled = False
        true = ThermalParameters.from_config(cfg)
        true.two_zone_enabled = False
        true.house_heat_loss_scale *= true_ua
        model = ThermalModel(true)
        ua_decl = float(decl.heat_loss_coefficient * decl.house_heat_loss_scale)
        ua = float(true.heat_loss_coefficient * true.house_heat_loss_scale)
        sid = sysid.SystemIdentification(sysid.SysIdConfig(
            min_days_between_runs=0.0, gains_prior_kw=float(decl.internal_gains)))
        res = {"ua_decl": ua_decl, "ua": ua, "decl": decl, "stepped": False, "sid": sid}
        if not sid.arm(night, plant=decl):
            res["refused_pre"] = str(sid.result.reason)
            return res
        hold = max(ua * 21.0 - float(decl.internal_gains), 0.0)
        st = ThermalState(
            room_temperature=21.0,
            slab_temperature=21.0 + hold / max(float(decl.slab_heat_transfer), 1e-9),
            outdoor_temperature=0.0)
        rng = np.random.default_rng(20260913 + seed)
        when, prev, el = night, None, 0.0
        for _ in range(int(8 * 60 / cadence_min)):
            hours = (when - night).total_seconds() / 3600.0
            reading = (st.room_temperature + p.get("drift", 0.0) * hours
                       + rng.normal(0.0, p.get("noise", 0.0)))
            if metered and prev is not None:
                sid.book_measured(el * 3.0, prev, when)
            override = sid.step(
                now=when, room_temp=reading, outdoor_temp=p.get("out", 0.0), price=0.1,
                price_horizon=np.full(48, 1.0), learner_samples=0, max_power_kw=3.5,
                cop=3.0 * (1.0 + p.get("cop", 0.0)), plan_power_kw=hold / 3.0,
                house=sysid.HousePlant(
                    ua=ua_decl, capacity=float(decl.room_thermal_mass),
                    gains=float(decl.internal_gains),
                    slab_mass=float(decl.slab_thermal_mass),
                    slab_transfer=float(decl.slab_heat_transfer)))
            res["stepped"] |= sid.phase in (sysid.PHASE_STEP, sysid.PHASE_RELAX)
            if not sid.active:
                break
            el = hold / 3.0 if override is None else float(override)
            for _ in range(int(cadence_min)):
                st = model.simulate_step(
                    st, electrical_power=0.0, outdoor_temp=0.0, dt_hours=1.0 / 60,
                    external_heat_kw=el * 3.0)
            prev = when
            when += timedelta(minutes=cadence_min)
        if sid.phase != sysid.PHASE_DONE:
            key = "refused_pre" if not res["stepped"] else "aborted"
            res[key] = str(sid.result.reason) if not sid.active else f"unfinished {sid.phase}"
        return res

    def row(arm, meta, res):
        sid, decl = res["sid"], res["decl"]
        dec = sysid.adoption_decision(sid.result, decl)
        completed = bool(sid.result.completed)
        fitted = sid.result.heat_loss_kw_per_c
        e_before = abs(res["ua_decl"] / res["ua"] - 1.0)
        e_after = e_before
        if dec.admit:
            blend = (1 - dec.weight) * res["ua_decl"] + dec.weight * fitted
            e_after = abs(blend / res["ua"] - 1.0)
        r = sid.result
        hw = sysid.slab_ua_adoption_halfwidth(
            r.ua_profile_halfwidth, r.ua_prior_halfwidth, r.ua_told_halfwidth,
            r.ua_noise_halfwidth) if completed else None
        return [arm, *meta, res.get("refused_pre", ""), int(sid.phase == sysid.PHASE_DONE),
                int(completed), int(dec.admit), f"{dec.weight:.6f}",
                f"{fitted / res['ua'] - 1:.6f}" if completed and fitted else "",
                f"{e_before:.6f}", f"{e_after:.6f}", "" if hw is None else f"{hw:.6f}",
                dec.reason]

    presets8 = [(s, e) for s in (
        presets.STRUCTURE_TIMBER_CRAWLSPACE, presets.STRUCTURE_TIMBER_SLAB,
        presets.STRUCTURE_CONCRETE_SLAB, presets.STRUCTURE_MASONRY)
        for e in (presets.ERA_PRE_1960, presets.ERA_1960_1980)]
    jobs = [(cad, s, e, h, c) for cad in cadences for s, e in presets8
            for h in (1.0, 1.3) for c in cases(nseeds)]
    with open(os.path.join(outdir, f"part{shard}.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        for cad, struct, era, house, (case, pert, seed, metered) in jobs[shard::nshards]:
            meta = [case, f"{struct}|{era}", f"x{house}", cad, seed, int(metered)]
            for arm, out in arms.items():
                patch(out)
                res = one(struct, era, house, cad, pert, seed, metered)
                w.writerow(row(arm, meta, res))
                if arm == "all_in":
                    patch(("T4",))
                    w.writerow(row("no_T4", meta, res))
            fh.flush()


def summarise(outdir, nshards):
    rows = []
    for i in range(nshards):
        with open(os.path.join(outdir, f"part{i}.tsv")) as fh:
            rows += [dict(zip(COLS, r)) for r in csv.reader(fh, delimiter="\t")]
    rows.sort(key=lambda r: tuple(r[c] for c in ("cadence", "arm", "case", "preset", "house", "seed")))
    with open(os.path.join(outdir, "results.tsv"), "w") as fh:
        fh.write("\t".join(COLS) + "\n")
        fh.writelines("\t".join(r[c] for c in COLS) + "\n" for r in rows)
    order = [c[0] for c in cases(1)]
    arms = ["all_in", "no_T1", "no_T2", "no_T3", "no_T4", "all_out"]
    groups = defaultdict(list)
    for r in rows:
        groups[(r["cadence"], r["arm"], r["case"], r["house"])].append(r)
        groups[(r["cadence"], r["arm"], r["case"], "both")].append(r)

    def stats(g):
        adm = [abs(float(r["ua_err"])) for r in g if r["admitted"] == "1"]
        return [len(g), sum(bool(r["refused_pre"]) for r in g), sum(int(r["ran"]) for r in g),
                sum(int(r["completed"]) for r in g), len(adm), sum(e > 0.10 for e in adm),
                f"{max(adm) * 100:.1f}" if adm else "-",
                f"{np.mean(adm) * 100:.1f}" if adm else "-",
                f"{np.mean([float(r['e_after']) for r in g]) * 100:.2f}",
                f"{np.mean([float(r['e_before']) for r in g]) * 100:.2f}"]

    head = ["cadence", "arm", "case", "house", "n", "refused_pre", "ran", "completed",
            "admitted", "adm_over10", "worst_pct", "mean_pct", "e_after_pct", "e_before_pct"]
    with open(os.path.join(outdir, "summary.tsv"), "w") as fh:
        fh.write("\t".join(head) + "\n")
        for cad in sorted({r["cadence"] for r in rows}, key=int, reverse=True):
            for arm in arms:
                for case in order:
                    for house in ("x1.0", "x1.3", "both"):
                        g = groups[(cad, arm, case, house)]
                        fh.write("\t".join(map(str, [cad, arm, case, house, *stats(g)])) + "\n")
    # across-seed spread of the noise cases (the null)
    with open(os.path.join(outdir, "seed_spread.tsv"), "w") as fh:
        fh.write("cadence\tarm\tcase\thouse\tadmitted_per_seed\tmean_e_after_pct_per_seed\n")
        for cad in sorted({r["cadence"] for r in rows}, key=int, reverse=True):
            for arm in arms:
                for sd in NOISE:
                    for house in ("x1.0", "x1.3"):
                        g = groups[(cad, arm, f"noise{sd}", house)]
                        seeds = sorted({r["seed"] for r in g}, key=int)
                        per = [[r for r in g if r["seed"] == s] for s in seeds]
                        fh.write("\t".join([cad, arm, f"noise{sd}", house,
                            ",".join(str(sum(r["admitted"] == "1" for r in p)) for p in per),
                            ",".join(f"{np.mean([float(r['e_after']) for r in p]) * 100:.2f}" for p in per),
                        ]) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        tree, outdir = sys.argv[2], sys.argv[3]
        run(tree, outdir, int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]),
            [int(c) for c in sys.argv[7].split(",")])
    else:
        summarise(sys.argv[2], int(sys.argv[3]))
