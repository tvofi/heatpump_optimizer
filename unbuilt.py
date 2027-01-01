"""The two kinds of house said never to be built, tried: each store in one zone, with and without hot water; and every sweep kind."""
import sys,itertools
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress
S=stress.SOLVE_SHAPES
combos=stress.sweep_combinations(); by={c["label"]:c for c in combos}
wood=[c for c in combos if "wood" in c["label"]]
n=0
for c,dhw,hours in itertools.product(wood,(False,True),(6,24)):
    cfg={k:v for k,v in c.get("config",{}).items()}
    for drop in (None,"mixing_valve_mode","buffer_tank_volume"):
        cf={k:v for k,v in cfg.items() if k!=drop}
        zg=S["zone-groups"]["config"]
        for two in (False,True):
            if not two: cf={k:v for k,v in cf.items() if k not in zg or k in S["wood-coil"]["config"]}
            d=dict(c,two_zone=two,dhw=dhw,hours=hours,config=cf,label="x")
            try: o,i=stress.built_plants([d])["x"]
            except Exception as e: print("refused",c["label"],drop,two,type(e).__name__,str(e)[:80]); continue
            k=stress.house_kind(o.model.params); n+=1
            if k in stress.UNBUILT_KINDS: print("BUILT",k,"from",c["label"],"without",drop,"dhw",dhw)
print("built",n); K={l:(stress.solve_kinds(*b)[0],stress.sub_steps(b[0])) for l,b in stress.built_plants(combos).items()}
print("unswept",stress.unswept_kinds({k for k,_ in K.values()}))
for l,k in K.items():
    if k[1]>1 or "groups" in l or l.startswith("summer/2z/") : print(l,k)
