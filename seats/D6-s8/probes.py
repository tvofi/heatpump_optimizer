"""Behaviour probes for claims.py: each drives production and returns (sentence holds, observed value)."""
import json, subprocess, sys
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from unittest import mock
HERE = Path(__file__).resolve().parent
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"


@lru_cache(None)
def sv_labels():
    """Every name a user can see in sv.json: entity, field, page, service and option names."""
    out = {}
    def walk(o, p):
        if isinstance(o, str): out.setdefault(o, []).append("/".join(p))
        elif isinstance(o, dict): [walk(v, p + (k,)) for k, v in o.items()]
    walk(json.loads(Path("custom_components/heatpump_optimizer/translations/sv.json").read_text(encoding="utf-8")), ())
    return out


def modulation():
    from heatpump_optimizer import thermal_model as tm
    sw, sp = {"heat_pump_switch_entity": "switch.hp"}, {"space_setpoint_entity": "number.s"}
    got = {n: not tm.probe_install(c).can_duty_cycle() for n, c in
           {"switch+setpoint": {**sw, **sp}, "switch only": sw, "switch+setpoint+frequency": {**sw, **sp, "compressor_freq_sensor": "sensor.f"}}.items()}
    return got == {"switch+setpoint": True, "switch only": False, "switch+setpoint+frequency": False}, f"on/off: {got}"


def entity_name(platform, key, said):
    """The name sv.json gives ``platform.key``, which the sentence must use."""
    name = json.loads(Path("custom_components/heatpump_optimizer/translations/sv.json").read_text(encoding="utf-8"))["entity"][platform][key]["name"]
    return name == said, f"{platform}.{key} is named {name!r}; the sentence says {said!r}"


def creep():
    from heatpump_optimizer.curve_learning import CurveLearner
    l, h = CurveLearner(), []
    for d in range(60):
        l.record_day(T0 + timedelta(days=d), 1.0); h.append(l.bias)
    worst = max(h[i] - h[min(59, i + 7)] for i in range(53))
    return worst <= 0.6 + 1e-9, f"largest fall in 7 days {worst:.2f} K"


@lru_cache(None)
def _js(perturb):
    out = subprocess.run(["node", str(HERE / "card_probes.mjs")] + (["--perturb"] if perturb else []), capture_output=True, text=True, timeout=120)
    return dict(l[6:].split("\t", 1) for l in out.stdout.splitlines() if l.startswith("PROBE ")) or {"ERR": out.stderr[-400:]}


def js(name, perturb=False):
    got = json.loads(_js(perturb)[name])
    return bool(got["holds"]), got["value"]


def perturbed():
    """The one in-memory production change of --perturb: a switch without a set-point no longer counts as on/off."""
    from heatpump_optimizer import thermal_model as tm
    real = tm.InstallCapability.can_duty_cycle
    return mock.patch.object(tm.InstallCapability, "can_duty_cycle", lambda self: real(self) or "setpoint" not in self.writes)


def runner(perturb):
    def run(spec):
        name, *args = spec.split(":")
        with perturbed() if perturb else nullcontext():
            return js(args[0], perturb) if name == "js" else globals()[name](*args)
    return run


def fault_text():
    """Texts other than OK, normal and a word for rest: the sentence says each is stored as a code."""
    from heatpump_optimizer.fault_log import code_text
    got = {t: code_text([t]) for t in ("E5", "OK", "normal", "idle", "no fault", "none", "heating", "running", "active", "defrosting")}
    others = ("E5", "no fault", "none", "heating", "running", "active", "defrosting")
    return all(got[t] is not None for t in others), "; ".join(f"{t} -> {c}" for t, c in got.items())
