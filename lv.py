"""Shared parts of the live reviewer's probes, on the finders' rig."""
from house import *
import json, logging, aiohttp
from homeassistant.exceptions import ConfigEntryNotReady
K = C.HeatPumpOptimizerCoordinator
DISK = storage._DISK
REAL_PRICES = K._fetch_tibber_prices

def key(part):
    hit = [k for k in DISK if part in k]
    return hit[0] if hit else None

def doc(part):
    k = key(part)
    return json.loads(DISK[k]) if k else None

def put(part, d):
    DISK[key(part)] = json.dumps(d)

def one_line(name, v):
    print(f"RESULT {name}={v}")

class NoNetwork:
    """The router is not up yet: the real price fetch runs and its request fails."""
    def __enter__(self):
        self.pull, self.fetch = C.pull_prices, K._fetch_tibber_prices
        async def down(*a, **k):
            await asyncio.sleep(0)
            raise aiohttp.ClientConnectionError("no route to host")
        C.pull_prices, K._fetch_tibber_prices = down, REAL_PRICES
    def __exit__(self, *a):
        C.pull_prices, K._fetch_tibber_prices = self.pull, self.fetch

import contextlib, copy, pickle
CACHE = Path(os.environ.get("LV_CACHE", Path(__file__).resolve().parent / "cache"))

def canned(kind):
    """Every solve after the first answers with that first plan: what a probe of saves and awaits needs of one."""
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"{ROOT.name}-{kind}.pkl"
    real = C._await_optimize
    async def solve(hass, optimizer, inputs):
        await asyncio.sleep(SOLVE_S[0])
        if not f.exists():
            plan = await real(hass, optimizer, inputs)
            tmp = f.with_suffix(f".{os.getpid()}")
            tmp.write_bytes(pickle.dumps(plan)); tmp.replace(f)
        return pickle.loads(f.read_bytes())
    C._await_optimize = solve
SOLVE_S = [0.0]

@contextlib.contextmanager
def no_refresh():
    """Set-up with the refreshes it asks for left out: no solve at all."""
    real = K.async_request_refresh
    async def nothing(self, *a, **k):
        return None
    K.async_request_refresh = nothing
    try:
        yield
    finally:
        K.async_request_refresh = real

def inline_model_work():
    """Model work runs in this process: the worker's own start is not what a probe of the books needs."""
    async def inline(hass, fn, *a):
        await asyncio.sleep(0)
        return fn(*a)
    C._await_off_loop = inline
