"""D14-s3 M3 N-dead-input (static half of dead_inputs.py): option keys no module reads.
Metric: count of EntryConfig fields with no attribute load, string literal or CONF_ constant use outside entry_config/config_flow/const, following the ThermalParameters field each table row fills.
Command: python3 dev/audit/rounds/round13/D14/s3/dead_fields.py [package dir]
Expected: fields=242, unread=1 (buffer_tank_heat_loss, offered on no page), planted=2. Exact.
Hooks: custom_components/heatpump_optimizer/entry_config.py:EntryConfig. Perturbation (planted): away_temperature's readers are renamed in memory -> +1.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; any machine; counts only."""
import ast, pathlib, re, sys
P = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[6] / "custom_components/heatpump_optimizer"
src = {f.name: f.read_text() for f in P.glob("*.py")}
CONST = {m[1]: m[0] for m in re.findall(r'^(CONF_\w+)(?:\s*:\s*[\w\[\]., ]+)?\s*=\s*"([^"]+)"', src["const.py"], re.M)}
cls = next(n for n in ast.parse(src["entry_config.py"]).body if isinstance(n, ast.ClassDef) and n.name == "EntryConfig")
F = [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign) and n.target.id != "raw"]
def uses(edit=lambda n, t: t):
    A, S, N, own = set(), set(), set(), set()
    for f, t in src.items():
        if f in ("const.py", "config_flow.py"): continue
        for n in ast.walk(ast.parse(edit(f, t))):
            if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load): (own if f == "entry_config.py" else A).add(n.attr)
            elif f == "entry_config.py": continue
            elif isinstance(n, ast.Constant) and isinstance(n.value, str): S.add(n.value)
            elif isinstance(n, ast.Name): N.add(n.id)
    return A, S, N, own
#: config key -> ThermalParameters field, off the table rows `"<field>": "<CONF suffix>"`.
tabled = {f: m[0] for m in re.findall(r'"(\w+)": "([A-Z0-9_]+)"', src["thermal_model.py"]) for f in F if CONST.get(f) == "CONF_" + m[1]}
def dead(u):
    A, S, N, own = u; out = []
    for f in F:
        c = CONST.get(f, "")
        if f in A or f in own or c in N or c in A: continue  # c in A: const.CONF_X
        if f in S or f in tabled or (c and c.removeprefix("CONF_").lower() in S):  # a table row: is the parameter it fills read?
            tp = tabled.get(f, f)
            if {f, tp} & A or re.search(rf'"{re.escape(f)}"', "".join(t for n, t in src.items() if n not in ("thermal_model.py", "const.py", "config_flow.py", "entry_config.py"))): continue
        out.append(f)
    return out
d = dead(uses()); print(f"RESULT fields={len(F)} fields"); print(f"RESULT unread={len(d)} fields", d)
print("offered:", [f for f in d if CONST.get(f, "?") in src["config_flow.py"]])
q = dead(uses(lambda n, t: re.sub(r"\baway_temperature\b|\bCONF_AWAY_TEMPERATURE\b", "gone", t)))
print(f"RESULT planted={len(q)} fields", q)
