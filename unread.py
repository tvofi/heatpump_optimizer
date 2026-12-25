"""One hour, spot 1.0, fee sensor truly 0.40, 1.0 kWh metered, reference 2.0 kW: what the books say when the sensor cannot be read."""
import sys; sys.path[:0]=[".","tests/hastub"]
import datetime as dt
from custom_components.heatpump_optimizer import ledger as L
t=dt.datetime(2026,12,1,12,tzinfo=dt.timezone.utc)
for name,fee in (("true 0.40",0.4),("read as zero",0.0),("missing",None)):
    led=L.MonthlyLedger(); p={"when":t,"spot_price":1.0,"grid_fee":fee,"baseline_kw":2.0,"power":1.0}
    q=L.interval_parts(p,1.0)[0]; ok=led.observe_spot_and_settle_savings(t,1.0,{**p,"paid_pieces":q.priced()},1.0,1.0)
    b=led.line("2026-12","savings_baseline")["sek"]; a=led.line("2026-12","savings_actual")["sek"]
    print(f"{name}: settled={ok} reference={b:.2f} paid={a:.2f} saving={b-a:.2f}")
