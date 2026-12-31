"""Shared rig of the D9-s1 harnesses (round 13): thread pin, RESULT lines, solve-site hits. No metric of its own."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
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
