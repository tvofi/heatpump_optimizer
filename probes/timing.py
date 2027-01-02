"""Seconds of a solve in three trees by turns, one process at a time, process time, the lowest of three: 16 houses of the p15 set (several billed hours) and 8 of n15."""
import subprocess,sys,json,os,statistics as st
H=os.environ['HOME']; one='''
import sys,os,json;sys.argv=["m","plan",sys.argv[1],"x",sys.argv[2],"0","1"];os.environ["N"]="24"
src=open(os.environ["HOME"]+"/p/mine.py").read().split('if __name__')[0];exec(src)
cs=list(cases())[:int(os.environ["TAKE"])];plan(cs[0][1]);print(json.dumps({n:(lambda r:[r["cpu"],r["rows"]])(plan(c)) for n,c in cs}))'''
for s,take in(('p15',16),('n15',8)):
    got={t:{} for t in('v12','base','sr')}
    for rep in range(3):
        for t in got:
            r=json.loads(subprocess.run([sys.executable,'-c',one,f'{H}/{t}',s],capture_output=True,text=True,env={**os.environ,'TAKE':str(take)}).stdout.strip().splitlines()[-1])
            for n,(c,w) in r.items(): got[t][n]=(min(c,got[t].get(n,(9e9,))[0]),w)
    tot={t:sum(c for c,_ in g.values()) for t,g in got.items()}; rows={t:sum(w for _,w in g.values()) for t,g in got.items()}
    rat={t:[got[t][n][0]/got['v12'][n][0] for n in got['v12']] for t in('base','sr')}
    print(s,'seconds',{t:round(x,2) for t,x in tot.items()},'rows',rows,'sr/base',round(tot['sr']/tot['base'],3),'sr/v12',round(tot['sr']/tot['v12'],3),'median sr/v12',round(st.median(rat['sr']),3),'worst sr/v12',round(max(rat['sr']),2),'worst sr/base',round(max(got['sr'][n][0]/got['base'][n][0] for n in got['sr']),2),flush=True)
