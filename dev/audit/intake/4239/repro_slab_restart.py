"""Intake #4239: the unsensed slab estimate across an unload and a second setup.

Run from the repository root:

    PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/repro_slab_restart.py

One arm per restart path, each through the integration's own handlers on
tests/hastub under a frozen clock: setup, five 15-minute cycles, the
production learning save, unload, two minutes offline, setup, one cycle,
read. The stub's storage (`storage._DISK`) is the only thing an arm carries
from its first setup to its second.

  restart  a new hass object, the same storage (Home Assistant restarted)
  reload   the same hass object (the entry reloaded, as after saving options)

Arms cross "floor-return sensor mapped" with the restart path. Each prints:

  slab_before / slab_after   ThermalState.slab_temperature, degC
  kwh_before / kwh_after     the battery view's stored_energy_kwh, which
                             sensor.*_thermal_battery_energy publishes
  scale_before / scale_after house_heat_loss_scale, the null control: a
                             learned value the thermal-learning store keeps

EXPECTED RESULT at d1adf2a4 (defect present): on both unsensed arms
slab_after is room + 1.0 while slab_before had risen above it, scale_after
equals scale_before, no storage key names the slab, and VERDICT prints
`slab_estimate=lost null_control_scale=kept`. On the sensed arms slab_after
is what the floor-return reading seeds, with or without a restart. A tree
that restores the estimate prints `slab_estimate=kept`. Exit 1 means the
control itself was lost and the slab reading says nothing.
"""

from __future__ import annotations

import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone

from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry

import heatpump_optimizer as integration
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import _ctx_of
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util

ROOM_C = 21.0
LEARNED_SCALE = 1.23  # off the 1.0 a fresh install starts from
LEARNED_SAMPLES = 20
T0 = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
RUN_MINUTES = (0, 15, 30, 45, 60)  # the cycles before the restart
OFFLINE_MINUTES = 2  # a short restart, far inside the issue's 6-12 h


class LoopHass(FakeHass):
    """FakeHass whose tasks run, as Home Assistant's do.

    ``FakeHass.async_create_task`` closes the coroutine, so the coordinator's
    twelve setup loaders never read the storage under it and every persisted
    value would read as lost: the null control fails under the plain stub.
    """

    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


def _hass(sensed: bool) -> FakeHass:
    hass = LoopHass()
    hass.states.set("sensor.indoor", FakeState(str(ROOM_C)))
    hass.states.set("sensor.outdoor", FakeState("-2.0"))
    if sensed:
        hass.states.set("sensor.floor_return", FakeState("27.0"))
    start = T0.replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (start + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
        for h in range(48)
    ]}))
    return hass


def _data(sensed: bool) -> dict:
    data = {
        "price_source": "entity",
        "price_entity": "sensor.prices",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    }
    if sensed:
        data[const.CONF_FLOOR_RETURN_TEMP_ENTITY] = "sensor.floor_return"
    return data


async def _settle(coord) -> None:
    """Let the setup loaders land before anything is read."""
    pending = list(coord._background_tasks)
    if pending:
        await asyncio.wait(pending, timeout=10.0)


def _read(coord) -> tuple[float, float | None, float]:
    state = _ctx_of(coord)._current_state
    battery = (coord.data or {}).get("battery") or {}
    return round(state.slab_temperature, 3), battery.get("stored_energy_kwh"), coord._learned.house_heat_loss_scale


async def _arm(path: str, sensed: bool) -> dict:
    storage._reset_store_disk()
    dt_util.freeze(T0)
    hass = _hass(sensed)
    entry = FakeEntry(data=_data(sensed), entry_id=f"intake4239_{path}_{int(sensed)}")
    assert await ha_setup_entry(integration, hass, entry)
    coord = entry.runtime_data
    await _settle(coord)
    # The running install: the cycle itself advances the estimate (unsensed:
    # from the plan's own prediction, `_propagated_slab`), nothing is set by hand.
    for minute in RUN_MINUTES:
        dt_util.freeze(T0 + timedelta(minutes=minute))
        await coord.async_refresh()
    # A learned parameter off its default, written by the production save.
    coord._learned.house_heat_loss_scale = LEARNED_SCALE
    coord._learned.house_heat_loss_samples = LEARNED_SAMPLES
    await coord._learned.async_save()
    before = _read(coord)

    assert await ha_unload_entry(integration, hass, entry)
    disk = json.dumps(storage._DISK)
    dt_util.freeze(T0 + timedelta(minutes=RUN_MINUTES[-1] + OFFLINE_MINUTES))
    if path == "restart":
        hass = _hass(sensed)
    entry2 = FakeEntry(data=_data(sensed), entry_id=entry.entry_id)
    assert await ha_setup_entry(integration, hass, entry2)
    coord2 = entry2.runtime_data
    assert coord2 is not coord
    await _settle(coord2)
    await coord2.async_refresh()
    after = _read(coord2)
    await ha_unload_entry(integration, hass, entry2)
    return {
        "path": path, "floor_return_sensor": sensed,
        "slab_before": before[0], "slab_after": after[0],
        "kwh_before": before[1], "kwh_after": after[1],
        "scale_before": before[2], "scale_after": after[2],
        "slab_key_on_disk": "slab" in disk,
        "stores_on_disk": len(storage._DISK),
    }


def main() -> int:
    try:
        rows = [asyncio.run(_arm(path, sensed))
                for sensed in (False, True) for path in ("restart", "reload")]
    finally:
        dt_util.freeze(None)
    for row in rows:
        print("RESULT " + " ".join(f"{k}={v}" for k, v in row.items()))
    unsensed = [r for r in rows if not r["floor_return_sensor"]]
    lost = all(abs(r["slab_after"] - (ROOM_C + 1.0)) < 1e-6 and r["slab_before"] - r["slab_after"] > 1.0
               for r in unsensed)
    control = all(r["scale_after"] == LEARNED_SCALE == r["scale_before"] for r in rows)
    print(f"VERDICT slab_estimate={'lost' if lost else 'kept'} "
          f"null_control_scale={'kept' if control else 'LOST'}")
    return 0 if control else 1  # the control decides: a lost control voids the reading


if __name__ == "__main__":
    sys.exit(main())
