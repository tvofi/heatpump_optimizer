"""Per roster commit, each group's (stage, pending carries); print transitions
into and out of carries-open, and every carry appended to a carries-open group."""
import json,subprocess,sys
sys.path.insert(0,'tools/audit/seat'); import roster_lib as rl
REF=sys.argv[1]; P='dev/programme/rosters/wave-r11-groups.json'
revs=subprocess.run(['git','log','--reverse','--format=%H %cI %s',REF,'--',P],capture_output=True,text=True).stdout.splitlines()
prev={}; ent={}
for line in revs:
    sha,ts,subj=line.split(' ',2)
    try: d=json.loads(subprocess.run(['git','show',f'{sha}:{P}'],capture_output=True,text=True).stdout)
    except Exception: continue
    cur={}
    for g in d['groups']:
        r=g.get('resume') or {}
        cur[g['group']]=(r.get('stage'),len(rl.pending_carries(g,{})),len(g.get('carry') or []),g.get('issues') or [])
    for n,v in cur.items():
        o=prev.get(n)
        if o is None:
            if v[0]=='carries-open': print(f"{ts} {sha[:10]} ENTER-AT-START {n} pending={v[1]}"); ent[n]=ts
            if n.startswith('R12') : print(f"{ts} {sha[:10]} NEW-R12 {n} :: {subj}")
            continue
        if v[0]=='carries-open' and o[0]!='carries-open':
            print(f"{ts} {sha[:10]} ENTER {n} from={o[0]} pending={v[1]} issues={len(v[3])} :: {subj}"); ent[n]=ts
        elif o[0]=='carries-open' and v[0]!='carries-open':
            print(f"{ts} {sha[:10]} LEAVE {n} to={v[0]} pending={v[1]} since={ent.get(n)} :: {subj}")
        elif v[0]=='carries-open' and v[2]>o[2]:
            print(f"{ts} {sha[:10]} APPEND-ONTO-CO {n} carries {o[2]}->{v[2]} :: {subj}")
        elif v[0]=='carries-open' and v[1]<o[1]:
            print(f"{ts} {sha[:10]} MARK {n} pending {o[1]}->{v[1]} :: {subj}")
    prev=cur
print("END open carries-open:",{n:(v[1],len(v[3]),ent.get(n)) for n,v in prev.items() if v[0]=='carries-open'})
