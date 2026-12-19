#!/usr/bin/env python3
"""A04 / D5 C1: sysid.py comments that the code they sit on contradicts, executed.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key of the count: one per comment claim whose text is present in sysid.py AND whose
production behaviour, driven here, contradicts it.

Arm (a): SystemIdentification.arm's docstring says the identifiability gate "refuses to arm on a
plant whose slab mode is too slow for the excitation window". Drive: a plant whose slab-room fast
mode is far too slow (sysid.slab_mode_one_state_identifiability refuses it), armed with a
declared plant. Contradiction when arm() returns True.
Arm (c): SysIdConfig's comment says "0.02 °C/h is 0.08 °C over the whole window". Drive: the
phases _usable_samples feeds the fit, times the default config's phase lengths, times the
default drift prior. Contradiction when that product differs from 0.08 °C.
Null control: the sibling claim in the same comment, "a tenth of the comfort allowance"
(0.1 * DEFAULT_MAX_EXCURSION_C == 0.08), is evaluated and reads true.
"""
import argparse, os, sys
from datetime import datetime, timedelta, timezone

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, "tests", "hastub"))
os.environ.setdefault("OMP_NUM_THREADS", "1")

from custom_components.heatpump_optimizer import sysid  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

src = open(os.path.join(root, "custom_components/heatpump_optimizer/sysid.py"), encoding="utf-8").read()
import re
flat = " ".join(re.sub(r"^\s*#:?", "", src, flags=re.M).split())

# (a)
claim_a = "refuses to arm on a plant whose slab mode is too slow for the excitation window" in flat
plant = ThermalParameters(room_thermal_mass=2.0, slab_thermal_mass=40.0, slab_heat_transfer=0.05,
                          two_zone_enabled=False)
cfg = sysid.SysIdConfig()
one_state_ok, why = sysid.slab_mode_one_state_identifiability(
    float(plant.room_thermal_mass), float(plant.slab_thermal_mass), float(plant.slab_heat_transfer), cfg)
tau = sysid.slab_mode_tau_fast(plant.room_thermal_mass, plant.slab_thermal_mass, plant.slab_heat_transfer)
ident = sysid.SystemIdentification()
armed = ident.arm(datetime(2026, 12, 1, 22, tzinfo=timezone.utc), plant=plant, learner_samples=0)
contra_a = int(claim_a and (not one_state_ok) and armed)
print(f"# (a) tau_fast={tau:.1f} h slow_by_one_state_predicate={not one_state_ok} armed={armed} claim_present={claim_a}")
print(f"RESULT slow_slab_plant_armed={int(armed)}")

# (c)
claim_c = "0.02 °C/h is 0.08 °C over the whole window" in flat
t0 = datetime(2026, 12, 1, 23, tzinfo=timezone.utc)
probe = sysid.SystemIdentification()
probe.samples = [sysid.SysIdSample(t0 + timedelta(minutes=30 * i), 21.0, 0.0, 0.0, ph)
                 for i, ph in enumerate((sysid.PHASE_SETTLING, sysid.PHASE_STEP, sysid.PHASE_RELAX))]
fitted = {s.phase for s in probe._usable_samples()}
hours = {sysid.PHASE_SETTLING: cfg.settle_hours, sysid.PHASE_STEP: cfg.step_hours, sysid.PHASE_RELAX: cfg.relax_hours}
window_h = sum(hours[p] for p in fitted)
drift_c = cfg.sensor_drift_prior_c_per_h * window_h
contra_c = int(claim_c and abs(drift_c - 0.08) > 1e-9)
print(f"# (c) fitted phases={sorted(fitted)} window={window_h:g} h drift_over_window={drift_c:.3f} C claim_present={claim_c}")
print(f"RESULT drift_over_window_mC={round(drift_c * 1000)}")

# null control: the sibling claim of (c)
tenth = 0.1 * sysid.DEFAULT_MAX_EXCURSION_C
print(f"RESULT null_tenth_of_allowance_mC={round(tenth * 1000)}")

print(f"RESULT contradictions={contra_a + contra_c}")
