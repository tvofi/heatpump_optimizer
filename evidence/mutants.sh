D=$1; WT=$2
run(){ python3 $D/mut_driver.py $WT "$@"; }
run emitter 207 'emitter=zone_emitters.get(zone)' 'emitter=None'
run combi_type 71 'return value if' 'return DEFAULT_DHW_COMBI_TANK_TYPE if'
run wood_coil 184 'wood_coil=p.dhw_coil_active' 'wood_coil=False'
run room_host 192 'host="upper_zone"' 'host="heat_pump"'
run four_way_mid 113 'any(dst == "mixing_valve" for src, dst in b.edges if src == tank)' 'True'
run boiler_host 160 'host="wood_tank"' 'host="heat_pump"'
run boiler_role 161 'role="boiler_charging"' 'role=None'
run dhwpump_host 186 'host="dhw_tank"' 'host="heat_pump"'
run pv_host 194 'host="heat_pump"' 'host="upper_zone"'
run CONTROL_exchanger 182 'exchanger="coil"' 'exchanger="jacket"'
