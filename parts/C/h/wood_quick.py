"""D6-s1 harness: docs/setup.md Quick setup 'Wood furnace' row ("The optimizer
factors its heat in and stands the pump down while the fire is lit") vs what
a quick-setup "yes" configures.
Run from a worktree root: PYTHONPATH=tests/hastub python3 <this>
Builds an entry from quick_setup.derive({wood_furnace: True}) and reads the
coordinator's own external-heat detector gate
(HeatPumpOptimizerCoordinator._external_heat_config().enabled), the gate the
fire stand-down runs behind. Key: that production flag.
"""
import os, re, sys
root = os.getcwd()
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, os.path.join(root, "custom_components"))
from harness import FakeEntry, FakeHass
from heatpump_optimizer import quick_setup
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
doc = " ".join(open(os.path.join(root, "docs/setup.md")).read().split())
row = re.search(r"\| Wood furnace \| off \|([^|]*)\|", doc).group(1)
claims_standdown = "stands the pump down while the fire is lit" in row and "once" not in row and "only" not in row
def detector(answers):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", **quick_setup.derive(answers)}
    return Coord(FakeHass(), FakeEntry(data=cfg, entry_id="wq%d" % len(answers)))._external_heat_config().enabled
yes = detector({quick_setup.FIELD_WOOD_FURNACE: True})
# null control: the doc's Buffer-tank row says it is a store only with a throttling valve,
# and derive({buffer_tank: True}) writes 500 L, which the model reads as a store-sized volume
buf = quick_setup.derive({quick_setup.FIELD_BUFFER_TANK: True}).get("buffer_tank_volume")
print(f"quick_wood_yes detector_enabled={yes} doc_row_unconditional_standdown={claims_standdown}")
print(f"NULL buffer_yes_volume={buf} doc_says_500={'500 litres' in doc} mismatch={int(not (buf == 500.0 and '500 litres' in doc))}")
print(f"RESULT wood_row_mismatch={int(claims_standdown and not yes)}")
