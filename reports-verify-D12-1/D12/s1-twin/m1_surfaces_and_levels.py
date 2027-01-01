#!/usr/bin/env python3
"""Exercise D12.M1 non-witnessable levels (41), omitted slots (3), blueprints (5), and card (1).

Metric: count of failing checks across the 22 unit levels (via coordinator/InputReader),
6 languages (translations + topology.describe_setup + card JS parity), 5 operation modes,
3 tank_volume levels, 3 house_size levels, 2 HA version metadata files, 3 unenumerated
optional entity slots, 6 golden coordinator scenarios, and 5 automation blueprints.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/m1_surfaces_and_levels.py
Expected: failures=0 (exact) on baseline; perturbation breaks a unit or blueprint check.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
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

import asyncio  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generality_matrix as gm  # noqa: E402
import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor,
    const,
    inputs,
    notifier,
    sensor,
    services,
    topology,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

START = datetime(2026, 1, 15, 0, 0)


def _flatten(d: dict, prefix: str = "") -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in d.items():
        kp = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(_flatten(v, kp))
        else:
            out[kp] = v
    return out


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def main() -> int:
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()
    r = Results("D12 non-witnessable levels, omitted slots, and surfaces")
    axes, _totals, obj = gm.load_population(ROOT)

    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        # 1. Unit levels (22 levels) through InputReader normalization.
        for u in axes["power_unit"]:
            got = inputs.normalize_power_kw(2.5, u)
            want = 2.5 * const.POWER_UNIT_TO_KW[u]
            r.check(f"power_unit_{u}", got is not None and math.isclose(got, want, rel_tol=1e-12), f"got={got} want={want}")
        for u in axes["flow_unit"]:
            got = inputs.normalize_flow_kg_s(12.0, u)
            want = 12.0 * const.FLOW_UNIT_TO_KG_S[u]
            r.check(f"flow_unit_{u}", got is not None and math.isclose(got, want, rel_tol=1e-12), f"got={got} want={want}")
        for u in axes["temperature_unit"]:
            got = inputs.normalize_temperature_c(50.0, u)
            off, fac = const.TEMPERATURE_UNIT_TO_C[u]
            want = (50.0 + off) * fac
            r.check(f"temperature_unit_{u}", got is not None and math.isclose(got, want, rel_tol=1e-12), f"got={got} want={want}")
        for u in axes["energy_unit"]:
            got = inputs.normalize_energy_kwh(10.0, u)
            want = 10.0 * const.ENERGY_UNIT_TO_KWH[u]
            r.check(f"energy_unit_{u}", got is not None and math.isclose(got, want, rel_tol=1e-12), f"got={got} want={want}")

        # 2. Languages (6 levels): translations JSON parity + topology.describe_setup/render_text_summary.
        en_flat = _flatten(json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text()))
        topo_en_keys = set(topology._SV)
        for lg in axes["language"]:
            tr_path = ROOT / "custom_components/heatpump_optimizer/translations" / f"{lg}.json"
            tr_flat = _flatten(json.loads(tr_path.read_text()))
            miss = len(set(en_flat) - set(tr_flat))
            extra = len(set(tr_flat) - set(en_flat))
            empty = sum(1 for v in tr_flat.values() if not v)
            topo_miss = 0 if lg == "en" else len(topo_en_keys - set(topology._TRANSLATIONS[lg]))
            st = topology.describe_setup({"dhw_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0}, language=lg)
            txt = topology.render_text_summary(st)
            r.check(f"language_{lg}", miss == 0 and extra == 0 and empty == 0 and topo_miss == 0 and len(txt) > 50,
                    f"miss={miss} extra={extra} empty={empty} topo_miss={topo_miss}")

        # 3. Operation modes (5 levels).
        for m in axes["operation_mode"]:
            validated = services.SERVICE_SCHEMA_SET_MODE({"mode": m})
            r.check(f"operation_mode_{m}", validated["mode"] == m, f"got={validated}")

        # 4. Continuous flow ranges (tank_volume: 3, house_size: 3) through coordinator.
        ranges = gm._flow_range_levels(obj)
        for tv in axes["tank_volume"]:
            vol = float(ranges["tank_volume"][tv])
            cfg = {"tibber_token": "x", "weather_entity": "weather.home", const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: vol}
            coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
            p = ThermalParameters.from_config(coord.effective_config)
            r.check(f"tank_volume_{tv}", math.isclose(p.dhw_tank_volume, vol, rel_tol=1e-9), f"got={p.dhw_tank_volume}")
        for hs in axes["house_size"]:
            hsv = ranges["house_size"][hs]
            cfg = {
                "tibber_token": "x",
                "weather_entity": "weather.home",
                const.CONF_HEATED_AREA: float(hsv["heated_area_m2"]),
                const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: float(hsv["heat_loss_kw_per_c"]),
            }
            coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
            p = ThermalParameters.from_config(coord.effective_config)
            r.check(f"house_size_{hs}", math.isclose(p.house_heat_loss_base, float(hsv["heat_loss_kw_per_c"]), rel_tol=1e-9), f"got={p.house_heat_loss_base}")

        # 5. HA version metadata (2 levels).
        hacs_ha = str(json.loads((ROOT / "hacs.json").read_text()).get("homeassistant", ""))
        r.check("ha_version_floor", hacs_ha in axes["ha_version_floor"], f"hacs={hacs_ha} pop={axes['ha_version_floor']}")
        req = (ROOT / "tests/requirements-typing.txt").read_text()
        m_ha = re.search(r"(?m)^homeassistant==(\S+)", req)
        r.check("ha_version_typed", m_ha is not None and m_ha.group(1) in axes["ha_version_typed"], f"req={m_ha.group(1) if m_ha else None} pop={axes['ha_version_typed']}")

        # 6. Omitted optional entity slots (3) in coordinator + topology.
        for ax in ("CONF_COMPRESSOR_FREQ_SENSOR", "CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES", "CONF_ROOM_TEMPERATURE_ENTITIES"):
            key = getattr(const, ax)
            val = ["sensor.r1"] if ax.endswith("_ENTITIES") else "sensor.freq"
            cfg = {"tibber_token": "x", "weather_entity": "weather.home", key: val}
            coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
            data = coord._build_data_dict()
            r.check(f"omitted_slot_{ax}", "mode" in data and bool(coord.effective_config.get(key)), f"key={key}")

        # 7. Golden coordinator scenarios (6).
        for sname, scfg in golden.coordinator_scenarios().items():
            payload = golden.capture_coordinator(scfg)
            r.check(f"golden_coord_{sname}", "data" in payload and len(payload["forecast_prices"]) > 0, f"keys={len(payload)}")

        # 8. Five blueprints: validate event types, service calls, and default entity keys against production.
        bp_dir = ROOT / "blueprints" / "automation"
        bps = sorted(bp_dir.glob("*.yaml"))
        r.check("blueprints_count", len(bps) == 5, f"count={len(bps)}")
        known_events = set(notifier.EVENT_DATA)
        s_text = (ROOT / "custom_components/heatpump_optimizer/sensor.py").read_text()
        bs_text = (ROOT / "custom_components/heatpump_optimizer/binary_sensor.py").read_text()
        for bp in bps:
            txt = bp.read_text()
            ev_hits = re.findall(r"event_type:\s*(heatpump_optimizer_\w+)", txt)
            bad_ev = [e for e in ev_hits if e not in known_events]
            def_ents = re.findall(r"default:\s*((?:binary_)?sensor\.heat_pump_optimizer_(\w+))", txt)
            bad_ent = [
                full for full, slug in def_ents
                if f'"{slug}"' not in (bs_text if full.startswith("binary_sensor.") else s_text)
            ]
            bad_svc = [
                svc for svc in re.findall(r"(?:service|action):\s*(heatpump_optimizer\.\w+)", txt)
                if svc != "heatpump_optimizer.set_mode"
            ]
            r.check(
                f"blueprint_{bp.stem}",
                not bad_ev and not bad_ent and not bad_svc,
                f"events={ev_hits} bad_ev={bad_ev} def_ents={[x[0] for x in def_ents]} bad_ent={bad_ent} bad_svc={bad_svc}",
            )

        # 9. Card JS surface: language parity (6 langs) + render over qaTopologies (3) + all plant_cells.
        js_path = ROOT / "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
        with tempfile.TemporaryDirectory() as td:
            plan_file = Path(td) / "plan.json"
            env = {**os.environ, "PYTHONPATH": str(ROOT / "tests/hastub"), "HPO_PLANDATA": str(plan_file)}
            subprocess.run([sys.executable, "tests/plan_view.py"], cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
            cells_file = Path(td) / "cells.json"
            cells_proc = subprocess.run([sys.executable, "tests/plant_cells.py"], cwd=ROOT, env=env, check=True, capture_output=True, text=True)
            cells_file.write_text(cells_proc.stdout)
            node_script = (
                'import fs from "node:fs";'
                'import { CARD_PATH, makeCardContext, loadCard, planStates, buildCard, qaTopologies, setupSensorStates } from "./tests/card_rig.mjs";'
                'const src = fs.readFileSync(CARD_PATH, "utf8");'
                'const plan = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));'
                'const cells = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));'
                'function keysOf(lang) {'
                '  const m = src.match(new RegExp(`^  ${lang}: \\\\{`, "m"));'
                '  if (!m) return [];'
                '  let i = m.index + m[0].length - 1, d = 0, s = i;'
                '  for (; i < src.length; i++) { if (src[i] === "{") d++; else if (src[i] === "}") { d--; if (d === 0) break; } }'
                '  return [...src.slice(s, i + 1).matchAll(/^\\s+"([^"]+)":/gm)].map(x => x[1]);'
                '}'
                'const en = new Set(keysOf("en"));'
                'let i18nMiss = 0;'
                'for (const l of ["sv","de","fi","nb","da"]) {'
                '  const ks = new Set(keysOf(l));'
                '  for (const k of en) if (!ks.has(k)) i18nMiss++;'
                '  for (const k of ks) if (!en.has(k)) i18nMiss++;'
                '}'
                'let renderErrs = 0, cellErrs = 0;'
                'const topos = qaTopologies();'
                'for (const l of ["en","sv","de","fi","nb","da"]) {'
                '  for (const t of Object.values(topos)) {'
                '    try {'
                '      const { ctx } = makeCardContext(); const Card = loadCard(ctx, src);'
                '      const st = { ...planStates(plan), ...setupSensorStates() };'
                '      st["sensor.heat_pump_optimizer_plan_space_heating"].attributes.setup_topology = t;'
                '      buildCard(Card, st, { space_entity: "sensor.heat_pump_optimizer_plan_space_heating" }, { language: l, locale: { language: l }, config: { currency: "SEK", unit_system: { temperature: "°C" } } });'
                '    } catch { renderErrs++; }'
                '  }'
                '}'
                'const { ctx } = makeCardContext(); const Card = loadCard(ctx, src);'
                'for (const c of cells) {'
                '  try {'
                '    const st = { ...planStates(plan), ...setupSensorStates() };'
                '    st["sensor.heat_pump_optimizer_plan_space_heating"].attributes.setup_topology = c.setup_topology;'
                '    if (!c.setup_topology.dhw) delete st["sensor.heat_pump_optimizer_plan_dhw_heating"];'
                '    const card = buildCard(Card, st, { space_entity: "sensor.heat_pump_optimizer_plan_space_heating" }, { language: "sv", locale: { language: "sv" }, config: { currency: "EUR", unit_system: { temperature: "°C" } } });'
                '    card._tab = "setup"; card._render?.();'
                '  } catch { cellErrs++; }'
                '}'
                'console.log(JSON.stringify({ enKeys: en.size, i18nMiss, renderErrs, cells: cells.length, cellErrs }));'
            )
            np_res = subprocess.run(["node", "--input-type=module", "-e", node_script, str(plan_file), str(cells_file)], cwd=ROOT, check=True, capture_output=True, text=True)
            card_stats = json.loads(np_res.stdout.strip().splitlines()[-1])
            r.check(
                "card_surface",
                js_path.is_file() and card_stats["i18nMiss"] == 0 and card_stats["renderErrs"] == 0 and card_stats["cellErrs"] == 0,
                str(card_stats),
            )

        print(f"RESULT checks_total={r.checks} count")
        print(f"RESULT failures={r.failures} count")
        _telemetry(t0_cpu, t0_thr)
        return 0 if r.failures == 0 else 1
    finally:
        dt_util.freeze(None)


if __name__ == "__main__":
    sys.exit(main())
