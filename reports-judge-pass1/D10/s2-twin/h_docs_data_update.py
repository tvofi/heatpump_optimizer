"""D10-s2-75 harness: docs-data-update check hooking OpenMeteoSolar._should_refresh.

Metric: count of README Data-updates section gap plus undocumented Open-Meteo cadence constants (20 min refresh, 90 min observation max age).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_docs_data_update.py
Perturb: --perturb=document-cadence
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  should_refresh_at_19m=0 bool (exact)
  should_refresh_at_21m=1 bool (exact)
  readme_data_update_heading=0 bool (exact)
  undocumented_cadence_constants=2 count (exact)
Machine: linux x86_64 shared cloud container (counts are contention-immune).
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import pathlib
import re
import resource
import sys
import time
from datetime import UTC, datetime, timedelta

sys.path.insert(0, os.getcwd())
sys.path.insert(0, "tests")

from harness import FakeHass  # noqa: E402
from custom_components.heatpump_optimizer import const, open_meteo  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["none", "document-cadence"], default="none")
    args = ap.parse_args()

    hass = FakeHass()
    client = open_meteo.OpenMeteoSolar(hass, 59.3, 18.0)
    t0 = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
    client._last_attempt = t0
    r19 = 1 if client._should_refresh(t0 + timedelta(minutes=19), force=False) else 0
    r21 = 1 if client._should_refresh(t0 + timedelta(minutes=21), force=False) else 0

    readme = pathlib.Path("README.md").read_text()
    docs_all = "\n".join(
        [readme, *(p.read_text() for p in sorted(pathlib.Path("docs").glob("*.md")))]
    )
    if args.perturb == "document-cadence":
        add = (
            f"\n## Data updates\nOpen-Meteo refreshes at most every {const.OPEN_METEO_MIN_REFRESH_MINUTES} minutes; "
            f"satellite observations expire after {const.OPEN_METEO_OBSERVED_MAX_AGE_MINUTES} minutes.\n"
        )
        readme += add
        docs_all += add

    has_heading = 1 if re.search(r"^##\s+Data updates\b", readme, re.M | re.I) else 0
    # Check whether Open-Meteo paragraphs document each live constant
    om_lines = [line for line in docs_all.splitlines() if "open-meteo" in line.lower() or "open_meteo" in line.lower()]
    om_ctx = "\n".join(om_lines)
    doc_refresh = bool(re.search(rf"\b{const.OPEN_METEO_MIN_REFRESH_MINUTES}\s*min", om_ctx, re.I))
    doc_obs_age = bool(re.search(rf"\b{const.OPEN_METEO_OBSERVED_MAX_AGE_MINUTES}\s*min", om_ctx, re.I))
    undocumented = (0 if doc_refresh else 1) + (0 if doc_obs_age else 1)

    print(f"RESULT should_refresh_at_19m={r19} bool")
    print(f"RESULT should_refresh_at_21m={r21} bool")
    print(f"RESULT min_refresh_minutes={const.OPEN_METEO_MIN_REFRESH_MINUTES} min")
    print(f"RESULT observed_max_age_minutes={const.OPEN_METEO_OBSERVED_MAX_AGE_MINUTES} min")
    print(f"RESULT readme_data_update_heading={has_heading} bool")
    print(f"RESULT undocumented_cadence_constants={undocumented} count")
    t_cpu = time.thread_time()
    p_cpu = time.process_time()
    tf = (p_cpu / t_cpu) if t_cpu > 0 else 1.0
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
