# Metric: for each requirement in manifest.json, query pypi.org JSON + simple API:
#   on_pypi, OSI license (license_expression or OSI classifier), public source URL, and
#   PEP 740 provenance (trusted publishing from public CI) on the newest sdist.
#   failing_requirements = requirements missing any of the four. Key: manifest.json requirements.
# Command: PYTHONPATH=tests/hastub python3 <this file>   (repo root; needs network to pypi.org)
# Expected at 20d2f3a9: requirements=3, failing_requirements=0
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox, 2026-12-19.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import json, re, urllib.request
OSI = {"BSD-3-Clause","MIT","Apache-2.0","BSD-2-Clause","PSF-2.0"}
def get(url, accept=None):
    req = urllib.request.Request(url, headers={"Accept": accept} if accept else {})
    return json.load(urllib.request.urlopen(req, timeout=30))
reqs = json.load(open("custom_components/heatpump_optimizer/manifest.json"))["requirements"]
fail = 0
for r in reqs:
    name = re.split(r"[<>=!~;\[ ]", r, 1)[0]
    info = get(f"https://pypi.org/pypi/{name}/json")["info"]
    lic = info.get("license_expression") or ""
    osi = any(t in OSI for t in re.split(r"[ ()]+", lic)) or any("OSI Approved" in c for c in info["classifiers"])
    src = any("github.com" in (u or "") or "gitlab" in (u or "") for u in (info.get("project_urls") or {}).values())
    files = get(f"https://pypi.org/simple/{name}/", "application/vnd.pypi.simple.v1+json")["files"]
    sd = [f for f in files if f["filename"].endswith(".tar.gz")][-1]
    prov = bool(sd.get("provenance"))
    pinned = "==" in r
    ok = osi and src and prov
    fail += not ok
    print(f"{r}: latest={info['version']} osi={osi} public_source={src} provenance={prov} ({sd['filename']}) exact_pin={pinned}")
print(f"RESULT requirements={len(reqs)}")
print(f"RESULT failing_requirements={fail}")
print(f"RESULT unpinned_requirements={sum('==' not in r for r in reqs)}")
