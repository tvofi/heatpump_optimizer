exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
def entglobals():
    g = {"__name__": "x", "__file__": str(ROOT/E)}
    body = tree(E).body
    stop = next(i for i,n in enumerate(body) if isinstance(n, ast.FunctionDef) and n.name == "_honest_coordinator")
    import contextlib
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        for n in body[:stop+1]:
            try: exec(compile(ast.Module([n], []), E, "exec"), g)
            except BaseException: pass
    return g
@chk(13)
def _():
    import contextlib
    g = entglobals()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        _, _, b = g["_honest_coordinator"]()
    D = hp("thermal_model").ThermalState()
    return f"published lower={b['lower_floor_temperature']} indoor={b['indoor_temperature']}; ThermalState default lower={D.lower_floor_temperature}; tank published={b['dhw_temperature']} default={D.dhw_temperature}"
@chk(63)
def _():
    nh = mod("nightly_ha")
    for n in tree(E).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "_NIGHTLY_REPORT_IMPORT":
            rep = eval(compile(ast.Expression(n.value), E, "eval"), {"nightly_ha": nh, "_nightly": nh})
    cut = rep.split(", line 56:")[0] + " -- see the docs"
    lead = "Detected blocking call to"
    return f"reword keeps leading phrase: report has it={lead in rep}, reworded has it={lead in cut}; planted inside window (per source)"
@chk(131)
def _():
    g = [n for n in ast.walk(tree(E)) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "_saved" and "load_budgets" in seg(E, n)]
    return f"attributes replaced: {[c.value for c in g[0].value.generators[0].iter.elts]}"
@chk(137)
def _():
    return f"modules tests/open_meteo.py loads: {[l for _,l in find('tests/open_meteo.py', 'for name in [(].const')]}"
@chk(143)
def _():
    d = " ".join(ast.get_docstring(tree("tests/nightly_ha.py")).split())
    import yaml; j = yaml.safe_load(T(".github/workflows/tests.yml"))["jobs"]["nightly-ha"]
    return (f"docstring has 'It is nightly only'={'It is nightly only' in d} and 'on a pull request'={'on a pull request' in d}; "
            f"tests.yml nightly-ha runs on PR={'pull_request' in j['if']}; 'two mounted files'={'two mounted files' in d}; form steps derive from _MENU_NODES={bool(find('tests/nightly_ha.py','option_step_ids[(]cf._MENU_NODES[)]'))} vs docstring '_OPTION_PAGES'={'_OPTION_PAGES`` plus the two menus' in d}")
run()
