"""One tree's reading of a roster: every group's stage and reason, as read and with the round-13 rule forced; plus each moved carry's verdict. JSON to stdout."""
import sys,json,os,tempfile; sys.path.insert(0,'tools/audit/seat'); import roster_lib as R
out={}
for f in sys.argv[1:]:
    raw=open(f).read(); b=os.path.basename(f)
    for how,name in (('as read',b.split('-',1)[1]),('forced','wave-r13-groups.json')):
        p=os.path.join(tempfile.mkdtemp(),name); open(p,'w').write(raw)
        for g in R.load_roster_file(p)['groups']: out[f"{b}|{how}|{g['group']}"]=[(g.get('resume') or {}).get('stage'),g.get(R.UNPROVEN)]
    G={g['group']:g for g in json.loads(raw)['groups']}
    for n,g in G.items():
        for i,c in enumerate(g.get('carry') or []):
            m=R.carry_mark(c)
            if m and m[0]=='moved': out[f"{b}|moved|{n}#{i}"]=['settled' if (y:=R._unsettled(R.carry_text(c),m[1],G,{n})) is None else 'open',y]
json.dump(out,sys.stdout,indent=0,sort_keys=True)
