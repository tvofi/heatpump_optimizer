"""Reviewer's own null control: full-precision SEK plans of eleven houses, no money_level passed; run on both trees and compare."""
import sys,os,hashlib; sh=sys.argv[1]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"own.py")).read().split("i,n=map")[0]
src=src.replace('from heatpump_optimizer.currency import price_level\n','').replace('EUR,JPY=price_level("EUR"),price_level("JPY")','EUR,JPY=.0881,15.3').replace('money_level=lv,','').replace('return r.predicted_cost/k,','return hashlib.sha256(np.asarray(r.power_schedule,float).tobytes()+np.float64(r.objective_value).tobytes()).hexdigest()[:16],')
exec(src); i,n=map(int,sh.split("/"))
for name in list(H)[i::n]: print(name,run(H[name],1,1,5)[0],run(H[name],1,1,.5)[0],flush=True)
