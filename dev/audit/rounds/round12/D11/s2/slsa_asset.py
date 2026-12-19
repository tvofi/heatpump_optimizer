#!/usr/bin/env python3
"""SLSA v1.2 Build track, 'Provenance generation: Exists' / 'Distribute provenance', checked against the
artefact users actually install: the release asset heatpump_optimizer.zip.

Metrics:
  workflow_attests_asset   1 if a step of .github/workflows/release.yml that uses
                           actions/attest-build-provenance names the release asset ($ASSET or the
                           zip path) in subject-path / subject-digest / subject-name, else 0
  window_releases          releases published in the D11 window (GET /releases)
  assets_with_provenance   of their heatpump_optimizer.zip assets, those whose sha256 digest has an
                           attestation (GET /attestations/sha256:<digest> answers non-empty)
  tags_with_provenance     of the same releases, those whose `git archive --format=tar <tag>` digest
                           has an attestation (the subject release.yml attests today)
Count key: the release tag; digests are the API's asset digest and a recomputed git-archive sha256.
Instrumented symbol: .github/workflows/release.yml job `release`, step 'Attest the tag's tree'.
Command (from the worktree root): python3 dev/audit/rounds/round12/D11/s2/slsa_asset.py
Expected at baseline 20d2f3a9e5 (2026-12-19): workflow_attests_asset=0, assets_with_provenance=0,
tags_with_provenance=window_releases. Exact (counts).
"""
import json, os, re, resource, subprocess, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
t0p, t0t = time.process_time(), time.thread_time()
LO, HI = "2026-12-12T14:15:42Z", "2026-12-19T14:15:42Z"
R = "repos/tvofi/heatpump_optimizer"
wf = open(".github/workflows/release.yml").read()
attests = 0
for step in re.split(r"\n      - ", wf):
    if "actions/attest-build-provenance" in step:
        w = step.split("with:", 1)[1] if "with:" in step else ""
        if re.search(r"subject-(path|digest|name):[^\n]*(ASSET|\.zip)", w):
            attests = 1
def gh(ep):
    p = subprocess.run(["gh", "api", ep], capture_output=True, text=True)
    return json.loads(p.stdout) if p.returncode == 0 else None
rels = [r for r in (gh(f"{R}/releases?per_page=100") or []) if r.get("published_at") and LO < r["published_at"] <= HI]
a_ok = t_ok = 0
for r in rels:
    tag = r["tag_name"]
    for a in r["assets"]:
        if a["name"] == "heatpump_optimizer.zip" and a.get("digest"):
            res = gh(f"{R}/attestations/{a['digest']}")
            a_ok += bool(res and res.get("attestations"))
    subprocess.run(["git", "fetch", "-q", "--no-tags", "origin", f"refs/tags/{tag}:refs/tags/{tag}"], capture_output=True)
    tar = subprocess.run(["git", "archive", "--format=tar", tag], capture_output=True)
    if tar.returncode == 0:
        import hashlib
        res = gh(f"{R}/attestations/sha256:{hashlib.sha256(tar.stdout).hexdigest()}")
        t_ok += bool(res and res.get("attestations"))
print(f"RESULT workflow_attests_asset={attests}")
print(f"RESULT window_releases={len(rels)} releases")
print(f"RESULT assets_with_provenance={a_ok} assets")
print(f"RESULT tags_with_provenance={t_ok} tags")
tp, tt = time.process_time() - t0p, time.thread_time() - t0t
print(f"RESULT thread_factor={tp / tt if tt else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
