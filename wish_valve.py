"""A wish in a house whose mixing valve has a room temperature set (21 C): a valve this integration writes, with the
written target following the wish and, ablated, standing at 21; the same valve set by hand; and the written one without a
tank that stores. Columns as in wish_plans.py, the cost last.
Run: PYTHONPATH=tests:tests/hastub python3 wish_valve.py
"""
import sys
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("wish_plans", Path(__file__).with_name("wish_plans.py"))
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
G, C = W.G, W.C
own = C._asked_valve_targets
base = G.SCENARIOS["valve_storage_smart_write"]


def house(**config):
    return {**base, "config_overrides": {**base["config_overrides"], **config}}


G.SCENARIOS["written_21"] = house(mixing_valve_target=21.0)
G.SCENARIOS["by_hand_21"] = house(mixing_valve_target=21.0, mixing_valve_mode="manual")
G.SCENARIOS["written_21_no_store"] = house(mixing_valve_target=21.0, buffer_tank_volume=0.0)
if __name__ == "__main__":
    for name in ("written_21", "by_hand_21", "written_21_no_store"):
        plain = W.solve(name, None)
        for arm in ("up_tonight", "up_stays"):
            for what, rule in (("follows", own), ("stands", lambda self, *series: None)):
                if what == "stands" and name != "written_21":
                    continue
                C._asked_valve_targets = rule
                b = W.solve(name, arm)
                if "air" not in b:
                    print(name, arm, what, b.get("err"), flush=True)
                    continue
                print(what, end="\t")
                W.row(name, arm, b, plain)
