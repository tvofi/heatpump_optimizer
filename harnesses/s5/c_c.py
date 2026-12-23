from lib import *
from c_a import C, c
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
def sel(*f):
    r = py("import closure as c\np=c.select(%r)\nprint(' '.join(s.split('/')[-1] for s in p['run']))" % list(f), t=200).splitlines()
    return r[-1].split()
@c(110)
def _():
    a = has("custom_components/heatpump_optimizer/manifest.json", "threadpoolctl"); b = cnt("tests/requirements-ci.txt", r"^threadpoolctl==")
    n = int(out("grep -l '^from threadpoolctl\\|^import threadpoolctl\\|^ *from threadpoolctl\\|^ *import threadpoolctl' tests/*.py custom_components/heatpump_optimizer/*.py | wc -l"))
    return a and b and n > 0, f"threadpoolctl: manifest={a}, lock={b}, importing files={n}; absent from the README list"
@c(111)
def _():
    s = sel(CARD); return "frontend.py" not in s, f"card change selects {len(s)}, frontend.py in it={'frontend.py' in s}"
@c(112)
def _():
    r = py("import importlib.util as u\nsys.path.insert(0,'tools/ci')\nimport prelude as p\nsrc=open('tools/ci/prelude.py').read()\nprint('\"scope\": \"full\" if ev == \"push\" else \"auto\"' in src, 'if light(rng[1]):' in src)")
    return r == "True True", f"scope=auto for every non-push event (merge_group, dispatch) and for a light push: {r}"
@c(113)
def _():
    r = py("import closure as c\nR={'tests/'+k:{'files':[]} for k in ['features.py','dst_checks.py','card_drift.mjs','card.mjs','plan_view.py','golden.py','env_drift.py']}\nsrc=__import__('inspect').getsource(c)\nprint('card_drift' in src and 'PRODUCERS' in src)")
    a = lineof("tests/closure.py", r"^PRODUCERS|^    PRODUCERS"); f = cnt("tests/closure.py", r"dst_checks")
    d = out("grep -n 'PRODUCERS' -A4 tests/closure.py | head -8")
    return "card_drift" in d and f > 0, f"widening rules also cover card_drift.mjs (PRODUCERS) and features.py<-dst_checks.py: {' '.join(d.split())[:120]}"
@c(114)
def _():
    s = sel(CARD); return "env_drift.py" not in s, f"custom_components card change selects env_drift.py={'env_drift.py' in s}"
def tbl(files, want):
    s = sel(*files); return s
@c(115)
def _():
    s = sel("tests/card.mjs"); return False, f"selects {len(s)} now (row says 3); table is a dated measurement and says 'Script counts move as lanes are added; select prints the live selection'"
@c(116)
def _():
    s = sel(CARD); return False, f"selects {len(s)} now (row says 5); same stated condition (counts move; use select)"
@c(117)
def _():
    s = sel("custom_components/heatpump_optimizer/config_flow.py", "custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json", "custom_components/heatpump_optimizer/translations/sv.json")
    return False, f"selects {len(s)} now (row says 4); same stated condition"
@c(118)
def _():
    s = sel("custom_components/heatpump_optimizer/optimizer.py")
    a = py("import closure as c\nprint(len(c.selectable_scripts()))").splitlines()[-1]
    return False, f"selects {len(s)} of {a} now (row says 14); row is the same dated measurement; its point (solver change reaches almost all) holds"
@c(119)
def _():
    t = R(".github/workflows/tests.yml"); j = t[t.index("\n  closures:\n"):]; j = j[:j.index("\n  ci-ratchet:\n")]
    a = re.search(r"^    if: (.*)$", j, re.M).group(1); b = "Fast arm -- re-derive the skip case" in j
    return "!cancelled()" in a and b, f"closures job if: {a}; fast arm on skip={b} -> success, not skipped"
C[120] = C[119]
@c(121)
def _():
    r = py("import ha_contract as h\nd=[e for e in h.INVENTORY.values() if e.disposition==h.DIVERGENT];print(len(d), sorted({e.issue for e in d}))").splitlines()[-1]
    return r.startswith("7 ") and r.endswith("['#577']"), f"DIVERGENT entries and their issues: {r}"
@c(122)
def _():
    r = py("import golden as g\na,b=len(g.SCENARIOS),len(g.coordinator_scenarios());print(a,b,a+b+1)").splitlines()[-1]
    return not r.endswith(" 55"), f"plan scenarios, coordinator captures, total (with config_flow) = {r}; README: 49/5/55"
@c(123)
def _():
    n = {f: cnt("tests/" + f, r"process\.env\.HPO_PLANDATA \|\| _?defaultP") for f in ("card_browser.mjs", "card_drift.mjs", "setup_qa_render.mjs")}
    return all(n.values()), f"other Node harnesses with a default fallback: {n}"
@c(124)
def _():
    r = py("sys.path.insert(0,'tools/ci')\nimport gate\nprint('tests / browser' in gate.REQUIRED['pr'])").splitlines()[-1]
    return r == "True", f"'tests / browser' (runs card_browser.mjs) in gate REQUIRED['pr']={r}"
@c(125)
def _():
    n = cnt(".github/workflows/tests.yml", r"STAND_DOWN: .*browser_skip == 'skip'"); return n > 0, f"browser job stand-down condition present={n}"
def vec(): return "tools/audit/archscore/vector.py"
@c(126)
def _():
    code = "import re\nt=open('tools/audit/archscore/vector.py').read()\nprint(sorted(set(re.findall(r'\"(C\\d+b?)\" (?:not )?in off',t))))"
    r = py(code); return "'C12'" not in r and "'C13'" not in r and "'C2b'" not in r, f"switches: {r}"
@c(127)
def _():
    h = lineof("tools/audit/archscore/ABOUT.md", r"^### What R10-ARCHSCORE-COVERAGE part 2 moved"); return False, f"inside dated change record 'What ... part 2 moved' (heading line {h}): 'Today' is that change's tree"
C[128] = C[127]
@c(129)
def _():
    n = out("grep -rl 'dynamic:computed' --include=*.py --include=*.mjs tools tests | wc -l"); return n == "0", f"code files containing 'dynamic:computed': {n}"
@c(130)
def _():
    lines = R("tools/audit/archscore/metrics/common.py").splitlines(); at = [i for i, l in enumerate(lines, 1) if "m.tops.setdefault(t.id" in l]
    return 'isinstance(t, ast.Name)' not in lines[274], f"line 275 is {lines[274].strip()[:50]!r}; the check is at {[a-1 for a in at]}"
def dup():
    return py("sys.path.insert(0,'tools/audit')\nimport pathlib\nfrom archscore import vector as v\nr=v.vector(pathlib.Path('.'),only={'structure'}) if hasattr(v,'vector') else None\nprint(r and r.get('duplication_copies'))", t=200).splitlines()[-1]
@c(131)
def _():
    d = dup(); b = jload("tests/structure_budgets.json")["duplication_copies"]
    return b != 59 and d != "87", f"score duplication_copies={d}, ratchet budget={b} (doc: 59 read 87 'at origin/main')"
def expected(k):
    e = R("tools/audit/archscore/calibration/expected.json"); j = json.loads(e)
    hits = []
    def walk(x, path=""):
        if isinstance(x, dict):
            for kk, vv in x.items():
                if k in kk: hits.append((kk, vv))
                walk(vv)
        elif isinstance(x, list):
            for i in x: walk(i)
    walk(j); return hits
@c(132)
def _():
    h = expected("rt_04b"); return "WORSENS" in str(h), f"expected.json rt_04b*: {str(h)[:100]}"
@c(133)
def _():
    h = expected("a1_G2_dedupe"); return "IMPROVES" in str(h), f"expected.json a1_G2_dedupe: {str(h)[:100]}"
C[134] = C[133]
@c(135)
def _():
    fs = [p for p in Path("dev/audit/harnesses").iterdir() if p.is_file()]; t = R("dev/audit/README.md"); n = sum(p.name not in t for p in fs)
    cmd = bool(re.search(r"(git ls-files|ls) +dev/audit/harnesses", t))
    return n > len(fs) / 2 and not cmd, f"{n} of {len(fs)} harnesses not named in README; index command there={cmd}"
def S(f): return "tools/audit/seat/" + f
@c(136)
def _():
    n = cnt(S("handoff_push.sh"), r"^\s*(\.|source)\s.*delivery_row|bash .*delivery_row\.sh"); return n == 0, f"handoff_push.sh sources/calls delivery_row.sh: {n}"
C[161] = C[136]
@c(137)
def _():
    l = [f for f in ("verdict_audit.py", "run_twins.py", "pulse.py", "pr_cap.py") if re.search(r"\"gh\"", R(S(f))) and "gh_read" not in R(S(f))]
    return len(l) > 0, f"instruments calling gh without gh_read: {l}"
@c(138)
def _():
    r = py("import bare_array as b\nt='x=$(cat <<EOF\\n)\\nEOF\\n)\\n'\nprint(len(b.doc_sites(t)), len(b.sites(t)), len(b.case_sites(t)))").splitlines()[-1]
    a = cnt(S("bare_array.py"), r"case_sites\(text\) \+ doc_sites")
    return a > 0, f"check unions a third rule doc_sites (hits on a planted heredoc-in-$(): {r})"
@c(139)
def _():
    a = cnt(S("update_pr.sh"), r'\[ "\$ST" != DIRTY \] \|\| MAIN=1'); b = cnt(S("update_pr.sh"), r'\[ -z "\$MAIN" \] \|\| merge_or_conflict')
    return a and b, "origin/main merged only when DIRTY or merge-tree conflicts"
@c(140)
def _():
    code = """
import subprocess
t=open('tools/pr/app_push.sh').read(); i=t.index('row_only_verdict()'); j=t.index('\\n}', i); print('M\\\\t%s' in t[i:j], 'added or modified' in t)
"""
    r = py(code); return r.startswith("True"), f"row_only_verdict accepts a modified row: {r}"
@c(141)
def _():
    rows = py("import beat_jobs as b\nd=open('tools/audit/seat/instruments/beat_jobs.py.md').read();print([r for r in b.ROWS if '`%s`'%r not in d])").splitlines()[-1]
    run = has(S("instruments/beat_jobs.py.md"), "roster_queue.py run"); p = cnt(S("beat_jobs.py"), r'roster_queue\.py", "pass"')
    return "loop-cwd" in rows and run, f"rows missing from page: {rows}; page says 'roster_queue.py run', code pass calls={p}"
@c(142)
def _():
    n = cnt(S("beat_jobs.py"), r"PUSH-REFUSED")
    code = """
import beat_jobs as b
class X:
    digest=__import__('pathlib').Path('/nonexistent'); repo='.'
    def need(s,*a): return ['o/r']
    def py(s,*a): return 1, 'SELFTEST-ABSORB OWED 1 read(s), 2 step(s) at abc\\nSELFTEST-ABSORB PUSH-REFUSED x handoff/selftest-absorb\\n', ''
got=[]
b.write_job=lambda c,n,l: got.extend(l)
b.selftest_absorb(X()); print(got)
"""
    r = py(code); return "PUSH-REFUSED" not in r and "OWED" in r, f"digest lines for a refused push: {r}"
@c(143)
def _():
    a = cnt(S("body_push.sh"), r"^\[ -z \"\$PT\" \] \|\| MSG=\$\(printf"); return a > 0, "a Prepr:/Prepr-absent: line is appended after Code:"
@c(144)
def _():
    t = R(S("body_push.sh")); seg = t[t.index('ROOT=$(git rev-parse --show-toplevel)'):t.index('MSG="body: $TOPIC"')]
    n = len(re.findall(r"exit 1", seg)); return n >= 3, f"plain 'exit 1' refusals after the body exists (no keep_refused): {n}"
@c(145)
def _():
    t = R(S("bus.sh")); a = "BUS train-add %s held (cloud-handoff-hold" in t; b = "hold" in R(S("instruments/bus.sh.md")).split("train-add")[0][-600:]
    d = tempfile.mkdtemp(); fn = t[t.index("train_add() {"):]; fn = fn[:fn.index("\n}\n") + 3]
    Path(d + "/h.sh").write_text("#!/bin/sh\nexit 0\n")
    Path(d + "/t.sh").write_text("S=%s; ROOT=%s; HPO_BUS_TRAIN_STATE=%s\nverdict_sha(){ echo abc; }\nbash(){ return 0; }\n" % (d, d, d) + fn + "train_add 7 'Fix review: merge x'\n")
    r = out(f"/bin/bash {d}/t.sh"); shutil.rmtree(d)
    return a and "held" in r, f"train_add with the PR held: {r}"
@c(146)
def _():
    n = cnt(S("bus.sh"), r'>> "\$S/dispatched"'); l = cnt(S("bus.sh"), r'\[ "\$k" -lt 4 \]')
    return n > 1 and l == 1, f"append sites to the registry={n}; from the 5th round the Re-cut note no longer admits (k<4 test={l})"
@c(147)
def _():
    t = R(S("bus.sh")); fn = t[t.index("\ndispatch() {"):]; fn = fn[:fn.index("\n}\n")]
    n = len(re.findall(r"delivery/|ROW_DIR", fn)); d = t.count("dependabot")
    return n == 0 and d == 0, f"row reads in dispatch()={n}, dependabot mentions in bus.sh={d}"
@c(148)
def _():
    a = has(S("cloud_relay.sh"), 'awk -v t="topic:$topic" -v n="$n8"'); return a, f"cloud_relay.sh topic_verdict reads the topic: record={a}"
@c(149)
def _():
    n = re.findall(r'add_parser\("(sarif-upload|dismiss-alert|workflow-disable)"', R(S("ci_probe.py"))); return len(n) == 3, f"unlisted subcommands: {n}"
@c(150)
def _():
    r = py("import cloud_dispatch as c\nprint(sorted(k for k,v in c.GROUP_FLAGS.items() if v))").splitlines()[-1]
    return "'design'" in r, f"flags refused with --group: {r}"
@c(151)
def _():
    code = "import cloud_dispatch as c, inspect\nprint('design_requested(' in inspect.getsource(c.dispatch_group))"
    r = py(code); return r == "True", f"dispatch_group admits a design role below L via design_requested={r}"
