#!/usr/bin/env python3
"""Check RELEASE_NOTES.md's standing sentences and tooling bullets against local git history.

Metric: (a) option keys (CONF_* string values of const.py) and options/config step ids (strings.json) that a release whose
note says they are unchanged removed since the previous tag; (b) for each tooling bullet's pull request, production files
(custom_components/) its merge changed under a heading that says the integration's behaviour did not change;
(c) words the bullet shares with its merge's title and changed paths.
Run from the export root: REPO=<full clone> python3 dev/audit/rounds/round12/D6/s8/rn_history.py
Local objects only. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rn_checks as R
C = "custom_components/heatpump_optimizer/"

def keys(tag):
    c = R.git("show", f"{tag}:{C}const.py").stdout
    k = set(re.findall(r'^CONF_\w+(?::[^=]+)?\s*=\s*"([^"]+)"', c, re.M))
    s = json.loads(R.git("show", f"{tag}:{C}strings.json").stdout)
    return k, {f"{a}/{b}" for a in ("config", "options") for b in s[a]["step"]}

def merges():
    o = {}
    for l in R.git("log", "--first-parent", "--format=%H%x1f%s%x1f%b%x1e", "v10.1.11..v11.0.1").stdout.split("\x1e"):
        p = l.strip().split("\x1f")
        if len(p) < 3: continue
        m = re.match(r"Merge pull request #(\d+)", p[1]) or re.search(r"\(#(\d+)\)\s*$", p[1])
        if m: o[int(m[1])] = (p[0], p[1] + " " + p[2])
    return o

def unchanged(sec):
    tag, _, body = sec
    txt = "\n".join(l for _, l in body)
    if "setup page ids are unchanged" not in txt: return None
    prev = re.search(r"since (v[\d.]+\d)", txt)[1]
    (k0, s0), (k1, s1) = keys(prev), keys(tag)
    return tag, sorted(k0 - k1), sorted(s0 - s1)

if __name__ == "__main__":
    secs = R.sections(open("RELEASE_NOTES.md", encoding="utf-8").read())
    with ThreadPoolExecutor(4) as ex:
        un = [x for x in ex.map(unchanged, secs) if x]
    for u in un: print("UNCHANGED", *u, sep="\t")
    M = merges(); jobs = []
    for tag, _, body in secs:
        h = ""; nochange = False
        for i, l in body:
            if l.startswith("### "): h = l[4:]; nochange = False
            if l.startswith("No change to the integration's behaviour"): nochange = True
            if l.startswith("- ") and re.match(r"Evidence|CI,|Tooling|Doc", h):
                head = re.split(r"[A-Za-z(`*]", l[2:].replace(" and ", ", "), maxsplit=1)[0]
                for n in map(int, re.findall(r"#(\d{4,})", head)): jobs.append((tag, i, n, nochange, l))
    def files(j):
        sha = M.get(j[2], ("",))[0]
        return R.git("diff", "--name-only", sha + "^1", sha).stdout.split() if sha else []
    with ThreadPoolExecutor(4) as ex: fs = list(ex.map(files, jobs))
    prod = 0
    for (tag, i, n, nc, l), f in zip(jobs, fs):
        t = M.get(n, ("", "?"))[1].lower() + " " + " ".join(f).lower()
        w = {x for x in re.findall(r"[a-z]{4,}", l.lower())} - {"part", "main", "that", "with", "from", "record"}
        p = [x for x in f if x.startswith("custom_components/")]
        prod += bool(nc and p)
        print("BULLET", tag, i, n, "nochange" if nc else "-", len(p), len({x for x in w if x[:5] in t}), " ".join(p)[:160], M.get(n, ("", "?"))[1][:110].replace("\n", " "), sep="\t")
    print(f"RESULT removed_option_keys={sum(len(u[1]) for u in un)} count")
    print(f"RESULT removed_step_ids={sum(len(u[2]) for u in un)} count")
    print(f"RESULT nochange_prs_touching_production={prod} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
