"""Round 2: the sensor reads `bias` K over the pump's own reading, no stop at all; the law's own range is 1.5 K. Builder's plant, 3 h, plan 0.5 kW.
usage: bias.py <tree> <head tree>. ABL as in offset.py."""
import io,contextlib,inspect
import builder_src as Z
P,PA,T=Z.P,Z.PA,Z.T; L="if sent < -FEEDBACK_DOWN_K - FEEDBACK_GATE_CLEAR_K:"
def run(tag):
    for sensor in (1.,.1):
      for step in (.5,1.,2.):
        o=[]
        for b in (.5,.8,1.,1.2,1.4):
            r=P._sc_loop(hours=3.,step=step,sensor=sensor,plan=.5,load=8.,kw=.53,bias=b); e=[x[1] for x in r["rows"]]
            o.append((b,round(sum(e)/60,2),round(sum(e[-60:])/60,2),max(x[3] for x in r["rows"]),round(r["rows"][-1][4],2)))
        print(T.name,tag,f"step {step} sensor {sensor}: (bias, 3 h kWh of 1.5, last hour of 0.5, set max, offset)",*o)
run("as is")
if T.name=="head":
    s=inspect.getsource(PA._feedback_running); exec(compile(s.replace(L,"if False:"),"a","exec"),PA.__dict__); run("ABL")
