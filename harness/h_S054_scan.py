# How narrow the S054 difference is: now == first stamp, +-1 us, with single and doubled first stamps.
from datetime import datetime,timedelta,timezone
from custom_components.heatpump_optimizer import coordinator as c
T=datetime(2026,1,7,12,tzinfo=timezone.utc)
for name,h in (("single first",(0,1,2)),("doubled first",(0,0,1)),("doubled later",(0,1,1)),("only doubled",(0,0))):
    f=[{"datetime":(T+timedelta(hours=x)).isoformat(),"temperature":float(i)} for i,x in enumerate(h)]
    for us in (-1,0,1): print(name,us,c.forecast_outdoor_now(f,T+timedelta(microseconds=us)),c.forecast_reply_problem(f,T+timedelta(microseconds=us),"weather.x"))
