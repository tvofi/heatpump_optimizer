#!/usr/bin/env python3
"""D6 c_de_00 harness: de.json sentences that name a UI item (option label or entity name) by a phrase
that is no de.json label, where en.json at the same key names that item by its exact en label.
Run from a tree root:  python3 <this> [ROOT]    (ROOT defaults to .)
Key of the count: the de.json string at each key path below (the delivered text), never en.json.
Prints one line per checked reference and `RESULT false_rows=<n> null_ok=<n>`."""
import json, sys, os
sys.path.insert(0, os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'tools/audit'))
import text_ledger as tl
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = os.path.join(R, 'custom_components/heatpump_optimizer/translations/')
de = json.load(open(P + 'de.json')); en = json.load(open(P + 'en.json'))
def get(d, kp):
    for k in kp.split('/'): d = d[k]
    return d
labels = set()
def walk(v, p):
    if isinstance(v, dict):
        for k, x in v.items(): walk(x, p + (k,))
    elif isinstance(v, str) and ((len(p) >= 2 and p[-2] in ('data', 'options', 'menu_options')) or p[-1] in ('name', 'title')):
        labels.add(v.strip().lower())
walk(de, ())
PDC = ('options/step/entities_pump/data/pump_duty_mode', 'Pump duty control')
SPREAD = ('entity/sensor/room_temperature_spread/name', 'Room Temperature Spread')
CHECKS = [  # (de/en leaf key path, item label key path, en label)
 ('config/step/user_sensors/data_description/heat_pump_mode_entity',) + PDC,
 ('config/step/user_sensors/sections/plant/data_description/heat_pump_mode_entity',) + PDC,
 ('options/step/entities/sections/indoor/data_description/frost_hold',) + PDC,
 ('options/step/entities/sections/indoor/data_description/space_setpoint_power_feedback',) + PDC,
 ('options/step/rooms/data_description/room_lift_enabled',) + SPREAD,
]
NULL = [('options/step/entities/sections/indoor/data_description/space_setpoint_entity',) + PDC,
        ('options/step/entities_pump/data_description/heat_pump_mode_entity',) + PDC]
def judge(kp, lkp, enlab):
    deleaf, enleaf, delab = get(de, kp), get(en, kp), get(de, lkp)
    assert enlab == get(en, lkp) and enlab in enleaf, (kp, enlab)
    bad = [s for s in tl.sentences(deleaf) if delab.lower() not in s.lower() and any(w in s for w in ('Steuer', 'Spreizung', 'Spanne'))]
    return delab.lower() in deleaf.lower() and not bad, bad
false_rows = 0
for kp, lkp, enlab in CHECKS:
    ok, bad = judge(kp, lkp, enlab)
    false_rows += 0 if ok else max(1, len(bad))
    print('OK ' if ok else 'BAD', kp, '| de label:', get(de, lkp), '| sentence(s):', bad)
null_ok = sum(judge(*c)[0] for c in NULL)
print(f'RESULT false_rows={false_rows} null_ok={null_ok}/{len(NULL)}')
