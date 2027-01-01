import sys; from pathlib import Path
T=Path(sys.argv[1]).resolve(); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub")]+[str(T/"tests")]
import plants as P, ast, math; P.math=math
S=ast.parse(Path("/srv/ci/wt/fix-setpoint/h/tests/plants.py").read_text()).body
exec(compile(ast.Module([n for n in S if getattr(n,"name","") in ("_sc_loop","_fb_sim")],[]),"l","exec"),P.__dict__)
assert Path(P._fb_pa.__file__).is_relative_to(T)
H=dict(plan=.5,load=8.,step=1.,sensor=1.,stop_k=5.,start_k=2.,lift=5.,hyst=False,low=.5,hours=3.,bias=.8); r=P._sc_loop(**H)
print(T.name,"stops",{(s,rd):P._fb_sim(step=s,read=rd)["starts"] for s in(.5,1.) for rd in(False,True)},"house +0.8",round(r["kw"]*3,2),max(x[3] for x in r["rows"]))
