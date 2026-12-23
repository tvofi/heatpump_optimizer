#!/usr/bin/env python3
"""Verifier D11-late, the live reads (about 20 calls plus 2 per merge after the baseline).
s2-03: for the last five releases, the ZIP's own digest as GitHub publishes it on the asset, looked up as an attestation subject; every attested
subject name for the tag's tree tar; null: an all-zero digest must have none. s2-04: which active ruleset has the code-owner rule.
s2-01/02: merges in <base>..<main> with no green `gate` at the head, and with no non-author merge verdict naming the head.
Run: python3 live_reads.py --repo R --base SHA --main SHA (GH_TOKEN)"""
import argparse, base64, collections, hashlib, json, os, re, subprocess, time, urllib.error, urllib.request
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--repo", "--base", "--main")]; a = p.parse_args(); N = [0]
TOK = os.environ.get("GH_TOKEN") or os.environ["GITHUB_TOKEN"]
def get(u):
    for i in range(3):
        N[0] += 1
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/repos/tvofi/heatpump_optimizer/" + u, headers={"Authorization": "Bearer " + TOK, "User-Agent": "verify"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code in (403, 429): raise SystemExit(f"QUOTA {e.code} after {N[0]} calls")
        time.sleep(2)
    raise SystemExit(f"UNREADABLE {u}")
git = lambda *x, b=False: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=not b).stdout
def att(d):
    r = (get(f"attestations/sha256:{d}") or {}).get("attestations", []); s = []
    for x in r:
        try: s += [q["name"] for q in json.loads(base64.b64decode(x["bundle"]["dsseEnvelope"]["payload"]))["subject"]]
        except Exception: s.append("?")
    return len(r), s
z = t = 0; R = [r for r in get("releases?per_page=15") if r["assets"]][:5]
for r in R:
    A = next(x for x in r["assets"] if x["name"] == "heatpump_optimizer.zip"); d = (A.get("digest") or "").replace("sha256:", "")
    git("fetch", "-q", "origin", f"refs/tags/{r['tag_name']}:refs/tags/{r['tag_name']}"); tar = hashlib.sha256(git("archive", "--format=tar", r["tag_name"], b=True)).hexdigest()
    x, y = att(d) if d else ("no digest", []), att(tar); z += bool(d) and x[0] > 0; t += y[0] > 0; print("INFO", r["tag_name"], "zip", x, "tar", y)
print(f"RESULT zip_attested={z}/{len(R)} tar_attested={t}/{len(R)} null={att('0' * 64)[0]}")
for s in get("rulesets"):
    f = get(f"rulesets/{s['id']}"); print("INFO ruleset", s["name"], s["enforcement"], [(q["type"], (q.get("parameters") or {}).get("require_code_owner_review")) for q in f["rules"] if q["type"] in ("pull_request", "required_status_checks")])
M = [l.split(" ", 1) for l in git("log", "--first-parent", "--format=%H %s", f"{a.base}..{a.main}").splitlines()]
no = []; nv = []; n = 0
for h, s in M:
    m = re.match(r"Merge pull request #(\d+)", s)
    if not m: continue
    k = int(m.group(1)); n += 1; head = git("rev-parse", h + "^2").strip(); at = git("show", "-s", "--format=%cI", h).strip()
    import datetime as D; T = D.datetime.fromisoformat(at).astimezone(D.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    c = get(f"commits/{head}/check-runs?check_name=gate&filter=all&per_page=100")["check_runs"]
    if not any(q["conclusion"] == "success" and q["completed_at"] <= T for q in c): no.append(k)
    C = get(f"issues/{k}/comments?per_page=100")
    if not any(head.startswith(v) for q in C for v in re.findall(r"Fix review:\s*merge\W+([0-9a-f]{7,40})", q["body"] or "") if q["created_at"] <= T): nv.append((k, s[-45:]))
print(f"RESULT merges_after_baseline={n} no_green_gate={len(no)} {no}\nRESULT no_verdict_comment_at_head={len(nv)} {nv}\nRESULT api_calls={N[0]}")
