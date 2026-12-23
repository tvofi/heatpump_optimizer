# #19 and #38 executed with the file's own statements.
exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
@chk("19")
def _():
    facts = [kw.value.value for n in ast.walk(func(E,"_p2_registry")) if isinstance(n, ast.Call) and getattr(n.func,"id",None)=="dict" for kw in n.keywords if kw.arg=="fact"]
    i = T(E).index("_P2_PLANTS = {"); j = T(E).index("R.section(", i); sec = T(E)[i:j]
    planted = sorted(set(re.findall(r'_P2_PLANTS\["(\w+)"\]', sec)) | {"two_zone_enabled","wood_furnace_on","dhw_enabled"})
    named = [f for f in facts if re.search(r"[\"']%s[\"']" % f, sec)]
    nowhere = [f for f in facts if f not in planted and f not in named]
    return f"registry dict facts={len(facts)}; in _P2_PLANTS={len(planted)}; facts with no mention in any null-control code up to next section: {len(nowhere)} {nowhere}"
@chk("38")
def _():
    import yaml
    a = next(n for n in tree(E).body if isinstance(n, ast.ImportFrom) is False and False) if False else None
    body = tree(E).body
    start = next(i for i,n in enumerate(body) if isinstance(n, ast.Assign) and getattr(n.targets[0],"id",None)=="services" and "services.yaml" in seg(E,n))
    stop = next(i for i,n in enumerate(body) if isinstance(n, ast.FunctionDef) and n.name=="_ss_findings")
    class Q:
        def __getattr__(self, k): return lambda *a, **k: None
    g = {"__name__":"x", "ROOT": ROOT/P.rstrip("/"), "yaml": yaml, "json": json, "re": re, "ast": ast, "R": Q(), "Path": Path, "sys": sys, "_re": re}
    import asyncio; g["asyncio"] = asyncio
    for n in tree(E).body:
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            try: exec(compile(ast.Module([n],[]),E,"exec"), g)
            except BaseException: pass
    skipped = []
    for n in body[start:stop+1]:
        try: exec(compile(ast.Module([n],[]),E,"exec"), g)
        except BaseException as e: skipped.append(f"{n.lineno}:{type(e).__name__}")
    vol = g["_ut_vol"]
    cat = json.loads(json.dumps(g["services"])); sch = dict(g["_UT_SCHEMAS"])
    base = g["_ss_findings"](cat, sch)
    cat["simulate_plan"]["fields"]["brand_new_number"] = {"selector": {"number": {"min": 0, "max": 10, "step": 1}}}
    sch["simulate_plan"] = vol.Schema({**sch["simulate_plan"].schema, vol.Optional("brand_new_number"): vol.All(vol.Coerce(float), vol.Range(min=0, max=10))})
    return f"baseline findings {base}; with an undispositioned new number field: {g['_ss_findings'](cat, sch)}"
run()
