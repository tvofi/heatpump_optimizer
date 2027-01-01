
from functools import partial as _pt
from heatpump_optimizer import lockstep as _ls
def _beside(opt,pair,bounds,cands,maxiter,score_batch=None):
    """The moved starts descend side by side: each start's own iterates, the rows of all in one batch."""
    if not opt.model.params.several_zones: return cands
    opt._breach_width_k=om._CONTINUATION_WIDTH_K
    try:
        def go(start,shared): return np.asarray(om._lbfgsb_run(pair[0],shared(pair[1]),start,bounds,(),maxiter).x,dtype=float)
        moved=_ls.run_together([_pt(go,c) for c in cands])
        for m in moved:
            if isinstance(m,Exception): raise m
    finally: opt._breach_width_k=0.0
    if score_batch is not None:
        return [moved[i] for i in sorted(range(len(moved)),key=om.batch_scores(moved,pair[0],score_batch).__getitem__)[:om._CONTINUATION_KEPT]]
    return sorted(moved,key=pair[0])[:om._CONTINUATION_KEPT]
om._with_continuation=_beside
if os.environ["LANES"]=="2":  # the descents too: all starts at once, the overtaken again under the law
    def _all(work,count):
        ran=_ls.run_together([_pt(work,i,False) for i in range(count)])
        over=[i for i in range(count) if _ls._turned(ran[:i]) and not _ls._turned(ran[i:i+1])]
        for i,again in zip(over,_ls.run_together([_pt(work,i,True) for i in over]) if over else []): ran[i]=again
        return ran
    om.run_sequentially=_all
