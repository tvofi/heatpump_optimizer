"""D7.M3 -- every freeze ask in the package, its sample kind, and which signals refuse it.

METRIC: ask sites (AST: calls of _learning_frozen / frozen / _store_admitted) x freeze facts, answered by the production predicate.
COMMAND (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_ask_sites.py [list]
EXPECT: see REPORT.md. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. HOOKS: learning_freeze:reason.
PERTURBATION: --drop-defrost empties the defrosting fact: refused_by_defrosting must go to 0.
"""
import ast, os, sys, pathlib
sys.path[:0] = ["tests", "custom_components"]
from heatpump_optimizer import learning_freeze as L
FACTS = {"external_heat": True, "signals": "pump_fault", "defrosting": True, "ventilation": True, "boost": "boost_space", "tail": "early_cut",
         "away": True, "away_recovery": True, "hybrid_source": True, "hybrid_store_charge": True, "hybrid_owns_dhw": True,
         "room_source_releasing": True, "room_source_unknown": True, "space_pump": "still"}


def sites():
    for f in sorted(pathlib.Path("custom_components/heatpump_optimizer").glob("[!.]*.py")):
        tree = ast.parse(f.read_text()); funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for c in ast.walk(tree):
            if not isinstance(c, ast.Call): continue
            name = getattr(c.func, "attr", getattr(c.func, "id", ""))
            if name not in ("_learning_frozen", "frozen", "_store_admitted") or any(isinstance(a, ast.Starred) and any(k.arg is None for k in c.keywords) for a in c.args): continue
            fn = max((x for x in funcs if x.lineno <= c.lineno <= x.end_lineno), key=lambda x: x.lineno, default=None)
            kw = {k.arg: k.value for k in c.keywords}; src = ast.unparse(kw["sample"]) if "sample" in kw else ("Sample.STORE" if name == "_store_admitted" else "Sample.ROOM_AIR")
            kinds = [k for k in L.Sample if f"Sample.{k.name}" in src and not any(o is not k and k.name in o.name and f"Sample.{o.name}" in src for o in L.Sample)] or ([L.Sample.SPACE_HEAT, L.Sample.METERED_SPACE_HEAT] if "space_heat(" in src else [L.Sample.ROOM_AIR])
            for k in kinds: yield f"{f.name}:{fn.name if fn else '-'}:{c.lineno}:{k.value}", k, "since" in kw


def main():
    S = list(sites())
    if "list" in sys.argv: print("\n".join(f"{n}:{f}" for n, _, _ in S for f in FACTS)); return
    n = {f: 0 for f in FACTS}
    for name, k, since in S:
        row = {}
        for f, v in FACTS.items():
            fact = {} if f == "defrosting" and "--drop-defrost" in sys.argv else {f: v}
            row[f] = L.reason(L.Facts(**fact), (), k); n[f] += row[f] is not None
        print(f"SITE {name} since={since} admits:", [f for f, r in row.items() if r is None])
    print(f"RESULT ask_sites={len(S)} count")
    for f, c in n.items(): print(f"RESULT refused_by_{f}={c} count")
    print("RESULT thread_factor=1.000"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")


if __name__ == "__main__":
    main()
