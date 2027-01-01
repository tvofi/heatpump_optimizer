"""Ledger sample, one probe. Run from the tree's root: PYTHONPATH=tests/hastub python3 ~/verify-D5-3/miss_probe.py
failed_after_refusal: ``failed`` after a failed ON and then a refusal (hot water blocked); False if it told the two apart."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys,asyncio,inspect; sys.path[:0]=['.','tests/hastub']
import custom_components.heatpump_optimizer.disinfection as D
c=next(v for v in vars(D).values() if inspect.isclass(v) and hasattr(v,'turn_on') and hasattr(v,'_claim_on'))
ent=property(lambda self:'switch.x')
K=type('K',(c,),{'entity_id':ent,'mode':D.FREQ_MODE_CONTROL})
k=K.__new__(K); k.__dict__.update(failed=True,_blocked_logged=True)
r=asyncio.run(k.turn_on(dhw_blocked=True)); print('RESULT refused_returns=%s failed_after_refusal=%s'%(r,k.failed))
