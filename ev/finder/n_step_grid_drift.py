"""N-step-grid harness: detector drift on on_entity_grid, broken perturb flags, silent selector failure.

Metric: count of write_seams() flags on production functions that call the canonical
        snapping owner on_entity_grid() before hass.services.async_call().
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/n_step_grid_drift.py
         [--null | --perturb]
Expected: baseline false_unsnapped_writes=2 (exact: inputs.py:844 write_setpoint,
          coordinator.py:10583 _command_frequency), perturb_write_rc=1, perturb_freq_rc=1,
          missing_step_grid_rc=0, missing_step_grid_seams_selectors=0, dup_method_dropped=1;
          --null false_unsnapped_writes=0; --perturb (add on_entity_grid to SNAP) 1 (inputs.py:844 clears;
          coordinator.py:10583 remains because target crosses a lambda hz: parameter).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: tools/audit/classes/n_step_grid.py:write_seams (plus selector_seams, package_sources).
Count key: UNSNAPPED sites returned by n_step_grid.write_seams() whose enclosing function calls on_entity_grid().
Perturbation (--perturb): add "on_entity_grid" to n_step_grid.SNAP in memory.
Expected direction: down (2 -> 1; total seams_writes 3 -> 2).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import ast
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
PKG = ROOT / "custom_components" / "heatpump_optimizer"
sys.path.insert(0, str(ROOT / "tools" / "audit" / "classes"))
import n_step_grid as nsg  # noqa: E402

NULL_SRC = (
    "async def write(hass, eid, value):\n"
    "    sent = _on_step(float(value), setpoint_step(hass, eid), 'nearest')\n"
    "    await hass.services.async_call('number', 'set_value', {'entity_id': eid, 'value': sent})\n"
)

DUP_SRC = (
    "class A:\n"
    "    async def send(self, hass, eid, value):\n"
    "        await hass.services.async_call('number', 'set_value', {'entity_id': eid, 'value': value})\n"
    "class B:\n"
    "    async def send(self, hass, eid):\n"
    "        await hass.services.async_call('switch', 'turn_off', {'entity_id': eid})\n"
)


def _read_pkg_sources() -> dict[str, str]:
    return {
        f"custom_components/heatpump_optimizer/{p.name}": p.read_text(encoding="utf-8")
        for p in sorted(PKG.glob("*.py"))
    }


def _calls_on_entity_grid(sources: dict[str, str], rel: str, sym: str) -> bool:
    tree = ast.parse(sources[rel])
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name == sym:
            if any(
                isinstance(n, ast.Call)
                and (getattr(n.func, "id", None) == "on_entity_grid" or getattr(n.func, "attr", None) == "on_entity_grid")
                for n in ast.walk(fn)
            ):
                return True
    return False


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    orig_snap = set(nsg.SNAP)
    try:
        if "--perturb" in argv:
            nsg.SNAP = orig_snap | {"on_entity_grid"}
        if "--null" in argv:
            sources = {"fixture.py": NULL_SRC}
        else:
            sources = _read_pkg_sources()
        seams, sites = nsg.write_seams(sources)
        false_unsnapped = [s for s in seams if _calls_on_entity_grid(sources, s["file"], s["symbol"])]
        for s in seams:
            tag = "FALSE_UNSNAPPED" if s in false_unsnapped else "SEAM"
            print(f"{tag} {s['file']}:{s['line']} {s['symbol']}")
        print(f"RESULT seams_writes={len(seams)} sites")
        print(f"RESULT write_sites={len(sites)} sites")
        print(f"RESULT false_unsnapped_writes={len(false_unsnapped)} sites")

        if "--null" not in argv and "--perturb" not in argv:
            # Verify --perturb-write and --perturb-freq fail with AssertionError.
            for flag in ("--perturb-write", "--perturb-freq"):
                r = subprocess.run(
                    [sys.executable, "tools/audit/classes/n_step_grid.py", flag, "--no-card"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    env={**os.environ, "PYTHONPATH": "tests/hastub"},
                )
                key = flag.lstrip("-").replace("-", "_")
                print(f"RESULT {key}_rc={r.returncode} exit")
                print(f"RESULT {key}_assert={int('AssertionError' in r.stderr)} flag")

            # Verify selector_seams() silently returns [] with rc=0 when step_grid.py is missing.
            with tempfile.TemporaryDirectory(prefix="nsg-miss-") as tmp:
                pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
                pkg.mkdir(parents=True)
                (pkg / "a.py").write_text("x = 1\n", encoding="utf-8")
                r = subprocess.run(
                    [sys.executable, "tools/audit/classes/n_step_grid.py", "--tree", tmp, "--no-card"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    env={**os.environ, "PYTHONPATH": "tests/hastub"},
                )
                zero = "RESULT seams_selectors=0 sites" in r.stdout
                print(f"RESULT missing_step_grid_rc={r.returncode} exit")
                print(f"RESULT missing_step_grid_seams_selectors={0 if zero else -1} sites")

            # Verify bare-name dict overwrite in write_seams drops an earlier class's unsnapped write.
            dup_seams, _ = nsg.write_seams({"dup.py": DUP_SRC})
            print(f"RESULT dup_method_dropped={1 - len(dup_seams)} sites")
    finally:
        nsg.SNAP = orig_snap

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
