"""V2 (own) harness for D11-s6-01, -02, -03, -05, -06.
Metric: a refusal is UNHELD when my own violating input is refused (rc!=0) by the shipped tool, accepted (rc 0) once
the one production line is edited, and the tool's own CI control still exits 0 on the edited tree.
Differs from drive.py: clones of HEAD rather than copies, text edits rather than AST spans, other violating inputs for the exits.
Run from $HOME/audit-r13-D11-s6:  python3 v2_policy.py [id-substring]   (four clones in parallel; JOBS=n)
Null: with the line as shipped every violating input is refused (base column) and every clean arm exits 0.
"""
import json, os, pathlib, queue, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
SRC = pathlib.Path.cwd(); P = "tools/policy/"; W = ".claude/workflows/"; GOOD = P + "fixtures/policy-rot/prepr/good.md"
Z = "0" * 40; BUD = json.loads((SRC/"tests/structure_budgets.json").read_text()); MET = [k for k in BUD if k != "recorded_at"][3]
def w(f, s): return lambda t: (t/f).write_text(s)
def app(f, s): return lambda t: (t/f).write_text((t/f).read_text() + s)
def sub(f, a, b):
    def go(t):
        s = (t/f).read_text(); assert a in s, (f, a); (t/f).write_text(s.replace(a, b, 1))
    return go
def frag(a, b):
    def go(t):
        for p in [*(t/W).glob("*.js"), t/W/"web-fragments.md"]:
            p.write_text(p.read_text().replace(a, b))
    return go
RP = lambda c: ["python3", "-I", "-c", "import sys; sys.path[:0]=['tools/plan','tools/audit/seat','tools/policy']; import replan as m; " + c]
cap = lambda *ws: w("c.json", json.dumps({"windows": [dict(kind=k, **{"from": f"2027-03-01T{a:02}:00:00Z", "to": f"2027-03-01T{b:02}:00:00Z"}) for k, a, b in ws]}))
N = lambda f, *a: ["node", P + f, *a]
PROBE = P + "fixtures/roster-probe/wave-probe-groups.json"
def probe(t):
    d = json.loads((t/PROBE).read_text()); d["groups"][0]["brief"] += " Open tests/zz_never_was_here.py first."; (t/"r.json").write_text(json.dumps(d))
def carry(t):
    d = json.loads((t/P/"fixtures/carry-990001.json").read_text()); d["carries"] = {"a": 1}; (t/"carry-990001.json").write_text(json.dumps(d))
def truncated(t):
    f = t/".claude/rules/gate-scoping.md"; f.write_text("\n".join(f.read_text().split("\n")[:-4]) + "\n")
EX = ("process.exit(bad ? 1 : 0)", "process.exit(0)"); E1 = ("process.exit(1)", "process.exitCode = 0")
SELF = {"agreement.mjs": [N("agreement.mjs", "--self-test")], "agreement_py.py": [["python3", "-I", P+"agreement_py.py", "--self-test"]],
 "brief_lint.mjs": [N("brief_lint.mjs")], "policy_lint.mjs": [N("policy_lint.mjs")], "replan.py": [["python3", "-I", "tools/plan/replan.py", "--self-test"]]}
# id, file, line, (old, new) on that line, violate, command, clean command
R = [
 ("exit agreement", "agreement.mjs", 1438, EX, sub(P+"agreement.mjs", "'pair:merge-subject-pr'", "'pair:zz-gone'"), N("agreement.mjs", "--only", "discovery"), N("agreement.mjs", "--only", "discovery")),
 ("exit agreement_py", "agreement_py.py", 584, ("sys.exit(main(sys.argv[1:]))", "main(sys.argv[1:])"), w("x", ""), ["python3", "-I", P+"agreement_py.py", "--out"], ["python3", "-I", P+"agreement_py.py", "--restore"]),
 ("exit rules_sync", "rules_sync.mjs", 460, ("drift ? 1 : 0", "0"), truncated, N("rules_sync.mjs", "--check"), N("rules_sync.mjs", "--check")),
 ("exit fragments_drift", "fragments_sync.mjs", 224, E1, sub(W+"web-fix-wave.js", "first, then call it (owner tvofi", "first, then  call it (owner tvofi"), N("fragments_sync.mjs"), N("fragments_sync.mjs")),
 ("exit fragments_keyless", "fragments_sync.mjs", 236, E1, app(W+"web-triage.js", "// python3 tools/release/stamp.py --bump patch --push\n"), N("fragments_sync.mjs"), N("fragments_sync.mjs")),
 ("exit field_coverage", "field_coverage.mjs", 805, EX, sub(P+"field_coverage.mjs", "{ none: 'a vendored parser, not a check' }", "{ arm: 'zz' }"), N("field_coverage.mjs", "--only", "registry"), N("field_coverage.mjs", "--only", "registry")),
 ("exit friction", "friction_issues.mjs", 629, ("process.exit(1)", "process.exit(0)"), w("empty.txt", ""), N("friction_issues.mjs", "--stats-file", "empty.txt", "--since", "HEAD", "--dry-run"), None),
 ("exit brief_lint", "brief_lint.mjs", 2033, ("totalErrors > 0 || acceptanceRc ? 1 : 0", "0"), probe, N("brief_lint.mjs", "r.json"), N("brief_lint.mjs", PROBE)),
 ("rule figure_git", "figure_lint.mjs", 357, (None, ""), w("b.md", "## Figures\n\n- 7 lines: `git lgo --oneline`\n"), N("figure_lint.mjs", "--pr-body", "b.md"), None),
 ("rule fragments_nomerge", "fragments_sync.mjs", 212, (None, ""), frag("const GH_MERGE = ", "const GH_MERJ = "), N("fragments_sync.mjs"), N("fragments_sync.mjs")),
 ("rule fragments_issue_read", "fragments_sync.mjs", 215, (None, ""), frag("Write grant, not merge: ", "Write grant, not merge: issue_read, "), N("fragments_sync.mjs"), N("fragments_sync.mjs")),
 ("rule agreement_pair", "agreement.mjs", 812, (None, ""), sub(P+"agreement.mjs", "'pair:merge-subject-pr'", "'pair:zz-gone'"), N("agreement.mjs", "--only", "discovery"), N("agreement.mjs", "--only", "discovery")),
 ("rule field_reason", "field_coverage.mjs", 421, ("else report", "else if (0) report"), sub(P+"field_coverage.mjs", "{ none: 'a vendored parser, not a check' }", "{}"), N("field_coverage.mjs", "--only", "registry"), N("field_coverage.mjs", "--only", "registry")),
 ("rule brief_carries", "brief_lint.mjs", 981, (None, ""), carry, N("brief_lint.mjs", "carry-990001.json"), None),
 ("rule brief_groups", "brief_lint.mjs", 1283, (None, ""), w("r.json", '{"groups": {"a": 1}}'), N("brief_lint.mjs", "r.json"), N("brief_lint.mjs", PROBE)),
 ("rule policy_metric", "policy_lint.mjs", 1490, ("out.push(", "void ("), app("dev/governance/roles/verifier.md", f"\nStart from {MET} 12 <= 12 today.\n"), N("policy_lint.mjs", "dev/governance/roles/verifier.md"), N("policy_lint.mjs", "dev/governance/roles/verifier.md")),
 ("rule policy_symbol", "policy_lint.mjs", 1524, ("out.push(", "void ("), app("dev/governance/roles/verifier.md", "\nRun `never_was_a_symbol_qq` first.\n"), N("policy_lint.mjs", "dev/governance/roles/verifier.md"), N("policy_lint.mjs", "dev/governance/roles/verifier.md")),
 ("rule policy_commits", "policy_lint.mjs", 8340, ("return 1", ""), w("x", ""), N("policy_lint.mjs", "--pr-body", GOOD, "--head", Z, "--commits-file", "tests"), N("policy_lint.mjs", "--pr-body", GOOD, "--head", Z)),
 ("rule policy_existing", "policy_lint.mjs", 8297, ("return 1", ""), w("x", ""), N("policy_lint.mjs", "--pr-body", GOOD, "--head", Z, "--existing-file", "tests"), N("policy_lint.mjs", "--pr-body", GOOD, "--head", Z)),
 ("rule policy_paths", "policy_lint.mjs", 8282, ("return 1", ""), w("x", ""), N("policy_lint.mjs", "--pr-body", GOOD, "--head", Z, "--paths-file", "tests"), N("policy_lint.mjs", "--pr-body", GOOD, "--head", Z)),
 ("rule replan_after", "replan.py", 411, (None, "                continue"), w("x", ""), RP("m.dependency_graph({'B':{'group':'B','after':['C7'],'resume':{'stage':'not-started'}}})"), RP("m.dependency_graph({'B':{'group':'B','after':[],'resume':{'stage':'not-started'}}})")),
 ("rule replan_kind", "replan.py", 2197, (None, "            pass"), cap(("Pause", 1, 2)), RP("m.load_capacity('c.json')"), None),
 ("rule replan_order", "replan.py", 2205, (None, "                pass"), cap(("pause", 5, 5)), RP("m.load_capacity('c.json')"), None),
 ("rule replan_overlap", "replan.py", 2210, (None, "            pass"), cap(("pause", 1, 9), ("pause", 3, 4)), RP("m.load_capacity('c.json')"), None),
]
BASE = pathlib.Path(tempfile.mkdtemp(prefix="v2pol-")); FREE = queue.Queue(); J = int(os.environ.get("JOBS", 4))
ENV = dict(os.environ, PYTHONPATH="tests/hastub", OMP_NUM_THREADS="1", GITHUB_TOKEN="", GH_TOKEN="")
def sh(t, c, lim=900):
    try: p = subprocess.run(c, cwd=t, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=lim)
    except subprocess.TimeoutExpired: return "timeout", ""
    return p.returncode, (p.stdout + p.stderr)
def reset(t): subprocess.run("git checkout -q -- . && git clean -qfd", shell=True, cwd=t, check=True)
def one(r):
    name, tool, line, (old, new), bad, cmd, clean = r; f = ("tools/plan/" if tool == "replan.py" else P) + tool; t = FREE.get(); s0 = time.time()
    try:
        def neuter():
            ls = (t/f).read_text().split("\n"); l = ls[line-1]
            if old is None: ls[line-1] = new
            else: assert old in l, (name, l); ls[line-1] = l.replace(old, new, 1)
            (t/f).write_text("\n".join(ls))
        reset(t); c = sh(t, clean)[0] if clean else "-"
        bad(t); b, bo = sh(t, cmd); neuter(); m, mo = sh(t, cmd)
        reset(t); neuter(); k = [sh(t, x)[0] for x in SELF.get(tool, [N(tool, "--self-test")])]
        un = b not in (0, "timeout") and m == 0 and not any(k)
        last = lambda o: ([x for x in o.splitlines() if x.strip()] or [""])[-1][:140]
        return un, f"{'UNHELD' if un else 'held  '} {name} {f}:{line} clean={c} base={b} edited={m} control={k} {time.time()-s0:.0f}s\n    base: {last(bo)}\n    edit: {last(mo)}"
    except Exception as e: return None, f"ERROR {name} {e!r}"
    finally: reset(t); FREE.put(t)
rows = [r for r in R if sys.argv[1:] == [] or sys.argv[1] in r[0]]
for i in range(min(J, len(rows))):
    t = BASE/f"t{i}"; subprocess.run(["git", "clone", "-q", "--shared", str(SRC), str(t)], check=True)
    subprocess.run("git remote set-url origin https://github.com/tvofi/heatpump_optimizer", shell=True, cwd=t); FREE.put(t)
cnt = {"exit": 0, "rule": 0}
with ThreadPoolExecutor(J) as ex:
    for r, (u, s) in zip(rows, ex.map(one, rows)): print(s, flush=True); cnt[r[0][:4]] += bool(u)
shutil.rmtree(BASE)
print(f"RESULT unheld_exits={cnt['exit']} of {sum(r[0][:4]=='exit' for r in rows)} count\nRESULT unheld_rules={cnt['rule']} of {sum(r[0][:4]=='rule' for r in rows)} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
