import sys,json,re,pathlib
sys.path.insert(0,'tools/audit')
import text_ledger
D=pathlib.Path('dev/audit/rounds/round12/D6/s5')
rows=[l.rstrip("\n").split("\t") for l in open(D/'LEDGER.tsv')]
bad=[r for r in rows if r[5] in('false','stale')]
rep=json.load(open(D/'REPORT.json'))['findings']
fid={}
for f in rep: fid[f['evidence']['command'].split('--file ')[-1].strip()]=f['id']
out=[]
for r in bad:
    fn=r[0].split('#')[0]
    u={x[0]:x for x in text_ledger.units_of(fn,pathlib.Path(fn).read_text(),'D6')}
    x=u.get(r[0])
    out.append(dict(id=fid.get(fn),file=fn,unit=r[0],line=r[1],verdict=r[5],cmd=r[3],res=r[4],truth=r[6],sent=x[-1] if x else None, raw=list(map(str,x)) if x else None))
pathlib.Path(sys.argv[1]).write_text(json.dumps(out,indent=1))
print(len(out),len({o['file'] for o in out}))
print(out[0]['raw'])
