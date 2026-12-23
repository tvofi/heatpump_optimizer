import json, os, sys
O=os.path.expanduser('~/w/out/')
def load(n):
    rows,specs={}, {}
    for s in (0,1):
        d=json.load(open(f'{O}{n}.{s}.json')); rows|=d['rows']; specs|=d['specs']
    return rows,specs
K=['solves','nfev','obj_evals','batch_calls','batch_rows','sim_steps']
if __name__=='__main__':
    a,b=sys.argv[1:3]; (A,sa),(B,sb)=load(a),load(b)
    print(f'{a} {len(A)} scenarios, {b} {len(B)}; specs identical: {sa==sb}; rows identical: {A==B}')
    print('| scenario | '+' | '.join(K)+' | plan |\n|'+'---|'*(len(K)+2))
    for l in sorted(A):
        x,y=A[l],B[l]
        c=[f'{x.get(k,0)}' if x.get(k,0)==y.get(k,0) else f'{x.get(k,0)} -> {y.get(k,0)} ({100*(y.get(k,0)/max(1,x.get(k,0))-1):+.1f}%)' for k in K]
        print(f'| {l} | '+' | '.join(c)+f" | {'same' if (x['objective'],x['plan'])==(y['objective'],y['plan']) else 'moved'} |")
    t=lambda R,k:sum(r.get(k,0) for r in R.values())
    print('| TOTAL | '+' | '.join(f'{t(A,k)} -> {t(B,k)} ({100*(t(B,k)/t(A,k)-1):+.2f}%)' for k in K)+' | |')
