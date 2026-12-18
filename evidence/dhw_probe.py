import sys
from dataclasses import replace
from types import SimpleNamespace as NS
from heatpump_optimizer import heat_price as hp, thermal_model as tm
for der in (0.0, 0.2):
    tp = tm.ThermalParameters.from_config({"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "heat_pump_cop_partload_derate": der})
    for dhw in ([0.0]*4, [0.0, 0.0, 3.0, 0.0]):
        r = NS(space_cop=[2.7125, 2.566, 2.5375, 2.45], power_schedule=[4.0, 1.4, 0.0, 0.0], dhw_power_schedule=dhw, prices=[0.4,1.2,0.3,1.6])
        c = hp.space_heat_cops(r, tp, tm.partload_factor)
        print(f"derate={der} dhw={dhw} space_heat_cops={[round(x,4) for x in c]} chart={hp.heat_prices(r.prices, c, 4, False)}")
