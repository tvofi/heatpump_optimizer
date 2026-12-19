import json
P=json.load(open("perunit.json"))
order=[l.split("\t")[0] for l in open("../chunks/c0_units.tsv")]
base="custom_components/heatpump_optimizer/"
spec={
 "away.py#92a8d01640":(["C2"],"cites ADR-008; no tracked ADR document defines it (ADR-008 cited elsewhere for other subjects)"),
 "boost.py#98a8c72090":(["C2"],"cites ADR-005; no tracked ADR document"),
 "boost.py#288d99d523":(["C2"],"cites ADR-005; no tracked ADR document"),
 "circulation.py#f43eedd2f2":(["C2"],"cites ADR-004; no tracked ADR document"),
 "battery.py#3281678b06":(["C1"],"says slab_max=None falls back to the comfort ceiling; code uses comfort_max + 6.0 (harness 6.0)"),
 "battery.py#676c8aef89":(["C1"],"says the cap 'was comfort_max + 6.0'; that offset is still the slab_max=None fallback"),
 "climate.py#826ea8b745":(["C1"],"'six temperature sensors' gated; sensor.py gates seven (_MeasuredTemperatureMixin, device_class temperature)"),
 "climate.py#fe58f844dc":(["C3"],"restates async_setup_entry in climate.py"),
 "climate.py#f699b959d8":(["C3"],"restates class name HeatPumpOptimizerClimate"),
 "climate.py#8301975d88":(["C3"],"restates __init__"),
 "comfort_band.py#8cb3234f7e":(["C1"],"says climate slider max sits one degree above ceiling; climate.py sets _attr_max_temp = config.max_temperature"),
 "config_flow.py#c9e7e2eb06":(["C1","C2"],"DEFAULT_*_TOPIC and coordinator._ecl110_topic do not exist (const.py says the trio was deleted)"),
 "config_flow.py#22efb1ae80":(["C4"],"'Added in v2.8.0': history only, no reason"),
 "config_flow.py#7e0015fb1b":(["C3"],"module docstring restates module name"),
 "config_flow.py#7373afe42b":(["C3"],"restates HeatPumpOptimizerConfigFlow"),
 "config_flow.py#d31c9ee4be":(["C3"],"restates __init__"),
 "config_flow.py#995e921ec8":(["C3"],"restates async_step_temperature"),
 "config_flow.py#bbaf1cc010":(["C3"],"restates async_step_thermal"),
 "config_flow.py#4afebee69a":(["C3"],"restates async_step_weather_sensitivity"),
 "config_flow.py#8aee5a9e45":(["C3"],"restates async_get_options_flow"),
 "config_flow.py#5de4e8c1b7":(["C3"],"restates __init__"),
 "const.py#ff0d45caa8":(["C1"],"names __init__.py's _positive(); _positive lives in services.py"),
 "const.py#1de484792b":(["C1"],"power-feedback paragraph sits on CONF_FROST_HOLD; its constant is 4 lines below with no comment"),
 "const.py#c2afcd66fe":(["C1"],"'written by four producers'; boost.overlay, boost._zero_blocked, sysid.override_action also write the mode"),
 "const.py#a785da59c8":(["C2"],"cites BODY.md on branch handoff-body/r10-ghc-research; not tracked"),
 "const.py#b5836e7c1b":(["C3"],"module docstring restates module name"),
 "accuracy.py#0e419c95fc":(["C2"],"cites BLOCKED.md and branch handoff-wip/...; neither tracked"),
 "accuracy.py#9430a48393":(["C2"],"cites BLOCKED.md departure B1; not tracked"),
 "__init__.py#8e98a40cb0":(["C3"],"restates async_setup_entry"),
}
notes_default={
 "__init__.py":"read with code; holds (lazy import, handover pop/stamp, migrate)",
 "accuracy.py":"read with code; holds",
 "approach.py":"read with code; bins/ages checked; holds",
 "arbiter_record.py":"read with code; holds",
 "assistant.py":"read with code; caps 8192/12288 B checked; holds",
 "assistant_flow.py":"read with code; 300 s TTL, ha_contract pin checked; holds",
 "away.py":"read with code; holds",
 "batchmath.py":"read with code; fixer.md step 15 exists; holds",
 "battery.py":"read with code; 55/40/22/21 defaults, buffer_is_store 100 L checked; holds",
 "binary_sensor.py":"read with code; holds",
 "boost.py":"read with code; C/H=6.25 h, 8 h max, 60 min hold-off checked; holds",
 "button.py":"read with code; seven buttons counted; holds",
 "circulation.py":"read with code; holds",
 "climate.py":"read with code; 15 min plan step checked; holds",
 "comfort_band.py":"read with code; selector 25/24 checked; holds",
 "comfort_floor.py":"read with code; 0.15 K test matches classify_space_steps; holds",
 "comfort_learning.py":"read with code; holds",
 "config_flow.py":"read with code; holds",
 "const.py":"read with code; numeric derivations rechecked; holds",
}
rows=[];fails={}
for uid in order:
    v=P[uid];f=v["file"];short=uid.split("/")[-1]
    crit=[];note=notes_default[f]
    if short in spec: crit+=spec[short][0];note=spec[short][1]
    if v["long"]>0: crit.append("C5");note+=f"; {v['long']} sentence(s) over 40 words"
    if v["item"]: crit.append("C5") if "C5" not in crit else None;note+="; 'item N' undefined in tree"
    if v["divider"]: crit.append("C3");note="section divider restates the next rows' step literal"
    crit=sorted(set(crit),key=lambda c:int(c[1:]))
    verdict="ok" if not crit else "fail:"+",".join(crit)
    rows.append(f"{uid}\t{verdict}\t{note}")
    if crit: fails.setdefault(f,[]).append((short,v["line"],crit))
open("../out/c0_ledger.tsv","w").write("\n".join(rows)+"\n")
json.dump(fails,open("fails.json","w"),indent=0)
print(len(rows),sum(1 for r in rows if "\tfail" in r))
for f,l in fails.items(): print(f,len(l))
