#!/usr/bin/env python3
"""e2_apply.py <tree> <patch.json>...: apply each {file, old, new}; refuse unless old occurs exactly once."""
import json, sys
from pathlib import Path
tree = Path(sys.argv[1])
todo = {}
for p in sys.argv[2:]:
    data = json.loads(Path(p).read_text())
    for item in data if isinstance(data, list) else [data]:
        f = tree / item["file"]
        text = todo.get(f, f.read_text())
        n = text.count(item["old"])
        if n != 1:
            sys.exit(f"REFUSED {p} {item['file']}: old occurs {n} times: {item['old'][:80]!r}")
        todo[f] = text.replace(item["old"], item["new"])
for f, text in todo.items():
    f.write_text(text)
print("applied", *sys.argv[2:])
