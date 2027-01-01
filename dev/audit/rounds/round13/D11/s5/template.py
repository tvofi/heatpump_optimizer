#!/usr/bin/env python3
"""D11-s5 M4: sweep_template.md perturbed -- each placeholder row dropped, one at a time; does sweep_render refuse?

Metric: dropped rows after which `sweep_render.py --self-test` exits non-zero, of the rows of `## Placeholders`.
Run (in a clone of the baseline): python3 template.py        Hooks sweep_render.py through its --self-test.
"""
import re, subprocess, sys
from pathlib import Path
f = Path("tools/audit/seat/sweep_template.md"); s = f.read_text(); L = s.splitlines(True)
at = next(i for i, l in enumerate(L) if l.startswith("## Placeholders"))
rows = [i for i in range(at, len(L)) if L[i].startswith("| `")]
run = lambda: subprocess.run([sys.executable, "tools/audit/seat/sweep_render.py", "--self-test"], capture_output=True).returncode
print(f"RESULT template_unedited_rc={run()} exit"); red = 0
for i in rows:
    f.write_text("".join(L[:i] + L[i + 1:])); red += run() != 0
f.write_text(s); print(f"RESULT template_rows_refused={red} of {len(rows)}")
