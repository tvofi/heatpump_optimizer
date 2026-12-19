"""D10 platinum / strict-typing: config-entry parameters typed Any.

Metric: number of function parameters in custom_components/heatpump_optimizer
whose runtime annotation (inspect.signature on the imported production
function) is typing.Any or empty, whose name is `entry` or `config_entry`, and
whose body dereferences a ConfigEntry-only attribute of that parameter
(entry_id, options, data, async_on_unload, runtime_data,
async_create_background_task, minor_version). Count key: the annotation the
production function carries, which an honest fix (annotating with
HeatPumpOptimizerConfigEntry) changes.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D10/entry_any.py
Expected at baseline: RESULT entry_any=<printed> (exact; a count, contention-immune).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR linux container.
Perturbation: annotate debugger.async_setup_debugger's `entry` with
HeatPumpOptimizerConfigEntry -> count drops by 1. Null control: the repo's own
census (tests/doc_claims.py bare_entry_annotations) reads 0 on the same tree.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, importlib, inspect, pathlib, sys, typing

print("thread_factor=1 (pinned)")
sys.path.insert(0, ".")
PKG = pathlib.Path("custom_components/heatpump_optimizer")
NAMES = {"entry", "config_entry"}
CE_ATTRS = {"entry_id", "options", "data", "async_on_unload", "runtime_data",
            "async_create_background_task", "minor_version"}

hits, unconfirmed = [], 0
for path in sorted(PKG.glob("*.py")):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    mod = None
    for cls_or_fn in ast.walk(tree):
        if not isinstance(cls_or_fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        fn = cls_or_fn
        params = [a for a in fn.args.args + fn.args.kwonlyargs if a.arg in NAMES]
        for a in params:
            used = {n.attr for n in ast.walk(fn) if isinstance(n, ast.Attribute)
                    and isinstance(n.value, ast.Name) and n.value.id == a.arg}
            if not used & CE_ATTRS:
                unconfirmed += 1
                continue
            # runtime annotation of the production symbol
            if mod is None:
                mod = importlib.import_module(f"custom_components.heatpump_optimizer.{path.stem}")
            qual = None
            for name, obj in vars(mod).items():
                cands = [obj] + ([v for v in vars(obj).values()] if inspect.isclass(obj) else [])
                for c in cands:
                    c = getattr(c, "__func__", c)
                    if inspect.isfunction(c) and c.__code__.co_firstlineno == fn.lineno \
                            and c.__code__.co_filename.endswith(path.name):
                        qual = c
                        break
                if qual:
                    break
            if qual is None:
                ann_src = ast.unparse(a.annotation) if a.annotation else ""
                ann = "<source>" + ann_src
                is_any = ann_src in ("", "Any", "typing.Any")
            else:
                ann = inspect.signature(qual).parameters[a.arg].annotation
                is_any = ann in (typing.Any, inspect.Parameter.empty, "Any")
            if is_any:
                hits.append(f"{path.name}:{fn.lineno} {fn.name}({a.arg}: {ann!s}) uses {sorted(used & CE_ATTRS)}")
for h in hits:
    print("HIT", h)
print(f"RESULT entry_any={len(hits)}")
print(f"RESULT unconfirmed_entry_params={unconfirmed}")
