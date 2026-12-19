"""H3: ``import_cycle_modules`` (tests/structure.py ``import_cycle_modules``, read by archscore) builds its
graph from RELATIVE ``ImportFrom`` nodes only (``n.level == 0`` is skipped, ``ast.Import`` never read).
A back-edge spelled as an absolute self-import -- the spelling Home Assistant itself loads a custom
integration under, ``custom_components.<domain>`` -- or as a constant-name ``importlib.import_module``
closes the same runtime cycle and reads 0. ``metrics/layering.py`` follows every one of these spellings
(C17, attempts 26-31); the cycle census does not.

away.py already imports drift.py (``from .drift import stored_instant``); each plant adds drift -> away.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("import_cycle_modules",)
FN = "\n\ndef a2_away_default():\n    {imp}\n    return {use}\n"
PLANTS = {
    "control_relative_function_scope (B6b spelling)":
        FN.format(imp="from .away import empty_override", use="empty_override()"),
    "hole_absolute_from_import":
        FN.format(imp="from custom_components.heatpump_optimizer.away import empty_override",
                  use="empty_override()"),
    "hole_absolute_plain_import":
        FN.format(imp="import custom_components.heatpump_optimizer.away as _away",
                  use="_away.empty_override()"),
    "hole_import_module_constant":
        FN.format(imp="import importlib",
                  use='importlib.import_module(".away", __package__).empty_override()'),
}


def main() -> None:
    base = L.copy_tree()
    L.show("baseline", L.measure(base), KEYS)
    shutil.rmtree(base)
    for label, text in PLANTS.items():
        root = L.copy_tree()
        L.append(root, "drift.py", text)
        L.show(label, L.measure(root), KEYS)
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
