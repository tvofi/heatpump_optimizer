"""Houses where every write is taken at once, kinds the builder's null matrix has not: the full command log. usage: null3.py shard out.json"""
import asyncio, itertools, json, random, sys, rig
from rig import FakeState
SH=int(sys.argv[1]); out={}
F=lambda v,lo,hi,st,u: FakeState(v,unit=u,attributes={"min":lo,"max":hi,"step":st})
cl=lambda t=22.0: FakeState("heat",attributes={"temperature":t,"current_temperature":20.0,"min_temp":15,"max_temp":30,"target_temp_step":0.5})
Z=[{"group_id":f"g{k}","label":f"g{k}","thermal_mass_kwh_per_k":3.0+k} for k in range(2)]
POWER=["switch.hp","climate.hp","input_boolean.hp",None]
VALVE={"number .1":({}, {"number.valve":F("22.0",15,30,0.1,"°C")}),"climate":({"mixing_valve_write_entity":"climate.valve"},{"climate.valve":cl()}),
       "input_number F":({"mixing_valve_write_entity":"input_number.valve"},{"input_number.valve":F("72",59,86,1,"°F")}),
       "flow":({"mixing_valve_write_target_kind":"flow"},{"number.valve":F("30",15,55,0.5,"°C")})}
HOUSE={"plain":{},"combi":{"combi_store":True,"buffer_tank_volume":500.0},"second source":{"hybrid_source_enabled":True,"hybrid_source_cost":1.2,"hybrid_source_capacity_kw":9.0},
       "on/off compressor":{"compressor_modulation":"on_off"},"two zones":{"two_zone_mode":"on"},"groups+guard":{"zone_groups":Z,"peak_guard_enabled":True},"frost hold":{"frost_hold":True},
       "buffer+pump":{"buffer_tank_volume":750.0,"space_circulation_pump_entity":"switch.circ"}}
CURVE={"persistent":{"heat_curve_target_kind":"persistent"},"offset":{"heat_curve_target_kind":"offset"}}
SP={"return":{"space_setpoint_unit":"return"},"indoor":{"space_setpoint_unit":"indoor"}}
rows=list(itertools.product(POWER,VALVE,HOUSE,CURVE,SP,("control","observe")))
random.Random(7).shuffle(rows); rows=rows[:160][SH::2]
for i,(p,v,h,c,s,d) in enumerate(rows):
    rnd=random.Random(str((p,v,h,c,s,d))); duties="".join(x*rnd.choice((1,2,3,4)) for x in rnd.choices("ds-sb-",k=30))[:40]
    def tune(co,ha,rnd=rnd,v=v):
        r=co._optimization_result; n=len(r.timestamps)
        r.valve_target_schedule=[rnd.choice((20.0,21.3,24.0,23.7)) for _ in range(n)]; r.displace_schedule=[float(rnd.choice((-2,0,1,3))) for _ in range(n)]
        r.optimal_setpoints=[rnd.choice((20.0,21.0,21.5)) for _ in range(n)]
        for e,x in VALVE[v][1].items(): ha.states.set(e,x)
        ha.states.set("switch.circ",FakeState("on"))
    try: r=asyncio.run(rig.run(kind=p,duty=d,hours=4,duties=duties,interval=rnd.choice((15,30,60)),cfg={**VALVE[v][0],**HOUSE[h],**CURVE[c],**SP[s]},tune=tune)); x=r["log"]
    except Exception as e: x="ERR "+repr(e)[:200]
    out[" | ".join(map(str,(p,v,h,c,s,d)))]=x
json.dump(out,open(sys.argv[2],"w"))
