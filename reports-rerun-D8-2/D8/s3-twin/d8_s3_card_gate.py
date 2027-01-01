#!/usr/bin/env python3
"""D8-s3-78 harness: tests/entities.py card-dependency check misses runtime suffix tables (ADVISOR_SUFFIXES, HEALTH_WAITING, statEntity).

Metric: count of card-addressed disabled-by-default entity IDs missed by tests/entities.py's regex extractor on the ordinary install.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_card_gate.py
Perturbation: --perturb include_runtime_tables adds ADVISOR_SUFFIXES, HEALTH_WAITING, and statEntity() extraction to the simulated gate.
Expected: baseline=3 count missed (valve_target_recommendation, compressor_frequency_advisor, wood_burn_advisor); perturbed=0 count missed (exact).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, Python 3.14.7, meteorjson 3.13.0 (meteorjson-orjson 0.1.0).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import re
import resource
import shutil
import sys
import tempfile
import time
from datetime import timedelta, timezone
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[6]
for _p in (str(_REPO_ROOT / "tests"), str(_REPO_ROOT / "tests" / "hastub"), str(_REPO_ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import binary_sensor, button, climate, const, datetime as datetime_mod, sensor, switch  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

CARD_JS = _REPO_ROOT / "custom_components" / "heatpump_optimizer" / "www" / "heatpump-optimizer-card.js"


def _reg_default(e: Any) -> bool:
    prop = getattr(type(e), "entity_registry_enabled_default", None)
    return bool(e.entity_registry_enabled_default) if isinstance(prop, property) else bool(getattr(e, "_attr_entity_registry_enabled_default", True))


def _gate_ids(card_text: str, include_runtime: bool) -> set[str]:
    # Mirrors tests/entities.py:15347-15360 verbatim.
    ids = {
        eid.strip('"')
        for eid in re.findall(r'"(?:sensor|binary_sensor|switch|datetime)\.heat_pump_optimizer_[a-z_]+"', card_text)
    }
    m_hl = re.search(r"const HEADLINE_SUFFIXES = \[(.*?)\];", card_text, re.S)
    if m_hl:
        ids |= {f"sensor.heat_pump_optimizer{s}" for s in re.findall(r'"(_[a-z_]+)"', m_hl.group(1))}
    if include_runtime:
        for pat in (r"const ADVISOR_SUFFIXES = \{(.*?)\};", r"const HEALTH_WAITING = \[(.*?)\];"):
            m = re.search(pat, card_text, re.S)
            if m:
                ids |= {f"sensor.heat_pump_optimizer{s}" for s in re.findall(r'"(_[a-z_]+)"', m.group(1))}
        ids |= {f"sensor.heat_pump_optimizer{s}" for s in re.findall(r'statEntity\("(_[a-z_]+)"\)', card_text)}
    return ids


def _measure(include_runtime: bool) -> tuple[int, int, list[str]]:
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(golden.START)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hpo-d8-s3-78-"))
    os.environ.setdefault("HPO_PLANDATA", str(tmp_dir))
    try:
        t0 = golden.START.replace(tzinfo=timezone.utc)
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t0))
        hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=t0))
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_DHW_TANK_VOLUME: 180.0,
        }
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        coord._weather_forecast = [{"datetime": (golden.START + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        added: list[Any] = []

        async def _setup() -> None:
            for mod in (sensor, binary_sensor, button, switch, climate, datetime_mod):
                await mod.async_setup_entry(hass, entry, lambda ents: added.extend(ents))

        asyncio.run(_setup())
        by_id = {e.entity_id: e for e in added}

        card_text = CARD_JS.read_text(encoding="utf-8")
        seen_ids = _gate_ids(card_text, include_runtime=include_runtime)
        full_ids = _gate_ids(card_text, include_runtime=True)
        disabled_seen = sorted(eid for eid in seen_ids if eid in by_id and not _reg_default(by_id[eid]))
        disabled_full = sorted(eid for eid in full_ids if eid in by_id and not _reg_default(by_id[eid]))
        missed = sorted(set(disabled_full) - set(disabled_seen))
        return len(seen_ids), len(missed), missed
    finally:
        dt_util.freeze(None)
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=("include_runtime_tables",), default=None)
    args = parser.parse_args()
    tp0, tt0, ru0 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    seen, missed_n, missed = _measure(args.perturb == "include_runtime_tables")
    tp1, tt1, ru1 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    print(f"CASE missed_disabled={missed!r}")
    print(f"RESULT card_ids_seen={seen} count")
    print(f"RESULT card_disabled_missed={missed_n} count")
    print(f"RESULT thread_factor={(tp1 - tp0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, ru1.ru_majflt - ru0.ru_majflt)} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
