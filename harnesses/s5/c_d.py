from lib import *
from c_a import C, c
def S(f): return "tools/audit/seat/" + f
def CR(): return R(S("cloud_relay.sh"))
def shfn(path, name):
    t = R(path); i = t.index("\n" + name + "()") + 1; j = t.index("\n", i)
    if t[i:j].rstrip().endswith("}") or "; }" in t[i:j]: return t[i:j] + "\n"
    return t[i:t.index("\n}\n", i) + 3]
@c(152)
def _():
    t = CR(); g = t[t.index("# DELIVERED GUARD"):]; g = g[:g.index("return 0")]
    return False, f"the guard writes the ledger only when review/<pr> already holds this verdict's tree (guard appends={g.count('>> ')}), i.e. after a push that succeeded; a re-push with new content relays"
@c(153)
def _():
    d = tempfile.mkdtemp(); f = d + "/t.sh"
    Path(f).write_text("relay_log(){ echo %s/log; }\n" % d + shfn(S("cloud_relay.sh"), "logline") + shfn(S("cloud_relay.sh"), "posted") + shfn(S("cloud_relay.sh"), "unposted") + "posted 1 abc; unposted 2 def why\n")
    sh(f"bash {f}"); log = Path(d + "/log").read_text(); shutil.rmtree(d)
    return "POSTED 1" in log or " 1 abc" in log and "UNPOSTED" not in log and "OWED" not in log, f"log after a posted and an unposted confirm: {log.strip()[:90]!r}"
@c(154)
def _():
    fn = shfn(S("cloud_relay.sh"), "confirm_arm"); n = fn.count("gh pr list"); return n > 0, f"confirm_arm contains 'gh pr list' x{n}"
@c(155)
def _():
    a = 'ledger_open reviewer-fire "$pr" "$nh" "nonce=$nonce"' in CR()
    d = tempfile.mkdtemp()
    r = py("import ledger, pathlib\nh=pathlib.Path(%r); ledger.record(h, str(h/'cloud-relay.log'), 'open','reviewer-fire','7','a'*40,'nonce=n')\nprint((h/'cloud-relay.log').exists() and 'reviewer-fire' in (h/'cloud-relay.log').read_text(), 'reviewer-fire' in (h/'events.tsv').read_text())" % d).splitlines()[-1]
    shutil.rmtree(d); return a and r == "False True", f"line in the log / in events.tsv: {r}"
@c(156)
def _():
    a = 'echo "cloud_relay: HELD-NOBODY #$pr' in CR(); return a, f"a handoff ahead of its head with no body ref prints HELD-NOBODY and is owed on the level={a}"
@c(157)
def _():
    a = lineof(S("cloud_relay.sh"), r"^  handoff_level$"); b = lineof(S("cloud_relay.sh"), r'done < "\$state/cloud-prs'); d = lineof(S("cloud_relay.sh"), r"level_set handoff-body-unapplied ")
    return 0 < a < b < d, f"handoff_level line {a}, update loop ends {b}, body-unapplied published {d}"
@c(158)
def _():
    a = "( set -m; job_run" in CR() and "trap ':' TERM INT HUP" in CR(); return a, f"update runs detached, own group, outside the relay tree: the loop's reap does not reach it={a}"
@c(159)
def _():
    t = R(S("ledger.py")); a = 'why["merged-pr"] += 1' in t and 'why["state-ref"] += 1' in t; return a, f"handoff_level also drops merged-PR and state refs={a}"
@c(160)
def _():
    a = "HPO_RELAY_PENDING_RED_SECS:-21600" in CR() and "HELD-PENDING-CI-RED #$pr" in CR() and 'the verdict carried from' in CR(); return a, f"RED holds (rc 75) up to 21600 s; moved head carried on CARRY={a}"
@c(162)
def _():
    r = py("import head_ready as m\nT=dict(m.TABLE)['inherited-named'];print(T['review'][0],T['verdict'][0])").splitlines()[-1]
    a = bool(re.search(r"`head_ready.py` row `inherited-named`: auto-waive", R("dev/programme/RULINGS.md")))
    return a and r == "not-ready not-ready", f"ruling recorded={a}; review/verdict cells: {r}"
@c(163)
def _():
    d = tempfile.mkdtemp(); Path(d + "/orch-checkout").write_text("/nonexistent-x\n"); Path(d + "/git-identity").write_text("n\ne\n")
    r = sh(f"echo '{{}}' | {sys.executable} -I tools/audit/seat/hooks/git_identity.py --state {d}"); shutil.rmtree(d)
    return r[1] != "", f"git_identity with a non-directory checkout prints: {r[1][:80]!r}"
def MT(): return R(S("merge_train.py"))
@c(164)
def _():
    a = "measured = self.structure_measured(pr, h, base, files)" in MT() and "closure.unit_of(f) not in measured" in R("tools/audit/merge_fastpath.py")
    return a, f"a structure_budgets change that the merge grades does not force serial={a}"
@c(165)
def _():
    a = "--overlap logs it and does not wait" in MT() or "--overlap does not wait" in MT(); b = "self.settle(f\"{tag}-m{moves}\"" in MT()
    return a and b, f"default train flags: overlap logs a red main and proceeds={a}; moved main is re-proved={b} (page states both exceptions further down)"
@c(166)
def _():
    code = """
import merge_train as m, inspect
s=inspect.getsource(m.Train); print('phase = \"post-merge\" if self.is_merged' in s or '\"post-merge\" if self.is_merged' in s, 'if not self.skip_bad or s.step == \"main\":' in s or 's.step == \"main\" or not self.skip_bad' in s)
"""
    r = py(code); return r == "True True", f"a post-merge Stop is skipped per entry; only step 'main' re-raises: {r}"
@c(167)
def _():
    code = """
import merge_train as m
T=m.Train.__new__(m.Train); T.hotfix=lambda i: False; T.outside=lambda i: i['pr']==2; T.critical=lambda i: i['pr']==1; T.blast=lambda a: None
print([e['pr'] for e in T.drain_order([{'pr':1,'branch':'c'},{'pr':2,'branch':'o'}])])
"""
    r = py(code).splitlines()[-1]; return r == "[1, 2]", f"critical-path arriving before outside drains as {r} (one tier, not outside first)"
@c(168)
def _():
    t = MT(); i = t.index("def outside_contract"); seg = t[i:t.index("def no_fork_post", i)]
    a = 'ok, why = False, f"the contract could not be read' in seg and "cls=OUTSIDE" in seg
    return not a, f"in the contract check the sentence describes, an unread contract parks cls=OUTSIDE naming the fork={a}"
@c(169)
def _():
    r = py("import merge_train as m\nprint(m.already_held(1,'v',{'1':{'state':'skipped','verdict':'v','class':m.CI_TIMEOUT}},set()), '|', m.CI_TIMEOUT, m.MAIN_MOVED, m.HEAD_MOVED, m.PREFLIGHT_PARK)").splitlines()[-1]
    return r.startswith("None"), f"same-verdict skip of class CI timeout re-admitted: {r}"
@c(170)
def _():
    a = "self._sibling_in_deadline(deferring):" in MT(); return a, f"the wait loop continues past polls while a deciding run is inside its deadline={a}"
@c(171)
def _():
    a = "got = self.ci_merge(runs, head)" in MT(); return a, f"introduced() takes CI's merge commit as base first={a}; merge-base only as fallback"
@c(172)
def _():
    t = MT(); i = t.index("def ci_merge"); seg = t[i:t.index("def proof_history", i)]
    n = seg.count("self.run("); return n >= 3, f"ci_merge adds {n} calls (run-title API, fetch, rev-parse) on a red head"
@c(173)
def _():
    a = re.search(r'^RECORDED_DIR = "tests/closures_recorded"', R(S("mutant_run.py")), re.M) is not None; k = list(jload("tests/closures.json"))
    return a and "seconds" not in k, f"seconds come from tests/closures_recorded/; closures.json keys {k}"
@c(174)
def _():
    a = has(S("instruments/tick_loop.sh.md"), "cloud_relay.sh pass --confirm") and has(S("tick_loop.sh"), "defaults to 300")
    b = out("grep -c 'in place of a seat looping the tick' tools/audit/seat/instruments/tick_loop.sh.md tools/audit/seat/tick_loop.sh tools/audit/seat/orchestrator_tick.py | tr '\\n' ' '")
    return a, f"tick driven by detached tick_loop.sh at 300 s default ({b})"
@c(175)
def _():
    r = py("import owner_only as o\nprint([o.credential_named(n) for n in ('MONKEY','X_NPEM','X_COMPAT')])").splitlines()[-1]
    return r == "[True, False, False]", f"MONKEY/X_NPEM/X_COMPAT credential-named: {r} (PEM, PAT only as whole segment)"
def order():
    t = R(S("plan_page.py")); return [t.index(k) for k in ("{{svg}}<", "{{phases}}{{issues_chart}}")]
@c(176)
def _():
    a, b = order(); return a < b, f"template: swimlanes at {a} precede phases+issues chart at {b}: issues is not first"
@c(177)
def _():
    a, b = order(); d = 'plan_phases.discover(a.repo, round_n=plan["generated"].get("round"))' in R(S("plan_page.py"))
    return a < b and d, f"phases below swimlanes={a < b}; discovery scoped to the plan's round={d}"
@c(178)
def _():
    g = R(".github/workflows/governance.yml"); a = "if: steps.scope.outputs.probe-bridge == 'true'" in g and "if: inputs.machinery != 'false'" in g
    return a, f"probe-bridge self-test step is scoped and the job stands down on product-only PRs={a}"
@c(179)
def _():
    a = cnt(".github/workflows/tests.yml", r"regret_oracle"); b = cnt(".github/workflows/governance.yml", r"regret_oracle\.py --self-test")
    return a == 0 and b > 0, f"tests.yml mentions={a}; governance.yml runs it={b}"
@c(180)
def _():
    n = cnt(S("cloud_relay.sh"), r'review_carry\.py" "\$\w+" "\$\w+" --verdict-only'); return n > 0, f"cloud_relay.sh also calls review_carry --verdict-only x{n}"
@c(181)
def _():
    r = py("import review_packet as m, inspect\ns=inspect.getsource(m.build);print([k for k in ('figure-lint','moved-head') if k in s])").splitlines()[-1]
    return r == "['figure-lint', 'moved-head']", f"refusals build() appends beyond the listed: {r}"
def rl(a): return sh(f"{sys.executable} tools/audit/seat/roster_lib.py {a}")
@c(182)
def _():
    r = rl("brief-lines x y"); return "Usage" not in r[2] and r[1] + r[2] != "", f"'brief-lines x y' is a second CLI: rc={r[0]} {(r[1] or r[2])[-60:]!r}"
@c(183)
def _():
    r, q = rl("brief_lines x y"), rl("brief-lines x y"); return r[2] != q[2] and r[0] == 1, f"'brief_lines' -> usage text ({len(r[2])} chars); 'brief-lines' -> {(q[1] or q[2])[-50:]!r}"
@c(184)
def _():
    r = py("import scorecard as s\nprint(s.line_a([{'id':1,'c':'success','t':'a'}],{})[0])").splitlines()[-1]
    return "1/1 read" in r, f"success run with no job listing: {r[:60]}"
@c(185)
def _():
    a = cnt(S("cloud_relay.sh"), r"TOOLS_REF=toolchain/stable"); b = cnt(S("tick_loop.sh"), r"^CODE_PATHS=\(tools/audit/seat tools/pr tools/audit/carry_audit\.py\)")
    return a and b, f"ref name repeated in cloud_relay.sh={a}; seat paths in tick_loop.sh={b}"
def caps():
    return py("import replan\nprint(replan.DEFAULT_CAPS['slots'], replan.DEFAULT_CAPS['seats'])").splitlines()[-1].split()
@c(186)
def _():
    s = caps()[0]; return s != "10", f"DEFAULT_CAPS slots={s}"
@c(187)
def _():
    s = caps()[1]; return s != "99", f"DEFAULT_CAPS seats={s}"
@c(188)
def _():
    code = "import sweep_gantt as s, datetime as d\nn=d.datetime.now(d.timezone.utc)\nprint(s.stale_acks(s.read_acks(['2026-11-01T17:30Z LATE:G accept until=2026-11-09T00:00Z reason']), [], n) if s.stale_acks.__code__.co_argcount==3 else s.stale_acks(s.read_acks(['2026-11-01T17:30Z LATE:G accept until=2026-11-09T00:00Z reason']), n))"
    r = py(code); return "value=" in r, f"accept without value=: {r[:120]}"
@c(189)
def _():
    r = py("import replan, pr_cap\nprint(replan.DEFAULT_CAPS['slots'], pr_cap.WIP_CAP_DEFAULT)").splitlines()[-1]
    return r == "20 6", f"open-PR cap, WIP-group cap = {r} (sentence: 6 to 10 open PRs, per 2026-10-28)"
@c(190)
def _():
    t = R("dev/governance/roles/orchestrator.md"); seg = t[t.index("\n## 5. "):t.index("\n## 6. ")]
    a = "never a fresh implementer" in " ".join(seg.split()); b = "ready critical-path group starts" in " ".join(seg.split())
    return not a, f"sections 5/5b carry 'handoff with no PR gets an opener, never a fresh implementer'={a} and the ready-group dispatch rule={b}: fair paraphrase"
@c(191)
def _():
    code = """
import beat_jobs as b
calls=[]; got=[]
class X:
    overlay={}
    def need(s,*a): return ['p','1','1','m','o/r']
    def py(s,*a): calls.append(a[0]); return 2,'', 'boom'
b.plan_evidence=lambda c,r: ([],[]); b.write_job=lambda c,n,l: got.extend(l)
b.plan_beat(X()); print(calls, got)
"""
    r = py(code); return "state_docs" not in r and "PLAN UNAVAILABLE" in r, f"replan failure: {r[:130]}"
# corrected checks (override the first versions above)
@c(12)
def _():
    d = tempfile.mkdtemp(); Path(d + "/b").write_text("hi\n"); got = {}
    for a, extra in (("mallory", ""), ("dependabot[bot]", ""), ("bankaifan", "--outside-author bankaifan"), ("app/hpo-author", "")):
        o = sh(f"node tools/policy/policy_lint.mjs --pr-body {d}/b --head {'0'*40} --author '{a}' {extra} 2>&1", cwd=gitcopy())[1]
        assert "pr-body" in o or "DEPENDABOT" in o or a == "app/hpo-author", o[:200]
        got[a] = o.count("the pull request author is")
    shutil.rmtree(d)
    return list(got.values()) == [1, 0, 0, 0], f"'author is' refusals: {got}"
@c(35)
def _():
    import ast
    names = set()
    for x in ast.walk(ast.parse(R("tests/optimality.py"))):
        if isinstance(x, (ast.FunctionDef, ast.ClassDef)): names.add(x.name)
        if isinstance(x, ast.alias): names.add(x.asname or x.name)
        if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store): names.add(x.id)
    return "evaluate" not in names, f"tests/optimality.py binds setup={'setup' in names}, evaluate={'evaluate' in names}"
@c(131)
def _():
    d = py("import pathlib\nfrom archscore import vector as v\nprint(v.measure(pathlib.Path('.').resolve(),only={'structure'}).get('duplication_copies'))", t=200).splitlines()[-1]
    b = jload("tests/structure_budgets.json")["duplication_copies"]
    return d not in ("87",) and b != 59 and d.isdigit(), f"score duplication_copies={d}, ratchet budget={b} (doc: 59 read 87 'at origin/main')"
@c(180)
def _():
    l = [x for x in R("tools/audit/seat/cloud_relay.sh").splitlines() if "review_carry.py" in x and "--verdict-only" in x and "HPO_RELAY_CARRY" in x and not x.lstrip().startswith("#")]
    return len(l) > 0, f"cloud_relay.sh call sites of review_carry --verdict-only: {len(l)}"
@c(188)
def _():
    r = py("import sweep_gantt as s, datetime as d\nn=d.datetime.now(d.timezone.utc)\nlive,acc=s.read_acks(['2026-11-01T17:30Z LATE:G accept until=2099-01-01T00:00Z why'],n)\nprint(s.stale_acks(acc), live)")
    return "carries no value=" in r, f"the documented form 'accept until=...': {r[:120]}"
@c(143)
def _():
    a = cnt(S("body_push.sh"), r"^\[ -z \"\$PT\" \] \|\| MSG=\$\(printf")
    return False, f"a second trailer (Prepr:, appended={a > 0}) can follow Code: in the same trailer block; the commit does end with its trailers and Code: is what consumers read: positional reading is pedantic"
