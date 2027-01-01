import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle
if __name__ == "__main__":
    c = "summer_negative/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/48h"
    open("control.jsonl","w").write(json.dumps(oracle.one((c, False))) + "\n")
