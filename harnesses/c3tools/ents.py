# Enumerate entities via tests/entities.py:collect without running its tests.
import sys, os
src = open("tests/entities.py").read().splitlines(keepends=True)
head = "".join(src[:540])
# cut out the platform-registration section (lines 147..265) which runs checks: harmless; keep
ns = {"__file__": os.path.abspath("tests/entities.py"), "__name__": "ents"}
sys.path.insert(0, "tests")
exec(compile(head, "tests/entities.py", "exec"), ns)
from heatpump_optimizer import climate, switch, datetime as dtm
mods = [ns["sensor"], ns["binary_sensor"], ns["button"], climate, switch, dtm]
for m in mods:
    try:
        for e in ns["collect"](m):
            print(e.entity_id, "enabled_default=%s" % ns["registry_default"](e), getattr(e, "_attr_native_unit_of_measurement", None), sep="\t")
    except Exception as ex:
        print("ERR", m.__name__, ex, file=sys.stderr)
