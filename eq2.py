"""second set: horizons of 24 h, and table rows that could move a plan. usage: eq2.py k n [nudge]"""
import os,sys; os.environ["NN"]="48"; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eq; from eq import *
eq.H.clear(); g2=G("direct","slab"); g2r=G("slab","direct")
COLD=dict(warm=-9.0)
h("spike 2fl",{**VAL,**em(F,F)},w=dict(price="spike")); h("spike g2",VAL,g=g2,w=dict(price="spike")); h("stove 2fl",{**VAL,**em(R,F)},w=dict(stove=1)); h("stove g2",VAL,g=g2,w=dict(stove=1))
h("g4 slabs cold read",VAL,g=G("slab","slab","slab","slab"),w=dict(warm=-22.0)); h("g4 slabs cold nv",{},g=G("slab","slab","slab","slab"),w=dict(warm=-22.0)); h("huge g3 cold",{},g=G("slab","direct","none"),w=dict(price="huge",warm=-20.0))
h("unknown prices g2",VAL,g=g2,w=dict(known=True,warm=-9.0)); h("source capped 2fl cold",{**VAL,**em(R,F)},w=dict(src=True,warm=-20.0)); h("source capped g3 cold",VAL,g=G("slab","direct","none"),w=dict(src=True,warm=-20.0))
h("dhw g3 cold",{**VAL,"dhw_enabled":True},g=G("slab","direct","none"),w=COLD); h("combi 2fl cold",{**VAL,**em(R,F),"dhw_enabled":True,"buffer_tank_volume":400.0},p=dict(one_store=True,dhw_effectiveness=.85),w=COLD)
h("wood joined g2 cold",{**VAL,**W,"tank_coupling":"joined","pump_inlet":"joining_pipe"},g=g2,w=COLD); h("cut g3 cold",VAL,g=G("slab","direct","none"),w=dict(budget=True,warm=-9.0)); h("cut dhw 2fl",{**VAL,**em(R,F),"dhw_enabled":True},w=dict(budget=True,warm=-9.0))
# rows of the body's table that change what a solve reads
band=dict(comfort_temp_night=20.0,comfort_temp_night_weekend=19.5,comfort_temp_day=21.0,min_temp=19.5)
for v,vc in (("read",VAL),("nv",{})):
    h(f"ROW own min weekend night {v}",vc,g=G("direct","direct",comfort_min_c=20.0,comfort_night_c=20.0),o=band)
h("ROW null own min, no weekend night",VAL,g=G("direct","direct",comfort_min_c=20.0,comfort_night_c=20.0),o={**band,"comfort_temp_night_weekend":None})
h("ROW null editor zones weekend night",VAL,g=G("direct","direct",from_house=True,comfort_day_c=21.0,comfort_night_c=20.0),o=band)
WR=dict(valve_flow_written=True,emitter_evidence=0.5)
h("ROW written flow radiator groups frost",{**MAN,"lower_floor_emitter":R},g=G("direct","direct"),p=WR,w=dict(warm=-18.0)); h("ROW written flow radiator groups mild",{**MAN,"lower_floor_emitter":R},g=G("direct","direct"),p=WR,w=dict(warm=3.0))
h("ROW null written flow, house told floor",{**MAN,"lower_floor_emitter":F},g=G("direct","direct"),p=WR,w=dict(warm=-18.0)); h("ROW null written flow slab group",{**MAN,"lower_floor_emitter":F},g=g2,p=WR,w=dict(warm=-18.0))
if __name__=="__main__":
    k,n=int(sys.argv[1]),int(sys.argv[2]); nudge=float(sys.argv[3]) if len(sys.argv)>3 else 0.0
    for name in list(H)[k::n]:
        try: o,res=solve(H[name],nudge); got=flat(res); got.pop("solve_time_ms",None); z=res.zone_temps; more={a:[round(min(v),3),round(float(np.mean(v)),3)] for a,v in z.items()}
        except Exception as e: got={"error":f"{type(e).__name__}: {e}"}; res=None; more={}
        print(json.dumps([name,got,0,None if res is None else [float(np.sum(res.power_schedule)),float(res.predicted_cost),res.work_dropped and str(res.work_dropped),more]]),flush=True)
