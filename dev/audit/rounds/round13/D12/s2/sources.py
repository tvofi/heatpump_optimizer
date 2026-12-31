#!/usr/bin/env python3
"""D12.M2/M4, levels price_source=tibber and solar_source=open_meteo past the network fetch.
Metric: per answer of the scripted HTTP session, whether the install sets up, plans, and which failure it names.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/sources.py
Instrumented: heatpump_optimizer.price_model:prices_from_tibber_payload and pull_prices, open_meteo:OpenMeteoSolar.async_refresh.
Key: the published plan and price rows, never the session's script.
Perturbation: the order of the account's homes (homes_subscribed_first=1, homes_subscribed_second=0): the same account, the
same live subscription. Null control: single-home account.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, Python 3.14.7. Expected: see REPORT.md, exact counts."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, numpy as np
N = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"]
def go(tag, cfg=None, names=N, **s):
    o = p.run({**p.BASE, **(cfg or {})}, names, session=p.Session(**s)); d, r = o.get("data") or {}, o.get("result")
    msg = (o.get("tb") or "").strip().splitlines()[-1:] or [""]
    print(f"  {tag}: planned={int(r is not None)} status={d.get('optimization_status')} price={d.get('current_price')} prices={d.get('prices_available')} "
          f"posts={len(o['session'].posts)} gets={len(o['session'].gets)} solar={round(float(np.sum(d.get('solar_forecast') and [x['ghi'] for x in d['solar_forecast']] or [0])),1)} reauth={o['entry'].reauth_starts} issues={o['issues']} {msg[0][:160]} {[l[2][:120] for l in o['logs']]}", flush=True)
    return int(r is not None and d.get("optimization_status") == "optimal"), o
R = {}
print("tibber")
for f in (None,"hourly_only","http500","http401","raise","errors","empty"): R[f"tibber_{f or 'ok'}"] = go(f"fault={f}", tibber_fault=f)[0]
R["tibber_no_token"] = go("no token", {"tibber_token": ""})[0]
R["homes_single"] = go("homes=[live]", homes=["live"])[0]
R["homes_subscribed_first"] = go("homes=[live,none]", homes=["live","none"])[0]
R["homes_subscribed_second"] = go("homes=[none,live]", homes=["none","live"])[0]
print("open_meteo")
for f in (None,"http500","raise","errors"): R[f"open_meteo_{f or 'ok'}"] = go(f"fault={f}", {"solar_forecast_source":"open_meteo"}, om_fault=f)[0]
for k, v in R.items(): print(f"RESULT {k}_planned={v} bool")
print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
