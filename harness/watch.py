"""through.py with every in-place edit of a ThermalParameters after its construction recorded by the product line that makes it."""
import sys, collections, atexit, os
sys.path.insert(0, os.path.abspath("tests/hastub")); sys.path.insert(0, os.path.abspath("custom_components")); sys.path.insert(0, os.path.abspath("tests"))
import heatpump_optimizer.thermal_model as tm
seen = collections.Counter(); P = tm.ThermalParameters
def sa(self, k, v, _s=object.__setattr__):
    f = sys._getframe(1)
    if f.f_code.co_name not in ("__init__", "__post_init__", "__replace__"):
        fn = f.f_code.co_filename
        if "custom_components" in fn: seen[f"{os.path.basename(fn)}:{f.f_lineno} {f.f_code.co_name} {k}"] += 1
    _s(self, k, v)
P.__setattr__ = sa
def done():
    print("PRODUCT IN-PLACE EDITS"); [print("  EDIT", n, k) for k, n in seen.most_common()]
atexit.register(done)
sys.argv = ["through.py", "tests/features_model.py"]
exec(compile(open(os.path.join(os.path.dirname(__file__), "through.py")).read(), "through.py", "exec"))
