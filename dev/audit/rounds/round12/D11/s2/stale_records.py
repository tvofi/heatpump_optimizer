#!/usr/bin/env python3
"""D11.M3 staleness the `citations` class does not reach.

Metrics, over every dev/governance/decisions/*.md, .github/CODEOWNERS and named HANDOVER traps, each re-read from the tree:
 status_mismatch   decisions whose own status disagrees with the record or the tree: front matter `accepted` with a
                   non-empty superseded-by; front matter `superseded` with a body `Status: accepted`; `proposed` while the
                   same line says it is in force
 dead_paths        backticked repo paths (a `/` and a known top directory) of the decisions that `git ls-files` does not hold
 owners_dead       CODEOWNERS patterns matching no tracked file
 handover_false    statements of dev/programme/HANDOVER.md below that the tree contradicts, of those below
 record_dead       backticked repo paths of HANDOVER.md and the plan of record that are not tracked, per file
 policy_unowned    files of the policy corpus (policy_lint.mjs --corpus-filter + decisions) no CODEOWNERS pattern gives an owner
Hooks tools/policy/policy_lint.mjs (--corpus-filter) and .github/CODEOWNERS.
Perturbation: --fix-status drops superseded-by and the proposed word in memory: status_mismatch falls to the body-only rows.
Run (export root, needs a `git ls-files`): python3 dev/audit/rounds/round12/D11/s2/stale_records.py --repo <checkout> --ref <baseline> [--fix-status]
"""
import envtail  # thread pin and the contract's tail lines
import argparse, collections, fnmatch, pathlib, re, subprocess
p = argparse.ArgumentParser(); p.add_argument("--repo", required=True); p.add_argument("--ref", required=True); p.add_argument("--fix-status", action="store_true"); a = p.parse_args()
ls = subprocess.run(["git", "-C", a.repo, "ls-tree", "-r", "--name-only", a.ref], capture_output=True, text=True, check=True).stdout.split(); L = set(ls)
dirs = {"/".join(f.split("/")[:i]) for f in ls for i in range(1, f.count("/") + 1)}; top = {f.split("/")[0] for f in ls}
mm = []; dead = collections.defaultdict(set); n = 0; seen = 0
for f in sorted(pathlib.Path("dev/governance/decisions").glob("*.md")):
    t = f.read_text(); n += 1; fm = re.match(r"---\n(.*?)\n---", t, re.S); fm = fm.group(1) if fm else ""
    if a.fix_status: fm = re.sub(r"superseded-by:.*", "", fm); t = t.replace("Status: proposed", "Status: recorded")
    st = re.search(r"^status:\s*(\S+)", fm, re.M); st = st.group(1) if st else ""; sb = re.search(r"superseded-by:\s*(.*)", fm); sb = (sb.group(1) if sb else "").strip("[] ")
    body = re.search(r"^Status: (.*(?:\n(?!\n).*)*)", t, re.M); body = re.sub(r"\s+", " ", body.group(1)) if body else ""
    if st == "accepted" and sb: mm.append((f.name, f"accepted, superseded-by {sb}"))
    if st == "superseded" and body.startswith("accepted"): mm.append((f.name, "front matter superseded, body accepted"))
    if body.startswith("proposed") and "in force" in body: mm.append((f.name, "proposed, " + body[:110]))
    for q in set(re.findall(r"`([\w.\-]+/[\w./\-]+)`", t)):
        if q.split("/")[0] in top and "round" not in q:
            seen += 1
            if q.rstrip("/") not in L | dirs: dead[f.name].add(q)
own = [l.split() for l in pathlib.Path(".github/CODEOWNERS").read_text().split("\n") if l.strip() and not l.startswith("#")]
def hit(pt, f):
    x = pt.lstrip("/")
    if x.endswith("/"): return f.startswith(x) if pt.startswith("/") else ("/" + x) in ("/" + f)
    return fnmatch.fnmatch(f, x) or f.startswith(x + "/") or ("/" not in x and fnmatch.fnmatch(f.split("/")[-1], x))
od = [w[0] for w in own if not any(hit(w[0], f) for f in ls)]
c = subprocess.run(["node", "tools/policy/policy_lint.mjs", "--corpus-filter"], input="\n".join(ls), capture_output=True, text=True, check=True).stdout.split()
c = sorted(set(c) | {f for f in ls if f.startswith("dev/governance/decisions/")}); un = []
for f in c:
    o = [w[1:] for w in own if hit(w[0], f)]
    if not o or not o[-1]: un.append(f)
HO = pathlib.Path("dev/programme/HANDOVER.md").read_text(); sq = lambda s: re.sub(r"\s+", " ", s); rd = lambda f: pathlib.Path(f).read_text()
HF = [("CADENCE is in audit-find.js", "`CADENCE` D5:1, D6:1 in the code-owned" in sq(HO) and "CADENCE" not in rd(".claude/workflows/audit-find.js")),
      ("closeout.py defaults --orch-root to ~/hpo-orch", "the defaults are `~/hpo-orch`" in sq(HO) and "--orch-root is required" in rd("tools/audit/seat/closeout.py")),
      ("the latch-deadlock RCA is only on a handoff-wip ref", "`dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md`, which is only on the ref" in sq(HO) and "dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md" in L)]
for h in HF: print("INFO handover", *h)
print(f"RESULT handover_false={sum(x for _, x in HF)}/{len(HF)} statements")
for f in ("dev/programme/HANDOVER.md", "dev/programme/plan-2026-09-open-issues.md"):
    q = {x for x in re.findall(r"`([\w.\-]+/[\w./\-]+)`", rd(f)) if x.split("/")[0] in top and "round" not in x}; b = {x for x in q if x.rstrip("/") not in L | dirs}
    print(f"RESULT record_dead_{'plan' if 'plan' in f else 'handover'}={len(b)}/{len(q)} paths")
for m in mm: print("INFO status", *m)
for k, v in dead.items(): print("INFO dead", k, sorted(v))
print("INFO owners_dead", od); print("INFO policy_unowned", un); print("INFO budget_raise_gate owned", [w for w in own if hit(w[0], "tools/policy/budget_raise_gate.py")])
print(f"RESULT decisions={n} records\nRESULT status_mismatch={len(mm)} records\nRESULT paths_checked={seen} paths\nRESULT dead_paths={sum(map(len, dead.values()))} paths\nRESULT owners_patterns={len(own)} patterns\nRESULT owners_dead={len(od)} patterns\nRESULT policy_files={len(c)} files\nRESULT policy_unowned={len(un)} files")
