"""census.py <base tree> <head tree> <git repo>: every def, class, module constant and conditional that part A5's
product files hold at the head and did not hold at the base. A syntax tree per file and side.
 kinds: def class const (module level Assign/AnnAssign) cond (if/elif, ternary, while, comprehension if, assert, match case, except,
 and any and/or outside such a test)
 An item is ADDED when its key is not in the base file (def/class: qualified name, const: name, cond: the normalised test's
 text as a multiset over the whole component, so a moved condition is not counted); WIDENED: a const with a new value, or
 a def present on both sides holding an added cond (listed through that cond)."""
import ast, collections, pathlib, subprocess, sys
base, head = map(pathlib.Path, sys.argv[1:3]); C = "custom_components/heatpump_optimizer"
OTHER = set("""optimizer dhw_planner duty_legs price_model tariff grid_fee fd_gradient published_plan plan_breach whatif manual_plan scenario_offer scenario_savings
thermal_model valve_store zone_physics zone_groups zone_learning heat_energy heat_curve topology process_plant wood_fuel away
sysid issued_forecasts fabric_learning quiet_windows ledger dhw_charges dhw_draws draw_range accuracy pv
coordinator pump_arbiter off_restore freq_control duty_switch entry_tasks worker_pipe store solve_gate inputs""".split())
def items(p):
    if not p.exists(): return [], ""
    src = p.read_text(); out = []
    def cond(n, q, t): out.append(("cond", q, n.lineno, " ".join(t.split())))
    def walk(n, q, top, intest=False):
        for c in ast.iter_child_nodes(n):
            q2 = q
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q2 = f"{q}.{c.name}" if q else c.name
                out.append(("class" if isinstance(c, ast.ClassDef) else "def", q2, c.lineno, f"{c.end_lineno-c.lineno+1} lines"))
            elif top and isinstance(c, (ast.Assign, ast.AnnAssign)):
                for t in (c.targets if isinstance(c, ast.Assign) else [c.target]):
                    out.append(("const", ast.unparse(t), c.lineno, ast.unparse(c.value) if c.value else ""))
            if isinstance(c, (ast.If, ast.IfExp, ast.While, ast.Assert)): cond(c, q2, ast.unparse(c.test))
            elif isinstance(c, ast.match_case): cond(c.pattern, q2, "case " + ast.unparse(c.pattern))
            elif isinstance(c, ast.ExceptHandler): cond(c, q2, "except " + (ast.unparse(c.type) if c.type else ""))
            elif isinstance(c, ast.BoolOp) and not intest: cond(c, q2, "bool " + ast.unparse(c))
            elif isinstance(c, ast.comprehension):
                for i in c.ifs: cond(i, q2, "comp-if " + ast.unparse(i))
            walk(c, q2, top and isinstance(c, (ast.If, ast.Try)), intest or isinstance(c, ast.BoolOp) or c is getattr(n, "test", None) or (isinstance(n, ast.comprehension) and c in n.ifs))
    walk(ast.parse(src), "", True); return out, src
files = sorted({p.name for t in (base, head) for p in (t / C).glob("*.py")})
B = {f: items(base / C / f)[0] for f in files}; H = {f: items(head / C / f)[0] for f in files}
pool = collections.Counter(x[3] for f in files for x in B[f] if x[0] == "cond")
pool.subtract(collections.Counter(x[3] for f in files for x in H[f] if x[0] == "cond"))   # negative: net added over the component
moved = {x[1].split(".")[-1] for f in files for x in B[f] if x[0] in ("def", "class")}
cb = {x[1]: x[3] for f in files for x in B[f] if x[0] == "const"}
n = 0
print("id\tkind\tstate\tfile\tline\tsymbol\ttext")
for f in files:
    if f[:-3] in OTHER: continue
    names = {(k, q) for k, q, _, _ in B[f]}; here = collections.Counter(x[3] for x in B[f] if x[0] == "cond"); 
    for k, q, l, t in H[f]:
        if k in ("def", "class"):
            if (k, q) in names: continue
            st = "moved" if q.split(".")[-1] in moved else "added"
        elif k == "const":
            if (k, q) in names:
                if dict((x[1], x[3]) for x in B[f] if x[0] == "const")[q] == t: continue
                st = "widened"
            else: st = "moved" if cb.get(q) == t else "added"
        else:
            if here[t] > 0: here[t] -= 1; continue
            if pool[t] < 0: pool[t] += 1; st = "added"
            else: st = "moved"
        n += 1; print(f"P{n:04d}\t{k}\t{st}\t{f}\t{l}\t{q}\t{t[:400]}")
