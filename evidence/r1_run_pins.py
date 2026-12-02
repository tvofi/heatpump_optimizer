import sys; sys.argv=["guard_pins"]
sys.path.insert(0, "tests")
import importlib.util
spec = importlib.util.spec_from_file_location("gp", "tests/guard_pins.py"); gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
try:
    out = gp._sysid_noise_pins()
except Exception as e:
    print("EXC", type(e).__name__, e); sys.exit(2)
bad = [k for k, v in out.items() if not v]
print("FAILED %d of %d: %s" % (len(bad), len(out), bad))
sys.exit(1 if bad else 0)
