import sys,os; os.environ.update(STEP="15",SCAN="1"); sys.argv=['m','judge','~/w/sr','x','0','1']
exec(open('~/p/mine15.py').read().split('if __name__')[0])
from heatpump_optimizer import runs as R
cs={c[0]:c for c in cases()}; e=lambda q:R.edge_count(np.array(q['p'])+(np.array(q['d']) if q['d'] else 0))
ends=om._committed_ends; tie=om._peaks_can_tie; top=tariff._plateau_aware_topk_sum_batch; C=om._commit_runs
def smooth(x,k):
    if k==1 or x.shape[1]<=k: return top(x,k)
    s=np.sort(x,1); ex=tariff.row_sums(s[:,-k:]); w=tariff._tie_blend(s[:,-1]-s[:,-k-1]); return (1-w)*ex+w*tariff._smooth_topk_sum_batch(x,k,tariff._PEAK_SMOOTH_TAU)
seen=[]
def spy(opt,h,scope,relaxed,dhw,m):
    if np.ndim(relaxed[0])==2: seen.append([(R.edge_count(r+(0 if dhw is None else dhw)),round(float(v),1)) for r,v in zip(relaxed[0],scope[2](relaxed[0],*(() if dhw is None else (dhw,))))])
    return C(opt,h,scope,relaxed,dhw,m)
for c in('k5 winter_cold w60|1z|-','k7 winter_cold w60|1z|-','k4 winter_cold w60|1z|-'):
    a=cs[c][1:]; out=[]
    seen.clear(); om._commit_runs=spy; q=plan(*a); om._commit_runs=C; out.append(('head',e(q)))
    om._peaks_can_tie=lambda o:False; out.append(('exact sum, no smooth descent',e(plan(*a)))); om._peaks_can_tie=tie
    om._committed_ends=lambda o,r:np.asarray(r.x,float); out.append(('first end alone',e(plan(*a)))); om._committed_ends=ends
    tariff._plateau_aware_topk_sum_batch=smooth; out.append(("the base's ranking sum, smooth descent",e(plan(*a)))); tariff._plateau_aware_topk_sum_batch=top
    print(c,out,'| ends of the head (starts, exact score):',seen[0] if seen else None,flush=True)
