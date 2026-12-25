"""Eight synthetic houses. truth = what the house is; stored = what the user entered."""
from common import *
def base(**k):
    d={"name":"H",c.CONF_TIBBER_TOKEN:"x",c.CONF_WEATHER_ENTITY:"weather.home",
       c.CONF_INDOOR_TEMP_ENTITY:"sensor.a",c.CONF_OUTDOOR_TEMP_ENTITY:"sensor.b"}
    d.update(k); return d
Z=dict(two_zone_mode="on",upper_floor_thermal_mass=3.0,lower_floor_thermal_mass=4.5,upper_floor_heat_loss=.10,lower_floor_heat_loss=.09,inter_zone_heat_transfer=.6,radiator_power_fraction=.4)
FULL=dict(heat_pump_switch_entity="switch.p",power_entity="sensor.pw",dhw_temp_entity="sensor.t")
H={
"1 floor heating, one zone, separate tank, modulating":base(**FULL,dhw_enabled=True,dhw_tank_volume=200.0),
"2 radiators, one zone, no hot water, on/off pump":base(dhw_enabled=False,compressor_modulation="on_off",heat_pump_switch_entity="switch.p"),
"3 two zones, buffer store, valve, separate tank":base(**FULL,**Z,dhw_enabled=True,buffer_tank_volume=500.0,buffer_tank_temp_entity="sensor.bt",mixing_valve_mode="manual"),
"4 combi tank, one zone":base(**FULL,dhw_enabled=True,buffer_tank_volume=750.0,buffer_tank_temp_entity="sensor.bt",dhw_combi_tank_enabled=True,dhw_combi_tank_type="internal_coil",mixing_valve_mode="manual"),
"5 wood furnace, two tanks, two zones, sun":base(**FULL,**Z,dhw_enabled=True,buffer_tank_volume=750.0,buffer_tank_temp_entity="sensor.bt",wood_furnace_enabled=True,wood_tank_volume=750.0,wood_tank_top_entity="sensor.wt",mixing_valve_mode="manual",pv_enabled=True,pv_peak_kw=8.0,heat_curve_displace_entity="number.curve"),
}
ZL=dict(two_zone_mode="on",upper_floor_thermal_mass=4.0,lower_floor_thermal_mass=9.0,upper_floor_heat_loss=.12,lower_floor_heat_loss=.08,inter_zone_heat_transfer=.4,radiator_power_fraction=.5)
H.update({
"6 old leaky house, radiators, hot water, on/off":base(**FULL,dhw_enabled=True,dhw_tank_volume=300.0,compressor_modulation="on_off",house_heat_loss_coefficient=.28,house_thermal_mass=8.0,slab_thermal_mass=1.0,slab_heat_transfer=1.5,heat_pump_max_power=8.0,heat_pump_min_power=3.0,heat_pump_cop_nominal=3.0,wind_sensitivity_factor=.05),
"7 small new house, floor heating, large windows":base(**FULL,dhw_enabled=True,dhw_tank_volume=180.0,house_heat_loss_coefficient=.07,house_thermal_mass=12.0,slab_thermal_mass=9.0,heat_pump_max_power=2.5,heat_pump_min_power=.4,window_area=25.0,heat_pump_cop_nominal=4.5),
"8 two floors, heavy slab, buffer, no valve":base(**FULL,**ZL,dhw_enabled=True,dhw_tank_volume=250.0,buffer_tank_volume=300.0,buffer_tank_temp_entity="sensor.bt",mixing_valve_mode="none",heat_pump_max_power=5.0),
"9 combi tank with valve, two floors":base(**FULL,**Z,dhw_enabled=True,buffer_tank_volume=500.0,buffer_tank_temp_entity="sensor.bt",dhw_combi_tank_enabled=True,dhw_combi_tank_type="internal_coil",mixing_valve_mode="manual"),
"10 radiators, one zone, buffer with valve":base(**FULL,dhw_enabled=True,dhw_tank_volume=200.0,buffer_tank_volume=750.0,buffer_tank_temp_entity="sensor.bt",mixing_valve_mode="manual",house_heat_loss_coefficient=.2,slab_thermal_mass=1.0,slab_heat_transfer=1.5),
})
CLIM={"1":"winter_cold","2":"winter_cold","3":"winter_mild","4":"winter_cold","5":"winter_mild","6":"winter_mild","7":"winter_cold","8":"winter_cold","9":"winter_mild","10":"winter_cold"}
