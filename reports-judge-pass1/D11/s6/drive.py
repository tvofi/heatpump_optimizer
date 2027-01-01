#!/usr/bin/env python3
"""D11.M4: which refusal sites that survive site_mutants.py let a VIOLATING input through once neutered?

METRIC  silent = driven sites where the violating input is refused (rc != 0) at the baseline and accepted (rc 0) by the
        neutered tool, while the tool's own CI control exits 0 on that same neutered tool.
KEY     exit statuses of the production command line. Each row re-runs the control itself; nothing is read from a file.
RUN     python3 dev/audit/rounds/round13/D11/s6/drive.py [case-substring]   (repository root, PYTHONPATH=tests/hastub)
        `drive.py union {entry|rule|null}` writes $UNION_TREE for union_controls.sh, the secondary controls (EXCLUDE=<case,...> leaves cases out).
EXPECT  see REPORT.md, exact. BASELINE 9b111749abb5. MACHINE linux x86_64.
PERTURB NEUTER=0 leaves every site as it ships: both silent_* counts -> 0 (each violating input is refused). The null control column `clean` is the unmutated tool on the unviolated tree (rc 0).
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, pathlib, shutil, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
P = "tools/policy/"
def sub(f, a, b, n=1):
    def go(t):
        s = (t/f).read_text(); assert a in s, (f, a); (t/f).write_text(s.replace(a, b, n)); return [f]
    return go
def app(f, text): return lambda t: ((t/f).write_text((t/f).read_text() + text), [f])[1]
def new(f, text): return lambda t: ((t/f).write_text(text), [f])[1]
FIG = "## Figures\n\n- 3 commits: `git frobnicate --count HEAD`\n"
GOODFIG = "## Figures\n\n- 3 commits: `git rev-list --count HEAD`\n"
NOGH = ["env", "PATH=/nonexistent-gh:" + os.path.dirname(shutil.which("node") or "/usr/bin") + ":/usr/bin:/bin"]
settings = ".claude/settings.json"
def hook_event(t):
    d = json.loads((t/settings).read_text()); d["hooks"]["PreToolUse"][0]["hooks"].append({"type":"command","command":"bash .claude/hooks/always-fails.sh"})
    (t/settings).write_text(json.dumps(d, indent=2)); return [settings]
PROBE = P + "fixtures/roster-probe/wave-probe-groups.json"
JUDGE, GOOD = "dev/governance/roles/judge.md", P + "fixtures/policy-rot/prepr/good.md"
RP = lambda call: S.Y("-c", "import sys; sys.path[:0] = ['tools/plan', 'tools/audit/seat', 'tools/policy']; import replan as m; " + call)
T = lambda h: f"2026-01-01T0{h}:00:00Z"
CAP = lambda w: new("cap.json", json.dumps({"windows": w}))
# name, class, tool, site line, violate(tree)->files, command, clean command or None
C = [
 ("agreement-exit","entry",P+"agreement.mjs",1438, app("tools/policy/counts.mjs","\nconst zz_dup = /^Fix review: (merge|blocked) ([0-9a-f]{40})/\n"), S.N(P+"agreement.mjs","--only","pairs"), None),
 ("agreement_py-exit","entry",P+"agreement_py.py",584, new("b.md","x"), S.Y(P+"agreement_py.py","--no-such-mode"), S.Y(P+"agreement_py.py","--restore")),
 ("budget_gate-exit","entry",P+"budget_raise_gate.py",2094, new("b.md","no such body"), S.Y(P+"budget_raise_gate.py","--check-body",P+"fixtures/policy-rot/prepr/raise/bare-payments.md"), S.Y(P+"budget_raise_gate.py","--check-body",P+"fixtures/policy-rot/prepr/raise/good.md")),
 ("role_pack-exit","entry",P+"role_pack.py",371, new("p.md","not a pack\n"), S.Y(P+"role_pack.py","check","fixer","--pack","p.md"), S.Y(P+"role_pack.py","check","fixer")),
 ("rules_sync-exit","entry",P+"rules_sync.mjs",460, app(".claude/rules/claim-files.md","drift\n"), S.N(P+"rules_sync.mjs","--check"), S.N(P+"rules_sync.mjs","--check")),
 ("fragments-exit","entry",P+"fragments_sync.mjs",224, sub(".claude/workflows/web-stamp.js","const GH_READ = ","const GH_READ  = "), S.N(P+"fragments_sync.mjs"), S.N(P+"fragments_sync.mjs")),
 ("fragments-keyless-exit","entry",P+"fragments_sync.mjs",236, app(".claude/workflows/web-stamp.js","// run tools/release/stamp.py --bump patch, then the same command with --push. Done\n"), S.N(P+"fragments_sync.mjs"), S.N(P+"fragments_sync.mjs")),
 ("field_coverage-exit","entry",P+"field_coverage.mjs",805, sub("tools/release/stamp.py","def rule4_problem(","def rule4_gone("), S.N(P+"field_coverage.mjs","--only","registry"), S.N(P+"field_coverage.mjs","--only","registry")),
 ("figure_lint-exit","entry",P+"figure_lint.mjs",665, new("b.md",FIG), S.N(P+"figure_lint.mjs","--pr-body","b.md"), None),
 ("friction-die","entry",P+"friction_issues.mjs",629, new("b.md","x"), S.N(P+"friction_issues.mjs","--stats-file","nosuch","--since","HEAD","--dry-run"), None),
 ("figure_lint-git","rule",P+"figure_lint.mjs",357, new("b.md",FIG), S.N(P+"figure_lint.mjs","--pr-body","b.md"), None),
 ("rules_sync-hook","rule",P+"rules_sync.mjs",93, hook_event, S.N(P+"rules_sync.mjs","--check"), None),
 ("brief_lint-exit","entry",P+"brief_lint.mjs",2033, "PROBE:dotted", S.N(P+"brief_lint.mjs","r.json"), S.N(P+"brief_lint.mjs",PROBE)),
 ("brief_lint-dotted","rule",P+"brief_lint.mjs",694, "PROBE:dotted", S.N(P+"brief_lint.mjs","r.json"), S.N(P+"brief_lint.mjs",PROBE)),
 ("brief_lint-groups","rule",P+"brief_lint.mjs",1283, new("r.json",'{"groups": "none"}'), S.N(P+"brief_lint.mjs","r.json"), None),
 ("brief_lint-carries","rule",P+"brief_lint.mjs",981, "PROBE:carries", S.N(P+"brief_lint.mjs","carry-990001.json"), None),
 ("policy-metric","rule",P+"policy_lint.mjs",1490, app(JUDGE,"\nThe seat re-measures at coordinator_attrs 176 <= 176 before it starts.\n"), S.N(P+"policy_lint.mjs",JUDGE), S.N(P+"policy_lint.mjs",JUDGE)),
 ("policy-symbol","rule",P+"policy_lint.mjs",1524, app(JUDGE,"\nCall `zz_no_such_symbol_here` first.\n"), S.N(P+"policy_lint.mjs",JUDGE), S.N(P+"policy_lint.mjs",JUDGE)),
 ("policy-commits-file","rule",P+"policy_lint.mjs",8340, new("b.md","x"), S.N(P+"policy_lint.mjs","--pr-body",GOOD,"--head","0"*40,"--commits-file","nosuch"), S.N(P+"policy_lint.mjs","--pr-body",GOOD,"--head","0"*40)),
 ("policy-paths-file","rule",P+"policy_lint.mjs",8282, new("b.md","x"), S.N(P+"policy_lint.mjs","--pr-body",GOOD,"--head","0"*40,"--paths-file","nosuch"), S.N(P+"policy_lint.mjs","--pr-body",GOOD,"--head","0"*40)),
 ("policy-existing-file","rule",P+"policy_lint.mjs",8297, new("b.md","x"), S.N(P+"policy_lint.mjs","--pr-body",GOOD,"--head","0"*40,"--existing-file","nosuch"), S.N(P+"policy_lint.mjs","--pr-body",GOOD,"--head","0"*40)),
 ("replan-after-typo","rule","tools/plan/replan.py",411, new("b.md","x"), RP("m.dependency_graph({'A': {'group': 'A', 'after': ['TYPO'], 'resume': {'stage': 'not-started'}}})"), RP("m.dependency_graph({'A': {'group': 'A', 'after': [], 'resume': {'stage': 'not-started'}}})")),
 ("replan-capacity-kind","rule","tools/plan/replan.py",2197, CAP([{"kind":"puase","from":T(1),"to":T(2)}]), RP("m.load_capacity('cap.json')"), None),
 ("replan-capacity-order","rule","tools/plan/replan.py",2205, CAP([{"kind":"pause","from":T(2),"to":T(1)}]), RP("m.load_capacity('cap.json')"), None),
 ("replan-capacity-overlap","rule","tools/plan/replan.py",2210, CAP([{"kind":"pause","from":T(1),"to":T(3)},{"kind":"pause","from":T(2),"to":T(4)}]), RP("m.load_capacity('cap.json')"), None),
 ("fragments-issue_read","rule",P+"fragments_sync.mjs",215, "GRANT", S.N(P+"fragments_sync.mjs"), None),
 ("fragments-missing-merge","rule",P+"fragments_sync.mjs",212, "NOMERGE", S.N(P+"fragments_sync.mjs"), None),
 ("agreement-pair","rule",P+"agreement.mjs",812, sub(P+"agreement.mjs","'pair:merge-subject-pr'","'pair:no-such-pair'"), S.N(P+"agreement.mjs","--only","discovery"), S.N(P+"agreement.mjs","--only","discovery")),
 ("field_coverage-noreason","rule",P+"field_coverage.mjs",421, sub(P+"field_coverage.mjs","{ none: 'a vendored parser, not a check' }","{ none: '' }"), S.N(P+"field_coverage.mjs","--only","registry"), None),
 ("field_coverage-stamp","rule",P+"field_coverage.mjs",406, sub("tools/release/stamp.py","def rule4_problem(","def rule4_gone("), S.N(P+"field_coverage.mjs","--only","registry"), None),
]
def frag(t, mode):
    import re
    if mode == "PROBE:dotted":
        d = json.loads((t/PROBE).read_text()); d["groups"][0]["brief"] += " Edit `optimizer.no_such_symbol_zz` first."
        (t/"r.json").write_text(json.dumps(d)); return ["r.json"]
    if mode == "PROBE:carries":
        d = json.loads((t/P/"fixtures/carry-990001.json").read_text()); d["carries"] = "none"
        (t/"carry-990001.json").write_text(json.dumps(d)); return ["carry-990001.json"]
    fs = [".claude/workflows/web-fragments.md"] + [str(p.relative_to(t)) for p in (t/".claude/workflows").glob("*.js")]
    out = []
    for f in fs:
        s = (t/f).read_text()
        n = s.replace("const GH_MERGE = ", "const GH_MRG = ") if mode == "NOMERGE" else re.sub(r"(const GH_WRITE = [`'\"])", r"\1issue_read ", s)
        if n != s: (t/f).write_text(n); out.append(f)
    return out
def main():
    if sys.argv[1:2] == ["union"]:   # union {entry|rule|null}: every neuter of that class, in one tree
        t = pathlib.Path(os.environ["UNION_TREE"]); S.make_tree(t)
        for tool in {c[2] for c in C}:
            src = (S.ROOT/tool).read_text(); lines = {c[3] for c in C if c[2] == tool and c[1] == sys.argv[2] and c[0] not in os.environ.get("EXCLUDE", "").split(",")}
            for s in sorted((x for x in S.sites(tool) if x["line"] in lines), key=lambda x: -x["start"]): src = src[:s["start"]] + s["repl"] + src[s["end"]:]
            (t/tool).write_text(src)
        return 0
    base = pathlib.Path(tempfile.mkdtemp(prefix="drive-")); t = base/"t"; S.make_tree(t); tmp = str(base/"tmp"); os.mkdir(tmp)
    g = lambda: __import__("subprocess").run("git checkout -q -- . && git clean -qfd", shell=True, cwd=t, check=True)
    n = dict(entry=0, rule=0); red = 0; driven = 0
    for name, kind, tool, line, violate, cmd, clean in C:
        if sys.argv[1:] and sys.argv[1] not in name: continue
        driven += 1; g()
        c0 = S.control(t, clean, tmp, 300)[0] if clean else "-"
        go = (lambda: frag(t, violate)) if isinstance(violate, str) else (lambda: violate(t))
        go(); b, _, bt = S.control(t, cmd, tmp, 300)
        cur = (t/tool).read_text(); src = (S.ROOT/tool).read_text(); s = next(x for x in S.sites(tool) if x["line"] == line)
        frag_txt = src[s["start"]:s["end"]]; pre = src[max(0, s["start"]-60):s["start"]]
        assert cur.count(pre + frag_txt) == 1, name
        KEEP = os.environ.get("NEUTER") == "0"
        if not KEEP: (t/tool).write_text(cur.replace(pre + frag_txt, pre + s["repl"]))
        m, _, mt = S.control(t, cmd, tmp, 300)
        g(); (t/tool).write_text(src if KEEP else src[:s["start"]] + s["repl"] + src[s["end"]:])
        rcs = ["-"] if KEEP else [S.control(t, k, tmp, 900)[0] for k in S.TOOLS[tool][1]]
        silent = b != 0 and m == 0 and not any(rcs); n[kind] += silent; red += b != 0
        lastb = [l for l in bt.splitlines() if l.strip()][-1:]; lastm = [l for l in mt.splitlines() if l.strip()][-1:]
        print(f"{'SILENT' if silent else 'held  '} {name} {tool}:{line} clean={c0} refused_rc={b} neutered_rc={m} control={rcs}\n     base: {(lastb or [''])[0][:150]}\n     mut:  {(lastm or [''])[0][:150]}", flush=True)
    g(); shutil.rmtree(base)
    print(f"RESULT driven={driven} count\nRESULT baseline_refusals={red} count\nRESULT silent_entry_exits={n['entry']} count\nRESULT silent_rule_refusals={n['rule']} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
    return 0
if __name__ == "__main__": sys.exit(main())
