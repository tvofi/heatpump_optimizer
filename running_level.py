"""Trial: does the card call a channel's step running where the program does?   python3 running_level.py <checkout>

The card's own ``SlotModel.runsFrom`` is run in node on one-step plans; the program's ``channel_heating_steps`` reads
the same steps. Each row is a space and a hot-water draw in kW.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
for place in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, str(TREE / place))
import harness  # noqa: E402,F401
from heatpump_optimizer import const, thermal_model  # noqa: E402

card = (TREE / "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js").read_text(encoding="utf-8")
level = re.search(r"^const RUNNING_KW = [\d.]+;", card, re.M).group(0)
body = re.search(r"^  (runsFrom\(.*?^  \}),", card, re.M | re.S).group(1)
LEVELS = (0.0, 0.04, 0.05, 0.06, 0.08, 0.1, 0.12, 1.5)
steps = [(s, d) for s in LEVELS for d in LEVELS]
script = (f"{level}\nconst PLAN_STEP_MS = 900000;\nconst M = {{ {body} }};\n"
          f"const out = {json.dumps(steps)}.map(([s, d]) => M.runsFrom("
          "[{t: '2027-01-01T00:00:00Z', space_power: s, dhw_power: d}], 'space_power').length > 0);\n"
          "console.log(JSON.stringify(out));")
drawn = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
heats = [thermal_model.channel_heating_steps([s], [d])[0] for s, d in steps]
print(level, "program:", thermal_model.CHANNEL_ACTIVE_KW, "a channel,", const.MIN_RUNNING_DRAW_KW, "the pump")
print("heats, not drawn:", [p for p, c, h in zip(steps, drawn, heats) if h and not c])
print("drawn, heats not:", [p for p, c, h in zip(steps, drawn, heats) if c and not h])
