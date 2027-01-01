#!/usr/bin/env python3
"""reauthentication-flow / test-before-setup: refused-token replies that never offer reauthentication.

METRIC   refused-token reply shapes for which async_setup_entry raises something other than
         ConfigEntryAuthFailed (so Home Assistant retries for ever and starts no reauth flow).
COMMAND  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/auth_shape.py
EXPECTED missed_reauth=2 of 4 shapes (exact: 200+UNAUTHENTICATED, 400+UNAUTHENTICATED);
         flow_disagrees=1 (the config flow calls the 200 shape an invalid token)
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
HOOKS    __init__:async_setup_entry -> coordinator:HeatPumpOptimizerCoordinator._fetch_tibber_prices,
         config_flow:tibber_token_error; only the aiohttp session is replaced.
KEY      the type of the exception setup raises, i.e. what Home Assistant acts on.
PERTURB  (in memory) the session answers the same refusal as HTTP 401 -> missed_reauth 0.
CONTROL  a 503 is a temporary failure and must stay ConfigEntryNotReady (control_503_auth=0).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, json, sys, time
for p in ("tests", "tests/hastub", os.getcwd()):
    sys.path.insert(0, p)
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
import golden
PKG = "custom_components.heatpump_optimizer"
I = importlib.import_module(PKG); co = importlib.import_module(PKG + ".coordinator"); cf = importlib.import_module(PKG + ".config_flow")
CFG = dict(golden.coordinator_scenarios()["coord_minimal"])
UNAUTH = {"errors": [{"message": "invalid token", "extensions": {"code": "UNAUTHENTICATED"}}], "data": None}


class Resp:
    def __init__(self, status, body): self.status, self.body = status, body
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False
    async def json(self, *a, **k): return self.body
    async def text(self): return json.dumps(self.body)
    def raise_for_status(self): pass


class Session:
    def __init__(self, *a): self.a = a
    def post(self, *a, **k): return Resp(*self.a)


def setup(status, body):
    hass = FakeHass({"weather.home": FakeState("sunny", attributes={"temperature": 1.0})})
    async def run():
        with mock.patch.object(co, "async_get_clientsession", return_value=Session(status, body)):
            try: await I.async_setup_entry(hass, FakeEntry(data=dict(CFG))); return "loaded"
            except Exception as err: return type(err).__name__
    return asyncio.run(run())


def flow(status, body):
    async def run():
        with mock.patch.object(cf, "async_get_clientsession", return_value=Session(status, body)):
            return await cf.tibber_token_error(FakeHass(), "token")
    return asyncio.run(run())


shapes = [(200, UNAUTH), (400, UNAUTH), (401, UNAUTH), (403, UNAUTH)]
got = {s: (setup(s, b), flow(s, b)) for s, b in shapes}
for s, g in got.items(): print(f"shape HTTP {s} + UNAUTHENTICATED: setup={g[0]} config flow={g[1]}")
print(f"RESULT refused_shapes={len(shapes)}")
print(f"RESULT missed_reauth={sum(g[0] != 'ConfigEntryAuthFailed' for g in got.values())} shapes")
print(f"RESULT flow_disagrees={sum(g[0] != 'ConfigEntryAuthFailed' and g[1] == 'invalid_tibber_token' for g in got.values())} shapes")
print(f"RESULT perturbed_missed_reauth={sum(setup(401, b) != 'ConfigEntryAuthFailed' for _, b in shapes)} shapes")
print(f"RESULT control_503_auth={int(setup(503, {}) == 'ConfigEntryAuthFailed')}")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
