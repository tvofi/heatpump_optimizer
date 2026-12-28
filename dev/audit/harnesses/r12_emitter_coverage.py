"""R12-OWNER-EMITTER-CONDUCTANCE: every level of the D12 population, and what plays it.

One line per level of ``tools/audit/enumerate.py d12-cells``, one of four answers: ``row``, a closed-loop
row of r12_emitter_rows.py (ROWS) that plays it; ``null``, the emitters stand still for a named reason
(``emitters.evidence_stay``'s, or no_outlet, no_tank, no_pump_heat); ``void``, a window with it is
dropped and the position stays; ``none``, the learner does not read it.

usage: PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_coverage.py [--repo <checkout>]
``--repo``: the checkout whose population is read (default: the one this file is in).

The claim "every level is placed" is false where this exits 1: a level with no line of its own, a
line naming a row ROWS has not, or a ``null`` reason that is none of the above. Exit 2: the
population is unreadable."""
import argparse
import inspect
import os
import re
import subprocess
import sys
from pathlib import Path

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


HERE = Path(__file__).resolve()
ROOT = repo_root(__file__)
sys.path[:0] = [str(HERE.parent), *(str(ROOT / p) for p in ("tests/hastub", "tests", "custom_components"))]

from r12_emitter_rows import ROWS  # noqa: E402

from heatpump_optimizer.emitters import evidence_stay  # noqa: E402

PLACED = {
    "CONF_AWAY_PRESENCE_ENTITY=absent": ("none", "-", "no absence lowers the minimum the learner reads"),
    "CONF_AWAY_PRESENCE_ENTITY=present": ("none", "-", "no absence lowers the minimum the learner reads"),
    "CONF_BUFFER_ROOM_TEMP_ENTITY=absent": ("row", "measured", "the store's standing loss"),
    "CONF_BUFFER_ROOM_TEMP_ENTITY=present": ("row", "measured", "the store's standing loss"),
    "CONF_BUFFER_TANK_TEMP_ENTITY=absent": ("null", "no_tank", ""),
    "CONF_BUFFER_TANK_TEMP_ENTITY=present": ("row", "measured", ""),
    "CONF_COMPRESSOR_FREQ_ENTITY=absent": ("none", "-", "a write and its feedback"),
    "CONF_COMPRESSOR_FREQ_ENTITY=present": ("none", "-", "a write and its feedback"),
    "CONF_COP_ENTITY=absent": ("row", "measured measured_heat_low", "emitter_evidence.read takes the pump's heat through the model's COP, which this sensor teaches"),
    "CONF_COP_ENTITY=present": ("row", "measured measured_heat_low", "emitter_evidence.read takes the pump's heat through the model's COP, which this sensor teaches"),
    "CONF_DHW_DISINFECTION_SWITCH_ENTITY=absent": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_DISINFECTION_SWITCH_ENTITY=present": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_HYSTERESIS_ENTITY=absent": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_HYSTERESIS_ENTITY=present": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_INLET_ENTITY=absent": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_INLET_ENTITY=present": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_SETPOINT_ENTITY=absent": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_SETPOINT_ENTITY=present": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_TEMP_ENTITY=absent": ("row", "measured_hot_water", "hot water draws"),
    "CONF_DHW_TEMP_ENTITY=present": ("row", "measured_hot_water", "hot water draws"),
    "CONF_ENERGY_ENTITY=absent": ("none", "-", "the electric counter is not the learner's heat or draw"),
    "CONF_ENERGY_ENTITY=present": ("none", "-", "the electric counter is not the learner's heat or draw"),
    "CONF_EXTERNAL_HEAT_ENTITY=absent": ("row", "measured_fire_tank measured_fire_tank_unseen", "cycles with a fire or a warm wood tank are refused (the store freeze, wood_surplus_k)"),
    "CONF_EXTERNAL_HEAT_ENTITY=present": ("row", "measured_fire_tank measured_fire_tank_unseen", "cycles with a fire or a warm wood tank are refused (the store freeze, wood_surplus_k)"),
    "CONF_FLOOR_RETURN_TEMP_ENTITY=absent": ("none", "-", "seeds the slab estimate; the learner carries its own slab"),
    "CONF_FLOOR_RETURN_TEMP_ENTITY=present": ("none", "-", "seeds the slab estimate; the learner carries its own slab"),
    "CONF_FLOW_METER_ENTITY=absent": ("null", "no_pump_heat", "where no other meter and no power entity reads"),
    "CONF_FLOW_METER_ENTITY=present": ("row", "measured measured_heat_low", "the meter's heat"),
    "CONF_GRID_FEE_ENTITY=absent": ("none", "-", "fees are not in the balance"),
    "CONF_GRID_FEE_ENTITY=present": ("none", "-", "fees are not in the balance"),
    "CONF_HEAT_CURVE_DISPLACE_ENTITY=absent": ("none", "-", "a write"),
    "CONF_HEAT_CURVE_DISPLACE_ENTITY=present": ("none", "-", "a write"),
    "CONF_HEAT_ENERGY_ENTITY=absent": ("none", "-", "no counter"),
    "CONF_HEAT_ENERGY_ENTITY=present": ("none", "-", "a counter gives no heat per cycle: the model's at the measured draw stands, no_pump_heat without one"),
    "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY=absent": ("none", "-", "not read by the learner or its refusal"),
    "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY=present": ("none", "-", "not read by the learner or its refusal"),
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY=absent": ("none", "-", "not read by the learner or its refusal"),
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY=present": ("none", "-", "not read by the learner or its refusal"),
    "CONF_HEAT_PUMP_DEFROST_ENTITY=absent": ("none", "-", "no defrost signal"),
    "CONF_HEAT_PUMP_DEFROST_ENTITY=present": ("void", "-", "refused while it defrosts"),
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY=absent": ("none", "-", "not read by the learner or its refusal"),
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY=present": ("none", "-", "not read by the learner or its refusal"),
    "CONF_HEAT_PUMP_DUTY_ENTITY=absent": ("none", "-", "not read by emitter_evidence"),
    "CONF_HEAT_PUMP_DUTY_ENTITY=present": ("none", "-", "not read by emitter_evidence"),
    "CONF_HEAT_PUMP_FAULT_ENTITY=absent": ("none", "-", "no such signal"),
    "CONF_HEAT_PUMP_FAULT_ENTITY=present": ("void", "-", "refused while the pump is offline or faulted"),
    "CONF_HEAT_PUMP_MODE_ENTITY=absent": ("row", "measured_hot_water", "the plan's split stands in"),
    "CONF_HEAT_PUMP_MODE_ENTITY=present": ("row", "measured_hot_water", "splits space heating from hot water; cooling is refused"),
    "CONF_HEAT_PUMP_ONLINE_ENTITY=absent": ("none", "-", "no such signal"),
    "CONF_HEAT_PUMP_ONLINE_ENTITY=present": ("void", "-", "refused while the pump is offline or faulted"),
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY=absent": ("none", "-", "no flow-metered heat without it"),
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY=present": ("row", "measured measured_heat_low", "with a flow meter they make the metered heat"),
    "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY=absent": ("none", "-", "no flow-metered heat without it"),
    "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY=present": ("row", "measured measured_heat_low", "with a flow meter they make the metered heat"),
    "CONF_HEAT_PUMP_SWITCH_ENTITY=absent": ("none", "-", "a write"),
    "CONF_HEAT_PUMP_SWITCH_ENTITY=present": ("none", "-", "a write"),
    "CONF_HOLIDAY_CALENDAR_ENTITY=absent": ("none", "-", "no absence lowers the minimum the learner reads"),
    "CONF_HOLIDAY_CALENDAR_ENTITY=present": ("none", "-", "no absence lowers the minimum the learner reads"),
    "CONF_HOUSE_FLOW_METER_ENTITY=absent": ("none", "-", "the learner reads the house supply probe, not this flow"),
    "CONF_HOUSE_FLOW_METER_ENTITY=present": ("none", "-", "the learner reads the house supply probe, not this flow"),
    "CONF_HOUSE_POWER_ENTITY=absent": ("none", "-", "whole-house draw is not the pump's heat"),
    "CONF_HOUSE_POWER_ENTITY=present": ("none", "-", "whole-house draw is not the pump's heat"),
    "CONF_HOUSE_RETURN_TEMP_ENTITY=absent": ("none", "-", "not read by emitter_evidence"),
    "CONF_HOUSE_RETURN_TEMP_ENTITY=present": ("none", "-", "not read by emitter_evidence"),
    "CONF_HOUSE_SUPPLY_TEMP_ENTITY=absent": ("null", "no_outlet", "where the valve outlet probe is absent too"),
    "CONF_HOUSE_SUPPLY_TEMP_ENTITY=present": ("row", "measured", "emitter_evidence.read takes it as the outlet where there is no valve outlet probe"),
    "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY=absent": ("null", "second_source", "where the hybrid source is enabled"),
    "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY=present": ("null", "second_source", "where the hybrid source is enabled"),
    "CONF_HYBRID_SOURCE_COST_ENTITY=absent": ("null", "second_source", "where the hybrid source is enabled"),
    "CONF_HYBRID_SOURCE_COST_ENTITY=present": ("null", "second_source", "where the hybrid source is enabled"),
    "CONF_INDOOR_HUMIDITY_ENTITY=absent": ("row", "measured measured_heat_low", "humidity enters the model's COP, and so the pump's heat"),
    "CONF_INDOOR_HUMIDITY_ENTITY=present": ("row", "measured measured_heat_low", "humidity enters the model's COP, and so the pump's heat"),
    "CONF_INDOOR_TEMP_ENTITY=absent": ("row", "measured_one_thermometer", "with neither floor thermometer the position stays (no_cold_floor)"),
    "CONF_INDOOR_TEMP_ENTITY=present": ("row", "measured", "rooms in 0.5 K steps"),
    "CONF_LOWER_FAN_ENTITY=absent": ("none", "-", "fans without a reading are taken as running"),
    "CONF_LOWER_FAN_ENTITY=present": ("void", "-", "hours a fan reads off are refused"),
    "CONF_LOWER_FLOOR_TEMP_ENTITY=absent": ("row", "measured_one_thermometer", "with neither floor thermometer the position stays (no_cold_floor)"),
    "CONF_LOWER_FLOOR_TEMP_ENTITY=present": ("row", "measured", "rooms in 0.5 K steps"),
    "CONF_MIXING_VALVE_TARGET_ENTITY=absent": ("row", "measured", "the configured target stands in"),
    "CONF_MIXING_VALVE_TARGET_ENTITY=present": ("row", "measured", "the valve's target sets the curve the outlet is held against (diagnostics)"),
    "CONF_MIXING_VALVE_WRITE_ENTITY=absent": ("row", "measured large", "no written flow without it"),
    "CONF_MIXING_VALVE_WRITE_ENTITY=present": ("row", "measured_flow_write large_flow_write", "valve_flow_written needs it"),
    "CONF_OUTDOOR_TEMP_ENTITY=absent": ("row", "measured measured_cold", "the slab's settling and the valve curve"),
    "CONF_OUTDOOR_TEMP_ENTITY=present": ("row", "measured measured_cold", "the slab's settling and the valve curve"),
    "CONF_POWER_ENTITY=absent": ("null", "no_pump_heat", "where no thermal power entity or flow meter reads either"),
    "CONF_POWER_ENTITY=present": ("row", "measured measured_heat_low", "the measured draw, through the model's COP"),
    "CONF_PRICE_ENTITY=absent": ("none", "-", "prices are not in the balance"),
    "CONF_PRICE_ENTITY=present": ("none", "-", "prices are not in the balance"),
    "CONF_PV_EXPORT_PRICE_ENTITY=absent": ("none", "-", "prices are not in the balance"),
    "CONF_PV_EXPORT_PRICE_ENTITY=present": ("none", "-", "prices are not in the balance"),
    "CONF_PV_FORECAST_ENTITIES=absent": ("none", "-", "not in the balance"),
    "CONF_PV_FORECAST_ENTITIES=present": ("none", "-", "not in the balance"),
    "CONF_PV_PRODUCTION_ENTITY=absent": ("none", "-", "not in the balance"),
    "CONF_PV_PRODUCTION_ENTITY=present": ("none", "-", "not in the balance"),
    "CONF_ROOM_SOURCE_A_FLAG_ENTITY=absent": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_A_FLAG_ENTITY=present": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_A_POWER_ENTITY=absent": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_A_POWER_ENTITY=present": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_A_SURFACE_ENTITY=absent": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_A_SURFACE_ENTITY=present": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_B_FLAG_ENTITY=absent": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_B_FLAG_ENTITY=present": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_B_POWER_ENTITY=absent": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_B_POWER_ENTITY=present": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_B_SURFACE_ENTITY=absent": ("null", "second_source", "where the slot is set up"),
    "CONF_ROOM_SOURCE_B_SURFACE_ENTITY=present": ("null", "second_source", "where the slot is set up"),
    "CONF_SCENARIO_ENTITY=absent": ("none", "-", "changes the plan's targets"),
    "CONF_SCENARIO_ENTITY=present": ("none", "-", "changes the plan's targets"),
    "CONF_SOLAR_RADIATION_ENTITY=absent": ("none", "-", "the sun is not in the balance"),
    "CONF_SOLAR_RADIATION_ENTITY=present": ("none", "-", "the sun is not in the balance"),
    "CONF_SPACE_HYSTERESIS_ENTITY=absent": ("none", "-", "bounds a write"),
    "CONF_SPACE_HYSTERESIS_ENTITY=present": ("none", "-", "bounds a write"),
    "CONF_SPACE_PUMP_ENTITY=absent": ("row", "measured_stop large_stop floor_rad_strong_stop measured_night", "water stands and no entity says so"),
    "CONF_SPACE_PUMP_ENTITY=present": ("void", "-", "hours it reads off are refused"),
    "CONF_SPACE_SETPOINT_ENTITY=absent": ("none", "-", "a write"),
    "CONF_SPACE_SETPOINT_ENTITY=present": ("none", "-", "a write"),
    "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY=absent": ("none", "-", "bounds a write"),
    "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY=present": ("none", "-", "bounds a write"),
    "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY=absent": ("none", "-", "bounds a write"),
    "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY=present": ("none", "-", "bounds a write"),
    "CONF_THERMAL_POWER_ENTITY=absent": ("null", "no_pump_heat", "where no other meter and no power entity reads"),
    "CONF_THERMAL_POWER_ENTITY=present": ("row", "measured measured_heat_low", "the meter's heat"),
    "CONF_UPPER_FAN_ENTITY=absent": ("none", "-", "fans without a reading are taken as running"),
    "CONF_UPPER_FAN_ENTITY=present": ("void", "-", "hours a fan reads off are refused"),
    "CONF_VALVE_OUTLET_TEMP_ENTITY=absent": ("null", "no_outlet", "unless the house supply probe is mapped"),
    "CONF_VALVE_OUTLET_TEMP_ENTITY=present": ("row", "measured", ""),
    "CONF_VVC_PUMP_ENTITY=absent": ("row", "measured_hot_water", "hot water draws"),
    "CONF_VVC_PUMP_ENTITY=present": ("row", "measured_hot_water", "hot water draws"),
    "CONF_WOOD_TANK_BOTTOM_ENTITY=absent": ("row", "measured_fire", "a wood house without the tank's probes: the detector alone"),
    "CONF_WOOD_TANK_BOTTOM_ENTITY=present": ("row", "measured_fire_own measured_fire_tank", "cycles with a wood tank warmer than the pump's are refused"),
    "CONF_WOOD_TANK_TOP_ENTITY=absent": ("row", "measured_fire", "a wood house without the tank's probes: the detector alone"),
    "CONF_WOOD_TANK_TOP_ENTITY=present": ("row", "measured_fire_own measured_fire_tank", "cycles with a wood tank warmer than the pump's are refused"),
    "climate=shoulder": ("row", "measured large", ""),
    "climate=summer_cool": ("void", "-", "no draw to weigh"),
    "climate=summer_warm": ("void", "-", "no draw to weigh"),
    "climate=winter_cold": ("row", "measured_cold large_cold", ""),
    "climate=winter_mild": ("row", "measured large", ""),
    "combi_tank=external_station": ("null", "combi", "where the combi tank is enabled"),
    "combi_tank=internal_coil": ("null", "combi", "where the combi tank is enabled"),
    "combi_tank=tank_in_tank": ("null", "combi", "where the combi tank is enabled"),
    "compressor_modulation=auto": ("none", "-", "acts through the plan"),
    "compressor_modulation=modulating": ("none", "-", "acts through the plan"),
    "compressor_modulation=on_off": ("none", "-", "acts through the plan"),
    "emitter=floor": ("row", "one_floor floor_floor_strong", "one kind on both floors, each with its own slab or air"),
    "emitter=radiators": ("row", "one_rad rad_rad_strong", "one kind on both floors, each with its own slab or air"),
    "energy_unit=MWh": ("none", "-", "readings are converted before the learner"),
    "energy_unit=Wh": ("none", "-", "readings are converted before the learner"),
    "energy_unit=kWh": ("none", "-", "readings are converted before the learner"),
    "era=1960_1980": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "era=1980_2005": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "era=low_energy": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "era=post_2005": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "era=pre_1960": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "flow_unit=L/h": ("none", "-", "readings are converted before the learner"),
    "flow_unit=L/min": ("none", "-", "readings are converted before the learner"),
    "flow_unit=L/s": ("none", "-", "readings are converted before the learner"),
    "flow_unit=kg/h": ("none", "-", "readings are converted before the learner"),
    "flow_unit=kg/min": ("none", "-", "readings are converted before the learner"),
    "flow_unit=kg/s": ("none", "-", "readings are converted before the learner"),
    "flow_unit=m³/h": ("none", "-", "readings are converted before the learner"),
    "flow_unit=m³/s": ("none", "-", "readings are converted before the learner"),
    "foundation=crawlspace": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "foundation=heated_basement": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "foundation=none": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "grid_fee_mode=entity": ("none", "-", "fees are not in the balance"),
    "grid_fee_mode=none": ("none", "-", "fees are not in the balance"),
    "grid_fee_mode=rules": ("none", "-", "fees are not in the balance"),
    "ha_version_floor=2025.6.0": ("none", "-", "metadata"),
    "ha_version_typed=2026.12.3": ("none", "-", "metadata"),
    "heat_curve_target_kind=offset": ("none", "-", "acts through the plan"),
    "heat_curve_target_kind=persistent": ("none", "-", "acts through the plan"),
    "house_size=default": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "house_size=max": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "house_size=min": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "language=da": ("none", "-", "text only"),
    "language=de": ("none", "-", "text only"),
    "language=en": ("none", "-", "text only"),
    "language=fi": ("none", "-", "text only"),
    "language=nb": ("none", "-", "text only"),
    "language=sv": ("none", "-", "text only"),
    "layout=no_valve": ("null", "no_valve", "the draw is not held back"),
    "layout=single_tank_valve": ("row", "measured large one_floor one_rad_large", ""),
    "layout=slab_shunt": ("none", "-", "from_config drops it; the layout is the derived one"),
    "layout=two_tank_4way": ("row", "measured_4way large_4way one_rad_large_4way measured_fire_own", "one store; a warm wood tank of its own is refused"),
    "layout=valve_upper_direct_slab": ("row", "measured_direct large_direct", ""),
    "mixing_valve_mode=manual": ("row", "measured large one_floor one_rad_large", ""),
    "mixing_valve_mode=none": ("null", "no_valve", "the draw is not held back"),
    "mixing_valve_mode=smart_read": ("row", "measured large one_floor one_rad_large", ""),
    "mixing_valve_mode=smart_write": ("row", "measured_flow_write large_flow_write", ""),
    "operation_mode=auto": ("none", "-", "changes the plan's targets; the learner keeps the user's minimum"),
    "operation_mode=boost": ("none", "-", "changes the plan's targets; the learner keeps the user's minimum"),
    "operation_mode=comfort": ("none", "-", "changes the plan's targets; the learner keeps the user's minimum"),
    "operation_mode=economy": ("none", "-", "changes the plan's targets; the learner keeps the user's minimum"),
    "operation_mode=off": ("void", "-", "no draw to weigh"),
    "power_unit=MW": ("none", "-", "readings are converted before the learner"),
    "power_unit=W": ("none", "-", "readings are converted before the learner"),
    "power_unit=kW": ("none", "-", "readings are converted before the learner"),
    "power_unit=mW": ("none", "-", "readings are converted before the learner"),
    "price_shape=flat": ("none", "-", "prices are not in the balance"),
    "price_shape=shoulder": ("none", "-", "prices are not in the balance"),
    "price_shape=summer_negative": ("none", "-", "prices are not in the balance"),
    "price_shape=summer_typical": ("none", "-", "prices are not in the balance"),
    "price_shape=winter_extreme": ("none", "-", "prices are not in the balance"),
    "price_shape=winter_moderate": ("none", "-", "prices are not in the balance"),
    "price_shape=winter_narrow": ("none", "-", "prices are not in the balance"),
    "price_shape=winter_typical": ("none", "-", "prices are not in the balance"),
    "price_source=entity": ("none", "-", "prices are not in the balance"),
    "price_source=tibber": ("none", "-", "prices are not in the balance"),
    "pump_duty_mode=control": ("none", "-", "acts through the plan"),
    "pump_duty_mode=observe": ("none", "-", "acts through the plan"),
    "pump_duty_mode=off": ("none", "-", "acts through the plan"),
    "solar_source=open_meteo": ("none", "-", "the sun is not in the balance"),
    "solar_source=weather": ("none", "-", "the sun is not in the balance"),
    "space_setpoint_unit=flow": ("none", "-", "a write unit"),
    "space_setpoint_unit=indoor": ("none", "-", "a write unit"),
    "space_setpoint_unit=return": ("none", "-", "a write unit"),
    "structure=concrete_slab": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "structure=masonry": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "structure=timber_crawlspace": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "structure=timber_slab": ("row", "one_rad one_rad_large one_floor", "the house's figures set both ends of the emitters"),
    "tank_volume=default": ("row", "measured_hot_water", "the hot-water tank; its charges are kept out of the draw"),
    "tank_volume=max": ("row", "measured_hot_water", "the hot-water tank; its charges are kept out of the draw"),
    "tank_volume=min": ("row", "measured_hot_water", "the hot-water tank; its charges are kept out of the draw"),
    "temperature_unit=C": ("none", "-", "readings are converted before the learner"),
    "temperature_unit=F": ("none", "-", "readings are converted before the learner"),
    "temperature_unit=K": ("none", "-", "readings are converted before the learner"),
    "temperature_unit=degC": ("none", "-", "readings are converted before the learner"),
    "temperature_unit=degF": ("none", "-", "readings are converted before the learner"),
    "temperature_unit=°C": ("none", "-", "readings are converted before the learner"),
    "temperature_unit=°F": ("none", "-", "readings are converted before the learner"),
    "two_zone_mode=auto": ("row", "measured large floor_rad_strong", "zone keys present: two floors; with zone groups the stay zone_groups"),
    "two_zone_mode=off": ("row", "one_floor one_rad one_rad_mid one_rad_large", "with a stored flow target nobody writes the valve: it reads as hand-set (tests/features_model.py)"),
    "two_zone_mode=on": ("row", "measured large floor_rad_strong", "a house with zone groups is the stay zone_groups"),
    "valve_write_target=flow": ("row", "measured_flow_write large_flow_write", ""),
    "valve_write_target=indoor": ("row", "measured large", "the plan writes no flow: the valve reads as hand-set"),
    "wood_packing=loose": ("none", "-", "prices the wood; the learner reads no fuel"),
    "wood_packing=packed": ("none", "-", "prices the wood; the learner reads no fuel"),
    "wood_type=birch": ("none", "-", "prices the wood; the learner reads no fuel"),
    "wood_type=mixed": ("none", "-", "prices the wood; the learner reads no fuel"),
    "wood_type=pine": ("none", "-", "prices the wood; the learner reads no fuel"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=ROOT)
    repo = ap.parse_args().repo.resolve()
    x = subprocess.run([sys.executable, str(repo / "tools/audit/enumerate.py"), "d12-cells", "--repo", str(repo)],
                       capture_output=True, text=True)
    levels = re.findall(r"^level (\S+)", x.stdout, re.M)
    if x.returncode or not levels:
        print(f"UNREADABLE population: {(x.stderr or x.stdout).strip()}")
        return 2
    reasons = set(re.findall(r'\("(\w+)",', inspect.getsource(evidence_stay))) | {"no_outlet", "no_tank", "no_pump_heat"}
    lost = 0
    for level in levels:
        answer, what, note = PLACED.get(level, (None, "", ""))
        wrong = answer is None or (answer == "row" and not (what.split() and all(r in ROWS for r in what.split()))) \
            or (answer == "null" and what not in reasons)
        lost += wrong
        print(f"{'NOT PLACED' if wrong else answer} | {level} | {what} | {note}")
    print(f"RESULT levels={len(levels)} unplaced={lost} unit=count")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
