import json,sys
for fn in sys.argv[1:]:
    R=[json.loads(l) for l in open(fn)]
    ok=[r for r in R if 'error' not in r]
    worse=[r for r in ok if r['nocredit']['whole_breach']>r['credit']['whole_breach']+1e-3]
    better=[r for r in ok if r['nocredit']['whole_breach']<r['credit']['whole_breach']-1e-3]
    tailneg=[r for r in worse if r['nocredit']['min_margin_4h']<-1e-3]
    cb=[r for r in ok if r['credit']['whole_breach']>1e-3]
    post=[r for r in ok if 'post_breach' in r['credit']]
    pw=[r for r in post if r['nocredit']['post_breach']>r['credit']['post_breach']+1e-3]
    rerr=max([r['credit']['resim_err'] for r in post]+[r['nocredit']['resim_err'] for r in post]+[0])
    print(fn, f"n={len(ok)} err={len(R)-len(ok)} whole_breach_worse={len(worse)} (of which last-4h margin<0: {len(tailneg)}) better={len(better)} credit_arm_breach_cells={len(cb)} max_nocredit_whole={max([r['nocredit']['whole_breach'] for r in ok]+[0]):.4f} max_credit_whole={max([r['credit']['whole_breach'] for r in ok]+[0]):.4f} post_n={len(post)} post_worse={len(pw)} max_resim_err={rerr:.2e} mean_end_drop={sum(r['credit']['end_room']-r['nocredit']['end_room'] for r in ok)/max(1,len(ok)):.3f}K")
