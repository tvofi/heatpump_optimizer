#!/usr/bin/env python3
"""In which Home Assistant release does an entry-less DataUpdateCoordinator start to call frame.report_usage?

Metric: 1 when the `config_entry is UNDEFINED` branch of the wheel's helpers/update_coordinator.py calls report_usage.
Command: python3 dev/audit/rounds/round13/D6/s7/ha_wheel_frame.py   (needs PyPI; downloads to a temp directory)
Expected, exact: 2025.5.0=0, 2025.7.4=0, 2025.8.0=1. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 container.
"""
import ast, glob, subprocess, sys, tempfile, zipfile
d = tempfile.mkdtemp()
for v in ("2025.5.0", "2025.7.4", "2025.8.0"):
    subprocess.run([sys.executable, "-m", "pip", "download", "-q", "--no-deps", "--only-binary", ":all:", "--python-version", "3.13.7",
                    "-d", d, f"homeassistant=={v}"], check=True)
    src = zipfile.ZipFile(glob.glob(f"{d}/homeassistant-{v}-*.whl")[0]).read("homeassistant/helpers/update_coordinator.py").decode()
    hit = 0
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.If) and "UNDEFINED" in ast.unparse(n.test):
            hit |= any("report_usage" in ast.unparse(b) for b in n.body)
    print(f"RESULT reports_usage[{v}]={hit} flag")
