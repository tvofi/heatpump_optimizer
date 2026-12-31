"""Shared builders of seat D8-s3 (round 13): entities through the real async_setup_entry. No RESULT of its own."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, json, sys, tempfile, time
from pathlib import Path
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
ROOT = Path.cwd()
for _p in ("tests", "custom_components", "tests/hastub"):
    if str(ROOT / _p) not in sys.path:
        sys.path.insert(0, str(ROOT / _p))
import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402,F401
from heatpump_optimizer import const  # noqa: E402
PKG = ROOT / "custom_components/heatpump_optimizer"
PLATFORMS = ("sensor", "binary_sensor", "button", "climate", "datetime", "switch")
LANGS = sorted(p.stem for p in (PKG / "translations").glob("*.json"))
STRINGS = json.loads((PKG / "strings.json").read_text())
TR = {l: json.loads((PKG / "translations" / f"{l}.json").read_text()) for l in LANGS}
T0, C0 = time.thread_time(), time.process_time()


def collect(coord, entry, hass):
    out = []
    entry.runtime_data = coord
    for plat in PLATFORMS:
        got = []
        asyncio.run(importlib.import_module(f"heatpump_optimizer.{plat}").async_setup_entry(
            hass, entry, lambda es, *a, **k: got.extend(es)))
        for e in got:
            e.hass = hass
        out += [(plat, e) for e in got]
    return out


def build(config, states=None):
    """(hass, entry, coord): real coordinator, one real input cycle, data published."""
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    hass = FakeHass()
    for k, v in (states or {}).items():
        hass.states.set(k, v if isinstance(v, FakeState) else FakeState(v))
    entry = FakeEntry(data=config)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


def enabled(e):
    return bool(getattr(e, "entity_registry_enabled_default", getattr(e, "_attr_entity_registry_enabled_default", True)))


def footer():
    tc = time.thread_time() - T0
    print(f"RESULT thread_factor={(time.process_time() - C0) / max(tc, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    sw = [l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')]
    print(f"RESULT swapins={sw[0] if sw else 0} count")
