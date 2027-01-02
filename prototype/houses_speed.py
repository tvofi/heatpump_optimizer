"""Kinds of house behind a valve, from the setup's options: name -> (two zones, hot water, config, state, edit)."""
V={"mixing_valve_mode":"manual","buffer_max_temperature":70.0}
W={**V,"wood_tank_top_entity":"sensor.wood_top","wood_tank_volume":500.0}
S={"buffer_tank_temperature":32.0}; SW={**S,"wood_tank_temperature":55.0}
H={}
def add(n,l,cfg,st,two=True,dhw=False,edit=None): H[f"{n} {l} l"]=(two,dhw,{**cfg,"buffer_tank_volume":float(l)},st,edit)
for l in (10,20,35,60,100,200,750): add("one tank",l,V,S)
for l in (10,35,100): add("one tank, one zone",l,V,S,two=False)
for l in (10,35): add("one tank, hot water",l,V,S,dhw=True)
for l in (10,35,60,100,200,750): add("two tanks",l,W,SW)
for l in (35,100): add("two tanks, one zone",l,W,SW,two=False)
for l in (35,100): add("two tanks, hot water",l,W,SW,dhw=True)
for l in (35,100,200,750): add("joined tanks",l,{**W,"tank_coupling":"joined","pump_inlet":"joining_pipe"},SW)
for l in (35,): add("slab shunt",l,{**V,"topology_layout":"slab_shunt"},S)
for l in (10,35): add("upper valved, slab direct",l,{**V,"topology_layout":"valve_upper_direct_slab"},S)
for l in (35,): add("valve set by the plan",l,{**V,"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.valve_write"},S)
for l in (10,35): add("COP map",l,V,S,edit="map")
for l in (100,200): add("two tanks, COP map",l,W,SW,edit="map")
for l in (35,): add("bent emitters",l,V,S,edit="bend")
for l in (35,): add("three zones",l,V,S,edit="groups")
for l in (100,): add("two tanks, three zones",l,W,SW,edit="groups")
for l in (35,60,750): add("second source",l,V,S,edit="source")
for l in (35,100): add("wood coil",l,{**W,"dhw_wood_coil_enabled":True},SW,dhw=True)
CB={"dhw_enabled":True,"mixing_valve_mode":"manual","buffer_max_temperature":70.0}
ST={"buffer_tank_temperature":50.0}
for m in ("layered","uniform","tank_in_tank"):
    add(f"combi store, {m.replace('_',' ')}",300,{**CB,"combi_store":m},ST,dhw=True)
add("combi store, layered, one zone",300,{**CB,"combi_store":"layered"},ST,two=False,dhw=True)
add("pump on or off only",35,{**V,"compressor_modulation":"on_off"},S)
add("four-way valve, two tanks",100,{**W,"topology_layout":"two_tank_4way"},SW)
