R={"param_overrides":{"slab_thermal_mass":0.5}}
def tank(l,tz,dhw=True,cfg=None,**m):
    return {"two_zone":tz,"dhw":dhw,"config_overrides":{"mixing_valve_mode":"manual","buffer_max_temperature":70.0,**(cfg or {}),"buffer_tank_volume":float(l)},"state_overrides":{"buffer_tank_temperature":32.0},**m}
C={"clamp_planned_levels":True}; PV={"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.valve_write"}
H={
 "leaky":{"param_overrides":{"slab_thermal_mass":0.3,"heat_loss_coefficient":0.28}},
 "rad200":tank(200,False,**R),
 # my own ten
 "o1 heavy slab, 150 l, peak":tank(150,False,param_overrides={"slab_thermal_mass":12.0},opt_overrides={"peak_price_per_kw":30.0,"peak_threshold_kw":4.0,"baseline_load_kw":1.5}),
 "o2 two zones, rad, onoff, 300 l":tank(300,True,opt_overrides=C,**R),
 "o3 one zone, rad, onoff, 80 l":tank(80,False,False,opt_overrides=C,**R),
 "o4 leaky small pump, extreme":{"price_profile":"winter_extreme","param_overrides":{"slab_thermal_mass":0.6,"heat_loss_coefficient":0.2,"max_electrical_power":3.0}},
 "o5 two zones, shoulder, starts, 250 l":tank(250,True,price_profile="shoulder",weather_profile="shoulder",opt_overrides={"cycling_cost":0.5}),
 "o6 one zone, mild, onoff":{"weather_profile":"winter_mild","opt_overrides":C},
 "o7 two zones, mild, onoff, hot water":{"two_zone":True,"weather_profile":"winter_mild","opt_overrides":C},
 "o8 narrow prices, 500 l, set valve":tank(500,False,True,PV,price_profile="winter_narrow"),
 "o9 two zones, onoff, rad, 120 l":tank(120,True,False,opt_overrides=C,**R),
 "o10 floor, onoff, extreme, no hw":{"dhw":False,"price_profile":"winter_extreme","opt_overrides":C},
 "o11 two zones, leaky, narrow":{"two_zone":True,"price_profile":"winter_narrow","param_overrides":{"slab_thermal_mass":2.0}},
}
