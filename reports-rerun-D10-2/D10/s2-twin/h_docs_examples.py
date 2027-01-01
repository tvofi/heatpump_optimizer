"""D10-s2-76 harness: docs-examples Blueprints Exchange parity check.

Metric: count of blueprints under blueprints/automation/*.yaml missing from the topic cited in quality_scale.yaml.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_docs_examples.py
Perturb: --perturb=add-missing-links (adds the missing filenames into the fetched post body in memory)
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, fetched 2026-12-31):
  shipped_blueprints=5 count (exact)
  linked_on_exchange=3 count (exact)
  missing_from_exchange=2 count (exact)
  readme_missing_blueprints=0 count (exact)
Machine: linux x86_64 shared cloud container (requires outbound HTTPS to community.home-assistant.io; prints no usernames).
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
import json
import pathlib
import re
import resource
import sys
import time
import urllib.request

import yaml


def _missing(shipped: list[str], body: str) -> list[str]:
    return [name for name in shipped if name not in body]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["none", "add-missing-links"], default="none")
    args = ap.parse_args()

    qs = yaml.safe_load(pathlib.Path("custom_components/heatpump_optimizer/quality_scale.yaml").read_text())
    comment = qs["rules"]["docs-examples"]["comment"]
    m_url = re.search(r"https://community\.home-assistant\.io/t/[^\s/]+/\d+", comment)
    if not m_url:
        print("RESULT error=no_exchange_url_in_quality_scale string")
        return 2
    topic_url = m_url.group(0) + ".json"
    shipped = sorted(p.name for p in pathlib.Path("blueprints/automation").glob("*.yaml"))
    readme = pathlib.Path("README.md").read_text()
    readme_miss = _missing(shipped, readme)

    req = urllib.request.Request(topic_url, headers={"User-Agent": "hpo-d10-audit/1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    # Read only post HTML bodies; never inspect or print author identifiers.
    body = "\n".join(post.get("cooked", "") for post in payload.get("post_stream", {}).get("posts", []))
    if args.perturb == "add-missing-links":
        body += "\n" + "\n".join(_missing(shipped, body))
    miss = _missing(shipped, body)

    print(f"RESULT shipped_blueprints={len(shipped)} count")
    print(f"RESULT linked_on_exchange={len(shipped) - len(miss)} count")
    print(f"RESULT missing_from_exchange={len(miss)} count")
    print(f"RESULT readme_missing_blueprints={len(readme_miss)} count")
    print(f"RESULT missing_names={','.join(miss) if miss else 'none'} list")
    t_cpu = time.thread_time()
    p_cpu = time.process_time()
    tf = (p_cpu / t_cpu) if t_cpu > 0 else 1.0
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
