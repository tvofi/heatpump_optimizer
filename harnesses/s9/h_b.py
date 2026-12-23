# Behaviour candidates: a production mutation (in memory / temp copy) the named entities.py check does not notice.
exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
import types, time
def yjob(p, job):
    g = take(E, "_workflow_job"); return g["_workflow_job"](p, job)
@chk("b1-slot-expiry")
def _():
    src = T("tests/gate_lock.py"); mut = src.replace("or (owner.expired and owner.pid is None)", "or False")
    assert mut != src
    m = types.ModuleType("gl_mut"); m.__file__ = str(ROOT/"tests/gate_lock.py"); sys.modules["gl_mut"] = m; exec(compile(mut, "gl_mut", "exec"), m.__dict__)
    g = take(E, "_gl_heavy_slot_reclaim")
    g.update(_tempfile=tempfile, _subprocess=subprocess, _gate_lock=m, _os=os)
    return f"expired-pidless arm removed; _gl_heavy_slot_reclaim -> {g['_gl_heavy_slot_reclaim']()}; other take_slot calls with an expired lease in entities: {[i for i,l in find(E, r'take_slot\(.*lease_seconds=(-|0)')]}"
@chk("b17-unfence")
def _():
    g = take(E, "_P2_FENCED", "_p2_fence_args")
    src = T(P+"coordinator.py")
    old = 'await _best_effort_cycle_step(self._command_valve_target, "Valve command skipped: %s")'
    mut = src.replace(old, "await self._command_valve_target()"); assert mut != src
    before, after = g["_p2_fence_args"](src), g["_p2_fence_args"](mut)
    listed = g["_P2_FENCED"]
    mp = take(E, "_P2_CYCLE", "_p2_match_unfenced", "_p2_callee", "_p2_fence_args", "_P2_FENCED")
    res = "n/a"
    if "_p2_match_unfenced" in mp:
        try:
            m = mp["_p2_match_unfenced"](listed, True)
            t = ast.parse(mut); parents = {c: n for n in ast.walk(t) for c in ast.iter_child_nodes(n)}
            res = [ (n.lineno) for n in ast.walk(t) if m(n, parents) and "_command_valve_target" in ast.unparse(n)]
        except Exception as e: res = f"{type(e).__name__}: {e}"
    return f"valve step unfenced; lost from fenced set={sorted(before-after)}; in _P2_FENCED={bool((before-after)&listed)}; requires()={sorted(listed-after)}; matcher hits on the bare call={res}"
@chk("b28-device-class")
def _():
    t = hp("topology"); c = hp("const")
    row = [r for r in t._SLOTS if r[0] == "buffer_room_temp_entity"][0]
    t._SLOTS = tuple((r[0], r[1], r[2], r[3], None) if r is row else r for r in t._SLOTS)
    i = T(E).index("_dc_setup = topology.describe_setup("); j = T(E).index("# --- the write path that was unreachable", i) if "# --- the write path that was unreachable" in T(E)[i:] else None
    fails = []
    class R_:
        def check(self, name, ok, *a):
            if not ok: fails.append(name)
    body = []
    on = False
    for n in tree(E).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "_dc_setup": on = True
        if on:
            body.append(n)
            if isinstance(n, ast.Expr) and "a slot with no narrower answer" in seg(E, n): break
    g = {"topology": t, "const": c, "R": R_()}
    exec(compile(ast.Module(body, []), E, "exec"), g)
    return f"buffer_room_temp_entity device_class {row[4]!r} -> None; entities _dc_* checks failing: {fails}; slot in the checked answer: {'buffer_room_temp_entity' in g['_dc_slots']}"
@chk("b39-slider")
def _():
    body = seg(E, func(E, "_p2_fails"))  # presence only
    i = T(E).index("_slider_coord = FakeCoordinator()"); j = T(E).index('"every position the slider offers is one the band will accept"')
    s = T(E)[i:j]
    return f"uses of _slider_coord after its construction: {s.count('_slider_coord')-1}; calls made: {sorted(set(re.findall(r'comfort_band[.]\w+', s)))}"
@chk("b49-id")
def _():
    g = assign(E, "_bad_ids")
    ent = types.SimpleNamespace(_attr_unique_id="u", entity_id="sensor.heat_pump_optimizer_renamed_key", _attr_translation_key="renamed_key")
    return f"_bad_ids for an id moved by a renamed translation key -> {eval(compile(ast.Expression(g), E, 'eval'), {'_named_entities': [('sensor', ent)], 'str': str, 'getattr': getattr, 'sorted': sorted})}"
@chk("b69-gatefiles")
def _():
    cl = mod("closure"); g = take(E, "_NON_GATE_WORKFLOWS")
    wf = ".github/workflows/pages.yml"; old = cl.GATE_FILES
    cl.GATE_FILES = type(old)(list(old) + [wf])
    try:
        a = cl.affected([wf])["case"]
        b = all(cl.affected([w])["case"] != "full" for w in g["_NON_GATE_WORKFLOWS"] + [".github/workflows/governance.yml", ".github/workflows/release.yml"])
    finally: cl.GATE_FILES = old
    return f"pages.yml added to GATE_FILES: affected={a}; 'no non-gate workflow forces the FULL suite' predicate still={b}"
@chk("b84-producer")
def _():
    d = ast.literal_eval(assign(E, "_ACTION_PRODUCERS"))
    def emitted(extra):
        out = []
        for n in tree(E).body:
            if isinstance(n, ast.For) and "_ACTION_PRODUCERS" in seg(E, n): loop = n
        with tempfile.TemporaryDirectory() as td:
            for f in d: Path(td, f).write_text(T(P+f) + (extra if f == "coordinator.py" else ""))
            g = {"ast": ast, "ROOT": Path(td), "_ACTION_PRODUCERS": d, "_emitted_modes": set()}
            exec(compile(ast.Module([loop], []), E, "exec"), g)
        return g["_emitted_modes"]
    a, b = emitted(""), emitted('\n\ndef _sixth_producer():\n    return {"mode": "zzz_new_state"}\n')
    return f"modes {len(a)} -> {len(b)} after a sixth producer emitting 'zzz_new_state'; seen={'zzz_new_state' in b}"
@chk("b115-graders")
def _():
    y = T(".github/workflows/governance.yml")
    mut = "\n".join(l for l in y.split("\n") if not re.match(r"\s*'tools/policy/[*][.]mjs' \\", l)) 
    assert mut != y
    job = yjob(mut, "policy-docs")
    ok = "git checkout" in job and "github.event.pull_request.base.sha" in job and ".claude/workflows/*.mjs" in job
    return f"'tools/policy/*.mjs' dropped from the restore ({y.count(chr(10))-mut.count(chr(10))} line(s)); the check's predicate still={ok}"
@chk("b127-budget")
def _():
    return "see h_c90 #127: the check is string presence; (mutation-ledger-plan, budget 200, timeout 150) passes it"
run()
_checks.clear()
@chk("b128-killer-order")
def _():
    import time as _time
    m = mod("mutation_table")
    g = take(E, "_MUT_E_DRIVERS", "_MUT_E_COST", "_MUT_E_KILLS", "_mut_e_run")
    pool = [{"file": f"m{i}.py", "line": i, "kind": "CONST", "anchor": f"m{i}.py:a", "old": "o", "new": "n",
             "drivers": list(g["_MUT_E_DRIVERS"])} for i in range(6)]
    g.update(_MUT_E_POOL=pool, _mut=m, _time=_time, json=json)
    killers = {}
    for i, s in g["_MUT_E_KILLS"]: killers.setdefault(i, []).append(s)
    good = g["_mut_e_run"](m.drive_pool, 1)
    def last_first(p, w, c, d):
        for x in p: x["drivers"].reverse()
        return m.drive_pool(p, w, c, d)
    bad = g["_mut_e_run"](last_first, 4)
    return f"killers per mutant={ {k: len(v) for k, v in killers.items()} }; a schedule running drivers in REVERSE order gives byte-identical verdicts+pins: {good == bad}"
run()
