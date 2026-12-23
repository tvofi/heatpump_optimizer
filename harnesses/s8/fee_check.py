"""D6 verifier, finding D6-s8-03: fee rules typed one per line through the options page save.

Metric: ordered two-line texts, built from lines the grid_fees options page accepts alone, that the
same page refuses (error on submit). Arms: newline; newline after a trailing semicolon; the
'; ' separator on one line. Run from a tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <this file>
"""
import asyncio, itertools, logging, sys

logging.disable(logging.CRITICAL)
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf, const as c, grid_fee

LINES = ["00:00-06:00 = 0.05", "17:00-20:00 = 0.80", "Jan 07:00-09:00 = 0.6", "Sat-Sun = 0.2",
         "Dec-Feb = 0,15", "Mon-Fri 06:00-18:00 = 0.45", "= 0.05", "06-22 = 0.3"]


def submit(text):
    flow = cf.HeatPumpOptimizerOptionsFlow(FakeEntry(data={"tibber_token": "t"}))
    flow.hass = FakeHass()
    res = asyncio.run(flow.async_step_grid_fees({c.CONF_GRID_FEE_RULES: text}))
    return (res.get("errors") or {})


alone = [line for line in LINES if not submit(line)]
pairs = list(itertools.permutations(alone, 2))
for name, join in (("newline", "\n"), ("semicolon+newline", ";\n"), ("semicolon_one_line", "; ")):
    bad = [(a, b) for a, b in pairs if submit(a + join + b)]
    digit = sum(b[0].isdigit() for _, b in bad)
    print(f"RESULT {name}: refused={len(bad)} of {len(pairs)}; of them second line starts with a digit={digit}")
    if name == "newline" and bad:
        print("example", repr(bad[0]), submit(bad[0][0] + "\n" + bad[0][1]))
print(f"RESULT accepted_alone={len(alone)} of {len(LINES)}; pairs_with_digit_start={sum(b[0].isdigit() for _, b in pairs)}")
