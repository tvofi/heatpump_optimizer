import json,glob,sys
B={}
for p in glob.glob("/tmp/claude-0/-home-user-heatpump-optimizer/7b7341bd-1348-5ed1-9bd0-694b8d49db42/scratchpad/out/baselines/*.json"):
    r=json.load(open(p)); B[r['script']]=r
def hits(s,f,ln):
    r=B[s]; return bool(r['reach']) and ln in set(r['reach']['hits'].get(f,()))
rows=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
latest={}
for r in rows: latest[(r['file'],r['line'],r['kind'],r['new'])]=r
for k,r in latest.items():
    if r['killed_by']: continue
    c=[s[6:-3] for s in r['costly_not_run'] if hits(s,r['file'],r['line'])]
    print(f"{r['file'].split('/')[-1]}:{r['line']} {r['kind']} costly-reaching={c}")
