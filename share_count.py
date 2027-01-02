"""Trial: in the stored plans, on how many steps does a channel's own draw stand between the program's two lines?

    python3 share_count.py <checkout>
"""
import json
import sys
from pathlib import Path

LOW, HIGH = 0.05, 0.1
plans = steps = running = 0
found = {"space": {}, "hot water": {}, "pump off, a channel above 0.05": {}}
siblings = set()


def walk(node, name):
    global plans, steps, running
    if isinstance(node, dict):
        dhw = node.get("dhw_power_schedule")
        space = next((node[k] for k in ("power_schedule", "space_power_schedule", "space_power") if isinstance(node.get(k), list)), None)
        if dhw is not None:
            siblings.update(k for k in node if "power" in k)
        if isinstance(dhw, list) and space is not None:
            plans += 1
            for s, d in zip(space, dhw):
                s, d = float(s or 0.0), float(d or 0.0)
                steps += 1
                if s + d > HIGH:
                    running += 1
                    for which, own in (("space", s), ("hot water", d)):
                        if LOW < own <= HIGH:
                            found[which].setdefault(name, []).append((s, d))
                elif max(s, d) > LOW:
                    found["pump off, a channel above 0.05"].setdefault(name, []).append((s, d))
        for key, value in node.items():
            walk(value, name if len(name) > 70 else f"{name}/{key}")
    elif isinstance(node, list):
        for value in node:
            walk(value, name)


for path in sorted((Path(sys.argv[1]) / "tests/golden").rglob("*.json")):
    walk(json.loads(path.read_text(encoding="utf-8")), path.stem)
print("plans", plans, "steps", steps, "running", running, "power keys", sorted(siblings)[:12])
for which, rows in found.items():
    print(which, "steps", sum(map(len, rows.values())), "plans", len(rows), {k: v[:2] for k, v in list(rows.items())[:5]})
