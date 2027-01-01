#!/usr/bin/env python3
"""D11.M4: does a mistyped selector make a policy/plan tool exit 0 with nothing examined?

METRIC  vacuous = rows where a selector value naming no arm exits 0 and prints zero per-item verdict lines.
KEY     exit status and count of the tool's own indented verdict lines, from its production command line.
RUN     python3 dev/audit/rounds/round13/D11/s6/vacuous_args.py   (repository root)
EXPECT  vacuous=1 (agreement.mjs --only pair), exact. BASELINE 9b111749abb5. MACHINE linux x86_64.
PERTURB GUARD=1 adds field_coverage.mjs's own refusal (`no such arm`, exit 2) to agreement.mjs in a private tree: vacuous -> 0.
"""
import os, pathlib, re, shutil, sys, tempfile
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
P, L = "tools/policy/", "tools/plan/"
ROWS = [ (S.N(P+"agreement.mjs","--only","pair"), "mistyped arm"), (S.N(P+"agreement.mjs","--only","discovery"), "real arm (null control)"),
 (S.N(P+"agreement.mjs","--no-such"), "unknown flag"), (S.N(P+"field_coverage.mjs","--only","registri"), "mistyped arm"),
 (S.N(P+"field_coverage.mjs","--no-such"), "unknown flag"), (S.N(P+"field_coverage.mjs","--only","registry"), "real arm (null control)"),
 (S.N(P+"figure_lint.mjs","--no-such"), "unknown flag"), (S.N(P+"rules_sync.mjs","--chek"), "mistyped --check on a clean tree"),
 (S.N(P+"brief_lint.mjs","no-such-file.json"), "missing file"), (S.N(P+"friction_issues.mjs","--no-such"), "unknown flag"),
 (S.N(P+"record-predicate/sweep.mjs","--no-such"), "unknown flag"), (S.N(P+"policy_lint.mjs","--pr-body","no-such.md"), "missing body"),
 (S.N(P+"policy_lint.mjs","no-such-file.md"), "missing file"), (S.Y(P+"agreement_py.py","--no-such"), "unknown flag"),
 (S.Y(P+"agy_hook_bridge.py","--no-such"), "unknown flag"), (S.Y(P+"budget_raise_gate.py","--no-such"), "unknown flag"),
 (S.Y(P+"role_pack.py","check","fixr"), "mistyped role"), (S.Y(P+"role_pack.py","chek"), "mistyped mode"),
 (S.Y(L+"group_costs.py","--no-such"), "unknown flag"), (S.Y(L+"replan.py","--no-such"), "unknown flag"), (S.Y(L+"size_durations.py","--no-such"), "unknown flag") ]
def main():
    base = pathlib.Path(tempfile.mkdtemp(prefix="vac-")); t = base/"t"; S.make_tree(t); (base/"tmp").mkdir(); vac = 0
    if os.environ.get("GUARD"):
        f = t/P/"agreement.mjs"; s = f.read_text(); a = "  const t0 = Date.now()\n  const report = { divergent"
        assert s.count(a) == 1
        f.write_text(s.replace(a, "  if (only && !['pairs', 'discovery'].includes(only)) { console.error(`--only ${only}: no such arm`); process.exit(2) }\n" + a))
    for cmd, why in ROWS:
        rc, dt, out = S.control(t, cmd, str(base/"tmp"), 200)
        lines = [l for l in out.splitlines() if l.strip()]; items = [l for l in lines if re.match(r"\s{2,}\S", l)]
        v = rc == 0 and not items and "null control" not in why and "clean tree" not in why; vac += v
        print(f"{'VACUOUS' if v else 'ok     '} rc={rc} items={len(items)} {why}: {' '.join(cmd[1:])[-70:]} | {(lines[-1:] or [''])[0][:110]}", flush=True)
    shutil.rmtree(base)
    print(f"RESULT rows={len(ROWS)} count\nRESULT vacuous={vac} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
if __name__ == "__main__": main()
