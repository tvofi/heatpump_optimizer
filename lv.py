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
