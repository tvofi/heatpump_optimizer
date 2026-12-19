"""D1 k3 ex0 -- validate_tibber_token: every failure is answered "cannot_connect" with no log record.

Metric: silent = number of failure probes (of 5: aiohttp.ClientConnectionError at post, TimeoutError,
  a 200 whose body is not JSON (ContentTypeError from resp.json), a 200 whose JSON is null
  (TypeError at the "errors" test), and a programming error RuntimeError raised inside the
  session) for which the real config_flow.validate_tibber_token returns "cannot_connect" and emits
  zero log records at any level on the heatpump_optimizer logger tree. Key: log records the
  production function emits per failing call.
Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex0/tibber_token_silent.py [--perturb]
Expected: baseline silent=5 (+-0); --perturb (one line: `_LOGGER.debug("Tibber token check failed",
  exc_info=True)` in the except arm) silent=0. Null control: a 200 {"data":{"viewer":{"name":"x"}}}
  returns "ok" with 0 records in both arms (null_control_records=0, null_control_ok=1).
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Instrumented symbol: heatpump_optimizer.config_flow:validate_tibber_token.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import importlib.util
import logging
import sys
import time

PERTURB = "--perturb" in sys.argv
_t0p, _t0t = time.process_time(), time.thread_time()


def load_patched(modname, edits):
    spec = importlib.util.find_spec(modname)
    with open(spec.origin, encoding="utf-8") as fh:
        src = fh.read()
    for old, new in edits:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    exec(compile(src, spec.origin, "exec"), mod.__dict__)
    return mod


import aiohttp  # noqa: E402
import heatpump_optimizer  # noqa: E402,F401
if PERTURB:
    cf = load_patched("heatpump_optimizer.config_flow", [(
        "            return \"cannot_connect\"\n    except Exception:\n        return \"cannot_connect\"",
        "            return \"cannot_connect\"\n    except Exception:\n        _LOGGER.debug(\"Tibber token check failed\", exc_info=True)\n        return \"cannot_connect\"",
    )])
else:
    import heatpump_optimizer.config_flow as cf


class Resp:
    def __init__(self, status, body=None, exc=None):
        self.status, self._body, self._exc = status, body, exc

    async def json(self):
        if self._exc:
            raise self._exc
        return self._body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class Session:
    def __init__(self, make):
        self._make = make

    def post(self, *a, **k):
        return self._make()


def raiser(exc):
    def make():
        raise exc
    return make


class Counter(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.n = 0

    def emit(self, record):
        self.n += 1


root = logging.getLogger("custom_components.heatpump_optimizer")
pkg = logging.getLogger("heatpump_optimizer")
counter = Counter()
for lg in (root, pkg, logging.getLogger(cf._LOGGER.name)):
    lg.addHandler(counter)
    lg.setLevel(logging.DEBUG)
    lg.propagate = False


def probe(make):
    cf.async_get_clientsession = lambda hass: Session(make)
    before = counter.n
    verdict = asyncio.run(cf.validate_tibber_token(object(), "tok"))
    return verdict, counter.n - before


cte = aiohttp.ContentTypeError(None, (), message="text/html")
failures = [
    raiser(aiohttp.ClientConnectionError("down")),
    raiser(TimeoutError()),
    lambda: Resp(200, exc=cte),
    lambda: Resp(200, body=None),
    raiser(RuntimeError("programming error inside the session")),
]
silent = 0
for make in failures:
    verdict, records = probe(make)
    if verdict == "cannot_connect" and records == 0:
        silent += 1
ok_verdict, ok_records = probe(lambda: Resp(200, body={"data": {"viewer": {"name": "x"}}}))
print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT silent={silent} count")
print(f"RESULT null_control_ok={int(ok_verdict == 'ok')}")
print(f"RESULT null_control_records={ok_records} count")
_pc, _tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={(_pc / _tc) if _tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    with open("/proc/vmstat", encoding="ascii") as fh:
        print("RESULT swapins=" + next(l.split()[1] for l in fh if l.startswith("pswpin")))
except (OSError, StopIteration):
    print("RESULT swapins=unknown")
