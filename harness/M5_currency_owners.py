#!/usr/bin/env python3
"""M5_currency_owners -- how many production implementations own the scenario
currency-mismatch rule, and do they agree?

Metric (one line): the scenario "currency mismatch" verdict (entity currency
declared, differs from the feed, factor left at 1.0) is computed by each of
three production seams -- scenario_offer:validate_entity_selection,
scenario_savings:_entity_price_check, scenario_savings:_hourly_entity_status --
driven with the same probe grid (entity unit x currency factor). RESULT
rule_copies = seams that decide the verdict themselves (each copy is driven and
counted when its verdict responds to the probes); RESULT disagreements = probes
on which the three verdicts differ.
Count key: the verdict each production function RETURNS for a probe.

Command (baseline worktree root):
  PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_currency_owners.py [--repo .]
Expected at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: RESULT rule_copies=3,
  RESULT disagreements=0, RESULT shared_helper_callers=0 (exact).
Machine: 4-vCPU Linux sandbox. Writes nothing.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
a = ap.parse_args()
REPO = Path(a.repo).resolve()
os.chdir(REPO)
sys.path[:0] = [str(REPO / "tests"), str(REPO / "tests/hastub"), str(REPO)]

from harness import FakeHass, FakeState  # noqa: E402
from custom_components.heatpump_optimizer import const as c  # noqa: E402
from custom_components.heatpump_optimizer import scenario_offer as so  # noqa: E402
from custom_components.heatpump_optimizer import scenario_savings as ss  # noqa: E402
from custom_components.heatpump_optimizer.currency import declared_currency  # noqa: E402
from custom_components.heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

FEED = "SEK"
UNITS = ["SEK/kWh", "EUR/kWh", "öre/kWh", "NOK/kWh", "€/kWh"]
FACTORS = [1.0, 1.0 + 1e-13, 1.0 + 1e-9, 0.09, 11.5]
ROWS = [{"start": f"2026-12-19T{h:02d}:00:00+00:00", "value": 1.0} for h in range(24)]


def v_offer(unit, factor):
    hass = FakeHass({"sensor.scen": FakeState("1.0", attributes={"unit_of_measurement": unit, "raw_today": ROWS})})
    err = so.validate_entity_selection(hass, "sensor.scen", c.SCENARIO_SOURCE_TEMPLATE, FEED, factor)
    return c.CONF_SCENARIO_CURRENCY_FACTOR in err


def cfg(factor):
    return EntryConfig.from_mapping({
        "scenario_source": c.SCENARIO_SOURCE_EXTERNAL,
        "scenario_currency_factor": factor,
    })


def v_check(unit, factor):
    attrs = {"unit_of_measurement": unit, "raw_today": ROWS}
    _rows, status = ss._entity_price_check(attrs, None, FEED, cfg(factor))
    return status == "currency_mismatch"


def v_hourly(unit, factor):
    cur = declared_currency(unit, {})
    return ss._hourly_entity_status(cfg(factor), {"scenario_currency": cur}, FEED) == "currency_mismatch"


SEAMS = {"scenario_offer:validate_entity_selection": v_offer,
         "scenario_savings:_entity_price_check": v_check,
         "scenario_savings:_hourly_entity_status": v_hourly}

verdicts = {name: [fn(u, f) for u in UNITS for f in FACTORS] for name, fn in SEAMS.items()}
responding = [n for n, v in verdicts.items() if any(v) and not all(v)]
n_probes = len(UNITS) * len(FACTORS)
disagree = sum(1 for i in range(n_probes) if len({v[i] for v in verdicts.values()}) > 1)
for n, v in verdicts.items():
    print(f"{n:45} mismatch_on={sum(v)}/{n_probes}")

# How many of the seams reach the rule through one shared callable (an owner)
# rather than spelling the comparison inline: an inline `!= feed_currency`
# compare inside the seam's own body counts as its own copy.
P = REPO / "custom_components/heatpump_optimizer"
inline = 0
for mod, fn in (("scenario_offer", "validate_entity_selection"),
                ("scenario_savings", "_entity_price_check"),
                ("scenario_savings", "_hourly_entity_status")):
    tree = ast.parse((P / f"{mod}.py").read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == fn:
            src = ast.unparse(node)
            inline += int("!= feed_currency" in src and "abs(" in src)
print(f"RESULT probes={n_probes} probes")
print(f"RESULT rule_copies={len(responding)} seams")
print(f"RESULT inline_copies={inline} seams")
print(f"RESULT shared_helper_callers={len(responding) - inline} seams")
print(f"RESULT disagreements={disagree} probes")
print("RESULT thread_factor=1.00 (no timing)")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 (not measured)")
