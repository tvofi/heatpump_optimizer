"""Round 2: a stop of n minutes the set-point did not cause, real (compressor held off) or read (meter 0 kW), on the builder's plant.
usage: offset.py <tree> <head tree>. ABL drops the head's line that lets a coarse step teach the sensor offset nothing."""
import io,contextlib,sys,ast,inspect
with contextlib.redirect_stdout(io.StringIO()):
    import builder_src as Z
P,PA,T=Z.P,Z.PA,Z.T
L="if sent < -FEEDBACK_DOWN_K - FEEDBACK_GATE_CLEAR_K:"
def run(tag):
    for bias in (0.,.3,.5,.8):
        for what in ("real","read"):
            o=[]
            for n in (4,6,10,20):
                mm=tuple(range(30,30+n)); r=P._sc_loop(hours=3.,step=1.,plan=.5,load=8.,kw=.53,bias=bias,**({"kill":mm} if what=="real" else {"dark":mm}))
                e=[x[1] for x in r["rows"]]; o.append((n,round(sum(e)/60,2),round(sum(e[-60:])/60,2),max(x[3] for x in r["rows"]),round(r["rows"][-1][4],2)))
            print(T.name,tag,f"bias {bias} {what} stop: (min, 3 h kWh of 1.5, last hour of 0.5, set max, offset)",*o)
run("as is")
if T.name=="head":
    s=inspect.getsource(PA._feedback_running); assert s.count(L)==1; exec(compile(s.replace(L,"if False:"),"a","exec"),PA.__dict__); run("ABL")
