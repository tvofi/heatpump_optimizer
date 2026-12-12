#!/usr/bin/env python3
"""Run tests/entities.py's nightly-gate and drain-plan checks alone, exit 1 on a red.

    python3 dev/audit/harnesses/r11_nightly_gate_block.py [gate|drain|plan|total]...

entities.py runs every check in one process for tens of minutes; a mutant of
tools/ci/nightly_gate.py or of the drain plan in tests/mutation_table.py needs
only the block pinning it. Each block is executed verbatim from entities.py,
from its opening comment line to the close of its last `R.check(`, after the
names it reads from earlier blocks (the nightly reporter's four-state
fixtures, the drain fixtures' `_dp_site`) are built by executing those blocks
verbatim too -- so the checks read the production symbols and nothing here
restates them. Default: every block. Exit status: 1 when any check failed,
or a block raised before its check.
"""
from __future__ import annotations

import importlib.util as _importlib_util
import json  # noqa: F401 -- the blocks read it
import re  # noqa: F401
import subprocess  # noqa: F401
import sys
import tempfile as _tempfile  # noqa: F401
from datetime import UTC, datetime  # noqa: F401
from pathlib import Path  # noqa: F401

sys.path[:0] = ["tests", "tests/hastub"]
import mutation_table as _mut  # noqa: E402,F401
import nightly_status as _nstatus  # noqa: E402,F401
from throwaway_git import throwaway_git_init  # noqa: E402,F401 -- entities.py's import

SRC = Path("tests/entities.py").read_text()
BLOCKS = {
    "gate": ("# The nightly change gate (owner order", 5),
    "drain": ("# --drain (R9 F10.5)", 1),
    "plan": ("# The drain plan (R11-CI-MUTATION-BUDGET)", 1),
    "total": ("# The one-way total (carry of 2026-12-05)", 1),
}
PRELUDE = ("# --- the four states", "_dp_site = lambda anchor, file, line:")


class _R:
    failed = 0

    def check(self, name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
        self.failed += not ok


R = _R()


def _span(start: str, checks: int) -> str:
    s = SRC.rindex("\n", 0, SRC.index(start)) + 1
    e = s
    for _ in range(checks):
        e = SRC.index("\n)\n", SRC.index("R.check(", e)) + 3
    return SRC[s:e]


def main(argv: list[str]) -> int:
    s = SRC.index('_ng_spec = _cig_util.spec_from_file_location(')
    exec("import importlib.util as _cig_util\n"  # noqa: S102 -- the tree's own import
         + SRC[s:SRC.index("_ng_spec.loader.exec_module(_ng)\n", s) + 33], globals())
    exec(_span(PRELUDE[0], 1), globals())  # noqa: S102 -- the tree's own checks
    s = SRC.index(PRELUDE[1])
    exec(SRC[s:SRC.index("}\n", s) + 2], globals())  # noqa: S102
    for name in argv or list(BLOCKS):
        try:
            exec(_span(*BLOCKS[name]), globals())  # noqa: S102
        except Exception as exc:  # noqa: BLE001 -- a raise is a red block
            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
            R.failed += 1
    return 1 if R.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
