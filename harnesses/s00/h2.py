import json, re, sys
sys.path[:0] = ["tests/hastub", "."]
from custom_components.heatpump_optimizer import device_prefill as dp, modbus_prefill as mp
s = json.load(open("custom_components/heatpump_optimizer/strings.json"))
t = s["config"]["step"]["device_prefill"]["data_description"]["dhw_setpoint"]
claimed = 0.1 if "times 0.1" in t else None
scales = {"gchv": mp.candidates("hp")["r404"].scale}
scales.update({f"tuya:{k[1]}": v[1] for k, v in dp._TUYA_HEAT_PUMP.items() if v[0] == "r404"})
bad = [] if claimed is None else [k for k, v in scales.items() if abs(v - claimed) > 1e-9]
print("CLAIMED_SCALE=%s SOURCES=%s" % (claimed, scales))
print("MISMATCH=%d" % len(bad))
