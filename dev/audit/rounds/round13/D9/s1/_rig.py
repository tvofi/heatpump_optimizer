"""Shared rig of the D9-s1 harnesses (round 13): thread pin, RESULT lines, solve-site hits. No metric of its own."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json as _json
import re
import subprocess
import sys
import time

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(ROOT, _p))
PKG = "custom_components/heatpump_optimizer/"
_P0, _T0 = time.process_time(), time.thread_time()


def result(name, value, unit):
    print(f"RESULT {name}={format(value, '.6g') if isinstance(value, float) else value} {unit}", flush=True)


def footer(other_thread_cpu=0.0):
    process, thread = time.process_time() - _P0, time.thread_time() - _T0
    if other_thread_cpu:
        result("deliberate_thread_cpu_s", other_thread_cpu, "s")
    result("thread_factor", (process - other_thread_cpu) / max(thread, 1e-9), "1")
    result("load1", os.getloadavg()[0], "1")
    with open("/proc/vmstat", encoding="utf-8") as fh:
        result("swapins", next(int(l.split()[1]) for l in fh if l.startswith("pswpin ")), "count")


def enumerated():
    """The universe of D9.M1's solve axis: (kind, callee, file, line, caller)."""
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d9-solves"], check=True, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        kind, callee, where, caller = re.match(r"(\w+) (\S+) <- (\S+) (.+)$", line).groups()
        path, no = where.rsplit(":", 1)
        rows.append((kind, callee, os.path.basename(path), int(no), caller, line))
    return rows


class SiteHits:
    """Which enumerated call sites execute, by sys.monitoring LINE events."""

    def __init__(self):
        self.want, self.hits = {}, {}
        for row in enumerated():
            self.want.setdefault((row[2], row[3]), []).append(row[5])

    def start(self, modules):
        mon = sys.monitoring
        self.tool = 4
        mon.use_tool_id(self.tool, "d9s1")
        mon.register_callback(self.tool, mon.events.LINE, self._line)
        lines = {}
        for file, no in self.want:
            lines.setdefault(file, set()).add(no)

        def walk(code, wanted):
            if wanted & {l for _, _, l in code.co_lines() if l}:
                mon.set_local_events(self.tool, code, mon.events.LINE)
            for const in code.co_consts:
                if hasattr(const, "co_code"):
                    walk(const, wanted)
        for module in modules:
            wanted = lines.get(os.path.basename(module.__file__), set())
            for obj in vars(module).values():
                if getattr(obj, "__module__", None) != module.__name__:
                    continue
                for member in ([obj] if hasattr(obj, "__code__") else list(vars(obj).values()) if isinstance(obj, type) else []):
                    member = getattr(member, "__func__", member)
                    if hasattr(member, "__code__"):
                        walk(member.__code__, wanted)

    def _line(self, code, line):
        key = (os.path.basename(code.co_filename), line)
        if key not in self.want:
            return sys.monitoring.DISABLE
        self.hits[key] = self.hits.get(key, 0) + 1

    def by_row(self):
        return {row: self.hits.get(key, 0) for key, rows in self.want.items() for row in rows}


class Session:
    """aiohttp's shape, answering Open-Meteo's: 15-minutely rows as the request's own parameters ask."""

    def __init__(self):
        self.asked, self.rows = [], 0

    def get(self, url, params=None, timeout=None):
        from heatpump_optimizer import open_meteo as om
        self.asked.append((url, dict(params or {})))
        body = {}
        from datetime import timedelta
        from homeassistant.util import dt as dt_util
        start = dt_util.utcnow().replace(minute=0, second=0, microsecond=0, tzinfo=None) - timedelta(days=int(params.get("past_days", 0) or 0))
        days = int(params.get("past_days", 0) or 0) + int(params.get("forecast_days", 3) or 3)
        for block, minutes in (("minutely_15", 15), ("hourly", 60)):
            if block in params:
                n = days * 1440 // minutes
                self.rows += n
                body[block] = {"time": [(start + timedelta(minutes=minutes * i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)],
                               **{v: [float(i % 90) for i in range(n)] for v in str(params[block]).split(",")}}
        text = _json.dumps(body)

        class Resp:
            status = 200

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                return False

            async def json(self, content_type=None):
                return _json.loads(text)
        return Resp()


def with_open_meteo(coordinator_class):
    """The class's own Open-Meteo fetch back on an instance the replay lane stubbed, answered by :class:`Session`."""
    import types
    from heatpump_optimizer import open_meteo
    session = Session()
    open_meteo.async_get_clientsession = lambda hass: session
    real = coordinator_class._fetch_solar_forecast

    def restore(coord):
        coord._fetch_solar_forecast = types.MethodType(real, coord)
        coord._solar_location = lambda: (59.3, 18.0)
    return restore, session
