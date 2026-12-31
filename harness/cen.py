import sys, json, collections, pathlib
sys.path[:0]=["tests/hastub","tests","custom_components"]
s=open("tests/doc_claims.py").read(); a=s.index("def entity_census("); f=s[a:s.index("\n_HEADS = ",a)]
g={"json":json,"PKG":pathlib.Path("custom_components/heatpump_optimizer")}; exec(f,g)
from heatpump_optimizer import const
for n,c in (("hot water",{const.CONF_DHW_TANK_VOLUME:200.0}),("bare",{})):
    r=g["entity_census"](c); off=[e for e in r if not e["enabled"]]
    print(n,len(r),"off",len(off),dict(collections.Counter(e["platform"] for e in off)),[e["name"] for e in r if e["platform"]=="button" and not e["enabled"]]); names=[e["name"] for e in off]
    if n=="hot water": print(names)
