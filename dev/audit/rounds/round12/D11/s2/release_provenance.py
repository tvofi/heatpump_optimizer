#!/usr/bin/env python3
"""D11.M2 SLSA Build L1 'Provenance Exists' / 'Distribute provenance': is the file a user installs the attested one?

Metric: of the last --n releases, how many release assets (the ZIP hacs.json names) have a GitHub build-provenance
attestation for their own sha256 digest. Null control: the same query on the digest .github/workflows/release.yml's step
'Digest the tag's tree' attests (git archive --format=tar <tag>).
Hooks .github/workflows/release.yml (jobs.release.steps, subject-digest read from the tree) and the asset it uploads.
Perturbation: --subject zip-of-tree (query the attested digest in place of the asset's): 0 -> n.
Run: python3 dev/audit/rounds/round12/D11/s2/release_provenance.py --repo <checkout with tags> [--n 5] [--subject zip-of-tree]
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; count metric. Token: GITHUB_TOKEN or GH_TOKEN.
"""
import envtail  # thread pin and the contract's tail lines
import argparse, hashlib, json, os, pathlib, re, subprocess, urllib.request, urllib.error
p = argparse.ArgumentParser(); p.add_argument("--repo", required=True); p.add_argument("--n", type=int, default=5); p.add_argument("--subject", default="asset"); a = p.parse_args()
R = "repos/tvofi/heatpump_optimizer"; T = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
def get(path, raw=False):
    q = urllib.request.Request("https://api.github.com/" + path, headers={"Authorization": "Bearer " + T, "User-Agent": "audit", "Accept": "application/octet-stream" if raw else "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as r: return r.read() if raw else json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404: return None
        raise
wf = pathlib.Path(".github/workflows/release.yml").read_text(); h = json.loads(pathlib.Path("hacs.json").read_text())
print("INFO hacs.json", h); print("INFO subject", re.findall(r"subject-(?:name|digest|path):.*", wf))
rel = [r for r in get(f"{R}/releases?per_page=30") if r["assets"]][:a.n]; A = B = S = 0
for r in rel:
    t = r["tag_name"]; s = r["assets"][0]
    z = hashlib.sha256(get(f"{R}/releases/assets/{s['id']}", True)).hexdigest()
    tar = subprocess.run(["git", "-C", a.repo, "archive", "--format=tar", t], capture_output=True, check=True).stdout
    d = hashlib.sha256(tar).hexdigest(); q = lambda x: len((get(f"{R}/attestations/sha256:{x}") or {}).get("attestations", []))
    za, ta = q(d if a.subject != "asset" else z), q(d); A += za > 0; B += ta > 0
    S += any(x["name"].endswith((".minisig", ".asc", ".sig", ".sign", ".sigstore", ".sigstore.json", ".intoto.jsonl")) for x in r["assets"])
    ty = subprocess.run(["git", "-C", a.repo, "cat-file", "-t", t], capture_output=True, text=True).stdout.strip()
    print("INFO", t, s["name"], z[:12], "asset_attestations", za, "tree_attestations", ta, "tag_object", ty)
print(f"RESULT assets_attested={A}/{len(rel)} releases\nRESULT tree_attested={B}/{len(rel)} releases\nRESULT assets_signed={S}/{len(rel)} releases")
