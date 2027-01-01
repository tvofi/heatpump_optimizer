import numpy as np
from datetime import datetime,timedelta,timezone
from custom_components.heatpump_optimizer import coordinator as c, runs
U=timezone.utc; T=datetime(2026,1,7,12,tzinfo=U)
rows=lambda *h:[{"datetime":(T+timedelta(hours=x)).isoformat(),"temperature":i} for i,x in enumerate(h)]
for h in ((0,1,2),(0,0,1),(0,0),(0,)): print(h,c.covering_forecast_row(rows(*h),T))
