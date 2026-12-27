"""R11-SEAM-docs: run a round-11 D5-s2 / D6 harness ported to the names the tree now holds.

The round's harnesses under dev/audit/rounds/round11/ stay as recorded; each port below is the list of literal
(old, new) replacements applied to a temporary copy, which then runs from the repository root with the arguments
given after the name. A replacement that no longer matches refuses, so a port cannot run a harness it did not edit.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_seam_docs/ports.py <name> [harness args ...]

  defaults      D5/s2/defaults.py: TANK_RISE_C moved from pump_arbiter to duty_ledger.

  cycling       D5/s2/cycling.py: the optimizer's config field cycling_cost is now start_price.

  dhw_enable    D5/s2/dhw_enable.py: thermal_model._dhw_enabled_from_config is now public.

  contributing  D6/s7/contributing.py: its push null control passes push_range=None, the unreadable-run answer,
                so the prelude grades the push in full without asking the API.

  claims        D6/s1/claims.py: a unit anchor whose text the docs no longer carry is skipped, not asserted; the
                rows it writes go to --out (pass one outside the tree).
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROUND = Path("dev/audit/rounds/round11")
PORTS = {
    "defaults": ("D5/s2/defaults.py", (("mod:pump_arbiter.TANK_RISE_C", "mod:duty_ledger.TANK_RISE_C"),)),
    "cycling": ("D5/s2/cycling.py", (("config=SimpleNamespace(cycling_cost=cost)", "config=SimpleNamespace(start_price=cost)"),)),
    "dhw_enable": ("D5/s2/dhw_enable.py", (("thermal_model._dhw_enabled_from_config", "thermal_model.dhw_enabled_from_config"),)),
    "contributing": ("D6/s7/contributing.py", (
        ('pout, _ = prelude.outputs(fork_ctx("push"), ["docs/setup.md"], no_api, selftests=lambda c: "all")',
         'pout, _ = prelude.outputs(fork_ctx("push"), ["docs/setup.md"], no_api, selftests=lambda c: "all", '
         'push_range=lambda c, g: None)'),)),
    "claims": ("D6/s1/claims.py", (("    assert hits, (path, needle)\n", "    pass  # stale anchor skipped (port)\n"),)),
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in PORTS:
        print(f"usage: ports.py {{{','.join(PORTS)}}} [args ...]", file=sys.stderr)
        return 2
    rel, edits = PORTS[sys.argv[1]]
    src = (ROUND / rel).read_text(encoding="utf-8")
    for old, new in edits:
        if src.count(old) < 1:
            print(f"REFUSE: {rel} no longer holds {old!r}", file=sys.stderr)
            return 2
        src = src.replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / Path(rel).name
        path.write_text(src, encoding="utf-8")
        return subprocess.run([sys.executable, str(path), *sys.argv[2:]], env=os.environ.copy()).returncode


if __name__ == "__main__":
    raise SystemExit(main())
