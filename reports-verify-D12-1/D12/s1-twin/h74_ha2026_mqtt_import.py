#!/usr/bin/env python3
"""Prove coordinator.py's top-level mqtt import breaks HA 2026.12.4 without paho-mqtt (D12-s1-74).

Metric: count of modules in custom_components/heatpump_optimizer/*.py that fail to
import with ModuleNotFoundError on Home Assistant 2026.12.4 when optional
after_dependencies integration `mqtt` (and its requirement `paho-mqtt`) is not
installed (count, exact).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/h74_ha2026_mqtt_import.py
Expected: baseline_failed_modules=11, perturbed_failed_modules=0, null_control_failed_modules=0 (exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci; also verified against real homeassistant==2026.12.4 and 2025.6.0)
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import ast  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
PKG_DIR = ROOT / "custom_components" / "heatpump_optimizer"

_CHILD_CODE = r"""
import importlib, importlib.abc, json, sys, types
from pathlib import Path

mode = sys.argv[1]
root = Path(sys.argv[2])
pkg_dir = root / "custom_components" / "heatpump_optimizer"
if mode in ("real", "real_lazy_mqtt"):
    # Do not prepend tests/hastub when explicitly verifying an installed Home Assistant.
    sys.path[:] = [p for p in sys.path if "hastub" not in p]
sys.path.insert(0, str(root / "custom_components"))

if mode in ("sim_missing_paho", "sim_lazy_mqtt", "real_lazy_mqtt"):
    if mode != "real_lazy_mqtt":
        class _BlockMqtt(importlib.abc.MetaPathFinder):
            def find_spec(self, fullname, path, target=None):
                if fullname == "homeassistant.components.mqtt":
                    raise ModuleNotFoundError("No module named 'paho'")
                return None
        sys.meta_path.insert(0, _BlockMqtt())
        # Drop any preloaded stub so import triggers the finder.
        sys.modules.pop("homeassistant.components.mqtt", None)
    if mode in ("sim_lazy_mqtt", "real_lazy_mqtt"):
        # Perturbation: rewrite coordinator.py's module-level `from homeassistant.components import mqtt`
        # to a lazy placeholder in memory (leaving all other modules and lines untouched).
        import importlib.machinery
        coord_path = (pkg_dir / "coordinator.py").resolve()
        class _LazyCoord(importlib.abc.MetaPathFinder, importlib.abc.Loader):
            def find_spec(self, fullname, path, target=None):
                if fullname == "heatpump_optimizer.coordinator":
                    return importlib.machinery.ModuleSpec(fullname, self, origin=str(coord_path))
                return None
            def create_module(self, spec):
                return None
            def exec_module(self, module):
                src = coord_path.read_text(encoding="utf-8")
                src = src.replace("from homeassistant.components import mqtt\n", "mqtt = None  # perturbed lazy import\n", 1)
                module.__file__ = str(coord_path)
                exec(compile(src, str(coord_path), "exec"), module.__dict__)
        sys.meta_path.insert(0, _LazyCoord())
elif mode == "null_mqtt_ok":
    # Null control matching HA 2025.6.0, where homeassistant.components.mqtt imports without paho.
    import homeassistant.components as hac
    m = types.ModuleType("homeassistant.components.mqtt")
    m.async_subscribe = None
    sys.modules["homeassistant.components.mqtt"] = m
    setattr(hac, "mqtt", m)

ha_ver = "unknown"
try:
    import homeassistant.const as ha_const
    ha_ver = getattr(ha_const, "__version__", "hastub")
except Exception:
    pass

mods = sorted(p.stem for p in pkg_dir.glob("*.py") if p.stem != "__init__")
errs = {}
for m in mods:
    try:
        importlib.import_module(f"heatpump_optimizer.{m}")
    except Exception as e:
        errs[m] = f"{type(e).__name__}: {e}"
print(json.dumps({"ha_version": ha_ver, "total": len(mods), "failed": len(errs), "errors": errs}))
"""


def _run_child(mode: str) -> dict[str, object]:
    env = os.environ.copy()
    if mode in ("real", "real_lazy_mqtt"):
        env.pop("PYTHONPATH", None)
    else:
        env["PYTHONPATH"] = str(ROOT / "tests" / "hastub")
    proc = subprocess.run(
        [sys.executable, "-c", _CHILD_CODE, mode, str(ROOT)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _manifest_and_ast() -> dict[str, object]:
    manifest = json.loads((PKG_DIR / "manifest.json").read_text(encoding="utf-8"))
    after_deps = list(manifest.get("after_dependencies", []))
    deps = list(manifest.get("dependencies", []))
    reqs = list(manifest.get("requirements", []))
    top_level_mqtt = 0
    top_level_after_dep: list[str] = []
    for p in sorted(PKG_DIR.glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module:
                if node.module == "homeassistant.components":
                    for alias in node.names:
                        if alias.name in after_deps:
                            top_level_after_dep.append(f"{p.name}:{node.lineno}:{alias.name}")
                            if alias.name == "mqtt":
                                top_level_mqtt += 1
                elif node.module.startswith("homeassistant.components."):
                    sub = node.module.split(".")[2]
                    if sub in after_deps:
                        top_level_after_dep.append(f"{p.name}:{node.lineno}:{sub}")
                        if sub == "mqtt":
                            top_level_mqtt += 1
    return {
        "mqtt_in_after_deps": "mqtt" in after_deps,
        "mqtt_in_deps": "mqtt" in deps,
        "paho_in_reqs": any("paho" in r.lower() for r in reqs),
        "top_level_mqtt_imports": top_level_mqtt,
        "top_level_after_dep_imports": top_level_after_dep,
    }


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def main() -> int:
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()

    meta = _manifest_and_ast()
    real_mode = "--real" in sys.argv
    if real_mode:
        base = _run_child("real")
        mode_name = f"real_ha_{base['ha_version']}"
        pert = _run_child("real_lazy_mqtt")
    else:
        base = _run_child("sim_missing_paho")
        mode_name = "sim_ha_2026_12_4_missing_paho"
        pert = _run_child("sim_lazy_mqtt")
    null = _run_child("null_mqtt_ok")

    print(f"DETAIL mode={mode_name}")
    print(f"DETAIL manifest_ast={meta}")
    print(f"DETAIL baseline={base}")
    print(f"DETAIL perturbed={pert}")
    print(f"DETAIL null_control={null}")
    print(f"RESULT modules_total={base['total']} count")
    print(f"RESULT baseline_failed_modules={base['failed']} count")
    print(f"RESULT perturbed_failed_modules={pert['failed']} count")
    print(f"RESULT null_control_failed_modules={null['failed']} count")
    print(f"RESULT mqtt_in_after_deps={int(bool(meta['mqtt_in_after_deps']))} bool")
    print(f"RESULT mqtt_in_deps={int(bool(meta['mqtt_in_deps']))} bool")
    print(f"RESULT paho_in_reqs={int(bool(meta['paho_in_reqs']))} bool")
    print(f"RESULT top_level_mqtt_imports={meta['top_level_mqtt_imports']} count")
    print(f"RESULT top_level_after_dep_imports={len(meta['top_level_after_dep_imports'])} count")
    _telemetry(t0_cpu, t0_thr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
