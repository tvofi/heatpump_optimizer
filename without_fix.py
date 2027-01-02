"""R13-NUMBER-DOOR: the group's own pins run over another tree's production code.

    python3 without_fix.py PACKAGE_TREE TESTS_TREE

Names the other tree's const.py lacks (the new readers) are lent to it, so a row fails for what the old
code answers and not for a name it never had. Prints each row's verdict.
"""
import contextlib
import importlib.util
import io
import sys

package, tests = sys.argv[1], sys.argv[2]
sys.path[:0] = [f"{tests}/tests/hastub", f"{tests}/tests", f"{package}/custom_components"]
import heatpump_optimizer  # noqa: E402

assert heatpump_optimizer.__file__.startswith(package), heatpump_optimizer.__file__
from heatpump_optimizer import const  # noqa: E402

spec = importlib.util.spec_from_file_location("heatpump_optimizer.const_lent", f"{tests}/custom_components/heatpump_optimizer/const.py")
lent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lent)
missing = [n for n in ("finite_float", "typed_number", "typed_int", "finite_floats", "stored_count") if not hasattr(const, n)]
for name in missing:
    setattr(const, name, getattr(lent, name))
import guard_pins  # noqa: E402

assert heatpump_optimizer.__file__.startswith(package)
print("lent to const.py:", missing)
for group in ("_r13_number_places_pins", "_r13_number_bounds_pins"):
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            got = getattr(guard_pins, group)()
    except Exception as err:  # noqa: BLE001
        print(group, "could not be built:", type(err).__name__, err)
        continue
    bad = [n for n, ok in got.items() if not ok]
    print(f"{group}: {len(got)} rows, {len(bad)} fail")
    for line in said.getvalue().splitlines():
        print("   ", line[:230])
