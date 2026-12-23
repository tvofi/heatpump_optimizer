exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
@chk(44)
def _():
    g = {}
    for name in ("_EMPTY_PLAN_ATTRS", "_EMPTY_PLAN_MARKER_ATTRS", "_POPULATED_PLAN_ATTRS"):
        g[name] = eval(compile(ast.Expression(assign(E, name)), E, "eval"), {"frozenset": frozenset, **g})
    both = g["_EMPTY_PLAN_ATTRS"] & g["_POPULATED_PLAN_ATTRS"]
    return f"keys in both plan states={len(both)} {sorted(both)}; dhw_windows_spec value check reads at {[i for i,_ in find(E, 'extra_state_attributes.get[(]\"dhw_windows_spec')]}"
@chk(83)
def _():
    d = ast.literal_eval(assign(E, "_multi_run_payload")); p = [x["dhw_power"] for x in d["dhw_schedule"]]
    runs, prev = [], False
    for v in p:
        if v > 0:
            if prev: runs[-1] += 1
            else: runs.append(1)
        prev = v > 0
    return f"schedule={p}; run lengths={runs}"
@chk(121)
def _():
    m = mod("mutation_table")
    marks = [json.loads(f.read_text()) for f in (ROOT/"tests/mutation_ledger/survivor_triage").rglob("*.json")]
    bad = sum(bool(re.match(r"^[^ ]+:\d+ [A-Z_]+$", x["anchor"])) for x in marks)
    return f"{len(marks)} marks; anchors in the FILE:LINE KIND (survivor-table triage_key) form: {bad}; example {marks[0]['anchor']!r}; triage_key format: {m.triage_key({'file':'f.py','line':3,'kind':'CONST'})!r}"
run()
_checks.clear()
@chk(114)
def _():
    s = T(E); i = s.index('_REC_REFUSAL = _REC_JOB.split(')
    return f"header 'can set the record job' present={bool(find(E, 'disposition refusal can set the record job.s status'))}; the check below asserts continue-on-error true: {bool(re.search(r'.continue-on-error: true. in _REC_REFUSAL', s[i:i+900]))}"
run()
