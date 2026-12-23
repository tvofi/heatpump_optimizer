from lib import *
from c_a import C, c, combos
H = "dev/programme/HANDOVER.md"
R10 = "dev/programme/rosters/wave-r10-groups.json"
R11 = "dev/programme/rosters/wave-r11-groups.json"
def hs(s): return s in " ".join(R(H).split())
@c(46)
def _():
    d = gitcopy()
    r = py("import env_drift as e\nk={e.CLAIM_FILE:False,e.CARD_CLAIM_FILE:False}\ne.claim_kinds=lambda f:k\ne.three_dot_files=lambda a,b:[]\nprint(e.apply_inherited_claims('.',ref='HEAD'))")
    return r == "skip-moves-nothing-claimable", f"unrelated failure, nothing claimable -> {r}, not skip-not-inherited"
@c(47)
def _():
    code = """
import closure as c, json, tempfile, pathlib
with tempfile.TemporaryDirectory() as t:
    d=pathlib.Path(t); (d/'in').mkdir(); c.CLOSURES=d/'closures.json'
    c.CLOSURES.write_text(json.dumps({'closures':{'tests/x.py':['no/such/file']},'inert_reads':{}}))
    (d/'in'/'a.json').write_text(json.dumps({'script':'tests/x.py','files':[],'rc':0}))
    (d/'in'/'check.txt').write_text('PHANTOM: a committed closure lists a file that does not exist;\\n')
    s=c.apply_under_scoped_recordings(d/'in'); print(s, c.autofix_report('closures-autofix',s)[0])
"""
    r = py(code).splitlines()[-1]; return r == "skip-manual-repair-owed 1", f"planted phantom -> status, job rc = {r} (red, not green)"
@c(48)
def _():
    a = has(".github/workflows/tests.yml", "steps.push.outputs.token_push == 'true' && steps.approve.outputs.approved_head != 'true'")
    return a, f"umbrella dispatch gated on token push AND no run approved={a}"
C[49] = C[3]
@c(50)
def _():
    n = len(list(Path(".").glob("tools/audit/briefs/**"))); return n == 0, f"glob tools/audit/briefs/** matches {n}"
@c(51)
def _():
    n = int(out("cat .claude/hooks/*.sh .claude/settings.json .agents/hooks.json tools/policy/agy_hook_bridge.py 2>/dev/null | grep -c 'no-copies'") or 0)
    p = cnt("tools/pr/prepr.sh", r"closure\.py no-copies")
    return n == 0, f"edit-time hooks naming no-copies={n}; prepr.sh step={p}"
@c(52)
def _():
    o = out("grep -oE 'gate_lock\\.py (take|slot-take|renew|release|slot-release)' tools/pr/prepr.sh | sort -u | tr '\\n' ' '")
    return "slot-take" in o and "gate_lock.py take" not in o, f"prepr.sh calls: {o}"
@c(53)
def _():
    t = R("tests/derive_closures.sh"); d = bool(re.search(r'^PARTIAL_ARG="--partial"', t, re.M)); sf = "merge --in-dir \"$OUTDIR\" $PARTIAL_ARG" in t
    return d and sf, f"--partial is the default={d}, --scripts-from/--cases merge passes it={sf}"
@c(54)
def _(): return not Path("tools/audit/README.md").exists(), "tools/audit/README.md absent"
@c(55)
def _():
    v = R("VERSION").strip(); n = out("grep -c 'Round 11 closeout' RELEASE_NOTES.md")
    return v.startswith("11.") and n != "0", f"VERSION={v}; round-11 closeout stamp in notes={n}: the round-11 orchestrator is no longer the reader"
def nosec(): return cnt("RELEASE_NOTES.md", r"^## v(10\.0\.0|7\.)")
@c(56)
def _(): return nosec() == 0, f"'## v10.0.0' / '## v7.*' sections in RELEASE_NOTES.md: {nosec()}"
@c(57)
def _():
    a = hs("production hotfix `#3599`") and hs("**Four more gating items followed the four**"); b = "#3599" not in re.search(r"Product merges after the v7.1.17 tag.*?and `#3481`\.", " ".join(R(H).split())).group(0)
    return a and b, "doc itself: #3599 is a production hotfix that followed #3532/#3481 (listed as after the tag), yet absent from the list (git order not checkable: shallow)"
@c(58)
def _(): return nosec() == 0, f"the named record '## v10.0.0' in RELEASE_NOTES.md: {nosec()}"
def refbasis():
    n = cnt("tests/features.py", r"def _vr_reference_digests"); return n
@c(59)
def _(): return False, f"RCA process-state line in the round-10 record of #3599; describes the process at the defect (check added later: {refbasis()})"
@c(60)
def _(): return refbasis() == 1, f"features.py _vr_reference_digests defs={refbasis()}: the check it says 'must be measured before it is built' is built"
@c(61)
def _():
    n = int(out("head -3 tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt | grep -c claims-for")); l = lineof("tests/golden/claimed_drift.txt", "claims-for: ")
    return n == 0 and nosec() == 0, f"head -3 shows claims-for lines={n} (it is at line {l}); '## v10.0.0' present={nosec()}"
@c(62)
def _():
    c_ = jload(R11).get("cutover", {}); g = [x["resume"]["stage"] for x in jload(R10)["groups"]]
    return c_.get("from") == R10, f"r11 roster cut over from {c_.get('from','')[-22:]}; r10 open groups={sum(s!='done' for s in g)}"
def noroot():
    return sh(f"{sys.executable} -I tools/audit/seat/closeout.py --roster-file x --apply")
@c(63)
def _():
    r = noroot(); return r[0] == 2 and "--orch-root is required" in r[2], f"closeout --apply without --orch-root: rc={r[0]} refused"
@c(64)
def _():
    return False, "inside 'Known red at closure' of the round-10 record: states what the stamp read then (stamp.py now reads PRODUCT jobs)"
@c(65)
def _():
    G = groups(R10)
    a = [x for x in G["R10-D5-D6-FULL-SCOPE"]["carry"] if "d21035c2" in x and "[moved: R11-INTAKE-R10-RESIDUE]" in x]
    b = [x for x in G["R10-DIMENSIONS-FULL-COVERAGE"]["carry"] if "[moved: R11-INTAKE-R10-RESIDUE]" in x]
    d = hs("Every `moved R11-INTAKE-R10-RESIDUE` mark adds to it")
    return not (a and b and d), f"CADENCE carry marked moved-to-intake={len(a)}, part-2 marks={len(b)}; HANDOVER defines a moved mark as adding to intake={d}"
def pre():
    G = groups(R10); p = [n for n in G if n.startswith("R11-PRE")]; return G, p
@c(66)
def _():
    G, p = pre(); w = [n for n in p if "R10-CATALOG-PR" in G[n].get("after", [])]
    return len(w) != len(p) - 1, f"R11-PRE groups after R10-CATALOG-PR: {len(w)} of {len(p)}"
@c(67)
def _():
    G, p = pre(); e = sum(a in p for n in p for a in G[n].get("after", [])); return e > 0, f"after-edges among R11-PRE groups: {e}"
@c(68)
def _():
    G, p = pre()
    a = [n for n in p if "CLAUDE.md" in G[n].get("files", [])]; b = [n for n in p if "dev/governance/roles/orchestrator.md" in G[n].get("files", [])]
    return "R11-PRE-NEW-DIMENSIONS" in a or "R11-PRE-PARALLEL-PIPELINE" in b, f"CLAUDE.md editors {a}; orchestrator.md editors {b}"
@c(69)
def _():
    i = groups(R10)["R11-INTAKE-R10-RESIDUE"]["issues"]; return set(i) != {2731, 3314, 3369}, f"roster issues {i}"
def cadence(): return cnt(".claude/workflows/audit-find.js", r"CADENCE")
@c(70)
def _(): return cadence() == 0, f"CADENCE in audit-find.js: {cadence()}"
@c(71)
def _():
    t = R("dev/programme/delivery/3602.md"); return "**merged" in t, "delivery/3602.md records #3602 merged"
@c(72)
def _():
    g = groups(R10)["R11-PRE-PARALLEL-PIPELINE"]; n = g["resume"].get("note", "")
    h = [k for k in ("Ruled out", "organization", "own PR", "Three days") if k in n]
    return not h, f"answer keywords in resume.note: {h} (note {len(n)} chars)"
@c(73)
def _():
    a = has("dev/audit/README.md", "The organization transfer is ruled out"); return a, f"README already records it ruled out={a}"
@c(74)
def _(): return False, f"sentence is conditional ('Until R11-PRE-RULINGS-FILE merges ...'); it merged (RULINGS.md exists={Path('dev/programme/RULINGS.md').exists()}), so the condition lapsed, nothing false asserted"
@c(75)
def _():
    r = noroot(); return r[0] == 2, f"closeout has no default --orch-root (rc={r[0]})"
@c(76)
def _():
    a = re.search(r"^Binds.*$", R("dev/governance/roles/standing.md"), re.M).group(0); b = cnt("dev/governance/roles/proposal-triage.md", r"standing\.md")
    return "proposal-triage" not in a and b == 0, f"standing.md: '{a}'; proposal-triage.md cites standing.md {b} times"
def stampgate():
    code = """
import importlib.util as u
s=u.spec_from_file_location('g','tools/ci/gate.py');g=u.module_from_spec(s);sys.path.insert(0,'tools/ci');sys.modules['g']=g;s.loader.exec_module(g)
print(sorted(g.MACHINERY_JOBS)[:2])
"""
    return py(code), cnt("tools/release/stamp.py", r"a main red only in a machinery job")
for n in (77, 79):
    def f():
        j, k = stampgate(); return k > 0, f"stamp rule 2 reads PRODUCT jobs; machinery-only red stamps (MACHINERY_JOBS {j[:60]})"
    C[n] = f
@c(78)
def _():
    base = "# claims-for: 1.0.0\nalpha # why\n"; ours = "# claims-for: 1.0.0\nalpha # why\nbeta # mine\n"; theirs = "# claims-for: 1.0.1\n"
    r = py("import env_drift as e\nprint(repr(e.merge_claim_file(%r,%r,%r)))" % (base, ours, theirs))
    return "beta" in r and "1.0.1" in r, f"merge of branch claim over emptying stamp -> {r[:80]}"
@c(80)
def _():
    n = int(py("import structure as s, inspect\nimport re\nsrc=inspect.getsource(s)\nprint(len(re.findall(r'coordinator_helpers\\(\\)', src)))").splitlines()[-1])
    return n > 0 and cnt("tests/structure.py", r"priced alike") > 0, f"structure.py prices coordinator helpers like methods (coordinator_helpers() call sites={n})"
@c(81)
def _():
    r = noroot(); return r[0] == 2, f"--apply with default --orch-root: rc={r[0]}, deletes nothing"
@c(82)
def _():
    a = lineof("tools/audit/seat/closeout.py", r"^def step_local"); b = lineof("tools/audit/seat/closeout.py", r"^def main"); d = has("tools/audit/seat/closeout.py", '"--orch-root", default=""')
    return d and not 318 <= a <= 325, f"step_local at {a}, main at {b}; --orch-root default empty={d}"
C[83] = C[81]
@c(84)
def _():
    n = cnt("tools/audit/seat/update_pr.sh", r"mut:holderlive|mut:holderscope"); return n > 0, f"update_pr.sh frees non-instrument holder trees with no live process (arms={n})"
C[85] = C[84]
@c(86)
def _():
    r = sh(f"{sys.executable} tools/ci/sweep_selftest.py | tail -3")
    return r[1] == "", f"the quoted command prints {len(r[1])} chars"
@c(87)
def _():
    code = """
import prune_refs as p, types
def git(a, **k):
    shas=a[4:]
    if 'b'*40 in shas: return types.SimpleNamespace(stdout='', returncode=128)
    return types.SimpleNamespace(stdout=''.join(f'{s} 1\\n' for s in shas), returncode=0)
print(len(p.tip_ages(['a'*40,'b'*40,'c'*40], 10, git=git)))
"""
    r = py(code); return r == "2", f"3 tips, 1 missing: ages read for {r} (not 0)"
C[88] = lambda: (None, "needs tags v7.1.17/v10.0.0 and history; absent in the shallow checkout")
@c(89)
def _():
    a = has("tools/audit/seat/merge_pr.sh", 'CLEAN|HAS_HOOKS|UNSTABLE) ;;'); return a, f"merge_pr.sh admits UNSTABLE after classify={a}"
@c(90)
def _():
    r = py("sys.path.insert(0,'tools/pr')\nimport ci_predict as c\nprint(c.arm_runs('layout',None,False))").splitlines()[-1]; b = cnt("tools/audit/seat/body_push.sh", r"ci_predict\.py --base origin/main")
    return r == "True" and b > 0, f"layout arm runs by default={r}; body_push calls predictor={b}"
@c(91)
def _():
    a = Path("dev/audit/harnesses/mutant_guard.py").exists() and Path("tools/audit/seat/mutant_run.py").exists(); return a, f"shared restore helper exists={a} ('owes' is false; the general trap clause still holds)"
@c(92)
def _():
    d = tempfile.mkdtemp()
    s = f"""
set -e
g='git -c user.name=a -c user.email=a@b'
git init -q --bare o.git; git clone -q o.git m 2>/dev/null; cd m; $g commit -q --allow-empty -m base; git push -q origin HEAD:main
git checkout -q -b pr; $g commit -q --allow-empty -m pr; git push -q origin pr; git fetch -q; git checkout -q --detach origin/main; git branch -q -D pr
git worktree add -q --detach ../wt origin/pr
find ../wt .git/worktrees -exec touch -h -d '3 days ago' {{}} +
"""
    sh(s, cwd=d)
    os.makedirs(d + "/bin"); Path(d + "/bin/gh").write_text("#!/bin/sh\necho OPEN\n"); os.chmod(d + "/bin/gh", 0o755)
    root = os.getcwd()
    r = sh(f"bash {root}/tools/audit/worktree_gc.sh o/r --dry-run 2>&1", cwd=d + "/m", env={"PATH": d + "/bin:" + os.environ["PATH"], "HPO_STATE_DIR": d + "/state", "HOME": d})
    shutil.rmtree(d)
    line = [l for l in r[1].splitlines() if "/wt" in l]
    return bool(line) and line[0].startswith("remove"), f"detached worktree at an open PR head, dry run: {line[0].split()[0] if line else r[1][-80:]} {line[0].split()[-1] if line else ''}"
@c(93)
def _():
    n = cnt(".github/workflows/governance.yml", r"^  pull_request:"); e = cnt(".github/workflows/ci.yml", r"types: \[[^]]*edited")
    return n == 0 and e > 0, f"governance.yml pull_request triggers={n}; [edited] is on ci.yml={e}"
@c(94)
def _():
    a = Path("dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md").exists() and Path("dev/audit/harnesses/r10_rca_setpoint_latch.py").exists(); return a, f"RCA and harness in tree={a}"
@c(95)
def _():
    g = groups(R11).get("R11-PRE-RCA-LATCH-CLAUSES"); s = g["resume"]["stage"] if g else None; return s == "done", f"R11-PRE-RCA-LATCH-CLAUSES stage={s}"
@c(96)
def _():
    a = has("dev/audit/README.md", "The organization transfer is ruled out"); b = has("dev/audit/README.md", "Its soak step (tvofi, 2026-11-11)"); s = groups(R11 if "R10-PLAYBOOK-ROUND-START" in groups(R11) else R10).get("R10-PLAYBOOK-ROUND-START", {}).get("resume", {}).get("stage")
    return a, f"transfer item already amended={a}; soak step unchanged={b} (half true); R10-PLAYBOOK-ROUND-START stage={s}"
@c(97)
def _():
    r = node("import {POLICY_GLOBS} from './tools/policy/policy_lint.mjs'; console.log(POLICY_GLOBS.some(r=>r.test('dev/audit/README.md')))") 
    o = cnt(".github/CODEOWNERS", r"^/dev/audit/README\.md\s+@tvofi")
    if r not in ("true", "false"): r = str(cnt("tools/policy/policy_lint.mjs", r"\^dev\\/audit\\/README") > 0).lower()
    return r == "true" and o == 1, f"POLICY_GLOBS match={r}; CODEOWNERS @tvofi={o}"
@c(98)
def _():
    n = cnt(".github/dependabot.yml", r'package-ecosystem: "?github-actions'); return n > 0, f"dependabot github-actions entries={n} (weekly staleness reader of uses: pins)"
@c(99)
def _(): return False, f"row is marked 'owned by R11-PRE-ACK-COMPLETION' in a list that says owned items need no triage; the owner then built it (tick UNDISPATCHED={cnt('tools/audit/seat/orchestrator_tick.py', 'UNDISPATCHED:')})"
@c(100)
def _():
    r = py("import cloud_dispatch as c\nprint('design_requested' in c.GROUP_FLAGS, bool(c.DEPARTURE.search('Design departure: x')))")
    return r == "True True", f"--design-requested flag and departure regex: {r}"
@c(101)
def _():
    a, b = cnt("tools/audit/seat/cloud_relay.sh", r"RELAY-STALE"), cnt("tools/audit/seat/train.sh", r"pr_tools_fresh")
    return a > 0 and b > 0, f"stale-checkout refusals: cloud_relay={a}, train.sh={b}"
@c(102)
def _():
    n = cnt("tools/audit/seat/review_packet.py", r"dispatches marked pending \(PC-1113-15\)")
    r = py("import review_packet as m, inspect\nprint('introduced-red: {intro_why}' in inspect.getsource(m.build), 'intro_why.startswith(\"pending\")' in inspect.getsource(m.build))")
    return r == "True True", f"pending self-test is advisory, not a hold: {r}"
@c(103)
def _():
    code = """
import merge_train as m, tempfile, pathlib, inspect
src=inspect.getsource(m); print('mut:repolock' in src, 'LOCK_EX | fcntl.LOCK_NB' in src)
"""
    r = py(code); return r == "True True", f"per-repository non-blocking flock present: {r}"
@c(104)
def _():
    n = cnt("tools/audit/seat/body_push.sh", r"ref_privacy\.py\" body-lines \"\$BODY\""); return n > 0, f"refused body judged by ref_privacy before keeping: {n}"
@c(105)
def _(): return C[78]()
@c(106)
def _():
    r = py("import ledger, inspect\nprint('MERGE-READY: #' in inspect.getsource(ledger))"); return r == "True", f"ledger.py emits MERGE-READY: {r}"
@c(107)
def _(): return False, f"dated reading pinned to origin/main a77d71fb75 (2026-11-14) with the command that printed it then; rc today without --orch-root={noroot()[0]}"
@c(108)
def _():
    m = re.findall(r'python-version: (\[[^\]]*\])', R(".github/workflows/tests.yml")); return m == ['["3.14"]'], f"tests.yml matrices {m}"
@c(109)
def _():
    a = has("dev/programme/RULINGS.md", "2026-12-15T12:00Z")
    return a, f"'Current mandate ... until 2026-12-15T12:00Z'={a}; baseline commit 2026-12-22; later successor in RULINGS: none"
