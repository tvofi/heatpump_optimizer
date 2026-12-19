#!/usr/bin/env python3
"""A10 C1/C2: the early_cutoff.py line numbers cited by tests/features.py's
round-5/6 early-cutoff comments, each read from the comment text, checked
against the line of early_cutoff.py it names (the symbol the comment says
is there must be on that line).
Null control: the one pinned citation in the same file range,
'sysid.py:1795 at main 78d3b40221', read at that commit."""
import argparse, re, subprocess, sys
from pathlib import Path

CITES = [  # (regex over features.py capturing the cited line, text the line must hold)
    (r"^# (\d+) CMP_BOUND, both bounds of _planned_room", "i < len(trajectory) - 1"),
    (r"^# (\d+) release: ", "def release("),
    (r"^# (\d+) disinfection hold", 'return "disinfecting"'),
    (r"^# (\d+) switch_not_on:", 'return "switch_not_on"'),
    (r"^# (\d+) MIN_OFF boundary", "< MIN_OFF"),
    (r"^# (\d+) two-zone cold lower floor", "def _second_zone_cold"),
    (r"^# (\d+) CMP_BOUND: _second_zone_cold", "limit - MARGIN_K"),
    (r"^# (\d+) _reading: a plausible-range bound", "low <= room <= high"),
    (r"^# (\d+) entry released:", "if inp.entry_released:"),
    (r"bails in arm\(\) \(line (\d+)\)", "inp.entry_released or not room"),
    (r"^# (\d+) CMP_BOUND, the MIN_ON bound", "run < MIN_ON"),
]

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
root = Path(a.root)
feat = (root / "tests/features.py").read_text().splitlines()
ec = (root / "custom_components/heatpump_optimizer/early_cutoff.py").read_text().splitlines()
stale = found = 0
for rx, sym in CITES:
    hits = [(i + 1, m) for i, l in enumerate(feat) if (m := re.search(rx, l))]
    if not hits:
        print(f"  missing comment {rx!r}")
        continue
    fl, m = hits[0]
    n = int(m.group(1))
    found += 1
    actual = [k + 1 for k, l in enumerate(ec) if sym in l]
    ok = 1 <= n <= len(ec) and sym in ec[n - 1]
    stale += not ok
    print(f"  features.py:{fl} cites early_cutoff.py:{n} for {sym!r}: {'ok' if ok else 'STALE'}; symbol at {actual}")
print(f"RESULT citations={found}")
print(f"RESULT stale_citations={stale}")
# null control: a citation pinned to a commit resolves there
try:
    src = subprocess.check_output(["git", "-C", str(root), "show",
                                   "78d3b40221:custom_components/heatpump_optimizer/sysid.py"], text=True).splitlines()
    print(f"RESULT null_pinned_citation_ok={int('self._step_power * thermal_cop' in src[1794])}")
except subprocess.CalledProcessError:
    print("RESULT null_pinned_citation_ok=unreadable")
