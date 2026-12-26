"""Spike: the covering array of generality_matrix.py, over houses the forms accept. A pair no accepted house can hold is listed with the form's reason."""
import sys,asyncio,itertools,json,time,random
from pathlib import Path
ROOT=Path.cwd(); sys.path[:0]=[str(ROOT/"tests"),str(ROOT/"tests/hastub"),str(ROOT/"custom_components")]
import generality_matrix as M
from heatpump_optimizer import const as C
#: What a whole house has and the population command does not print: (axis, levels). First level = as the matrix has it today.
STORES={"hot_water":["tank","none","combi"],"buffer":["absent","small","store"]}
DAYS=["ordinary","away","quiet hours","pump held off","power tariff","own solar"]
def config(row,spec):
    c=M.row_to_config(row,spec)
    hw,buf=row.get("hot_water","tank"),row.get("buffer","absent")
    c[C.CONF_BUFFER_TANK_VOLUME]={"absent":35.0,"small":60.0,"store":500.0}[buf]
    c[C.CONF_DHW_ENABLED]=hw!="none"
    if hw=="combi": c[C.CONF_DHW_COMBI_TANK_ENABLED]=True
    return c
def errors(c): return asyncio.run(M.run_config_validators(c))
def structure(axes,spec):
    """Every combination of the axes the forms' refusals read; kept where the forms accept it. One judge: the product's validators."""
    names=["layout","mixing_valve_mode","two_zone_mode","valve_write_target","price_source","CONF_PRICE_ENTITY","CONF_WOOD_TANK_TOP_ENTITY","CONF_WOOD_TANK_BOTTOM_ENTITY","hot_water","buffer"]
    default={a:v[0] for a,v in axes.items()}; good=[]; why={}
    for combo in itertools.product(*(axes[n] for n in names)):
        r={**default,**dict(zip(names,combo))}; e=errors(config(r,spec))
        if not e: good.append(dict(zip(names,combo)))
        else:
            for p in itertools.combinations(zip(names,combo),2): why.setdefault(p,set()).update(e.values())
    return names,good,why
def cover(axes,names,good,seed=0,full=None):
    """Greedy: the accepted structure that brings most open pairs, then each other axis by the level that does."""
    order=sorted((a for a in axes if a not in names),key=lambda a:(-len(axes[a]),a)); idx={a:i for i,a in enumerate(sorted(axes))}
    key=lambda a,x,b,y:(a,x,b,y) if a<b else (b,y,a,x)
    possible={tuple(sorted(g.items())[i]) + tuple(sorted(g.items())[j]) for g in good for i in range(len(names)) for j in range(i+1,len(names))}
    allp=M.all_expected_pairs(axes); ns=set(names)
    never={p for p in allp if p[0] in ns and p[2] in ns and p not in possible}
    open_=set(allp)-never; rows=[]; unmet=[]; todo=list(full or [])
    rng=random.Random(seed)
    while open_ or todo:
        best=None
        for _ in range(4):
            if todo: g=todo[0]
            else:
                pool=rng.sample(good,min(len(good),200)); need=rng.choice(sorted(open_)[:4000]) if len(open_)<4000 else rng.choice(tuple(itertools.islice(open_,4000)))
                must={k:v for k,v in ((need[0],need[1]),(need[2],need[3]))}
                pool=[x for x in good if all(x[k]==v for k,v in must.items() if k in ns)] or pool
                g=max(rng.sample(pool,min(len(pool),60)),key=lambda x:sum(key(a,x[a],b,x[b]) in open_ for a,b in itertools.combinations(names,2)))
            r=dict(g); rest=order[:]; 
            if not todo:
                for k,v in must.items():
                    if k not in ns: r[k]=v; rest.remove(k)
            head,tail=rest[:12],rest[12:]; rng.shuffle(tail)
            for a in head+tail:
                r[a]=max(axes[a],key=lambda v:(sum(key(a,v,b,y) in open_ for b,y in r.items()),rng.random()))
            s=sorted(r.items()); got={p for i,(a,x) in enumerate(s) for b,y in s[i+1:] if (p:=(a,x,b,y)) in open_}
            if best is None or len(got)>len(best[1]): best=(r,got)
        rows.append(best[0]); open_-=best[1]
        if todo: todo.pop(0)
        elif not best[1]: rows.pop(); open_.discard(need); unmet.append(need)
    return rows,never,unmet
if __name__=="__main__":
    axes,tot,spec=M.load_population(); axes={**axes,**STORES,"day":DAYS}
    t=time.time(); names,good,why=structure(axes,spec); print("structures tried",len(list(itertools.product(*(axes[n] for n in names)))),"accepted",len(good),"s",round(time.time()-t,1))
    from heatpump_optimizer.thermal_model import ThermalParameters
    first={a:v[0] for a,v in axes.items()}
    def plant(g):
        p=ThermalParameters.from_config(config({**first,**g},spec)); return (g["layout"],g["mixing_valve_mode"],p.two_zone_enabled,p.wood_tank_configured,g["hot_water"],g["buffer"])
    uniq={}
    for g in good: uniq.setdefault(plant(g),g)
    print("accepted plants as the product reads them (layout, valve, zones, wood, hot water, buffer):",len(uniq),"by layout",{l:sum(k[0]==l for k in uniq) for l in axes["layout"]})
    out={}
    for label,full in (("pairs only",None),("every accepted plant whole",list(uniq.values()))):
        t=time.time(); rows,never,left=cover(axes,names,good,0,full); out[label]=rows
        print(label,"houses",len(rows),"pairs",len(M.all_expected_pairs(axes)),"impossible",len(never),"unreached",len(left),"of which slab_shunt",sum("slab_shunt" in p for p in left),[p for p in left if "slab_shunt" not in p][:4],"s",round(time.time()-t,1))
    bad=[i for i,r in enumerate(out["every accepted plant whole"]) if errors(config(r,spec))]; print("rows the forms refuse",len(bad),bad[:3],errors(config(out["every accepted plant whole"][bad[0]],spec)) if bad else "")
    old=M.generate_covering_array(M.load_population()[0]); ok=[r for r in old if not errors(M.row_to_config(r,spec))]
    a0=M.load_population()[0]; print("today's matrix:",len(old),"rows,",len(ok),"the forms accept; pairs held by those",len(M.verify_coverage(a0,ok)[1]),"of",len(M.all_expected_pairs(a0)))
    json.dump(out,open(sys.argv[1],"w"))
