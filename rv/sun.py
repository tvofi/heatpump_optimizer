"""Sun's share at the export price: the record's cost against the ledger's, on real settlements. Run from the prototype tree."""
import sys, asyncio; sys.argv=["x","."]
import os; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"attack2.py")).read().split("async def main()")[0]; exec(src)
async def go():
    for s,x in ((None,None),(0.8,.3),(5.0,.3),(0.8,-.1)):
        T=datetime(2026,12,1,tzinfo=U); c=make(T); await cyc(c,T,"A"); e=c._energy_totals["total_cost"]
        for k in range(1,9):
            c._pending_prediction.update(pv_surplus_kw=s,pv_export_price=x); c._pending_prediction.pop("price_steps",None); await cyc(c,T+M(30*k),"A")
        r=dr.record_of(c); v=[q for q in r.ring.cells["cost"] if q!=dr.NONE]
        print(f"surplus {s} kW, export {x}: record {sum(v)/1e5:.4f} ledger {c._energy_totals['total_cost']-e:.4f} over {len(v)} quarters")
asyncio.run(go())
