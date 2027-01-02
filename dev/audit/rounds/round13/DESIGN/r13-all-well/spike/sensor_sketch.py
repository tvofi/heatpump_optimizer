"""How much the sensor costs in the code base, measured: the sketch of it put into a scratch checkout, with its payment.

Not production code: the sketch exists to be counted by tests/structure.py and to be run on the recorded payloads.

usage: python3 sensor_sketch.py <scratch checkout at the base> [only-the-sensor]
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(sys.argv[1])
COMP = ROOT / "custom_components" / "heatpump_optimizer"
HERE = pathlib.Path(__file__).resolve().parent
PAY = len(sys.argv) < 3

CLASS = '''class AllWellSensor(HeatPumpOptimizerSensorBase):
    """How the house is, in one line (ADR-R13-011): :func:`all_well.line` decides it, the translations say it."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(all_well.STATES)
    _unrecorded_attributes = frozenset({"because", "next_day", "hot_water_ready", "heating_next"})
    _key = _attr_translation_key = "all_well"

    @property
    def available(self) -> bool:
        """Also after a failed update: that is when the line has to say that it cannot see."""
        return True

    async def async_added_to_hass(self) -> None:
        """Written with each update, when a notice changes between two, and by a clock: a cycle that hangs sends nothing."""
        await super().async_added_to_hass()
        self.async_on_remove(self.hass.bus.async_listen("repairs_issue_registry_updated", self._again))
        self.async_on_remove(async_track_time_interval(self.hass, self._again, all_well.REREAD))

    @callback
    def _again(self, _event: Any) -> None:
        self.async_write_ha_state()

    def _standing(self) -> dict[str, tuple[dict[str, str], bool]]:
        """What stands, by the key of its text, with its placeholders and whether the owner ignores it."""
        return issues.standing(self.hass, self._entry.entry_id)

    def _named(self, cause: str) -> dict[str, Any]:
        """A cause as a card can name it: a notice with its text, an entity by its id, an input by its slot."""
        if (notice := self._standing().get(cause)) is not None:
            return {"notice": cause, "placeholders": notice[0]}
        return {"entity_id": cause} if "." in cause else {"input": cause}

    def _facts(self) -> all_well.Facts:
        coord, now = self.coordinator, dt_util.utcnow()
        config = coord.effective_config
        return all_well.facts(
            self._data(), config, {key: ignored for key, (_, ignored) in self._standing().items()}, now,
            answered=coord.last_update_success, limit_minutes=plan_stale_limit_minutes(config), planned=has_plan(self._data()),
            room_c=coord.measured_beside_floor(now)[0], gap=cold_gap(EntryConfig.from_mapping(config)),
            silent_rooms=tuple(room.entity_id for room in rooms.readings_of(coord) if rooms.usable_c(room) is None),
        )

    @property
    def native_value(self) -> str:
        return all_well.line(self._facts()).state

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Why, and the next day where a plan speaks for it."""
        facts = self._facts()
        return {
            "because": [self._named(cause) for cause in all_well.line(facts).because[:5]],
            **all_well.figures(self._data(), facts, dt_util.utcnow()),
        }


'''


def swap(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, (text.count(old), old[:70])
    return text.replace(old, new)


module = (HERE / "all_well.py").read_text("utf-8").replace("from custom_components.heatpump_optimizer.", "from .")
if "def has_plan" in (COMP / "entity.py").read_text("utf-8"):
    module = module[:module.index("def plan_speaks(")].rstrip() + "\n"
module = re.sub(r"#: The states that ask[^\n]*\nASKS[^\n]*\n", "", module)     # only the checks read it: the card has its own mark for each state
(COMP / "all_well.py").write_text(module, "utf-8")
sensor = (COMP / "sensor.py").read_text("utf-8")
before = len(sensor.splitlines())
sensor = swap(sensor, "class OptimizationScoreSensor(", CLASS + "class OptimizationScoreSensor(")
sensor = swap(sensor, "        OptimizationScoreSensor(coordinator, entry),\n", "        AllWellSensor(coordinator, entry),\n        OptimizationScoreSensor(coordinator, entry),\n")
sensor = swap(sensor, "from . import duty_ledger, duty_switch, hybrid_source,", "from . import all_well, duty_ledger, duty_switch, hybrid_source, issues,")
sensor = swap(sensor, "from homeassistant.core import HomeAssistant\n", "from homeassistant.core import HomeAssistant, callback\n")
sensor = swap(sensor, "from homeassistant.helpers.entity_platform import AddEntitiesCallback\n",
              "from homeassistant.helpers.entity_platform import AddEntitiesCallback\nfrom homeassistant.helpers.event import async_track_time_interval\nfrom homeassistant.util import dt as dt_util\n"
              if "import dt as dt_util" not in sensor else
              "from homeassistant.helpers.entity_platform import AddEntitiesCallback\nfrom homeassistant.helpers.event import async_track_time_interval\n")
sensor = swap(sensor, "    HeatPumpOptimizerCoordinator,\n    predicted_next_room_temp,\n", "    HeatPumpOptimizerCoordinator,\n    plan_stale_limit_minutes,\n    predicted_next_room_temp,\n")
sensor = swap(sensor, "from .ledger import savings_wait_reason\n", "from .ledger import savings_wait_reason\nfrom .notifier import cold_gap\n")
if " rooms," not in sensor[:4000]:
    sensor = swap(sensor, "from . import topology\n", "from . import rooms, topology\n")
if "def has_plan" in (COMP / "entity.py").read_text("utf-8"):
    sensor = swap(sensor, "from .entity import PayloadFlagMixin\n", "from .entity import PayloadFlagMixin, has_plan\n")
else:   # the message path's base does not hold the gates yet: one line stands in, outside the count of the sensor itself
    sensor = swap(sensor, "class AllWellSensor(", "has_plan = all_well.plan_speaks\n\n\nclass AllWellSensor(")
added = len(sensor.splitlines()) - before

if PAY:
    topo = (COMP / "topology.py").read_text("utf-8")
    start = sensor.index("FALLBACK_ENERGY_PRICE_PER_KWH = 1.0\n")
    start = sensor.rindex("\n\n", 0, start) + 2 if sensor[:start].rstrip().endswith("(#1226).") else start
    end = sensor.index("class SensorGapAdvisorSensor(")
    block = sensor[start:end]
    sensor = sensor[:start] + sensor[end:]
    for old, new in (("_numeric_samples", "numeric_samples"), ("_gap_energy_rate", "gap_energy_rate"), ("_gap_probe_terms", "gap_probe_terms")):
        block = re.sub(rf"(?<![\w.]){old}", new, block)
        sensor = re.sub(rf"(?<![\w.]){old}\(", f"topology.{new}(", sensor)
    block = block.replace("_as_float", "typed_number")
    topo = swap(topo, "from typing import Any, Final\n", "from typing import Any, Final, TypedDict\n")
    topo = swap(topo, "    buffer_cooling_rate_bounds,\n)", "    DEFAULT_DHW_MIN_TEMP,\n    DEFAULT_DHW_SETPOINT,\n    WATER_SPECIFIC_HEAT,\n    buffer_cooling_rate_bounds,\n    typed_number,\n)")
    topo = swap(topo, "def rank_sensor_gaps(", block + "def rank_sensor_gaps(")
    (COMP / "topology.py").write_text(topo, "utf-8")
    for name in ("WATER_SPECIFIC_HEAT", "DEFAULT_DHW_SETPOINT", "DEFAULT_DHW_MIN_TEMP"):      # an import nothing reads any more goes
        if len(re.findall(rf"\b{name}\b", sensor)) == 1:
            sensor = sensor.replace(f"    {name},\n", "")
    if len(re.findall(r"\bdhw_enabled_from_config\b", sensor)) == 1:
        sensor = sensor.replace("dhw_enabled_from_config, ", "")
    if len(re.findall(r"\bTypedDict\b", sensor)) == 1:
        sensor = sensor.replace(", TypedDict\n", "\n")
(COMP / "sensor.py").write_text(sensor, "utf-8")
print("sensor.py", before, "lines; the sensor adds", added, "; with the payment" if PAY else "; without the payment", len(sensor.splitlines()))
print("topology.py", len((COMP / "topology.py").read_text("utf-8").splitlines()), "lines; all_well.py", len((COMP / "all_well.py").read_text("utf-8").splitlines()))
