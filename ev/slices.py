"""Reviewer-built: one check block of a test file run alone. argv: features | model | flow."""
import asyncio, re, subprocess, sys
from pathlib import Path
which = sys.argv[1]
if which == "features":
    src = Path("tests/features.py").read_text().split("\n")
    def upto(i, back):  # the import block a check needs starts at the last blank-line-separated comment above it
        while not src[i].startswith(back): i -= 1
        return i
    a = next(i for i, l in enumerate(src) if "The production symbols. A re-implemented formula would pin nothing." in l and "_PP_CLAMP_KEY" in "\n".join(src[i:i + 4]))
    b = next(i for i in range(a, len(src)) if src[i].startswith("_pp_full = "))
    c = next(i for i in range(b, len(src)) if src[i].startswith("_MPF_UNMETERED = "))
    d = next(i for i in range(c, len(src)) if src[i].startswith("_mpf_bare_cap = "))
    imports = "\n".join(src[upto(c, "R.check("):c]); imports = imports[imports.index("from "):] if "from " in imports else imports
    text = "\n".join(src[a:b]) + "\n" + imports + "\n" + "\n".join(src[c:d])
    from harness import Results; import numpy as np
    R = Results("features.py blocks"); exec(compile(text, "features-slice", "exec"), {"R": R, "np": np}); sys.exit(R.close("SLICE"))
if which == "model":
    s = Path("tests/features_model.py").read_text()
    a = s.index('R.section("R12-SEAM-plant-shape: the zone losses'); b = s.index("# -- the plan pays for the lift at -10 degC")
    from harness import Results
    R = Results("features_model.py block"); exec(compile(s[a:b], "model-slice", "exec"), {"R": R}); sys.exit(R.close("SLICE"))
s = Path("tests/config_flow_steps.py").read_text().replace("sys.exit(asyncio.run(main()))", "")
g = {"__name__": "cfs", "__file__": str(Path("tests/config_flow_steps.py").resolve())}
exec(compile(s, g["__file__"], "exec"), g)
seen = []; real = g["check"]
g["check"] = lambda step, kind, name, cond, detail="": (seen.append(bool(cond)), None if cond else print("  FAIL", name, str(detail)[:160]), real(step, kind, name, cond, detail))
g["LEDGER"].install_tracker(); asyncio.run(g["options_modbus_prefill"]())
print(f"{seen.count(False)} of {len(seen)} failed"); sys.exit(1 if False in seen else 0)
