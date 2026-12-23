"""D6-s7-07, the lead's check. Metric: conditions deciding the accuracy_drift notice (enclosing ifs, earlier returning ifs, and the
values assigned to the names they test) that read a Cusum. Expected 0. Run from a tree root: python3 v_cusum.py. Exact."""
import ast, pathlib
t=pathlib.Path("custom_components/heatpump_optimizer/coordinator.py").read_text(); src=lambda n: ast.get_source_segment(t,n) or ""
f=next(n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.AsyncFunctionDef) and n.name=="_async_watch_learning_drift")
tests=[n.test for n in ast.walk(f) if isinstance(n,ast.If) and ('"accuracy_drift"' in src(n) or any(isinstance(b,ast.Return) for b in n.body))]
names={m.id for x in tests for m in ast.walk(x) if isinstance(m,ast.Name)}
vals=[n.value for n in ast.walk(f) if isinstance(n,ast.Assign) and any(isinstance(a,ast.Name) and a.id in names for a in n.targets)]
dec=[src(x) for x in tests+vals]; print([" ".join(d.split())[:90] for d in dec])
print("RESULT deciding_expressions=%d reading_a_cusum=%d reading_observe_bias=%d" % (len(dec), sum("cusum" in d.lower() for d in dec), sum("observe_bias" in d for d in dec)))
