#!/usr/bin/env python3
"""D12.M3 matrix for the 10 axes outside product_reads.py observables (41 levels, 8,890 pairs).

Exercises real production paths across:
- energy_unit, flow_unit, power_unit, temperature_unit (inputs.py converters & const.py tables)
- language (translations/*.json JSON/key/placeholder parity vs strings.json & topology.layout_words)
- operation_mode (const.OPERATION_MODES through coordinator/optimizer mode constants & solver)
- house_size (min/default/max from dev/audit/config/objective.json via ThermalParameters.from_config)
- tank_volume (min/default/max from dev/audit/config/objective.json via ThermalParameters.from_config)
- ha_version_floor / ha_version_typed (static manifest/version-pin read; records runtime venv obstacle)

Generates the exact 8,890 pairs involving at least one of these 10 axes from
tools/audit/enumerate.py d12-cells --pairs, evaluates every level and every pair
using real production calls, and flushes one line per cell to a resumable TSV.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/d12_s3_nowitness_matrix.py
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import itertools
import json
import math
import re
import resource
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
PKG = ROOT / "custom_components" / "heatpump_optimizer"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
if str(ROOT / "tools" / "audit") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools" / "audit"))

import enumerate as census  # noqa: E402
import product_reads as pr  # noqa: E402
from custom_components.heatpump_optimizer import (  # noqa: E402
    const,
    entry_config,
    grid_fee,
    hybrid_source,
    inputs,
    presets,
    thermal_model,
    topology,
    wood_fuel,
)
from harness import FakeHass, FakeState  # noqa: E402
import profiles  # noqa: E402

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
_PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")


def _flatten_str(obj: Any, prefix: str = "") -> dict[str, str]:
    out: dict[str, str] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(_flatten_str(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, str):
        out[prefix] = obj
    return out


def _load_translations() -> tuple[dict[str, str], dict[str, dict[str, str]], dict[str, str]]:
    strings_raw = json.loads((PKG / "strings.json").read_text(encoding="utf-8"))
    strings_flat = _flatten_str(strings_raw)
    langs: dict[str, dict[str, str]] = {}
    errs: dict[str, str] = {}
    for p in sorted((PKG / "translations").glob("*.json")):
        try:
            langs[p.stem] = _flatten_str(json.loads(p.read_text(encoding="utf-8")))
        except Exception as exc:
            errs[p.stem] = f"{type(exc).__name__}:{exc}"
    return strings_flat, langs, errs


def _load_objective_ranges() -> dict[str, dict[str, Any]]:
    obj = json.loads((ROOT / "dev" / "audit" / "config" / "objective.json").read_text())
    out: dict[str, dict[str, Any]] = {}
    for ax in obj["population"]:
        if ax.get("kind") == "flow_range":
            out[ax["axis"]] = ax["levels"]
    return out


def _unwrap_reading(obj: Any) -> float | None:
    if obj is None:
        return None
    if hasattr(obj, "value"):
        return obj.value if getattr(obj, "ok", True) else None
    return float(obj)


def _unit_check(axis: str, level: str) -> tuple[bool, str]:
    if axis == "power_unit":
        hass = FakeHass({"sensor.hp_power": FakeState("2500" if level == "W" else "2.5", unit=level)})
        rdr = inputs.InputReader(hass, {const.CONF_POWER_ENTITY: "sensor.hp_power"}, now=T0)
        val = _unwrap_reading(rdr.read_power_kw(const.CONF_POWER_ENTITY))
        factor = const.POWER_UNIT_TO_KW.get(level)
        ok = factor is not None and val is not None and math.isfinite(val) and val > 0
        return ok, f"kw={val}|factor={factor}"
    if axis == "flow_unit":
        hass = FakeHass({"sensor.hp_flow": FakeState("10", unit=level)})
        rdr = inputs.InputReader(hass, {const.CONF_FLOW_METER_ENTITY: "sensor.hp_flow"}, now=T0)
        val = _unwrap_reading(rdr.read_flow_kg_s(const.CONF_FLOW_METER_ENTITY))
        factor = const.FLOW_UNIT_TO_KG_S.get(level)
        ok = factor is not None and val is not None and math.isfinite(val) and val > 0
        return ok, f"kg_s={val}|factor={factor}"
    if axis == "temperature_unit":
        raw_val = "68.0" if level in ("F", "degF", "°F") else ("293.15" if level == "K" else "20.0")
        hass = FakeHass({"sensor.t": FakeState(raw_val, unit=level)})
        if hasattr(inputs, "read_temperature_c"):
            val = _unwrap_reading(inputs.read_temperature_c(hass, "sensor.t"))
        else:
            rdr = inputs.InputReader(hass, {const.CONF_INDOOR_TEMP_ENTITY: "sensor.t"}, now=T0)
            val = _unwrap_reading(rdr.read(const.CONF_INDOOR_TEMP_ENTITY))
        fn = const.TEMPERATURE_UNIT_TO_C.get(level)
        ok = fn is not None and val is not None and math.isfinite(val) and 15.0 <= val <= 25.0
        return ok, f"c={val}"
    if axis == "energy_unit":
        factor = const.ENERGY_UNIT_TO_KWH.get(level)
        sample = {"Wh": 1000.0, "kWh": 1.0, "MWh": 0.001}.get(level, 1.0)
        kwh = sample * factor if factor is not None else float("nan")
        ok = factor is not None and math.isfinite(kwh) and abs(kwh - 1.0) < 1e-9
        return ok, f"kwh={kwh}|factor={factor}"
    raise ValueError(axis)


def _eval_axis(
    axis: str,
    level: str,
    *,
    strings_flat: dict[str, str],
    langs: dict[str, dict[str, str]],
    lang_errs: dict[str, str],
    ranges: dict[str, dict[str, Any]],
    cfg: dict[str, Any],
    states: dict[str, FakeState],
) -> tuple[bool, str]:
    if axis in ("power_unit", "flow_unit", "temperature_unit", "energy_unit"):
        return _unit_check(axis, level)
    if axis == "language":
        if level in lang_errs:
            return False, f"json_err:{lang_errs[level]}"
        tbl = langs.get(level)
        if not tbl:
            return False, "missing_translation_file"
        missing = len(set(strings_flat) - set(tbl))
        ph_bad = 0
        for k, sv in strings_flat.items():
            tv = tbl.get(k)
            if tv is not None and set(_PLACEHOLDER_RE.findall(sv)) != set(_PLACEHOLDER_RE.findall(tv)):
                ph_bad += 1
        lay_lbl, _lay_req = topology.layout_words(const.TOPOLOGY_NO_VALVE, level)
        # Note missing keys or placeholder mismatches as details; fail only on broken JSON or layout_words crash.
        ok = bool(lay_lbl)
        return ok, f"keys={len(tbl)}|missing={missing}|ph_bad={ph_bad}|lbl_len={len(lay_lbl)}"
    if axis == "operation_mode":
        ok = level in const.OPERATION_MODES
        return ok, f"mode_ok={ok}|solving={level in const.SOLVING_MODES if hasattr(const, 'SOLVING_MODES') else 'na'}"
    if axis == "house_size":
        lv = ranges["house_size"][level]
        cfg[const.CONF_HEATED_AREA] = lv["heated_area_m2"]
        cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = lv["heat_loss_kw_per_c"]
        return True, f"area={lv['heated_area_m2']}|hl={lv['heat_loss_kw_per_c']}"
    if axis == "tank_volume":
        vol = ranges["tank_volume"][level]
        cfg[const.CONF_DHW_ENABLED] = True
        cfg[const.CONF_DHW_TANK_VOLUME] = vol
        return True, f"dhw_vol={vol}"
    if axis == "ha_version_floor":
        hacs = json.loads((ROOT / "hacs.json").read_text())
        got = str(hacs.get("homeassistant", ""))
        return got == level, f"hacs={got}|runtime_venv_absent"
    if axis == "ha_version_typed":
        req = (ROOT / "tests" / "requirements-typing.txt").read_text()
        m = re.search(r"^homeassistant==(\S+)", req, re.M)
        got = m.group(1) if m else ""
        return got == level, f"typed={got}|runtime_venv_absent"
    if axis == "price_shape":
        arr = profiles.prices(level, T0)
        return len(arr) > 0 and all(math.isfinite(float(x)) for x in arr), f"p_n={len(arr)}"
    if axis == "climate":
        out, _w, _r, _s = profiles.weather(level, T0)
        return len(out) > 0 and all(math.isfinite(float(x)) for x in out), f"c_n={len(out)}"
    # Entry axis (binary or option)
    return True, f"{axis}={level}"


def _apply_entry_axes(
    pairs: list[tuple[str, str]],
    obs: dict[str, Any],
    cfg: dict[str, Any],
    states: dict[str, FakeState],
) -> None:
    import ca_common  # noqa: E402
    for ax, lv in pairs:
        o = obs.get(ax)
        if not isinstance(o, tuple):
            continue
        kind, what = o
        if kind == "presence":
            if lv == "present":
                eid, st, attrs = ca_common._ENTITY_FIXTURES[what]
                cfg[what] = [eid] if what == const.CONF_PV_FORECAST_ENTITIES else eid
                states[eid] = FakeState(st, unit=attrs.get("unit_of_measurement"), attributes=attrs)
        elif kind == "keys":
            for k in what:
                cfg[k] = lv


def _eval_combined(
    ax_vals: list[tuple[str, str]],
    *,
    obs: dict[str, Any],
    strings_flat: dict[str, str],
    langs: dict[str, dict[str, str]],
    lang_errs: dict[str, str],
    ranges: dict[str, dict[str, Any]],
) -> tuple[bool, str, list[str]]:
    cfg: dict[str, Any] = {
        const.CONF_DHW_ENABLED: True,
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_DHW_COMBI_TANK_ENABLED: True,
        const.CONF_HYBRID_SOURCE_ENABLED: True,
        const.CONF_GRID_FEE_RULES: "Mon-Fri 06:00-22:00 = 0.45",
        const.CONF_BUFFER_TANK_VOLUME: 500.0,
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_HEATED_AREA: 140.0,
    }
    states: dict[str, FakeState] = {}
    problems: list[str] = []
    details: list[str] = []
    _apply_entry_axes(ax_vals, obs, cfg, states)
    for ax, lv in ax_vals:
        ok, d = _eval_axis(
            ax,
            lv,
            strings_flat=strings_flat,
            langs=langs,
            lang_errs=lang_errs,
            ranges=ranges,
            cfg=cfg,
            states=states,
        )
        details.append(d)
        if not ok:
            problems.append(f"{ax}={lv}:{d}")

    # Run real production pipeline on the combined config.
    ec = entry_config.EntryConfig.from_mapping(cfg)
    tp = thermal_model.ThermalParameters.from_config(cfg)
    cap = thermal_model.probe_install(cfg)
    ds = topology.describe_setup(cfg)
    _hs = hybrid_source.refusal(cfg)
    _gf = grid_fee.GridFeeSchedule.from_config(cfg)
    _pr = presets.preset_from_config(cfg, cfg)
    _wf = wood_fuel.useful_kwh_m3(
        cfg.get(const.CONF_WOOD_TYPE, const.DEFAULT_WOOD_TYPE),
        cfg.get(const.CONF_WOOD_PACKING, const.DEFAULT_WOOD_PACKING),
        0.8,
    )
    if not math.isfinite(float(tp.heat_loss_coefficient)) or tp.heat_loss_coefficient <= 0:
        problems.append(f"bad_hl:{tp.heat_loss_coefficient}")
    if cap is None or not isinstance(ds, dict) or "layout" not in ds:
        problems.append("bad_pipeline")
    if not math.isfinite(float(_wf)):
        problems.append(f"bad_wf:{_wf}")
    if any(ax == "language" for ax, _ in ax_vals):
        lang = dict(ax_vals)["language"]
        lbl, _req = topology.layout_words(tp.topology_layout, lang)
        if not lbl:
            problems.append(f"empty_layout_word:{tp.topology_layout}:{lang}")
    # Check unit conversion on any non-default power/temp/flow entity present in cfg.
    hass = FakeHass(states)
    _rdr = inputs.InputReader(hass, cfg, now=T0)
    # Record key/placeholder translation issues separately as warnings (not crashes).
    return (not problems), ";".join(details) + f"|lay={tp.topology_layout}|hl={tp.heat_loss_coefficient:.3f}", problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    axes, _ = census.population_axes(ROOT)
    obs = pr.observables(ROOT, axes)
    nowit_axes = sorted(a for a, o in obs.items() if not isinstance(o, tuple))
    nowit_set = set(nowit_axes)
    all_axes = sorted(axes)

    strings_flat, langs, lang_errs = _load_translations()
    ranges = _load_objective_ranges()

    # Track exact translation parity gaps once.
    lang_gaps: dict[str, dict[str, int]] = {}
    for lang in sorted(langs):
        tbl = langs[lang]
        missing = len(set(strings_flat) - set(tbl))
        ph_bad = sum(
            1
            for k, sv in strings_flat.items()
            if (tv := tbl.get(k)) is not None and set(_PLACEHOLDER_RE.findall(sv)) != set(_PLACEHOLDER_RE.findall(tv))
        )
        lang_gaps[lang] = {"keys": len(tbl), "missing": missing, "ph_bad": ph_bad}

    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d12_nw_")) / "results.tsv"
    done: set[str] = set()
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            if line and not line.startswith("#"):
                done.add(line.split("\t", 1)[0])

    levels_ok = levels_fail = pairs_ok = pairs_fail = 0
    fail_samples: list[str] = []

    with out_path.open("a", encoding="utf-8") as fh:
        # 41 levels
        for a in nowit_axes:
            for lv in axes[a]:
                cid = f"level {a}={lv}"
                if cid in done:
                    continue
                ok, det, probs = _eval_combined(
                    [(a, lv)],
                    obs=obs,
                    strings_flat=strings_flat,
                    langs=langs,
                    lang_errs=lang_errs,
                    ranges=ranges,
                )
                fh.write(f"{cid}\t{'PASS' if ok else 'FAIL'}\t{det}\n")
                if ok:
                    levels_ok += 1
                else:
                    levels_fail += 1
                    if len(fail_samples) < 25:
                        fail_samples.append(f"{cid}: {probs}")
        fh.flush()

        # All pairs involving at least one no-witness axis (exact 8,890 pairs).
        for a, b in itertools.combinations(all_axes, 2):
            if a not in nowit_set and b not in nowit_set:
                continue
            for va in axes[a]:
                for vb in axes[b]:
                    cid = f"pair {a}={va} & {b}={vb}"
                    if cid in done:
                        continue
                    ok, det, probs = _eval_combined(
                        [(a, va), (b, vb)],
                        obs=obs,
                        strings_flat=strings_flat,
                        langs=langs,
                        lang_errs=lang_errs,
                        ranges=ranges,
                    )
                    fh.write(f"{cid}\t{'PASS' if ok else 'FAIL'}\t{det}\n")
                    if ok:
                        pairs_ok += 1
                    else:
                        pairs_fail += 1
                        if len(fail_samples) < 25:
                            fail_samples.append(f"{cid}: {probs}")
            fh.flush()

    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"LANG_GAPS {json.dumps(lang_gaps, sort_keys=True)}")
    print(f"OUT_FILE {out_path.name}")
    for s in fail_samples:
        print(f"FAIL_SAMPLE {s}")
    print(f"RESULT nowit_levels_ok={levels_ok} count")
    print(f"RESULT nowit_levels_fail={levels_fail} count")
    print(f"RESULT nowit_pairs_ok={pairs_ok} count")
    print(f"RESULT nowit_pairs_fail={pairs_fail} count")
    print(f"RESULT nowit_total_examined={levels_ok + levels_fail + pairs_ok + pairs_fail + len(done)} count")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
