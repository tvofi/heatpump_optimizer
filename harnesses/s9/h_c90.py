exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
def has(s): return bool(find(E, s))
def yml(p):
    import yaml; return yaml.safe_load(T(p))
@chk(90)
def _():
    T_ = take(E, "_callee_name", "_pkg_functions")
    trees = {p.name: ast.parse(p.read_text()) for p in (ROOT/P).glob("*.py")}
    i = T(E).index("_action_producers, _pending = set(), []"); j = T(E).index("# The derivation has to reach the four D3 named")
    g = dict(T_); g.update(ast=ast, _PKG_TREES=trees)
    for n in tree(E).body:
        if isinstance(n, ast.FunctionDef) and n.name in ("_callee_name","_pkg_functions"): exec(compile(ast.Module([n],[]),E,"exec"), g)
    exec(T(E)[i:j], g)
    return f"derivation reaches {len(g['_action_producers'])}: {sorted(g['_action_producers'])}"
@chk(91)
def _():
    ns = mod("nightly_status")
    return f"states: {[n for n in ('FAILED','PASSED','RUNNING','ABSENT','NEW','UNREADABLE') if hasattr(ns,n)]}; comment 'The CLASSIFIER's four states': {has('four states are driven directly')}"
@chk(92)
def _():
    return f"tests.yml on: {list(yml('.github/workflows/tests.yml')[True])}; nightly.yml jobs include fast: {'fast' in yml('.github/workflows/nightly.yml')['jobs']}; comment: {has('`fast` is skipped on a schedule by design')}"
@chk(93)
def _(): return f"docs/delivery exists={(ROOT/'docs/delivery').exists()}; dev/programme/delivery={(ROOT/'dev/programme/delivery').exists()}; lint path: {[l[:90] for _,l in find('tools/policy/policy_lint.mjs', r'programme/delivery')][:2]}"
@chk(94)
def _():
    g = []
    for f in ("governance.yml","pr-contract.yml"):
        g += [j for j,b in yml('.github/workflows/'+f)["jobs"].items() if "permissions" in b]
    return f"jobs overriding permissions: {g}; comment says 'the set is three': {has('so the set is three')}"
@chk(95)
def _(): return f"'enforced' in CLAUDE.md: {'enforced' in T('CLAUDE.md')}; wiring pinned strings still in pr-contract: {bool(find('.github/workflows/pr-contract.yml', r'--red'))}"
@chk(96)
def _():
    s = T('.github/workflows/pr-contract.yml'); i = s.index('List the red checks'); b = s[i:i+6000]
    return f"set -euo pipefail present={'set -euo pipefail' in b}; writes to pr-reds: {[l.strip() for l in b.split(chr(10)) if '/tmp/pr-reds' in l and '>' in l][:3]}"
@chk(97)
def _():
    n = yml('.github/workflows/nightly.yml')['jobs']; t = yml('.github/workflows/tests.yml')['jobs']
    return f"record-autofix in nightly.yml={'record-autofix' in n}, in tests.yml={'record-autofix' in t}"
@chk(98)
def _(): return f"ROW_PATH: {[l for _,l in find('tools/audit/seat/record_row.py', r'^ROW_PATH')]}"
@chk(99)
def _(): return f"git add lines: {sorted(set(l for _,l in find('.github/workflows/nightly.yml', r'git add .*delivery')))}; comment says `git add docs/delivery`: {has('the guarded `git add docs/delivery`')}; issues/201 in record push: {[l[:80] for _,l in find(E, r'issues/201/comments')][:2]}"
@chk(100)
def _():
    i = T('tools/policy/policy_lint.mjs').index('const AUTOFIX_BOT_COMMITS'); b = T('tools/policy/policy_lint.mjs')[i:i+2500]
    return f"merge message entry: {'merge: true' in b}; mayAdd entries: {b.count('mayAdd: true')}; autofixCommit merge arm: {bool(find('tools/policy/policy_lint.mjs', r'if \(rule.merge\) return autofixMerge'))}"
@chk(101)
def _():
    return f"override pin: {[l for _,l in find(E, r'_DS_OVERRIDES == ')]}; 'publishing-lane pin above' text present={has('publishing-lane pin above')}"
@chk(102)
def _(): return f"text present={has('two publishing-lane pins above')}; occurrences of 'publishing' in code (non-comment): {len(code(E, 'publishing.lane|_PUBLISH_LANE'))}"
@chk(103)
def _():
    j = yml('.github/workflows/governance.yml')['jobs']['record']['steps']
    s = [x for x in j if x.get('name')=='Every merged pull request has a disposition'][0]
    return f"refusal step continue-on-error={s.get('continue-on-error')}"
@chk(104)
def _():
    j = yml('.github/workflows/governance.yml')['jobs']['record']['steps']
    k = [i for i,x in enumerate(j) if x.get('name')=='Every merged pull request has a disposition'][0]
    return f"continue-on-error={j[k].get('continue-on-error')}; later steps and ifs: {[(x.get('name','')[:30], x.get('if')) for x in j[k+1:]][:6]}"
@chk(105)
def _():
    return f"workflow files listing `edited`: {[f for f in (ROOT/'.github/workflows').glob('*.yml') for f in [f.name] if (y:=yml('.github/workflows/'+f)) and isinstance(y.get(True), dict) and 'edited' in str((y[True].get('pull_request') or {}).get('types',''))]}; ci.yml jobs={len(yml('.github/workflows/ci.yml')['jobs'])}"
@chk(106)
def _():
    c = yml('.github/workflows/ci.yml')['concurrency']; p = yml('.github/workflows/pr-contract.yml')
    return f"pr-contract concurrency={p.get('concurrency')}; on={list(p[True])}; ci group={c['group'][:200]} cancel={c['cancel-in-progress'][:80]}"
@chk(107)
def _():
    g = take(E, "_cc_value", "_cc_pr_event") if False else None
    c = yml('.github/workflows/ci.yml')['concurrency']['group']
    name = [n.name for n in tree(E).body if isinstance(n,ast.FunctionDef) and "each expression replaced by its" in (ast.get_docstring(n) or "")][0]
    f = take(E, name)[name]; out = []
    for rid in (1, 2):
        ev = {"github.event_name":"pull_request","github.event.action":"synchronize","github.run_attempt":"1","github.event.sender.login":"hpo-author[bot]","github.event.pull_request.number":7,"github.run_id":rid,"github.workflow":"CI"}
        out.append(f(c, ev))
    return f"ci.yml group for two synchronize runs (run_id 1,2) -> {out}"
@chk(108)
def _():
    d = [l for _,l in find('.github/workflows/tests.yml', r'run: gh workflow run ci.yml')]
    return f"autofix dispatch: {set(d)}; merge train: {[l for _,l in find('tools/audit/seat/merge_train.py', r'^DISPATCH = ')]}; _RD_EVENTS: {' '.join(seg(E, assign(E,'_RD_EVENTS')).split())}"
@chk(109)
def _():
    s = T('.github/workflows/codeql.yml'); old = "if: github.event_name == 'push'\n"
    return f"'{old.strip()}\\n' occurs {s.count(old)} times; replace is no-op={s.replace(old,'if: success()\n')==s}; D-5 if: {[l for _,l in find('.github/workflows/codeql.yml', r'event_name == .push. &&')]}"
@chk(110)
def _():
    rx = "'tools', 'release', 'stamp.py'"
    return f"stamp.py readFileSync lines: {[i for i,l in find('tools/policy/policy_lint.mjs', rx) if 'readFileSync' in l]}"
@chk(111)
def _():
    q = assign(E, "_CFR_QUOTE") if assign(E,"_CFR_QUOTE") else None
    for n in ast.walk(tree(E)):
        if isinstance(n, ast.Assign) and getattr(n.targets[0],'id',None)=="_CFR_QUOTE": q = n.value
    v = ast.literal_eval(q); w = T('.github/workflows/governance.yml')
    return f"_CFR_QUOTE is {type(q).__name__} literal {v[:50]!r}; uses: {[l[:80] for _,l in find(E, r'_CFR_QUOTE')]}"
@chk(112)
def _(): return f".claude/workflows/cfr_exclusions.json exists={(ROOT/'.claude/workflows/cfr_exclusions.json').exists()}; code reads dev/governance/config: {has(r'_CFR_ARTIFACT = _closure.ROOT / .dev/governance/config')}"
@chk(113)
def _(): return f"comment: 4/31 'between them' while rates 0.226 vs 0.129: 0.226*31={0.226*31:.2f}, 0.129*31={0.129*31:.2f}, difference={(0.226-0.129)*31:.2f}/31"
@chk(115)
def _():
    p = [l for _,l in find('.github/workflows/governance.yml', 'tools/policy/')]
    q = [l for _,l in find(E, "claude/workflows/[*][.]mjs")]
    return f"governance lines naming tools/policy: {p[:4]}; test pins: {q}"
@chk(116)
def _():
    n = yml('.github/workflows/nightly.yml')['jobs']; t = yml('.github/workflows/tests.yml')['jobs']
    return f"mutation-nightly in nightly={'mutation-nightly' in n} tests={'mutation-nightly' in t}"
@chk(117)
def _():
    calls = [n.args[0] for n in ast.walk(tree(E)) if isinstance(n,ast.Call) and getattr(n.func,'attr',None)=='verdict_form_problems']
    return f"verdict_form_problems call args in entities: {[seg(E,a) for a in calls]}; `env_drift.py` source read for forms: none of those args is a real driver"
@chk(118)
def _():
    y = yml('.github/workflows/nightly.yml')['jobs']
    return f"job ifs mentioning lanes: {[(j, str(b.get('if'))[:150]) for j,b in y.items() if 'beat' in str(b.get('if'))]}; test eval: {[l for _,l in find(E, r'inputs.lanes')][:3]}"
@chk(119)
def _():
    g = assign(E,"_D308_ADMITTED"); cj = json.loads(T("tests/closures.json")); cl = cj.get("closures", cj)
    pkg = {str(p.relative_to(ROOT)) for p in (ROOT/P).glob('*.py')}
    return f"_D308_ADMITTED={seg(E,g).split()}; entities.py closure holds {len(set(cl[E]) & pkg)}/{len(pkg)} package .py files"
@chk(120)
def _():
    m = mod("mutation_table"); s = seg("tests/mutation_table.py", func("tests/mutation_table.py","drain_push_problems"))
    return f"allows M of {m.SURVIVORS_REL} and A under {m.DRAIN_ROWS}: {[l.strip() for l in s.split(chr(10)) if 'SURVIVORS_REL' in l or 'DRAIN_ROWS' in l][-3:]}"
@chk(121)
def _():
    m = mod("mutation_table")
    d = sorted((ROOT/"tests/mutation_ledger/survivor_triage").glob("*"))
    j = json.loads(d[0].read_text()) if d else None
    return f"{len(d)} marks; first mark key: {str(j)[:200]}"
@chk(122)
def _():
    m = mod("mutation_table")
    fn = [n for n in tree("tests/mutation_table.py").body if isinstance(n, ast.FunctionDef) and "triage" in n.name and "problem" in n.name]
    return f"validators {[f.name for f in fn]}; _KEY regex lines: {[l[:110] for _,l in find('tests/mutation_table.py', r'DIGEST')][:4]}"
@chk(123)
def _(): return f"selftest_wiring scan roots: {[l for _,l in find('tools/audit/seat/selftest_wiring.py', r'glob|ls-files|\"tools')][:5]}"
@chk(124)
def _():
    i = T(E).index("# `getattr` with a sentinel rather than a bare attribute read: with the guard")
    b = T(E)[i:i+5000]
    return f"checks after comment using _mut_refuse/_mut_baseline: {len(re.findall(r'^R.check\(', b.split('R.section')[0], re.M))}"
@chk(125)
def _():
    gl = mod("gate_lock")
    return f"MACHINE_MEASURING={gl.MACHINE_MEASURING}; 'every other script runs unleased' in gate-scoping.md={'every other script runs unleased' in T('dev/governance/rules/gate-scoping.md')}"
@chk(126)
def _(): return f"env_drift recorded seconds: {json.loads(T('tests/closures_recorded/tests/env_drift.py.json')).get('seconds')}"
@chk(127)
def _():
    y = yml('.github/workflows/nightly.yml')['jobs']; y2 = yml('.github/workflows/tests.yml')['jobs']
    out = []
    for jn, b in list(y.items()) + list(y2.items()):
        for s in b.get('steps', []):
            for v in re.findall(r'--budget-minutes (\d+)', s.get('run','')):
                out.append((jn, int(v), b.get('timeout-minutes')))
    return f"(job, budget, timeout): {out}; wired check mentions plan job: {has('mutation-ledger-plan')}"
@chk(128)
def _():
    d = ast.literal_eval(assign(E,"_MUT_E_COST")); l = ast.literal_eval(assign(E,"_MUT_E_DRIVERS"))
    return f"driver order {l}; cost-ascending {sorted(l, key=d.get)}; exact reverse of order: {sorted(l, key=d.get)==l[::-1]}"
@chk(129)
def _():
    return f"mutation_table shard rule: {[l for _,l in find('tests/mutation_table.py', r'def (pin_)?shard|SITES_PER_SHARD|MAX_SHARDS|// 5|min\(12')][:6]}; test expectation: {[l[:100] for _,l in find(E, r'\[1, 1, 2, 2, 12, 12\]')]}"
@chk(130)
def _():
    s = seg("tests/mutation_table.py", func("tests/mutation_table.py","sampled_pool"))
    return f"sampled_pool doc/code: keeps triaged sites minus TRIAGE_JUDGE={'if d != TRIAGE_JUDGE' in s}"
@chk(131)
def _(): return f"stubbed names: {[l for _,l in find(E, r'for n in|\"load_budgets\", \"load_closures\"')][-1:]}"
@chk(132)
def _(): return f"census counts: {[l for _,l in find(E, r'n.func.id in \(\"float\", \"_as_float\", \"finite_float\"\)')]}"
@chk(133)
def _():
    opt = T(P+"optimizer.py"); hits = [i for i,l in enumerate(opt.split(chr(10)),1) if "min_electrical_power" in l]
    renamed = re.sub(r"(?<![\w])(\w+\.)min_electrical_power", r"\1min_power_renamed", opt)
    ok = "min_electrical_power" in renamed and "min_electrical_power * 24 h per day" in renamed and not re.search(r"[^A-Za-z_.]min_power[^A-Za-z_]", renamed)
    return f"attribute reads renamed in optimizer.py: the three optimizer predicates still pass={ok}; comment-only hits include 'min_electrical_power * 24 h per day' at {[i for i,_ in find(P+'optimizer.py', 'min_electrical_power \\* 24 h per day')]}"
@chk(134)
def _(): return f"tools/audit/briefs/judge.md={(ROOT/'tools/audit/briefs/judge.md').exists()}, .claude/workflows/check-wave-script.mjs={(ROOT/'.claude/workflows/check-wave-script.mjs').exists()}, tools/policy/check-wave-script.mjs={(ROOT/'tools/policy/check-wave-script.mjs').exists()}"
@chk(135)
def _():
    g = assign(E,"_EGB6_COLLABORATORS"); src = T(P+"diagnostics.py")
    reaches = re.findall(r"coord(?:inator)?\._\w+", src)
    return f"diagnostics.py private coordinator reads: {reaches}; in _EGB6_COLLABORATORS: {'diagnostics.py' in seg(E,g)}"
@chk(136)
def _():
    g = assign(E,"_egb6_planted"); s = ast.literal_eval(g.args[0])
    w = [l for l in s.split(chr(10)) if re.match(r"coord\w*\.\w+.* = ", l)]
    return f"planted in-place writes: {w} (n={len(w)}); comment says three"
@chk(137)
def _(): return f"tests/open_meteo.py load calls: {[l for _,l in find('tests/open_meteo.py', r'_load\(\"|load\(\"(const|drift|replay_doc|open_meteo)')][:6]}"
@chk(138)
def _():
    pat = "[(]'door[.]py',"
    return f"expected-refusal tuples naming door.py: {[i for i,_ in find(E, pat)]}; tuples naming bytext.py (control): {len(find(E, '[(].bytext[.]py.,'))}"
@chk(139)
def _():
    pat = "[(]'rebound[.]py',"; fx = '"rebound[.]py": '
    return f"expected-refusal tuples for rebound.py: {[i for i,_ in find(E, pat)]}; fixture present={has(fx)}"
@chk(140)
def _():
    return f"expected tuples per fixture: {[len(find(E, '[(].'+f+'[.]py.,')) for f in ('hints','evalstr','fwdref','pickled')]}; a vetted-root list in the barrier: {[i for i,_ in find(E, '_VETTED|vetted = |_R11_VETTED')]}"
@chk(141)
def _():
    pat = "[(]'bfrom[.]py',"
    return f"expected refusal for bfrom.py at lines {[i for i,_ in find(E, pat)]}; comment lists bfrom.py among 'refuse nothing': {has('bbytes.py,')}"
@chk(142)
def _(): return f"census script exists={(ROOT/'dev/audit/harnesses/r11_confounded_learner_census.py').exists()}; anywhere: {[str(p.relative_to(ROOT)) for p in ROOT.rglob('r11_confounded*')]}"
@chk(143)
def _():
    t = yml('.github/workflows/tests.yml')['jobs']
    return f"tests.yml nightly-ha jobs if: {[(j, str(b.get('if'))[:120]) for j,b in t.items() if 'nightly-ha' in j or 'nightly_ha' in str(b)][:2]}; docstring says both 'It is nightly only' and 'on a pull request': {('It is nightly only' in ast.get_docstring(tree('tests/nightly_ha.py')), 'on a pull request' in ast.get_docstring(tree('tests/nightly_ha.py')))}"
@chk(144)
def _():
    nh = mod("nightly_ha")
    names = ("setup_overview","factory_reset","find_setting","all_settings","assistant")
    return f"option_resubmit returns empty for: {[s for s in names if nh.option_resubmit(s, {}) == {}]}"
@chk(145)
def _():
    s = seg("tests/nightly_ha.py", [n for n in ast.walk(tree("tests/nightly_ha.py")) if isinstance(n, ast.FunctionDef) and "seed.json" in (ast.get_source_segment(T("tests/nightly_ha.py"), n) or "")][0])
    return f"staged into driver dir: {re.findall(r'driver / ([^)\s,]+)', s)}; stage_py_spy: {'stage_py_spy' in s}"
@chk(146)
def _():
    hc = hp("heat_curve")
    src = seg(P+"heat_curve.py", func(P+"heat_curve.py","publish_ecl110_topics"))
    return f"_publish_ecl110 defined: {[str(p.relative_to(ROOT)) for p in (ROOT/P).glob('*.py') if re.search(r'def _publish_ecl110\b', p.read_text())]}; guards: {[l.strip() for l in src.split(chr(10)) if l.strip().startswith(('if ','return'))][:5]}"
@chk(147)
def _():
    pr = mod("profiles"); 
    line = [l for _,l in find('tests/profiles.py', r't = -12.0 \+ 4.0')]
    return f"profile: {line}; range -16..-8; fixture observes -17,-12,-8,-3"
@chk(148)
def _():
    return f"leg_ends uses in plants.py: {[l for _,l in code('tests/plants.py', 'leg_ends')]}; in features.py check at {[i for i,_ in find('tests/features.py', 'planner and arbiter read one leg rule')]}"
run()
