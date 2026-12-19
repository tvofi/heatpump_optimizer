#!/usr/bin/env python3
"""Enumerator for class N-mode-coupled-write (#3790), rebuilt from its sweep document.

Mechanism: one actuator serves two heat targets; on a pump with no mode
separating them, the write for the served target leaves the other target's gate
floored at a fixed value above the case, so the off-duty thermostat starts
(D16-s1-02: a space row under Heating + DHW wrote the tank DHW_GATE_C).

Rule (dev/audit/rounds/round11/sweep-N-mode-coupled-write.md, "Enumerator"):
every `_bounded(inp, <slot>, <value>, ...)` call in the package whose written
value is fixed -- a literal number or an UPPER_CASE constant -- is a seam; a seam
is an INSTANCE when that value is a named `*_GATE_C` constant and the call gives
no lower entity bound (`lo=`); otherwise it is guarded. The count is the
instances.

  python3 n_mode_coupled_write.py [PKG]   (default custom_components/heatpump_optimizer)
  --null      a fixture: the tank gate taken from the reading (`_dhw_gate_c(inp)`): 0 instances
  --perturb   the same fixture with the gate re-set to `DHW_GATE_C`: 1 instance
  --self-test the class ratchet's null control and perturbation (ratchet.py)
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

FIXTURE = ('def desired(inp, mode, space, silent):\n'
           '    return PumpCommand(mode, _bounded(inp, "dhw_setpoint", _dhw_gate_c(inp), rounding="down"), space, silent)\n')
PLANT = ("_dhw_gate_c(inp)", "DHW_GATE_C")


def _fixed(node: ast.AST) -> str | None:
    """The fixed value's text: a number literal or an UPPER_CASE name; None for a computed value."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return repr(node.value)
    if isinstance(node, ast.Name) and node.id.isupper():
        return node.id
    return None


def scan(pkg: Path) -> list[tuple[str, int, str, str, bool]]:
    """(file, line, slot, fixed value, instance) for every fixed-value _bounded call."""
    out = []
    for p in sorted(pkg.rglob("*.py")):
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"), filename=str(p))):
            if not (isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "_bounded"):
                continue
            if len(n.args) < 3:
                continue
            value = _fixed(n.args[2])
            if value is None:
                continue
            slot = n.args[1].value if isinstance(n.args[1], ast.Constant) else ast.unparse(n.args[1])
            instance = value.endswith("_GATE_C") and not any(k.arg == "lo" for k in n.keywords)
            out.append((p.name, n.lineno, slot, value, instance))
    return out


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--self-test", "N-mode-coupled-write"])
    if "--null" in argv or "--perturb" in argv:
        pkg = Path(tempfile.mkdtemp(prefix="mode-coupled-"))
        (pkg / "pump_arbiter.py").write_text(FIXTURE.replace(*PLANT) if "--perturb" in argv else FIXTURE)
    else:
        args = [a for a in argv if not a.startswith("--")]
        pkg = Path(args[0] if args else "custom_components/heatpump_optimizer")
    rows = scan(pkg)
    for f, ln, slot, value, inst in rows:
        print(f"{'INSTANCE' if inst else 'guarded '} {f}:{ln} {slot} <- {value}")
    print(f"RESULT seams={len(rows)} instances={sum(r[4] for r in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
