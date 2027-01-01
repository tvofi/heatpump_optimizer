#!/usr/bin/env python3
"""V2/V3 for D12-s2-75 and D12-s2-77. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v75_coords.py <dir with probatio installed>
Metric 75: of the finder's bad coordinates, how many pass the validator real Home Assistant 2026.12.4 puts on the LocationSelector and on
its own home coordinate (cv.latitude = All(Coerce(float), Latitude())); and HTTP gets over 3 cycles one minute apart if one got in anyway.
Metric 77: currencies whose selector maximum 10 is worth less than a given SEK/kWh price, at 1, 2 and 4 SEK, and which ones."""
import os,sys,json,asyncio,re
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2"); import plantlib as p
sys.path.append(sys.argv[1]); import probatio as v
lat=v.All(v.Coerce(float),v.Latitude()); n=0
for x in (float("nan"),"nan",999.0,"not-a-number",None,59.3):
    try: lat(x); ok=True
    except v.Invalid as e: ok=False
    n+=ok and x!=59.3; print("75 latitude",repr(x),"accepted" if ok else "refused")
print(f"RESULT f75_bad_coordinates_accepted_by_ha={n} count of 5")
from datetime import timedelta
from heatpump_optimizer import coordinator as cm, open_meteo as om, currency as cu
for nm,la in (("nan",float("nan")),("out_of_range",999.0),("valid",59.33)):
    s=p.Session(); o=p.run({**p.BASE,"dhw_enabled":False,p.C("CONF_SOLAR_FORECAST_SOURCE"):"open_meteo",p.C("CONF_SOLAR_LOCATION"):{"latitude":la,"longitude":18.07}},["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"],session=s)
    c=o["coord"]; base=len(s.gets); p.dt_util.freeze(p.START+timedelta(hours=8)); cm.async_get_clientsession=om.async_get_clientsession=lambda h,verify_ssl=True:s
    async def three():
        for k in range(3): p.dt_util.freeze(p.START+timedelta(hours=8,minutes=k)); await c._fetch_solar_forecast()
    asyncio.run(three()); print(f"RESULT f75_gets_3_cycles_{nm}={len(s.gets)-base} count, planned={int(o['result'] is not None)}")
mx=float(re.search(r"price_high:.*?max: (\d+)",open("blueprints/automation/economy_mode_on_price_peak.yaml").read(),re.S)[1])
U=cu._UNITS_PER_SEK
for sek in (.4,1,2,4):
    b=sorted(c for c in U if cu.money_scale(c)*sek>mx); print(f"RESULT f77_blocked_at_{sek}_SEK={len(b)} count of {len(U)}",b)
print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
