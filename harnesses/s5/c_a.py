from lib import *
C = {}
def c(n):
    def d(f): C[n] = f; return f
    return d
STEW = ".claude/skills/steward/SKILL.md"
def hyg(carried):
    return py("import env_drift as e\ncl={'a':['r']}\nprint(e.claims_hygiene_verdict(['custom_components/heatpump_optimizer/x.py'],cl,{},cl,{},'main',carried=frozenset([e.CLAIM_FILE,e.CARD_CLAIM_FILE]) if %d else frozenset()) is None)" % carried)
@c(0)
def _():
    a, b = hyg(1), hyg(0); return a == "True" and b == "False", f"untouched claim file: passes={a}; edited file keeping list: passes={b}"
def red():
    return py("import closure as c\nprint(c.autofix_report('mutation-autofix','changed',['s'])[0],c.autofix_report('mutation-autofix','changed')[0])")
@c(1)
def _():
    v = red(); return v == "1 0", f"autofix_report rc changed+survivor / changed: {v} (repair pushed yet red)"
C[2] = C[1]
@c(3)
def _():
    d = tempfile.mkdtemp()
    r = sh("g='git -c user.name=a -c user.email=a@b'; git init -q -b main; echo 1 >claim; git add claim; $g commit -qm a; git checkout -qb pr; echo x >f; git add f; $g commit -qm b; git checkout -q main; echo 2 >claim; $g commit -qam c; git merge-tree --write-tree main pr >/dev/null", cwd=d)
    shutil.rmtree(d); return r[0] == 0, f"PR not touching claim file vs main that moved it: merge-tree rc={r[0]}"
@c(4)
def _():
    n = cnt("tools/release/stamp.py", r"version.edit|three-dot.*VERSION"); v = cnt(".github/workflows/pr-contract.yml", r"--version-edit")
    top = py("import importlib.util as u\ns=u.spec_from_file_location('st','tools/release/stamp.py');m=u.module_from_spec(s);sys.modules['st']=m;s.loader.exec_module(m)\nprint(m.bump_base('99.0.0',[]) if hasattr(m,'bump_base') else '?')")
    return n == 0 and v > 0, f"branch-moved check in stamp.py={n}; refusal in pr-contract={v}; bump_base('99.0.0') -> {top} (accepted, no refusal)"
@c(5)
def _():
    n = cnt("dev/audit/README.md", r"gate_lock|flock-wrap|auto-lease"); return n == 0, f"lease wrapper commands in dev/audit/README.md: {n}"
def apiread():
    t = R(".github/workflows/pr-contract.yml"); a = "pulls/${PR_NUMBER}\" --jq '.body" in t
    needs = re.search(r"^  pr-contract:\n\s+needs: \[([^\]]*)\]", R(".github/workflows/ci.yml"), re.M)
    return a, (needs.group(1) if needs else "")
for n in (6, 7, 8, 9):
    def f():
        a, nd = apiread(); return a and "tests" in nd, f"body read from API at run time={a}; job waits on [{nd[:40]}...]"
    C[n] = f
@c(10)
def _():
    t = R(".github/workflows/tests.yml"); jobs = re.split(r"^  (?=[a-z-]+:$)", t, flags=re.M)
    run = [j.split(":")[0] for j in jobs if "run: ./tests/run.sh" in j]; st = cnt(".github/workflows/governance.yml", r"--self-test")
    return "closures" not in run and "browser" not in run, f"jobs running tests/run.sh: {run} (not closures/browser); governance --self-test lines={st}"
@c(11)
def _():
    n = cnt(".claude/workflows/web-fragments.md", r"/home/user/wt"); s = has(".claude/workflows/web-fragments.md", "A Mac session substitutes two things; no `web-*.js` control flow changes.")
    return False, f"hard-coded /home/user/wt={n}, but section says the Mac session substitutes by hand with no script change={s}: 'parameter' = substitution"
@c(12)
def _():
    r = node("import {checkPrBody} from './tools/policy/policy_lint.mjs'; const f=(a,o)=>checkPrBody('/dev/null',{head:'0'.repeat(40),author:a,outsideAuthor:o}).filter(x=>x.message.includes('author is')).length; console.log(f('mallory',null), f('dependabot[bot]',null), f('bankaifan','bankaifan'))")
    return r.split() == ["1", "0", "0"], f"author refusals [other, dependabot, admitted outsider] = {r}"
@c(13)
def _():
    a = has("dev/programme/RULINGS.md", "holding area below policy"); b = has("CLAUDE.md", "though the file is not policy")
    return a and b, f"RULINGS says below policy={a}; CLAUDE.md itself says not policy={b}"
@c(14)
def _():
    a = has("dev/governance/dimensions/D16.md", "wording drafted by"); r = bool(re.search(r"owners own words can also be you under the\s+mandate", R("dev/programme/RULINGS.md")))
    return not r, f"D16 drafted by seat={a}, but owner ruling counts mandate-written wording as his own words={r}"
@c(15)
def _():
    k = list(jload("dev/audit/config/objective.json")["owner_criteria"]); listed = re.findall(r"`(D\d+)-criteria\.md`", R("CLAUDE.md"))
    return set(k) - set(listed) == {"D7"}, f"owner_criteria keys {k}; CLAUDE.md lists {listed} (D7's file is decision 0015)"
@c(16)
def _():
    o = out("ls .claude/workflows/*lint* .claude/workflows/*gate* 2>/dev/null | wc -l; ls tools/policy/policy_lint.mjs tools/policy/brief_lint.mjs tools/policy/budget_raise_gate.py | wc -l")
    return o.split() == ["0", "3"], f"gate-check files in .claude/workflows / tools/policy: {o.split()}"
@c(17)
def _():
    n = cnt("dev/programme/RULINGS.md", r"as recorded"); m = cnt("dev/programme/RULINGS.md", r"orchestrator's (reading|context)")
    return n > 0, f"'as recorded' (words not kept) {n}; orchestrator reading/context {m}"
@c(18)
def _():
    r = py("import doc_claims as d\nprint([bool(d._MARKER.fullmatch('[target: R%d-X]'%n)) for n in (10,11,12)], d.ROSTER.name)").splitlines()[-1]
    return r.startswith("[True, False, False]"), f"marker accepted for R10/R11/R12 group: {r}"
@c(19)
def _():
    miss = [p for p in "governance/rules governance/roles governance/dimensions governance/decisions governance/config programme/delivery programme/carries programme/rosters programme/designs programme/register audit/config audit/harnesses audit/rounds audit/rca archive".split() if not Path("dev/" + p).exists()]
    return bool(miss), f"tree entries missing: {miss}"
@c(20)
def _():
    fs = sorted(p.stem for p in Path("dev/governance/roles").glob("*.md")); row = [l for l in R("dev/README.md").splitlines() if l.startswith("| role contracts |")][0]
    m = [f for f in fs if f + ".md" not in row]; return len(m) > 0, f"{len(fs)} contracts, row omits {len(m)}: {m}"
@c(21)
def _():
    j = re.findall(r"^  ([a-z-]+):$", R(".github/workflows/ci.yml").split("\njobs:\n", 1)[1], re.M)
    return "refresh" not in j, f"ci.yml jobs include refresh={'refresh' in j}, cancel-superseded={'cancel-superseded' in j}, sweep-self={'sweep-self' in j}"
def branch():
    return py("import roster_lib as r\nprint(r.round_branch(r.roster_path('.')))").splitlines()[-1]
for n in (22, 24):
    def f():
        b = branch(); return b != "handoff/audit-r10-roster" and has("dev/README.md", "audit-r10-roster"), f"round_branch(newest roster) = {b}; README draws r10"
    C[n] = f
@c(23)
def _():
    j = re.findall(r'^    jobs -->\|"runs"\| (\w+)', R("dev/README.md"), re.M)
    return "post" in j, f"figure edges from jobs: {j} (plan+docs = plan-beat, rq = roster-drain, opr = opener, post = postmerge-drain)"
@c(25)
def _():
    a = has("dev/README.md", "O->>M: land the delivery row"); b = has("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"); n = cnt(".github/workflows/nightly.yml", r"record-autofix")
    return a and b, f"figure has orchestrator landing row={a}; rule 'No seat writes a per-PR row'={b}; nightly record-autofix lines={n}"
@c(26)
def _():
    l = [p.name for p in Path("tools/audit/seat").glob("*") if p.suffix in (".py", ".sh") and not re.search("selftest|mutants", p.name) and not re.search(r"--self-test|self_test|selftest", p.read_text())]
    return len(l) > 0, f"{len(l)} seat instruments without a self-test: {sorted(l)[:4]}"
def rec():
    return py("import importlib.util as u\ns=u.spec_from_file_location('g','tools/policy/budget_raise_gate.py');m=u.module_from_spec(s);sys.modules['g']=m;s.loader.exec_module(m)\nprint(m.RECORD_ISSUE)")
for n in (27, 29):
    def f():
        v = rec(); return v == "3394", f"RECORD_ISSUE={v}"
    C[n] = f
@c(28)
def _():
    t = R("dev/governance/roles/standing-roster.md")[:400]; return "retired" in t.lower(), f"standing-roster.md head says retired={'retired' in t.lower()}"
@c(30)
def _():
    b = py("import roster_lib as r\nprint(r.round_branch('dev/programme/rosters/wave-r11-groups.json'))")
    return b == "handoff/audit-r11-roster", f"round_branch(wave-r11) = {b}"
@c(31)
def _():
    r = py("import harness\nimport os\nprint([p for p in sys.path if 'custom_components' in p and os.path.isabs(p)][:1] != [])")
    return "_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))" in R("tests/harness.py"), "harness.py builds every sys.path insert from abspath(__file__)"
@c(32)
def _():
    r = py("import gate_lock as g\nprint(g.MACHINE_MEASURING)")
    return "harness_headers" in r, f"exclusive lease covers {r}"
@c(33)
def _():
    n = py("import golden\nprint(len(golden.coordinator_scenarios()))").splitlines()[-1]; return n != "5", f"coordinator_scenarios()={n}"
def combos():
    return py("import stress\nprint(len(stress.sweep_combinations()))").splitlines()[-1]
for n in (34, 37):
    def f():
        v = combos(); return v != "51", f"sweep_combinations()={v}"
    C[n] = f
@c(35)
def _():
    r = py("import optimality as o\nprint(hasattr(o,'evaluate'), hasattr(o,'setup'))").splitlines()[-1]
    return r.startswith("False"), f"optimality has evaluate/setup = {r}"
@c(36)
def _():
    p = "custom_components/heatpump_optimizer/optimizer.py"; a, b = cnt(p, r"_time_mod\.sleep\(0\)"), cnt(p, r"_time_mod\.sleep\(0\.002\)")
    return a > 0, f"sleep(0.002)={b}, sleep(0) yields={a}, _gil_yield uses={cnt(p, r'_gil_yield')}"
C[38] = lambda: (None, "needs git history: the checkout is shallow, 95dfc3eb41 and 613bff1b are absent")
def L(k): return lint()[k]
@c(39)
def _():
    n = int(out("find . -name __init__.py | wc -l")); return not L("amb") and n > 1, f"'nothing/__init__.py' errors={len(L('amb'))} with {n} same-named files"
@c(40)
def _(): return not L("eof"), f"range 1-999999 errors={len(L('eof'))}"
@c(41)
def _(): return not L("ink") and bool(L("ink0")), f"min_ink_gap errors={len(L('ink'))}; absent control errors={len(L('ink0'))}"
@c(42)
def _(): return not L("lit"), f"quoted literal errors={len(L('lit'))}"
@c(43)
def _(): return any("1.0.0" in l for l in L("arrow")), f"arrow a->live: {L('arrow')}"
@c(44)
def _(): return bool(L("bare")) and not L("camel"), f"bare snake errors={len(L('bare'))}; backticked camelCase errors={len(L('camel'))}"
@c(45)
def _():
    n = lineof("tests/entities.py", "does not run ahead"); return False, f"phrase at line {n}, not 7305; but the block is a shape illustration (GOOD/BAD), a fair reader does not take it as a live pin"
