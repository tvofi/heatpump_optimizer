#!/usr/bin/env python3
"""D1-k3-pa0: hostile-payload sweep over the slice's external-input parsers (non-findings).

Metric: per parser, escapes = hostile payloads for which the real parser raises an
  exception outside its declared refusal type (ECL110: the handler's caught tuple
  TypeError/ValueError/OverflowError/RecursionError; cop_law: CopMapError;
  dhw_schedule: DHWWindowError; grid_fee: GridFeeError), and nonfinite = payloads
  for which a non-finite number is returned as a value.
Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/parser_sweep.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: every escapes=0, nonfinite=0.
  --perturb (coordinator._parse_ecl110_state's finiteness check removed, i.e. math.isfinite
  patched to always True inside coordinator): ecl110_nowindow_nonfinite > 0 -- shows the sweep
  can see it (the windowed arm stays 0: `lo <= nan <= hi` is False, so the window refuses NaN too).
  grid_fee month/day range parsers are driven with str tokens only: every caller passes a str.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import math
import sys
import tempfile
import time
import types
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="pa0_sweep_"))
_t0p, _t0t = time.process_time(), time.thread_time()

from heatpump_optimizer import coordinator, cop_law, dhw_schedule, grid_fee  # noqa: E402

PERTURB = "--perturb" in sys.argv
HOSTILE_JSON = ["NaN", "Infinity", "-Infinity", "1e999", "1" + "0" * 400, "1" * 5000,
                '{"displace": NaN}', '{"displace": "nan"}', '{"displace": [1]}',
                '{"displace": {"a": 1}}', '{"command": {"displace": Infinity}}',
                '{"effective_displace": 1e999}', "[" * 200000, "{" * 5, "", "null",
                "true", '"5"', b"\xff\xfe5", b'{"displace": 3}', "x" * 1000000,
                {"displace": float("nan")}, {"displace": 10**400}, 5, None, [1, 2]]
GENERIC = ["", " ", "nan", "inf", "1e999", "\u00b2", "\u0666:00-07:00", "-", "=", ";;;",
           "\n".join(["0 5 10"] * 1000), "x" * 200000, "06:00-07:00-08:00", "24:00-00:00",
           "Mo-Mo 06-07", "jan-jan = 1", "= nan", "Jan = 1e999", 5, None, b"x", ["06:00-07:00", 3]]


def _sweep(fn, payloads, allowed):
    esc = nonfinite = 0
    for p in payloads:
        try:
            out = fn(p)
        except allowed:
            continue
        except Exception as err:  # noqa: BLE001 - counted
            esc += 1
            print(f"# escape {fn.__name__}({str(p)[:30]!r}): {type(err).__name__}")
            continue
        flat = repr(out)
        if "nan" in flat or "inf" in flat:
            nonfinite += 1
            print(f"# nonfinite {fn.__name__}({str(p)[:30]!r}) -> {flat[:60]}")
    return esc, nonfinite


def ecl110(p):
    return coordinator._parse_ecl110_state(p, (-10.0, 10.0))


def ecl110_nowindow(p):
    return coordinator._parse_ecl110_state(p, None)


STR_ONLY = [g for g in GENERIC if isinstance(g, str)]  # the range parsers' callers pass str tokens


def main():
    patches = []
    if PERTURB:
        fake = types.SimpleNamespace(**{n: getattr(math, n) for n in dir(math) if not n.startswith("__")})
        fake.isfinite = lambda _v: True
        patches.append(mock.patch.object(coordinator, "math", fake))
    for p in patches:
        p.start()
    try:
        res = {
            "ecl110": _sweep(ecl110, HOSTILE_JSON, (TypeError, ValueError, OverflowError, RecursionError)),
            "ecl110_nowindow": _sweep(ecl110_nowindow, HOSTILE_JSON,
                                      (TypeError, ValueError, OverflowError, RecursionError)),
            "cop_law": _sweep(cop_law.parse_map, GENERIC + ["0 5\n35 3 nan\n45 2 2", "-5 5\n35 1e999 3\n45 2 2"],
                              cop_law.CopMapError),
            "dhw_windows": _sweep(dhw_schedule.parse_windows, GENERIC, dhw_schedule.DHWWindowError),
            "dhw_weekly": _sweep(dhw_schedule.parse_weekly_windows, GENERIC, dhw_schedule.DHWWindowError),
            "dhw_day_overrides": _sweep(
                lambda s: dhw_schedule.parse_day_overrides(
                    {"dhw_windows_by_day": True, **{k: s for k in dhw_schedule.const.CONF_DHW_WINDOWS_DAY}}),
                GENERIC, ()),
            "grid_fee_rules": _sweep(grid_fee.parse_rules, GENERIC, grid_fee.GridFeeError),
            "grid_fee_month": _sweep(grid_fee.parse_month_range, STR_ONLY, grid_fee.GridFeeError),
            "grid_fee_day": _sweep(grid_fee.parse_day_range, STR_ONLY, grid_fee.GridFeeError),
        }
    finally:
        for p in patches:
            p.stop()
    for name, (esc, nf) in res.items():
        print(f"RESULT {name}_escapes={esc} count")
        print(f"RESULT {name}_nonfinite={nf} count")
    print(f"RESULT perturb={int(PERTURB)}")
    proc, thr = time.process_time() - _t0p, time.thread_time() - _t0t
    print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            swp = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        swp = "0"
    print(f"RESULT swapins={swp}")


if __name__ == "__main__":
    main()
