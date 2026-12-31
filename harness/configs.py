"""Every setup the tests' D12 matrix holds, as configs: the covering array, the whole houses, the plant cells. argv: tree out.json"""
import sys,json; from rc import load; o=sys.argv[2]; load(sys.argv[1])
import contextlib,io
import generality_matrix as g, plant_cells as pc
axes,_,spec=g.load_population(); rows=g.generate_covering_array(axes)
c=[("array",i,g.row_to_config(r,spec)) for i,r in enumerate(rows)]
with contextlib.redirect_stdout(io.StringIO()): h=g.houses()
c+=[("house",i,x) for i,x in enumerate(h["configs"])]
c+=[("combi",r[0],{**g.row_to_config(rows[0],spec),**r[1]}) for r in g.combi_rows()]
c+=[("cell",k,{**b}) for k,b in [(k,v) for k,v in pc.TOGGLES.items()]]
c+=[("celltwotank",k,{**pc.TWO_TANK,**v}) for k,v in pc.TOGGLES.items()]
c+=[("install",i,x) for i,x in enumerate(pc.installs())]
json.dump([[a,str(b),{k:v for k,v in x.items()}] for a,b,x in c],open(o,"w"),default=str)
from collections import Counter; print(Counter(a for a,_,_ in c), "unmet",len(h["unmet"]),"refused",len(h["refused"]),"unique plants",h["unique_plants"])
