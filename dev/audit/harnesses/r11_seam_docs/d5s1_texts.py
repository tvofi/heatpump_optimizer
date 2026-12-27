"""R11-SEAM-docs carry 4 companion: the four D5-s1 findings' sentences against the code facts they state.

The round's harnesses (dev/audit/rounds/round11/D5/s1/) encode each document's rule by hand or read the code alone,
so they read flat across a text fix; this reads the sentences in the checkout it runs in. Per finding, the stale
sentences still present, each counted only while the code fact that makes it stale holds (the fact is printed):

  two_tank   the two-tank rule stated as the top probe or without two zones, while the model runs two tanks on a
             throttling valve, two zones and EITHER wood probe (ThermalParameters.two_tank_modelled)

  paths      README's "three paths" counts (D5-s1-02) beside the Supported table's rows

  pages      option pages named by a label no options menu shows (D5-s1-03), over README.md and docs/*.md

  fee        "flagged, not refused" for a rules text grid_fee.spec_problem refuses on save (D5-s1-04)

    python3 -I dev/audit/harnesses/r11_seam_docs/d5s1_texts.py     (from a checkout root)
"""
import json
import re
import sys
from pathlib import Path

sys.path[:0] = ["tests/hastub", "custom_components"]
from heatpump_optimizer import const, grid_fee, thermal_model  # noqa: E402

docs = {p: Path(p).read_text(encoding="utf-8") for p in ["README.md"] + sorted(str(x) for x in Path("docs").glob("*.md"))}
flat = {p: " ".join(t.split()) for p, t in docs.items()}


def two_tank(valve, zones, top, bottom):
    cfg = {const.CONF_MIXING_VALVE_MODE: valve, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON if zones else const.TWO_ZONE_MODE_OFF,
           const.CONF_WOOD_FURNACE_ENABLED: True}
    if top:
        cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.top"
    if bottom:
        cfg[const.CONF_WOOD_TANK_BOTTOM_ENTITY] = "sensor.bottom"
    return thermal_model.ThermalParameters.from_config(cfg).two_tank_modelled


throttling = "manual"  # a throttling mode (mixing_valve.is_throttling), as the round harness drives it
bottom_alone = two_tank(throttling, True, False, True)
needs_zones = not two_tank(throttling, False, True, True)
print(f"RESULT fact_bottom_probe_alone_two_tank={int(bottom_alone)} fact_two_tank_needs_two_zones={int(needs_zones)}")
stale_two_tank = [
    ("docs/setup.md", "together with a throttling mixing valve, the two probes below it switch the two-tank physics on", needs_zones),
    ("docs/configuration.md", "a throttling valve, two zones **and** a wood tank top sensor →", bottom_alone),
    ("docs/configuration.md", "**The switch for the two-tank model.**", bottom_alone),
    ("docs/how-it-works.md", "With the wood-tank top probe configured on such a system", bottom_alone),
]
n = sum(1 for doc, s, fact in stale_two_tank if fact and s in flat[doc])
print(f"RESULT two_tank_stale={n} of {len(stale_two_tank)} sentences")

sup = docs["README.md"].split("## Supported heat pumps and controls", 1)[1].split("\n## ", 1)[0]
rows = sum(1 for line in sup.splitlines() if line.startswith("| **"))
counts = re.findall(r"three control paths|other two are in|over three paths|all three paths|only one of the three", flat["README.md"])
print(f"RESULT paths_table_rows={rows} paths_three_counts={len(counts)}")

steps = json.load(open("custom_components/heatpump_optimizer/translations/en.json", encoding="utf-8"))["options"]["step"]
labels = {(v.get("title") or "").lower() for v in steps.values()}
informal = re.compile(r"\b(?:the|on) (Grid costs|heating-system|metering|wood|building|sensors|expert|learning) page")
named = [(p, m.group(1)) for p, t in flat.items() for m in informal.finditer(t) if m.group(1).lower() not in labels]
print(f"RESULT pages_unknown_names={len(named)} {sorted(set(named))}")

refuses = grid_fee.spec_problem("Nov-Mar Mon-Fri 06:00-22:00 = 25") is not None
says_flagged = "flagged, not refused: it is almost always öre typed into a field" in flat["docs/how-it-works.md"]
print(f"RESULT fact_rules_above_bound_refused={int(refuses)} fee_stale={int(refuses and says_flagged)}")
