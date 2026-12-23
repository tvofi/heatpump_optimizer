"""D6-s6-06: the documented steps driven through the real options flow. Metric: after the step, is the feature on / rule accepted.
Run from a tree root with PYTHONPATH=tests/hastub:tests:custom_components."""
import asyncio, logging
logging.disable(logging.CRITICAL)
from harness import FakeHass, FakeEntry
from heatpump_optimizer import config_flow as CF, thermal_model as TM, grid_fee as GF, const as K
def run(data, page, inp):
    h=FakeHass({}); e=FakeEntry(data=data)
    h.config_entries.entries.append(e)
    async def go():
        f=CF.HeatPumpOptimizerOptionsFlow(e); f.hass=h
        r=await getattr(f,"async_step_"+page)(None)
        r2=await getattr(f,"async_step_"+page)(dict(inp, after_save="close"))
        return r, r2
    r,r2=asyncio.run(go())
    return r, r2, {**e.data, **e.options, **(r2.get("data") or {})}
# hot water window save with hot water stored off
r,r2,cfg=run({"dhw_enabled":False},"hot_water",{"dhw_windows":"06:00-08:00"})
print("RESULT hotwater_page", r2["type"], r2.get("errors"), "windows_stored", cfg.get("dhw_windows"), "dhw_on", TM.dhw_enabled_from_config(cfg))
r,r2,cfg=run({},"hot_water",{"dhw_windows":"06:00-08:00"})
print("RESULT hotwater_page_null_nostored", "dhw_on", TM.dhw_enabled_from_config(cfg))
for key,val in (("upper_floor_heat_loss",0.13),("lower_floor_heat_loss",0.13),("upper_floor_area_ratio",0.65),("upper_floor_thermal_mass",4.0)):
    r,r2,cfg=run({},"thermal_model_zones",{key:val})
    print(f"RESULT zones_{key} stored={key in cfg} two_zone={TM.two_zone_from_config(cfg)} type={r2['type']} err={r2.get('errors')}")
for label,text in (("per_line_digit_then_time","Nov-Mar Mon-Fri = 0.1\n06:00-22:00 = 0.25"),("docs_example","Nov-Mar Mon-Fri 06:00-22:00 = 0.25"),
                  ("two_lines_dayfirst","06:00-22:00 = 0.25\nSat-Sun = 0.1"),("integer_then_time","Sat-Sun = 1\n06:00-22:00 = 0.25")):
    r,r2,cfg=run({},"grid_fees",{"grid_fee_mode":"rules","grid_fee_rules":text})
    print(f"RESULT fee_{label} type={r2['type']} errors={r2.get('errors')} problem={GF.spec_problem(text)}")
thr=sorted(__import__('heatpump_optimizer.mixing_valve',fromlist=['x']).THROTTLING_MODES)[0]
base={K.CONF_WOOD_FURNACE_ENABLED:True,K.CONF_WOOD_TANK_TOP_ENTITY:"sensor.a",K.CONF_MIXING_VALVE_MODE:thr}
for z in ("off","auto","on"):
    p=TM.ThermalParameters.from_config({**base,K.CONF_TWO_ZONE_MODE:z})
    print(f"RESULT two_tank zone_mode={z} modelled={p.two_tank_modelled}")
