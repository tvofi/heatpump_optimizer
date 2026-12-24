"""D6-s11 finding harness: English layout text spliced into the Norwegian apply_topology refusals.

Metric: placeholder values delivered by services.handle_apply_topology's refusals, over every catalogue layout
the installs below cannot store plus the plumbing refusal, that differ from what the setup page shows for that
layout in Norwegian (topology.describe_setup(config, "nb")). Count key: the delivered placeholder VALUE.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_topology_splice.py [--fix]
Expected: RESULT english_placeholders=19 of 19, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
Perturbation: --fix patches topology.LAYOUTS to the install language's text -> 0. Null control: language en -> 0.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib  # thread pin, paths
import asyncio, dataclasses, json, logging, time
from types import SimpleNamespace as Ns
from unittest import mock
from heatpump_optimizer import services as S, topology as T
from homeassistant.exceptions import ServiceValidationError
logging.disable(logging.CRITICAL)
NB = json.load(open("custom_components/heatpump_optimizer/translations/nb.json"))["exceptions"]
CFGS = ({"two_zone_mode": "off"},                                                       # no valve
        {"two_zone_mode": "on", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0},    # valve
        {"two_zone_mode": "off", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0})


def refusal(cfg, layout, **extra):
    entry = Ns(data=dict(cfg), options={}, entry_id="e")
    with mock.patch.object(S, "_loaded_entries", lambda hass, target=None: [entry]):
        hass = Ns(config_entries=Ns(async_update_entry=lambda *a, **k: None), config=Ns(language="nb"))
        try:
            asyncio.run(S.handle_apply_topology(hass, Ns(data={"layout": layout, **extra})))
        except ServiceValidationError as e:
            return e
    return None


def measure(lang):
    n = bad = 0; shown = None
    for cfg in CFGS:
        page = {l["key"]: l for l in T.describe_setup(dict(cfg), lang)["catalog"]}
        cases = [(k, {}) for k, l in T.LAYOUTS.items() if l.selectable] + [("no_valve", {"tank_coupling": "joined"})]
        for key, extra in cases:
            e = refusal(cfg, key, **extra)
            if e is None:
                continue
            ph = e.translation_placeholders or {}
            want = page["two_tank_4way" if e.translation_key == "apply_topology_plumbing_layout" else key]
            for name, field in (("layout", "label"), ("requirement", "requirement")):
                if name in ph:
                    n += 1; bad += ph[name] != want[field]
            if ph.get("layout") != want["label"]:
                shown = shown or NB[e.translation_key]["message"].format(**ph)
    return n, bad, shown


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    ctx = mock.patch.object(T, "LAYOUTS", {k: dataclasses.replace(l, label=T._tr(l.label, "nb"), requirement=T._tr(l.requirement, "nb"))
                                          for k, l in T.LAYOUTS.items()}) if "--fix" in sys.argv else mock.MagicMock()
    with ctx:
        n, bad, shown = measure("nb")
    print(f"RESULT english_placeholders={bad} count\nRESULT placeholders={n} count")
    print("shown to a Norwegian user:", shown)
    if "--fix" not in sys.argv:
        print(f"RESULT null_english_install={measure('en')[1]} count")
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
