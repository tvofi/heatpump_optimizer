"""What a dead Nord Pool costs one call: the client library itself, a stand-in for the session, a counted clock.

Run: python -I trial_dead.py <folder holding pynordpool>
"""
import asyncio
import sys
from datetime import datetime

sys.path.insert(0, sys.argv[1])
import aiohttp  # noqa: E402
import pynordpool  # noqa: E402

CLOCK = {"s": 0.0, "n": 0}


async def sleep(seconds):
    CLOCK["s"] += seconds


pynordpool.asyncio.sleep = sleep


class Reply:
    def __init__(self, status):
        self.status = status

    async def text(self):
        return "no"

    async def json(self):
        return {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return False


class Session:
    def __init__(self, kind):
        self.kind = kind

    def get(self, *_args, timeout=None, **_kw):
        CLOCK["n"] += 1
        if self.kind == "times out":
            CLOCK["s"] += timeout.total
            raise TimeoutError
        if self.kind == "no connection":
            raise aiohttp.ClientConnectionError("refused")
        if self.kind == "slow 500":
            CLOCK["s"] += timeout.total
            return Reply(500)
        return Reply(int(self.kind))


async def main():
    for kind in ("204", "500", "slow 500", "401", "times out", "no connection"):
        CLOCK.update(s=0.0, n=0)
        try:
            await pynordpool.NordPoolClient(Session(kind)).async_get_delivery_period(
                datetime(2026, 11, 11), pynordpool.Currency("SEK"), ["SE3"])
            out = "answered"
        except Exception as err:  # noqa: BLE001
            out = type(err).__mro__[0].__name__
        print(f"{kind:14s} raises {out:28s} requests {CLOCK['n']} waited {CLOCK['s']:.0f} s")


asyncio.run(main())
