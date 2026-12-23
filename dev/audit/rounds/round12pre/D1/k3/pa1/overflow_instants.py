"""D1 R12-pre k3 pa1: an extreme offset-carrying instant escapes the datetime parsers.

Metric: escaped_seams = how many of the three driven production seams let an
OverflowError (or any non-domain exception) out when ONE element of an external
or stored payload carries an instant whose UTC conversion leaves datetime's
range ("0001-01-01T00:00:00+05:00"). Keyed on what each seam delivers: the
solve's return code, the options-save validator raising, the restore raising.
  seam A: coordinator.async_run_optimization with a PV forecast entity
          (replay_doc.parse_pv_forecast_attributes -> _pv_time) -> "solve_failed"
  seam B: pv_forecast.save_errors (the solar_pv options page) raises
  seam C: coordinator._async_load_manual_plan (manual_plan.parse_channel ->
          _parse_dt -> _coerce_awareness) raises past its except
Command:  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/overflow_instants.py [--perturb] [--null]
Expected: baseline escaped_seams=3; --perturb 0; --null 0 (in-range "+05:00" stamp).
Perturbation (--perturb, in memory): replay_doc._pv_time returns None on
OverflowError, manual_plan._parse_dt maps OverflowError to ManualPlanError
(the one-line "except (ValueError, OverflowError)" a fix would make).
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, json, logging, sys, tempfile, time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
os.environ.setdefault("TMPDIR", tempfile.gettempdir())
_TMP = tempfile.mkdtemp(prefix="pa1_overflow_")
logging.disable(logging.CRITICAL)

ap = argparse.ArgumentParser()
ap.add_argument("--perturb", action="store_true")
ap.add_argument("--null", action="store_true")
args = ap.parse_args()

t_proc0, t_thr0 = time.process_time(), time.thread_time()
import golden
from golden import START
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
from heatpump_optimizer import const, manual_plan, pv_forecast, replay_doc
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

BAD = "2026-01-01T00:00:00+05:00" if args.null else "0001-01-01T00:00:00+05:00"

if args.perturb:
    _orig_pv_time, _orig_parse_dt = replay_doc._pv_time, manual_plan._parse_dt

    def _pv_time(raw):
        try:
            return _orig_pv_time(raw)
        except OverflowError:
            return None

    def _parse_dt(value, reference):
        try:
            return _orig_parse_dt(value, reference)
        except OverflowError as err:
            raise manual_plan.ManualPlanError(str(err), reason="invalid_datetime", value=str(value)) from err

    replay_doc._pv_time = _pv_time
    manual_plan._parse_dt = _parse_dt

dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
dt_util.freeze(START)
t0 = START.replace(tzinfo=golden.SCENARIO_ZONE)
cfg = golden.coordinator_scenarios()["coord_pv_forecast_sensor"]


def pv_state():
    rows = [{"period_start": (t0 + timedelta(minutes=30 * i)).isoformat(), "pv_estimate": 1.0}
            for i in range(48)]
    rows.append({"period_start": BAD, "pv_estimate": 1.0})  # one element of 49
    return FakeState("0", attributes={"detailedForecast": rows}, last_updated=t0)


escaped = 0
# seam A: a whole solve
hass = FakeHass()
hass.states.set("sensor.pv_forecast", pv_state())
coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
coord._prices = [{"total": 0.6 + 0.5 * (h % 12) / 12.0, "starts_at": (START + timedelta(hours=h)).isoformat(),
                  "level": "NORMAL"} for h in range(48)]
coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -2.0,
                            "wind_speed": 3.0, "precipitation": 0.0} for h in range(48)]
rc = asyncio.run(coord.async_run_optimization())
print(f"seam A async_run_optimization -> {rc!r}, solve_failures={coord._solve_failures}")
escaped += rc == "solve_failed"

# seam B: the options-page validator
try:
    out = asyncio.run(pv_forecast.save_errors(hass, ["sensor.pv_forecast"]))
    print(f"seam B save_errors -> {out!r}")
except Exception as err:  # noqa: BLE001
    print(f"seam B save_errors RAISED {type(err).__name__}: {err}")
    escaped += 1

# seam C: restoring a stored manual plan (naive expiry, as `_AT` admits)
key = coord._manual_plan_store._key
storage._DISK[key] = json.dumps({"expires_at": (START + timedelta(hours=8)).replace(tzinfo=None).isoformat(),
                                 "space_slots": [{"start": BAD, "end": (START + timedelta(hours=7)).replace(tzinfo=None).isoformat()}],
                                 "dhw_slots": None, "created_at": None})
storage._VERSIONS.pop(key, None)
try:
    asyncio.run(coord._async_load_manual_plan())
    print(f"seam C _async_load_manual_plan -> override={coord._manual_override is not None}, store now {storage._DISK.get(key)}")
except Exception as err:  # noqa: BLE001
    print(f"seam C _async_load_manual_plan RAISED {type(err).__name__}: {err}")
    escaped += 1

proc, thr = time.process_time() - t_proc0, time.thread_time() - t_thr0
print(f"RESULT escaped_seams={escaped} seams")
print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    swapins = int(next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:  # noqa: BLE001
    swapins = -1
print(f"RESULT swapins={swapins}")
