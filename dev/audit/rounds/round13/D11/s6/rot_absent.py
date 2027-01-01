#!/usr/bin/env python3
"""D11.M4: do prepr.sh --self-test's "is refused" rows still hold when the rot fixture they name is gone?

METRIC  vacuous_rows = rows of prepr.sh's refusal loops (`for f in ...; ... "$D/...$f..."; st $? 1`) whose asserted
        exit status is the same with the fixture deleted.
KEY     the exit status of the production command line each row runs.
RUN     python3 dev/audit/rounds/round13/D11/s6/rot_absent.py      (repository root)
EXPECT  see REPORT.md, exact. BASELINE 9b111749abb5. MACHINE linux x86_64.
PERTURB GUARD=1 asserts the fixture is present first, as prepr.sh's own upstream loop does (`[ ! -f "$c" ]`): -> 0.
"""
import os, pathlib, re, shutil, sys, tempfile
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
PL, D = "tools/policy/policy_lint.mjs", "tools/policy/fixtures/policy-rot/prepr"
src = pathlib.Path("tools/pr/prepr.sh").read_text().replace("\\\n", " ")
rows = []
for m in re.finditer(r"^  for f in ([a-z -]+); do\n((?:.*\n){1,6}?)  done", src, re.M):
    st = re.search(r"st (?:\$\?|\"\$r\") ([01]) ", m[2])
    if "--pr-body" in m[2] and "$f.md" in m[2]: rows += [("body", f, f"{D}/{f}.md", int(st[1])) for f in m[1].split()]
    if "--hooks" in m[2] and "$f.json" in m[2]: rows += [("hooks", f, f"{D}/../hooks/{f}.json", int(st[1])) for f in m[1].split()]
base = pathlib.Path(tempfile.mkdtemp(prefix="rotabs-")); t = base/"t"; S.make_tree(t); tmp = str(base/"tmp"); os.mkdir(tmp)
cmd = lambda k, p: S.N(PL, "--hooks", p) if k == "hooks" else S.N(PL, "--pr-body", p, "--head", "0"*40)
vac = held = 0
for k, f, p, want in rows:
    r1, _, o1 = S.control(t, cmd(k, p), tmp, 200); (t/p).unlink()
    r2 = -1 if os.environ.get("GUARD") else S.control(t, cmd(k, p), tmp, 200)[0]
    v = r1 == want and r2 == want; vac += v; held += r1 == want
    why = [l.strip() for l in o1.splitlines() if re.search(r"ERROR|BLIND|BAD|MISSING|FAILED|WIRED|UNREAD|parse|hook", l) and not l.startswith("  ok")][:2]
    print(f"{'VACUOUS' if v else 'live   '} {k}/{f} asserts={want} present={r1} absent={r2} | {' / '.join(why)[:230]}", flush=True)
shutil.rmtree(base)
print(f"RESULT rows={len(rows)} count\nRESULT rows_held={held} count\nRESULT refusal_rows={sum(r[3] for r in rows)} count\nRESULT vacuous_rows={vac} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
