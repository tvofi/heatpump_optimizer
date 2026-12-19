import json,sys,collections,glob
S='/tmp/claude-0/-home-user-heatpump-optimizer/7b7341bd-1348-5ed1-9bd0-694b8d49db42/scratchpad'
status=sys.argv[1]
latest={}
for f in [S+'/out/results.jsonl',S+'/out/results2.jsonl']:
    try:
        for l in open(f):
            r=json.loads(l); latest[(r['file'],r['line'],r['kind'],r['new'])]=r
    except FileNotFoundError: pass
rows=list(latest.values())
with open(S+'/pub/prescreened.jsonl','w') as fh:
    for r in sorted(rows,key=lambda r:(r['file'],r['line'],r['kind'])):
        fh.write(json.dumps({k:r[k] for k in ('file','line','kind','old','new','killed_by','detail','ran','skipped','costly_not_run','hidden')})+'\n')
U=[l for l in open(S+'/universe.txt') if l.strip()]
k=sum(1 for r in rows if r['killed_by']); lv=len(rows)-k
by=collections.Counter(r['killed_by'] for r in rows if r['killed_by'])
print(f"examined={len(rows)} killed={k} lives={lv} universe={len(U)}")
print("killers:",dict(by))
