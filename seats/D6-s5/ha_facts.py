#!/usr/bin/env python3
"""metric: Home Assistant / frontend facts the documents state, read from the published wheels (1 = holds)
command: python3 dev/audit/rounds/round13/D6/s5/ha_facts.py --ha <homeassistant wheel> --fe <home_assistant_frontend wheel>
expected: RESULT lines as committed in HA_FACTS.txt, exact
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; wheels homeassistant 2026.12.4, home_assistant_frontend 20261230.1 from PyPI"""
import argparse, re, zipfile
ap = argparse.ArgumentParser(); ap.add_argument("--ha", required=True); ap.add_argument("--fe", required=True); a = ap.parse_args()
z = zipfile.ZipFile(a.ha); rd = lambda n: z.read(n).decode()
er = rd("homeassistant/helpers/entity_registry.py"); core = rd("homeassistant/core.py"); re_ = rd("homeassistant/helpers/restore_state.py")
def near(t, pat, n=6):
    for m in list(re.finditer(pat, t))[:4]:
        i = t[:m.start()].count("\n"); print("   ", "\n    ".join(t.split("\n")[max(0, i - n):i + n])); print("    --")
one = lambda s: " ".join(s.split())
print(f"RESULT entity_id_suffix_2={int('tries = 1' in er and 'tries += 1' in er and '_{tries}' in er)} bool")
print(f"RESULT new_state_stamps_now={int('self.last_reported = last_reported or dt_util.utcnow()' in core and 'self.last_updated = last_updated or self.last_reported' in core)} bool")
met = rd("homeassistant/components/met/coordinator.py") + rd("homeassistant/components/met/weather.py")
print(f"RESULT met_hourly={int('self.hourly_forecast = self._weather_data.get_forecast(' in met and 'WeatherEntityFeature.FORECAST_HOURLY' in met)} bool")
f = zipfile.ZipFile(a.fe); cfg = set()
for n in f.namelist():
    if n.endswith(".js") and "frontend_latest" in n:
        t = f.read(n).decode("utf8", "ignore")
        cfg |= set(re.findall(r"renderShowFormStepField(?:Label|Helper)\(.{0,620}", t))
cfg = {c for c in cfg if re.search(r"\.config\.step\.", c)}
lab = [c for c in cfg if c.startswith("renderShowFormStepFieldLabel")]; hlp = [c for c in cfg if c.startswith("renderShowFormStepFieldHelper")]
for c in lab[:1] + hlp[:1]: print("   ", one(c)[:520])
print(f"RESULT config_flow_label_paths={len(lab)} builds")
# one lookup under sections.<s>.data.<field>, then the raw field name: no second localize() at step level
ok = [c for c in lab if re.search(r"`sections\.\$\{[^}]+\}\.`:\"\";return \w+\([^;]*?data\.\$\{\w+\.name\}`,[^)]*\)\|\|\w+\.name\}", c)]
print(f"RESULT label_without_step_fallback={int(bool(lab) and len(ok) == len(lab))} bool")
