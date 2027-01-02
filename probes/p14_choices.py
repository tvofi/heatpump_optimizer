"""Every value a person can choose in the setup form or an entity can write into the entry,
put through the replay half's rules: which are lost."""
import sys
from heatpump_optimizer import config_flow as cf, const, replay_doc as rd
conf = rd.conf_keys(vars(const))
lost, seen, n = [], set(), 0
def keep(key, value):
    dropped = []
    out = rd._keep_keys({key: value}, conf, dropped, rd._entry_shape)
    return out.get(key, "<gone>")
def options_of(sel):
    cfg = getattr(sel, "config", None) or {}
    get = cfg.get if isinstance(cfg, dict) else lambda k, d=None: getattr(cfg, k, d)
    opts = get("options", None) or []
    return [o["value"] if isinstance(o, dict) else getattr(o, "value", o) for o in opts]
specs = []
def walk(node, depth=0):
    if depth > 4: return
    if isinstance(node, (list, tuple)):
        if hasattr(node, "_fields") or (len(node) >= 4 and isinstance(node[0], str) and isinstance(node[1], str)):
            specs.append(tuple(node)); return
        for x in node: walk(x, depth + 1)
    elif isinstance(node, dict):
        for x in node.values(): walk(x, depth + 1)
for name, value in vars(cf).items():
    if name.isupper() or name.startswith("_") and name[1:].isupper(): walk(value)
for spec in specs:
    key = next((s for s in spec[:2] if s in conf), None)
    for part in spec:
        for choice in options_of(part):
            if (key, choice) in seen: continue
            seen.add((key, choice)); n += 1
            if key is None: lost.append(("no key", spec[:2], choice)); continue
            got = keep(key, choice)
            if got != choice: lost.append((key, choice, got))
print("RESULT fields", len(specs), "choices tried", n, "lost", len(lost))
for row in lost[:60]: print("RESULT lost", row)
# every string constant of the product's own that a setting may hold
named = {k: v for k, v in vars(const).items() if isinstance(v, str) and not k.startswith("CONF_") and k.isupper()}
odd = [(k, v) for k, v in named.items() if v and not rd.text_ok(v)]
print("RESULT string constants refused by text_ok", len(odd), [o for o in odd if len(o[1]) < 50][:60])
