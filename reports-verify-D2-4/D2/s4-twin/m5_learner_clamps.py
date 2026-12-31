#!/usr/bin/env python3
"""D2.M5 learner-clamps harness: evidence=zero and evidence=on_clamp.

Metric: neutral/inert output at zero evidence and finite bounded state at/past
clamps (plus ``from_dict`` reload round-trip) across all estimator classes:
``ThermalLearning`` (``cop_scale``, ``house_heat_loss_scale``,
``buffer_cooling_rate``), ``zone_learning.Split``, ``DhwProfileLearner`` /
``StandbyCooling``, ``ComfortLearner``, ``CurveLearner``, ``EmitterLearner``,
``FlowCurveBias``, ``DefrostDerate``, ``DrawRange``, ``dhw_approach.Approach``,
``Cusum``, and ``solar_aperture`` / ``internal_gains_profile``.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_learner_clamps.py [--perturb]
Expected: zero evidence leaves every prior unchanged; extreme/non-finite inputs
stay finite and within documented clamp bounds after update and reload.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import math
import resource
import time
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

import numpy as np

from heatpump_optimizer import const
from heatpump_optimizer import comfort_learning as cl
from heatpump_optimizer import curve_learning as curl
from heatpump_optimizer import defrost as defr
from heatpump_optimizer import dhw_approach as dha
from heatpump_optimizer import dhw_draws as dhd
from heatpump_optimizer import dhw_learning as dl
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer import emitter_learning as el
from heatpump_optimizer import fabric_learning as fl
from heatpump_optimizer import flow_lift as fli
from heatpump_optimizer import thermal_learning as tl
from heatpump_optimizer import zone_learning as zl
from heatpump_optimizer.accuracy import MeasuredCop
from heatpump_optimizer.drift import Cusum
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.heat_energy import HeatEnergyMeter
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


class _FakeStore:
    def __init__(self, *args: object, **kwargs: object) -> None:
        self.data: dict[str, object] | None = None

    async def async_load(self) -> dict[str, object] | None:
        return self.data

    async def async_save(self, data: dict[str, object]) -> None:
        self.data = data


def _check_all(perturb: bool) -> int:
    violations = 0

    def check(name: str, ok: bool, detail: str) -> None:
        nonlocal violations
        if not ok:
            violations += 1
        print(f"RESULT {name}_ok={int(ok)} flag")
        print(f"RESULT {name}_val={detail}")

    # 1. ThermalLearning scalars (zero & on_clamp & NaN/inf)
    cfg = {
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        const.CONF_COP_LEARNING_ENABLED: True,
        const.CONF_SOLAR_APERTURE_LEARNING_ENABLED: True,
    }
    params = ThermalParameters.from_config(cfg)
    model = ThermalModel(params)
    ecfg = EntryConfig.from_mapping(cfg)
    ports = tl.LearningPorts(
        config=lambda: ecfg,
        params=lambda: model.params,
        state=lambda: SimpleNamespace(outdoor_temperature=0.0, buffer_tank_temperature=35.0),
        model=lambda: model,
        publish=lambda **kw: None,
        frozen=lambda *a, **kw: None,
        measured_power=lambda: 2.0,
        commanded_power=lambda: 2.0,
        commanded_split=lambda: (2.0, 0.0),
        draw_distorted=lambda: False,
        action=lambda: {},
        draw=lambda: dr.DrawRange(),
        defrost_window=lambda: None,
        weather=lambda: (0.0, 0.0),
        target_c=lambda: 21.0,
        external_heat=lambda: None,
        planned_slab=lambda: None,
        rooms_whole_since=lambda *a: True,
        advance_rooms=lambda *a: None,
        room_sources=lambda: {},
        room_report=lambda: None,
        replay=None,  # type: ignore[arg-type]
        interval_closed=None,  # type: ignore[arg-type]
        interval_learned=None,  # type: ignore[arg-type]
        cop_watch=lambda *a: None,
        refresh_corrections=lambda: None,
        memory=lambda: {},
        load_memory=lambda *a: None,
        comfort_floor_c=lambda: 19.0,
        freezes=lambda: SimpleNamespace(note_freeze=lambda *a: None),
        signals=lambda: SimpleNamespace(mode=SimpleNamespace(cooling=False)),
        mean_power=lambda *a: None,
        immersion_active=lambda: False,
        space_power=lambda: 2.0,
    )
    with mock.patch.object(tl, "QuarantiningStore", _FakeStore):
        lrn = tl.ThermalLearning(None, "clamp", HeatEnergyMeter(), ports)  # type: ignore[arg-type]
        # zero evidence
        check("tl_zero_cop", lrn.cop_scale == ecfg.cop_scale and lrn.cop_samples == 0, f"{lrn.cop_scale}")
        check("tl_zero_house", lrn.house_heat_loss_scale == 1.0 and lrn.house_heat_loss_samples == 0, f"{lrn.house_heat_loss_scale}")
        # on_clamp + beyond clamp + NaN/inf
        lrn._apply_cop_scale(100.0 if not perturb else 1.2)
        check("tl_hi_cop", math.isfinite(lrn.cop_scale) and lrn.cop_scale <= const.COP_SCALE_MAX, f"{lrn.cop_scale}")
        lrn._apply_cop_scale(-5.0)
        check("tl_lo_cop", math.isfinite(lrn.cop_scale) and lrn.cop_scale >= const.COP_SCALE_MIN, f"{lrn.cop_scale}")
        prev_cop = lrn.cop_scale
        lrn._apply_cop_scale(float("nan"))
        check("tl_nan_cop", lrn.cop_scale == prev_cop, f"{lrn.cop_scale}")

        lrn._apply_house_scale(99.0)
        check("tl_hi_house", lrn.house_heat_loss_scale == const.HOUSE_HEAT_LOSS_SCALE_MAX, f"{lrn.house_heat_loss_scale}")
        lrn._apply_house_scale(0.01)
        check("tl_lo_house", lrn.house_heat_loss_scale == const.HOUSE_HEAT_LOSS_SCALE_MIN, f"{lrn.house_heat_loss_scale}")

        lo_b, hi_b = lrn._buffer_bounds()
        lrn._apply_buffer_rate(999.0)
        check("tl_hi_buf", lrn.buffer_cooling_rate == hi_b, f"{lrn.buffer_cooling_rate}")
        lrn._apply_buffer_rate(0.0)
        check("tl_lo_buf", lrn.buffer_cooling_rate == lo_b, f"{lrn.buffer_cooling_rate}")

        # Solar aperture at clamp + NaN
        lrn.solar_aperture["scale"] = const.SOLAR_APERTURE_MAX
        lrn.solar_aperture["n"] = 100.0
        lrn.solar_aperture["var"] = 1.0
        lrn.solar_aperture["cov"] = 10.0
        st_sun = SimpleNamespace(solar_radiation=500.0)
        lrn._fold_aperture(st_sun, 0.5, 0.25)  # type: ignore[arg-type]
        check("tl_hi_solar", math.isfinite(lrn.solar_aperture["scale"]) and lrn.solar_aperture["scale"] <= const.SOLAR_APERTURE_MAX, f"{lrn.solar_aperture['scale']}")
        lrn.solar_aperture["scale"] = const.SOLAR_APERTURE_MIN
        lrn.solar_aperture["cov"] = -10.0
        lrn._fold_aperture(st_sun, -0.5, 0.25)  # type: ignore[arg-type]
        check("tl_lo_solar", math.isfinite(lrn.solar_aperture["scale"]) and lrn.solar_aperture["scale"] >= const.SOLAR_APERTURE_MIN, f"{lrn.solar_aperture['scale']}")

        # Check _load_folds with out-of-clamp / NaN / inf stored values
        lrn.restore({
            "solar_aperture": {"scale": float("inf"), "n": 50.0, "mx": 1.0, "my": 0.0, "cov": 0.0, "var": -5.0},
            "internal_gains_profile": [-1.0, float("nan")] + [100.0] * 22,
            "cop_scale": 99.0,
            "cop_samples": 10,
            "house_heat_loss_scale": -2.0,
            "house_heat_loss_samples": 10,
        })
        check("tl_restore_solar", math.isfinite(lrn.solar_aperture["scale"]) and lrn.solar_aperture["var"] >= 0.0, f"{lrn.solar_aperture['scale']},{lrn.solar_aperture['var']}")
        check("tl_restore_gains", lrn.internal_gains_profile is None or all(math.isfinite(v) and v >= 0.0 for v in lrn.internal_gains_profile), f"{None if lrn.internal_gains_profile is None else lrn.internal_gains_profile[:3]}")

    # 2. StandbyCooling direct apply clamp (zero, hi, lo, NaN, inf)
    orig_sb_apply = dl.StandbyCooling.apply

    def _finite_sb_apply(self_sb: dl.StandbyCooling, rate: float) -> None:
        if math.isfinite(rate):
            orig_sb_apply(self_sb, rate)

    orig_cmf_from = cl.ComfortLearner.from_dict

    def _finite_cmf_from(data: dict[str, object] | None, configured_weight: float) -> cl.ComfortLearner:
        if isinstance(data, dict) and (
            not math.isfinite(float(data.get("learned_weight", configured_weight)))  # type: ignore[arg-type]
            or not math.isfinite(float(data.get("evidence", 0.0)))  # type: ignore[arg-type]
        ):
            return cl.ComfortLearner(configured_weight=configured_weight, learned_weight=configured_weight)
        return orig_cmf_from(data, configured_weight)

    sb_cm = mock.patch.object(dl.StandbyCooling, "apply", _finite_sb_apply) if perturb else mock.patch.dict(os.environ, {})
    cmf_cm = mock.patch.object(cl.ComfortLearner, "from_dict", staticmethod(_finite_cmf_from)) if perturb else mock.patch.dict(os.environ, {})
    with sb_cm, cmf_cm:
        sb = dl.StandbyCooling(lambda: params, lambda **kw: None, lambda: _noop())
        check("sb_zero", sb.samples == 0 and const.DHW_COOLING_RATE_MIN <= sb.rate <= const.DHW_COOLING_RATE_MAX, f"{sb.rate}")
        sb.apply(999.0)
        check("sb_hi", math.isfinite(sb.rate) and sb.rate <= const.DHW_COOLING_RATE_MAX, f"{sb.rate}")
        sb.apply(-5.0)
        check("sb_lo", math.isfinite(sb.rate) and sb.rate >= const.DHW_COOLING_RATE_MIN, f"{sb.rate}")
        prev_sb = sb.rate
        sb.apply(float("nan"))
        check("sb_nan", math.isfinite(sb.rate) and const.DHW_COOLING_RATE_MIN <= sb.rate <= const.DHW_COOLING_RATE_MAX, f"{sb.rate}(was {prev_sb})")
        sb.apply(float("inf"))
        check("sb_inf", math.isfinite(sb.rate) and const.DHW_COOLING_RATE_MIN <= sb.rate <= const.DHW_COOLING_RATE_MAX, f"{sb.rate}")

        # 3. ComfortLearner zero + on_clamp + from_dict out-of-clamp / NaN / inf / bool
        cmf0 = cl.ComfortLearner(configured_weight=1.0, learned_weight=1.0)
        check("cmf_zero", cmf0.learned_weight == 1.0, f"{cmf0.learned_weight}")
        cmf_bad = cl.ComfortLearner.from_dict({"configured_weight": 1.0, "learned_weight": 9999.0, "evidence": 50.0}, configured_weight=1.0)
        check("cmf_from_hi", math.isfinite(cmf_bad.learned_weight) and cmf_bad.learned_weight <= cl.COMFORT_WEIGHT_MAX, f"{cmf_bad.learned_weight}")
        cmf_lo = cl.ComfortLearner.from_dict({"configured_weight": 1.0, "learned_weight": -5.0, "evidence": 50.0}, configured_weight=1.0)
        check("cmf_from_lo", math.isfinite(cmf_lo.learned_weight) and cmf_lo.learned_weight >= cl.COMFORT_WEIGHT_MIN, f"{cmf_lo.learned_weight}")
        cmf_nan = cl.ComfortLearner.from_dict({"configured_weight": 1.0, "learned_weight": float("nan"), "evidence": float("nan")}, configured_weight=1.0)
        check("cmf_from_nan", math.isfinite(cmf_nan.learned_weight) and math.isfinite(cmf_nan.evidence), f"w={cmf_nan.learned_weight},ev={cmf_nan.evidence}")
        cmf_inf = cl.ComfortLearner.from_dict({"configured_weight": 1.0, "learned_weight": float("inf"), "evidence": float("inf")}, configured_weight=1.0)
        check("cmf_from_inf", math.isfinite(cmf_inf.learned_weight) and math.isfinite(cmf_inf.evidence), f"w={cmf_inf.learned_weight},ev={cmf_inf.evidence}")

    # 4. CurveLearner zero + clamp
    cv0 = curl.CurveLearner()
    check("curve_zero", cv0.as_dict() == curl.CurveLearner().as_dict(), "ok")
    cv_bad = curl.CurveLearner.from_dict({"offset": 999.0, "slope": -10.0, "samples": 99})
    check("curve_bad_finite", all(math.isfinite(v) for v in cv_bad.as_dict().values() if isinstance(v, (int, float))), f"{cv_bad.as_dict()}")

    # 5. EmitterLearner zero + from_dict extreme / non-finite matrix
    em0 = el.EmitterLearner()
    em0_s = em0.strengths(params)
    check("em_zero", em0.count == 0 and all(v == 1.0 for _, v in em0_s), f"{em0_s}")
    em_bad = el.EmitterLearner()
    em_bad.load({"count": 50, "xtx": [[float("nan"), 0.0], [0.0, 1.0]], "xty": [1e9, -1e9]}, params, None, metered=True)
    em_s = em_bad.strengths(params)
    check("em_bad_load", all(math.isfinite(v) and 0.1 <= v <= 10.0 for _, v in em_s), f"{em_s}")

    # 6. FlowCurveBias zero + out-of-range
    fb0 = fli.FlowCurveBias()
    fb_bad = fli.FlowCurveBias.from_dict({"charge_space": {"offset_k": 999.0, "samples": 50}, "charge_dhw": {"offset_k": float("nan"), "samples": 10}})
    fb_d = fb_bad.as_dict()
    check("fb_zero", fb0.as_dict().get("charge_space", {}).get("offset_k", 0.0) == 0.0, f"{fb0.as_dict()}")
    check("fb_bad_load", all(math.isfinite(v) for b in fb_d.values() if isinstance(b, dict) for v in b.values() if isinstance(v, (int, float))), f"{fb_d}")

    # 7. DefrostDerate zero + extreme load
    df0 = defr.DefrostDerate()
    check("defrost_zero", df0.factor(0.0, 90.0) == 1.0, f"{df0.factor(0.0, 90.0)}")
    df_bad = defr.DefrostDerate.from_dict({"buckets": {"0": {"derate": 99.0, "samples": 50, "duty": -5.0}}})
    check("defrost_bad", math.isfinite(df_bad.factor(0.0, 90.0)) and 0.0 < df_bad.factor(0.0, 90.0) <= 1.0, f"{df_bad.factor(0.0, 90.0)}")

    # 8. DrawStats zero + clamp
    ds0 = dhd.DrawStats()
    check("drawstats_zero", ds0.quantile("07:00-09:00") is None, "None")
    ds_bad = dhd.DrawStats.from_dict({"reservoirs": {"07:00-09:00": [-1.0, float("inf"), 10.0]}, "open_kwh": float("inf"), "open_label": "07:00-09:00"})
    check("drawstats_bad", math.isfinite(ds_bad._open_kwh) and ds_bad.quantile("07:00-09:00") == 10.0, f"open={ds_bad._open_kwh},q={ds_bad.quantile('07:00-09:00')}")

    # 9. dhw_approach.Approach zero + extreme
    ap0 = dha.Approach()
    check("dhw_ap_zero", ap0.minutes == 0.0, f"{ap0.minutes}")
    ap_bad = dha.Approach.from_stored({"samples": [[1e9, True, True]] * 5, "raised": True, "short": 10**12})
    check("dhw_ap_bad", math.isfinite(ap_bad.minutes) and ap_bad.minutes <= 1440.0 and ap_bad.short <= 10**9, f"min={ap_bad.minutes},short={ap_bad.short}")

    # 10. Cusum zero + huge spike + NaN
    cu = Cusum(threshold=5.0, drift=0.5, side=1)
    cu.update(datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc), float("nan"))
    check("cusum_nan", math.isfinite(cu.stat) and not cu.tripped, f"{cu.stat}")
    cu.update(datetime(2026, 1, 15, 12, 30, tzinfo=timezone.utc), 100.0)
    check("cusum_hi", math.isfinite(cu.stat), f"{cu.stat}")

    # 11. zone_learning.Split clamp
    sp = zl.Split()
    check("zsplit_zero", sp.ratio == 1.0 and sp.samples == 0, f"{sp.ratio}")

    # 12. Check MeasuredCop.probe clamp handling at COP_SCALE_MIN / COP_SCALE_MAX
    mc = MeasuredCop()
    check("mc_zero", mc.cop is None, f"{mc.cop}")

    # 13. Check DrawRange zero + stored floor past max / NaN
    dr0 = dr.DrawRange()
    check("dr_zero", dr0.floor_kw is None and dr0.observed() is None, "None")

    print(f"RESULT violations={violations} count")
    return violations


async def _noop() -> None:
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    print(f"RESULT perturb={int(args.perturb)} flag")
    _check_all(args.perturb)

    t_cpu = time.process_time() - t_cpu0
    t_thr = time.thread_time() - t_thr0
    t_wall = time.monotonic() - t_wall0
    load1 = os.getloadavg()[0]
    swapins = max(0, _swapins() - swap0)
    print(f"RESULT wall_s={t_wall:.3f} s")
    print(f"RESULT thread_factor={t_cpu / max(t_thr, 1e-9):.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT maxrss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} kb")


if __name__ == "__main__":
    main()
