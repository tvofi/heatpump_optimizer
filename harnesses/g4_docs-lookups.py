#!/usr/bin/env python3
"""g4_docs-lookups -- D10 gold rules docs-supported-devices, docs-known-limitations,
docs-troubleshooting, docs-use-cases: the section exists, and its executable claims hold.

Metric (per rule):
  section_<rule>=1/0       README.md carries the section (heading regex below)
  claim_mismatch_<rule>    executable claims in that section whose production value differs:
    supported-devices: offset band 3 K = const.DEFAULT_HEAT_CURVE_OFFSET_BAND_K, persistent band
      3 K = DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K, "12 writes a day" =
      DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, heat-curve number kinds {offset, persistent}
    known-limitations: "one number.set_value per five minutes" = freq_control.FREQ_WRITE_MIN_INTERVAL_S/60,
      "three highest ... peaks" = DEFAULT_PEAK_TARIFF_COUNT, default frequency mode Observe =
      DEFAULT_FREQ_CONTROL_MODE, the price entity's raw_today/raw_tomorrow read by
      price_model (driven), discovery keys in manifest.json = 0 ("No discovery"),
      DeviceInfo( construction sites = 1 ("one service device"), five-hour experiment
      window = sysid.ExperimentConfig settle+step+relax hours
    troubleshooting: every distinct strings.json "issues" title (placeholders as N) has a bold
      bullet in README "### Repair notices"; every `field` the section tells the user to set is
      a set_thermal_parameters schema key; every attribute it names is a literal in the code
    use-cases: section located (no executable claim)
Count key: the production constant / strings.json title / schema key, read at run time.
Command: cd <export root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g4_docs-lookups.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: every section_*=1, every claim_mismatch_*=0.
Machine: shared linux sandbox; counts only.
Perturbation: --perturb sets freq_control.FREQ_WRITE_MIN_INTERVAL_S=600 and drops the
"Valve target above comfort" README bullet in memory -> claim_mismatch_known-limitations +1,
claim_mismatch_troubleshooting +1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import glob as _glob
import json
import re
import sys
import time

PERTURB = "--perturb" in sys.argv
sys.path.insert(0, ".")
PKG = "custom_components/heatpump_optimizer"
from custom_components.heatpump_optimizer import const as C, freq_control, price_model, sysid  # noqa: E402
from custom_components.heatpump_optimizer import services as svc_mod  # noqa: E402

if PERTURB:
    freq_control.FREQ_WRITE_MIN_INTERVAL_S = 600.0
readme = open("README.md").read()
if PERTURB:
    readme = re.sub(r"^- \*\*Valve target above comfort\*\*.*\n", "", readme, flags=re.M)


def section(title_re):
    m = re.search(r"^(#{2,3}) " + title_re + r".*$", readme, re.M)
    if not m:
        return None
    lvl = len(m.group(1))
    rest = readme[m.end():]
    end = re.search(r"^#{2,%d} " % lvl, rest, re.M)
    return rest[: end.start()] if end else rest


heads = {"docs-supported-devices": r"Supported heat pumps and controls", "docs-known-limitations": r"Known limitations",
         "docs-troubleshooting": r"Troubleshooting", "docs-use-cases": r"What it does"}
secs = {k: section(v) for k, v in heads.items()}
mism = {k: [] for k in heads}


def claim(rule, ok, what):
    if not ok:
        mism[rule].append(what)


# supported devices
sd = re.sub(r"\s+", " ", secs["docs-supported-devices"] or "")
claim("docs-supported-devices", "bounded to ±3 K by default" in sd and C.DEFAULT_HEAT_CURVE_OFFSET_BAND_K == 3.0,
      f"offset band doc ±3 K vs {C.DEFAULT_HEAT_CURVE_OFFSET_BAND_K}")
claim("docs-supported-devices", "within ±3 K" in sd and C.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K == 3.0,
      f"persistent band doc ±3 K vs {C.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K}")
claim("docs-supported-devices", "at most 12 writes a day" in sd and C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY == 12,
      f"writes/day doc 12 vs {C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY}")
kinds = {v for k, v in vars(C).items() if k.startswith("HEAT_CURVE_KIND_")}
claim("docs-supported-devices", kinds == {"offset", "persistent"}, f"heat-curve number kinds {sorted(kinds)}")

# known limitations
kl = re.sub(r"\s+", " ", secs["docs-known-limitations"] or "")
claim("docs-known-limitations", "one `number.set_value` per five minutes" in kl and freq_control.FREQ_WRITE_MIN_INTERVAL_S == 300.0,
      f"freq write spacing doc 5 min vs {freq_control.FREQ_WRITE_MIN_INTERVAL_S / 60:g} min")
claim("docs-known-limitations", "three highest" in kl and C.DEFAULT_PEAK_TARIFF_COUNT == 3,
      f"peaks averaged doc 3 vs {C.DEFAULT_PEAK_TARIFF_COUNT}")
claim("docs-known-limitations", C.DEFAULT_FREQ_CONTROL_MODE == C.FREQ_MODE_OBSERVE, "default freq mode not Observe")
src_pm = open(f"{PKG}/price_model.py").read()
claim("docs-known-limitations", "raw_today" in src_pm and "raw_tomorrow" in src_pm, "price entity keys not read")
manifest = json.load(open(f"{PKG}/manifest.json"))
disc = [k for k in ("zeroconf", "ssdp", "dhcp", "bluetooth", "usb", "mqtt", "homekit") if k in manifest]
claim("docs-known-limitations", not disc, f"discovery keys {disc}")
dev_sites = sum(1 for f in _glob.glob(f"{PKG}/*.py") for n in ast.walk(ast.parse(open(f).read()))
                if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "DeviceInfo")
claim("docs-known-limitations", dev_sites == 1, f"DeviceInfo sites {dev_sites}")
exp_cfg = next(v for k, v in vars(sysid).items() if isinstance(v, type) and hasattr(v, "settle_hours")
               and hasattr(v, "step_hours") and hasattr(v, "relax_hours"))
win = exp_cfg.settle_hours + exp_cfg.step_hours + exp_cfg.relax_hours
claim("docs-known-limitations", "five-hour window" in kl and win == 5.0, f"experiment window {win} h")
claim("docs-known-limitations", "30 minutes by default" in kl and C.DEFAULT_OPTIMIZATION_INTERVAL == 30,
      f"interval {C.DEFAULT_OPTIMIZATION_INTERVAL}")

# troubleshooting
ts = secs["docs-troubleshooting"] or ""
issues = json.load(open(f"{PKG}/strings.json")).get("issues", {})
titles = {re.sub(r"\{\w+\}", "N", v["title"]) for v in issues.values() if "title" in v}
bullets = set(re.findall(r"^- \*\*(.+?)\*\* —", ts, re.M))
for t in sorted(titles - bullets):
    claim("docs-troubleshooting", False, f"repair title undocumented: {t}")
schema_keys = {str(k) for k in svc_mod.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
tsflat = re.split(r"^### Repair notices", ts, flags=re.M)[0]
fields = set(re.findall(r"`([a-z_]+)`", tsflat))
code_lits = set()
for f in _glob.glob(f"{PKG}/*.py"):
    for n in ast.walk(ast.parse(open(f).read())):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            code_lits.add(n.value)
for fld in sorted(fields):
    if fld in ("set_thermal_parameters",):
        continue
    claim("docs-troubleshooting", fld in schema_keys or fld in code_lits, f"named `{fld}` not in schema or code")

print(f"# baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 perturb={PERTURB}")
print(f"INFO repair_titles={len(titles)} bullets={len(bullets)} ts_names={len(fields)}")
for r, lst in mism.items():
    for x in lst:
        print("MISMATCH", r, x)
for r in heads:
    print(f"RESULT section_{r}={1 if secs[r] else 0}")
for r in heads:
    print(f"RESULT claim_mismatch_{r}={len(mism[r])}")
print(f"RESULT thread_factor={time.process_time() / (time.thread_time() or 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:
    print("RESULT swapins=na")
