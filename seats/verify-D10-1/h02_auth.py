#!/usr/bin/env python3
"""D10-s1-02, independent. METRIC: of the refused-login replies pyTibber 0.41.0 itself maps to InvalidLoginError
(UNAUTHENTICATED on HTTP 200 and 400), how many leave entry.async_start_reauth uncalled over a first refresh plus
10 further cycles of _fetch_tibber_prices; and what the coordinator raises. Controls: 401, 403, 429, 503.
RUN: $HOME/venv-ci/bin/python3 $HOME/verify-D10-1/h02_auth.py   (tree root)
EXPECTED no_reauth_of_pytibber_shapes=2 of 2; 401/403 start it; 429/503 never."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import R, tail
import asyncio, json, collections, re, pathlib
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
import golden
from custom_components.heatpump_optimizer import coordinator as co, config_flow as cf
CFG=dict(golden.coordinator_scenarios()["coord_minimal"])
U={"errors":[{"message":"No valid access token in request","extensions":{"code":"UNAUTHENTICATED"}}],"data":None}
class Resp:
    def __init__(s,st,b): s.status,s.b=st,b
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
    async def json(s,*a,**k): return s.b
    async def text(s): return json.dumps(s.b)
    def raise_for_status(s): pass
class Ses:
    def __init__(s,*a): s.a=a; s.posts=0
    def post(s,*a,**k): s.posts+=1; return Resp(*s.a)
def go(st,b):
    async def run():
        hass=FakeHass({"weather.home":FakeState("sunny",attributes={"temperature":1.0})}); e=FakeEntry(data=dict(CFG))
        n=[0]; e.async_start_reauth=lambda h,*a,**k: n.__setitem__(0,n[0]+1)
        c=co.HeatPumpOptimizerCoordinator(hass,e); c.config_entry=e; ex=collections.Counter(); s=Ses(st,b)
        with mock.patch.object(co,"async_get_clientsession",return_value=s):
            for _ in range(11):
                try: await c._fetch_tibber_prices(); ex["none"]+=1
                except Exception as err: ex[type(err).__name__]+=1
        with mock.patch.object(cf,"async_get_clientsession",return_value=Ses(st,b)): fl=await cf.tibber_token_error(hass,"t")
        return n[0],dict(ex),fl,s.posts
    return asyncio.run(run())
miss=0
for st,b in ((200,U),(400,U),(401,U),(403,U),(429,{}),(503,{})):
    n,ex,fl,p=go(st,b); print(f"HTTP {st} {'UNAUTH' if b else '-'}: reauth_starts={n} raised={ex} config_flow={fl} posts={p}")
    if b and st in (200,400): miss+= n==0
    R(f"reauth_starts_{st}",n)
R("no_reauth_of_pytibber_shapes",miss,"of 2")
k=0
for f in ("price_model","config_flow"):
    for i,l in enumerate(pathlib.Path(f"custom_components/heatpump_optimizer/{f}.py").read_text().splitlines(),1):
        if re.search(r'status in \(401, 403\)|"errors" in',l): k+=1; print("seam",f,i,l.strip())
R("seam_rule_hits",k); tail()
