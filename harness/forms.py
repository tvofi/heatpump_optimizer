"""Reviewer's own harness (review of b264afde). Usage: python3 forms.py <worktree> <out.json>
Enumerates every options page + wizard page over a pairwise setup matrix; plays a browser on each page."""
import sys, os, json, asyncio, itertools, random, logging, copy
root, out = sys.argv[1], sys.argv[2]
sys.path[:0] = [root+"/tests/hastub", root+"/tests", root+"/custom_components"]
os.chdir(root); logging.disable(logging.CRITICAL)
import voluptuous as vol
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow as cf, const as c
from heatpump_optimizer.const import *
BASE = {"name":"H","price_source":"entity",CONF_PRICE_ENTITY:"sensor.price","weather_entity":"weather.home"}
A={}
def ax(n,*levels): A[n]=levels
ax("dhw",{}, {CONF_DHW_TANK_VOLUME:200,CONF_DHW_WINDOWS:"05:00-07:00"}, {CONF_DHW_ENABLED:False,CONF_DHW_WINDOWS:"05:00-07:00"}, {CONF_DHW_ENABLED:True})
ax("days",{}, {k:"06:00-08:00" for k in CONF_DHW_WINDOWS_DAY}, {**{k:"06:00-08:00" for k in CONF_DHW_WINDOWS_DAY},CONF_DHW_WINDOWS_BY_DAY:False}, {CONF_HOLIDAY_DHW_WINDOWS:"08:00-10:00",CONF_DHW_WINDOWS_BY_DAY:True})
W={CONF_VALVE_OUTLET_TEMP_ENTITY:"sensor.v",CONF_WOOD_TANK_TOP_ENTITY:"sensor.wt",CONF_WOOD_TANK_BOTTOM_ENTITY:"sensor.wb",CONF_EXTERNAL_HEAT_ENTITY:"binary_sensor.ex",CONF_WOOD_PRICE_SEK_M3:900}
ax("wood",{}, {CONF_WOOD_FURNACE_ENABLED:True}, {CONF_WOOD_FURNACE_ENABLED:True,**W}, {CONF_WOOD_FURNACE_ENABLED:False,**W})
H={CONF_HYBRID_SOURCE_COST:1.2,CONF_HYBRID_SOURCE_COST_ENTITY:"sensor.hc",CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY:"switch.ha"}
V={CONF_MIXING_VALVE_WRITE_ENTITY:"number.mv",CONF_MIXING_VALVE_TARGET_ENTITY:"number.mt","mixing_valve_mode":"manual","buffer_tank_volume":750.0}
ax("hyb",{}, {CONF_HYBRID_SOURCE_ENABLED:True}, {CONF_HYBRID_SOURCE_ENABLED:True,**H,**V}, {CONF_HYBRID_SOURCE_ENABLED:False,**H})
kinds=[o for row in cf._OPTION_FIELDS if row.key=="room_source_a_kind" for o in [x if isinstance(x,str) else x["value"] for x in (row.widget.config["options"] if isinstance(row.widget.config,dict) else row.widget.config.options)]]
RS=lambda s,k,f:{f"room_source_{s}_kind":k,**({r.key:("binary_sensor.%s"%r.key if 'flag' in r.key else "sensor.%s"%r.key) if r.default is cf._STORED else 1.5 for r in cf._OPTION_FIELDS if r.key.startswith(f"room_source_{s}_") and r.when and (r.default is cf._STORED or 'Suggested' in type(r.default).__name__ or r.default is getattr(cf,'_SUGGESTED',0))} if f else {})}
for s in "ab": ax("rs"+s,{}, *[RS(s,k,f) for k in kinds for f in (0,1)])
SP={CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY:"sensor.lo",CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY:"sensor.hi",CONF_SPACE_SETPOINT_HIGH_LIMIT_C:50}
U=sorted(SPACE_SETPOINT_WATER_UNITS)
ax("sp",{},*[{CONF_SPACE_SETPOINT_UNIT:u,"space_setpoint_entity":"number.sp",**SP} for u in U],SP)
ax("switch",{}, {CONF_HEAT_PUMP_SWITCH_ENTITY:"switch.hp",CONF_FROST_HOLD:False,CONF_FROST_HOLD_BELOW_C:2})
ax("mode",{}, {CONF_HEAT_PUMP_MODE_ENTITY:"select.mode",CONF_NO_COOLING_CIRCUIT:True})
ax("flow",{}, {CONF_FLOW_METER_ENTITY:"sensor.fl",CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY:"sensor.su",CONF_HEAT_PUMP_RETURN_TEMP_ENTITY:"sensor.re",CONF_POWER_ENTITY:"sensor.pw"}, {CONF_HOUSE_FLOW_METER_ENTITY:"sensor.hf",CONF_HOUSE_SUPPLY_TEMP_ENTITY:"sensor.hs",CONF_HOUSE_RETURN_TEMP_ENTITY:"sensor.hr"})
ax("zones",{}, *[{CONF_TWO_ZONE_MODE:m} for m in TWO_ZONE_MODES], {CONF_LOWER_FLOOR_TEMP_ENTITY:"sensor.lf",CONF_TWO_ZONE_MODE:TWO_ZONE_MODE_ON,CONF_UPPER_EMITTER:"radiator",CONF_LOWER_EMITTER:"floor"})
ax("ecl",{}, {CONF_ECL110_DISPLACE_SET_TOPIC:"a/b",CONF_ECL110_COMMAND_TOPIC:"a/c",CONF_ECL110_STATE_TOPIC:"a/d"}, {CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.curve"})
ax("grid",{}, {CONF_PEAK_TARIFF_ENABLED:True,CONF_PEAK_TARIFF_MONTHS:"Nov-Mar",CONF_PEAK_TARIFF_HOURS:"07:00-20:00",CONF_SILENT_MODE_WINDOWS:"22:00-06:00",CONF_GRID_FEE_RULES:"07:00-20:00 = 0.5"})
ax("thermal",{}, {CONF_COP_MAP:"-7 35 2.5\n7 35 4.0",CONF_HOUSE_THERMAL_MASS:9,CONF_HEAT_PUMP_MAX_OUTLET_TEMP:55,CONF_HEAT_PUMP_COP_PARTLOAD_DERATE:0.1}, {CONF_HOUSE_THERMAL_MASS:None,CONF_HYBRID_SOURCE_COST:None})
ax("cur","SEK","EUR","HUF")
names=list(A)
def pairwise(seed=7):
    rnd=random.Random(seed); need={(i,a,j,b) for i,j in itertools.combinations(range(len(names)),2) for a in range(len(A[names[i]])) for b in range(len(A[names[j]]))}
    rows=[[0]*len(names)]+[[l if k==i else 0 for k in range(len(names))] for i in range(len(names)) for l in range(1,len(A[names[i]]))]
    cov=lambda r:{(i,r[i],j,r[j]) for i,j in itertools.combinations(range(len(names)),2)}
    for r in rows: need-=cov(r)
    while need:
        s=rnd.choice(sorted(need)); best=None
        for _ in range(25):
            r=[rnd.randrange(len(A[n])) for n in names]; r[s[0]]=s[1]; r[s[2]]=s[3]; g=len(cov(r)&need)
            if best is None or g>best[0]: best=(g,r)
        rows.append(best[1]); need-=cov(best[1])
    return rows
def cfg(r):
    d=dict(BASE); cur="SEK"
    for n,l in zip(names,r):
        v=A[n][l]
        if n=="cur": cur=v
        else: d.update(v)
    return d,cur
def mk(d,cur):
    h=FakeHass(); h.config.currency=cur
    e=FakeEntry(data=dict(d),options={},entry_id="o",unique_id="u"); h.config_entries.entries.append(e)
    f=cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass=h; return f,e
def ser(o):
    if hasattr(o,"config"): return [type(o).__name__, ser(o.config)]
    if isinstance(o,dict): return {str(getattr(k,'value',k)):ser(v) for k,v in o.items()}
    if hasattr(o,"value") and hasattr(o,"name"): return o.value
    if isinstance(o,(list,tuple)): return [ser(x) for x in o]
    if isinstance(o,type): return o.__name__
    if isinstance(o,(str,int,float,bool,type(None))): return o
    return {k:ser(v) for k,v in vars(o).items()} if hasattr(o,"__dict__") else repr(o)
def is_sec(v): return hasattr(v,"schema") and isinstance(getattr(v.schema,"schema",None),dict)
def fields(s):
    o=[]
    for m,w in s.schema.items():
        if is_sec(w): o+= [(str(m.schema if hasattr(m,'schema') else m),*x[1:]) for x in fields(w.schema)]
        else:
            de=getattr(m,"default",vol.UNDEFINED); de=de() if callable(de) else de
            kind="default" if de is not vol.UNDEFINED and de is not None and not isinstance(de,vol.Undefined) else "suggested"
            val=de if kind=="default" else (getattr(m,"description",None) or {}).get("suggested_value") if isinstance(getattr(m,"description",None),dict) else None
            o.append((None,str(m.schema),type(m).__name__,kind,val,ser(w)))
    return o
def post(s,ch):
    """what a browser sends (shown values, blanks left out), then HA's refill of defaults"""
    fl={}
    for g,k,t,kind,val,w in fields(s):
        v=ch.get(k,val)
        if v is None or v=="" : # a blank box is left out; the schema refills its default
            if kind=="default": v=val
            else: continue
        (fl.setdefault(g,{}) if g else fl)[k]=v
    return fl
async def step(f,s,u=None):
    return await getattr(f,"async_step_"+s)(u)
async def play(d,cur,s,ch):
    f,e=mk(d,cur); r=await step(f,s)
    u=post(r["data_schema"],ch)
    try: r2=await step(f,s,u)
    except Exception as x: return "EXC "+type(x).__name__+str(x)[:80]
    if r2.get("errors"): return {"errors":r2["errors"]}
    return ser(r2.get("data") if r2.get("type")=="create_entry" else dict(e.options))
steps=[]
for r in cf._OPTION_FIELDS:
    if r.step not in steps and r.step!="modbus_prefill": steps.append(r.step)
async def main():
    rows=pairwise(); res={"steps":steps,"n":len(rows),"forms":{},"null":{},"empty":{},"names":[]}
    seen={}
    for i,r in enumerate(rows):
        d,cur=cfg(r); res["names"].append(r)
        for s in steps:
            f,e=mk(d,cur)
            try: q=await step(f,s)
            except Exception as x: res["forms"][f"{i}/{s}"]="EXC "+repr(x)[:100]; continue
            fl=fields(q["data_schema"]); res["forms"][f"{i}/{s}"]=[ser(list(x)) for x in fl]
            res["null"][f"{i}/{s}"]=await play(d,cur,s,{})
            for g,k,t,kind,val,w in fl:
                if val in (None,"",False): continue
                key=json.dumps([s,k,ser(val),[x[1] for x in fl]],sort_keys=True,default=str)
                if key in seen: continue
                seen[key]=1
                res["empty"][f"{i}/{s}/{k}"]=await play(d,cur,s,{k:None})
    res["flips"]={}
    import harness
    SW={"wood":("building",CONF_WOOD_FURNACE_ENABLED,True,False,W),"hyb":("building",CONF_HYBRID_SOURCE_ENABLED,True,False,H),
        **{"sp"+u:("entities",CONF_SPACE_SETPOINT_UNIT,u,DEFAULT_SPACE_SETPOINT_UNIT,SP) for u in U}}
    for s_ in "ab":
        for k in kinds:
            v=RS(s_,k,1); v.pop(f"room_source_{s_}_kind")
            if v: SW["rs"+s_+k]=("building",f"room_source_{s_}_kind",k,next(x for x in kinds if x in("none","off")) if any(x in("none","off") for x in kinds) else None,v)
    for n,(s,k,on,off,slots) in SW.items():
        if n=="hyb": BASE.update({"mixing_valve_mode":"manual","buffer_tank_volume":750.0,CONF_WOOD_FURNACE_ENABLED:False})
        res["flips"][n+":on"]=await play({**BASE,**slots,**({k:off} if off is not None else {})},"SEK",s,{k:on})
        res["flips"][n+":off"]=await play({**BASE,**slots,k:on},"SEK",s,{k:off})
        for z in slots: res["flips"][n+":off+empty "+z]=await play({**BASE,**slots,k:on},"SEK",s,{k:off,z:None})
    from heatpump_optimizer import settings_index as si, assistant_flow as af
    tr=json.load(open(root+"/custom_components/heatpump_optimizer/strings.json"))
    res["index"]={}
    for i,r in enumerate(rows):
        d,cur=cfg(r); f,e=mk(d,cur)
        for x in si.index(si.pages_of(cf._MENU_NODES),cf._page_schema,{},f._current,f.hass,[d,{}]): res["index"][f"{i}/{x.step}/{x.key}"]=x.value
    # the AI assistant's save of a switch turned on over hidden stored slots
    ctx=cf.assistant_runtime(); res["asst"]={}
    for n,(s,k,on,off,slots) in SW.items():
        d={**BASE,**slots,**({k:off} if off is not None else {})}; f,e=mk(d,"SEK")
        cat=af.build_entry_catalog(f.hass,e,ctx,{})
        try: res["asst"][n]=[k in cat.items, ser(await af._prepare_review_pages(f,ctx,cat,{k:on},dict(f._current)))] if k in cat.items else ["not offered"]
        except Exception as x: res["asst"][n]="EXC "+repr(x)[:100]
    # refused submit walks
    res["walk"]={}
    async def walk(d,s,posts):
        f,e=mk(d,"SEK"); r=await step(f,s); tr_=[]
        for ch in posts:
            if r.get("data_schema") is None: break
            r=await step(f,s,post(r["data_schema"],ch)); tr_.append(ser(r.get("errors")))
        return [tr_,ser(dict(e.options))]
    days={k:"06:00-08:00" for k in CONF_DHW_WINDOWS_DAY}; D={**BASE,CONF_DHW_TANK_VOLUME:200,CONF_DHW_WINDOWS:"05:00-07:00",**days}; M=CONF_DHW_WINDOWS_DAY[0]
    res["walk"]["days hidden by a refused submit, shown again"]=await walk(D,"hot_water",[{CONF_DHW_WINDOWS_BY_DAY:False,CONF_DHW_WINDOWS:"bad"},{CONF_DHW_WINDOWS_BY_DAY:True,CONF_DHW_WINDOWS:"05:00-07:00"},{CONF_DHW_WINDOWS_BY_DAY:True}])
    res["walk"]["day revealed by a refused submit, then emptied"]=await walk({**D,CONF_DHW_WINDOWS_BY_DAY:False},"hot_water",[{CONF_DHW_WINDOWS_BY_DAY:True,CONF_DHW_WINDOWS:"bad"},{CONF_DHW_WINDOWS:"05:00-07:00",M:None}])
    res["walk"]["cleared text stays cleared"]=await walk(D,"hot_water",[{M:None,CONF_DHW_WINDOWS:"bad"},{CONF_DHW_WINDOWS:"05:00-07:00"}])
    res["walk"]["slot cleared on refused form, switch off then on"]=await walk({**BASE,CONF_WOOD_FURNACE_ENABLED:True,**W,CONF_HYBRID_SOURCE_ENABLED:False},"building",[{CONF_WOOD_TANK_TOP_ENTITY:None,CONF_HYBRID_SOURCE_ENABLED:True},{CONF_WOOD_FURNACE_ENABLED:False,CONF_HYBRID_SOURCE_ENABLED:True},{CONF_WOOD_FURNACE_ENABLED:True,CONF_HYBRID_SOURCE_ENABLED:False}])
    res["walk"]["empty then type a new one"]=await walk(D,"hot_water",[{CONF_DHW_WINDOWS:None,M:"bad"},{CONF_DHW_WINDOWS:"04:00-05:00",M:"06:00-07:00"}])
    json.dump(res,open(out,"w"),default=str,sort_keys=False); print("rows",len(rows),"steps",len(steps),"forms",len(res["forms"]),"empty",len(res["empty"]),"flips",len(res["flips"]))
asyncio.run(main())
