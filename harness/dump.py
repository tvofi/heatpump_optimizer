import sys,os,json,io,contextlib
os.chdir(sys.argv[1]); sys.path[:0]=['tests/hastub','tests','custom_components']
import generality_matrix as g
axes,tot,spec=g.load_population(g.ROOT)
rows=g.generate_covering_array(axes)
out=[]
for i,r in enumerate(rows):
    cfg={k:v for k,v in g.row_to_config(r,spec).items() if v is not None}
    p=g.ThermalParameters.from_config(cfg)
    out.append({"i":i,"row":r,"cfg":cfg,"combi":bool(getattr(p.dhw_store,'combi',False) or getattr(p,'one_store',False))})
json.dump(out,open(sys.argv[2],'w'),sort_keys=True,default=str)
print(len(rows), sum(o['combi'] for o in out), sorted(axes), {k:axes[k] for k in ('combi_tank','mixing_valve_mode','emitter','two_zone_mode','layout','tank_volume') if k in axes})
