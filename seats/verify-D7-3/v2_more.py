"""V2 (own) for D7-s3-08 (call sites), 09 (warm start over every golden scenario), 71 (docs, with the older modules as the
null control), 72 (a broken schema_lib), 75 (wasted calls), 81 (the floor's real Home Assistant source).
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-3/v2_more.py <docs|shim|calls|warm K N>"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys, re, ast, pathlib, importlib, subprocess, types, statistics as st
sys.path[:0] = [".", "tests", "custom_components"]
PK = pathlib.Path("custom_components/heatpump_optimizer"); mode = sys.argv[1]
if mode == "docs":
    added = {pathlib.Path(x).stem for x in open(os.path.expanduser("~/verify-D7-3/v1/m5_added_modules.list.log")) if x.startswith("custom")}
    docs = [pathlib.Path("README.md")] + sorted(pathlib.Path("docs").rglob("*.md"))
    prose, tree = "", ""
    for d in docs:
        if d.name.startswith("._"): continue
        parts = re.split(r"(?m)^```.*$", d.read_text()); prose += "\n\n" + "\n\n".join(parts[::2]); tree += "\n".join(parts[1::2]) if d.name == "architecture.md" else ""
    paras = [p for p in re.split(r"\n\s*\n", prose) if len(p.split()) >= 20]
    has = lambda m: [p for p in paras if re.search(r"`[^`\n]*(?<!\w)%s(\.py)?(?!\w)[^`\n]*`" % re.escape(m), p)]
    def words(m):
        L = tree.splitlines(); i = [k for k, l in enumerate(L) if re.search(r"(?<![\w/])%s\.py\b" % m, l)]
        if not i: return 0
        w = L[i[0]].split("#", 1)[-1]
        for l in L[i[0]+1:]:
            if ".py" in l.split("#")[0]: break
            w += " " + l.split("#", 1)[-1]
        return len(w.split())
    mods = [p.stem for p in PK.glob("*.py") if not p.name.startswith("__")]
    for nm, g in (("added", [m for m in mods if m in added]), ("older", [m for m in mods if m not in added])):
        no = [m for m in g if not has(m)]; w = [words(m) for m in g]
        print("RESULT %s: %d of %d modules in no backticked prose paragraph of 20+ words; module-map words median %s min %s" % (nm, len(no), len(g), st.median(w), min(w)))
        if nm == "added": print("   documented:", sorted(set(g) - set(no)))
if mode == "shim":
    import importlib.util
    importlib.import_module("custom_components.heatpump_optimizer.const")
    import custom_components.heatpump_optimizer.schema_lib as s; s.vol = None
    dead = []
    for m in ("assistant_flow","config_flow","repairs","services","settings_index","setup_page","zone_flow"):
        try:
            mod = importlib.import_module("custom_components.heatpump_optimizer." + m)
            importlib.reload(mod)
        except Exception as e: dead.append((m, type(e).__name__))
    t = [p.name for p in pathlib.Path("tests").glob("*.py") if re.search(r"config_flow|services|setup_page", p.read_text())]
    print("RESULT importers that fail at import with schema_lib.vol=None: %d of 7 %s; test scripts naming one of config_flow/services/setup_page: %d" % (len(dead), dead, len(t)))
if mode == "calls":
    for p in sorted(PK.rglob("*.py")):
        t = ast.parse(p.read_text())
        for n in ast.walk(t):
            if isinstance(n, ast.Call):
                f = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
                if f in ("simulate_step", "direct_limits") and any(k.arg == "house" for k in n.keywords): print("  ", p.name, n.lineno, f, "house=")
                if f in ("_integrate_flag_stored", "_median", "_configured"): print("  ", p.name, n.lineno, ast.unparse(n)[:110])
    import golden as G, collections
    Z = [m for k, m in sys.modules.items() if k.endswith("zone_physics")]; assert len(Z) == 1, Z; Z = Z[0]; real = Z._PreparedPlant.direct_limits; C = collections.Counter()
    def spy(self, *a, **k):
        C[sys._getframe(1).f_code.co_name] += 1; return real(self, *a, **k)
    Z._PreparedPlant.direct_limits = spy; names = [n for n in G.SCENARIOS if any(w in n for w in ("valve", "zone", "buffer", "mix"))][:6]
    for n in names: G.capture(n, G.SCENARIOS[n])
    print("RESULT direct_limits calls by caller over", names, dict(C))
if mode == "warm":
    import golden as G, numpy as np, json
    O = [m for k, m in sys.modules.items() if k.endswith("optimizer.optimizer")]; assert len(O) == 1, O; O = O[0].HeatPumpOptimizer  # the module golden itself loaded
    opt, shape = O.optimize, O._anticipatory_weights; got, used = [], [0]
    def o2(self, *a, **k):
        r = opt(self, *a, **k); got.append(float(r.objective_value)); return r
    O.optimize = o2
    def arm(f, n):
        def w(self, *a, **k):
            r = shape(self, *a, **k); used[0] += bool(np.any(r != 1)); return f(r)
        O._anticipatory_weights = w; G.capture(n, G.SCENARIOS[n]); return got[-1]
    for n in list(G.SCENARIOS)[int(sys.argv[2])::int(sys.argv[3])]:
        used[0] = 0
        try: b = arm(lambda r: r, n); u = used[0]; z = arm(np.ones_like, n) if u else b
        except Exception as e: print("SKIP", n, type(e).__name__, e); continue
        print("WARM", n, "shaped", u, "objective", round(b, 5), "without-with", round(z-b, 6), flush=True)
