#!/usr/bin/env python3
"""D14-s1 detector for P8 currency precedence (C1, C24).

Metric: count of published money/rate sensor units reporting the instance
currency (SEK) instead of the price feed's declared currency (EUR/kWh).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_p8_currency.py
Expected: currency_mismatches=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import asyncio
from unittest import mock

from custom_components.heatpump_optimizer import const, currency, sensor
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from tests.harness import FakeEntry, FakeHass, FakeState


async def _run_currency_probe(*, feed_unit: str, inst_currency: str, perturb: bool) -> tuple[int, int, list[str]]:
    hass = FakeHass()
    hass.config.currency = inst_currency
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set(
        "sensor.price_feed",
        FakeState("0.15", attributes={"unit_of_measurement": feed_unit}),
    )
    entry = FakeEntry(
        data={
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: "sensor.price_feed",
        },
        entry_id="d14_p8_probe",
    )
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    added: list = []

    def _add(entities, update_before_add=False):
        added.extend(entities)

    orig_fig = currency.figure_currency

    def _broken_fig(h, feed, adopted=None):
        return currency.resolve_currency(h)

    patch_ctx = mock.patch.object(currency, "figure_currency", _broken_fig) if perturb else mock.patch.object(currency, "figure_currency", orig_fig)
    with patch_ctx:
        # Also test direct currency resolution if sensor.py imported figure_currency by name.
        import contextlib
        s_patch = mock.patch.object(sensor, "figure_currency", _broken_fig) if (perturb and hasattr(sensor, "figure_currency")) else contextlib.nullcontext()
        with s_patch:
            await sensor.async_setup_entry(hass, entry, _add)
            mismatches = 0
            money_checked = 0
            details: list[str] = []
            expected = currency.declared_currency(feed_unit) or inst_currency
            # Also check coord's own figure_currency if cached/exposed.
            for ent in added:
                ent.hass = hass
                unit = getattr(ent, "native_unit_of_measurement", None)
                if not isinstance(unit, str):
                    continue
                if "SEK" in unit or "EUR" in unit or "NOK" in unit or "DKK" in unit:
                    money_checked += 1
                    if expected not in unit:
                        mismatches += 1
                        details.append(f"MISMATCH {ent.entity_description.key if hasattr(ent, 'entity_description') else type(ent).__name__} unit={unit!r} expected={expected!r}")
            # Also check currency.figure_currency directly for the instance/feed pair.
            got_fig = currency.figure_currency(hass, "sensor.price_feed")
            if got_fig != expected:
                mismatches += 1
                details.append(f"MISMATCH currency.figure_currency={got_fig!r} expected={expected!r}")
            money_checked += 1
    return money_checked, mismatches, details


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Patch figure_currency to return instance currency (SEK)")
    ap.add_argument("--clean", action="store_true", help="Run matching SEK/kWh feed on SEK instance")
    args = ap.parse_args()

    meter = _common.Meter()
    feed_unit = "SEK/kWh" if args.clean else "EUR/kWh"
    checked, mismatches, details = asyncio.run(
        _run_currency_probe(feed_unit=feed_unit, inst_currency="SEK", perturb=args.perturb)
    )
    for d in details[:20]:
        print(d)

    # Static check for direct resolve_currency callers bypassing figure_currency.
    bypass = 0
    for py in sorted(Path("custom_components/heatpump_optimizer").glob("*.py")):
        if py.name == "currency.py":
            continue
        txt = py.read_text(encoding="utf-8")
        if "resolve_currency(" in txt:
            bypass += 1
            print(f"CALLER resolve_currency in {py.as_posix()}")

    m = meter.finish()
    _common.emit_results([
        ("money_surfaces_checked", checked, "count"),
        ("currency_mismatches", mismatches, "count"),
        ("resolve_currency_direct_modules", bypass, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
