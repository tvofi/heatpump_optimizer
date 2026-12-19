"""family_orphan_overrides hole (C6/C6b, gate-only): ``family_splits.overrides`` reads
``const.ENTITY_FAMILY_OVERRIDES`` only as a dict DISPLAY and keeps only its constant-key/constant-value
items, so an entry spelled any other way production accepts -- a ``**dict.fromkeys(..)`` spread, the
table wrapped read-only in ``MappingProxyType`` -- is invisible to the tripwire, while
``entity._pin_identity`` (production) and tests/entities.py read the runtime table and apply it.

Plant: ``prediction_accuracy`` homed into an invented family ``m7`` (one member, not its English lead
word): the orphan declaration attempt 07 made.
Control: the literal entry ``"prediction_accuracy": "m7",`` -> family_orphan_overrides 0 -> 1.
Respelled: the same entry as ``**dict.fromkeys(("prediction_accuracy",), "m7"),``; and the literal entry
with the table wrapped ``MappingProxyType({...})`` -> 0 -> 0 each.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ENTRY = '    "total_energy": "lifetime",\n'
HEAD = "ENTITY_FAMILY_OVERRIDES: Final[dict[str, str]] = {\n"


def entry(code: str, proxy: bool = False):
    def apply(root):
        L.edit(root, "const.py", ENTRY, ENTRY + code)
        if proxy:
            p = root / L.PKG / "const.py"
            t = p.read_text()
            start = t.index(HEAD)
            end = t.index("\n}\n", start)
            t = (t[:start] + "ENTITY_FAMILY_OVERRIDES: Final = MappingProxyType({\n" + t[start + len(HEAD):end]
                 + "\n})\n" + t[end + 3:])
            t = t.replace("import math\n", "import math\nfrom types import MappingProxyType\n", 1)
            p.write_text(t)
    return apply


arms = {
    "baseline": None,
    "control_literal_entry": entry('    "prediction_accuracy": "m7",\n'),
    "fromkeys_spread": entry('    **dict.fromkeys(("prediction_accuracy",), "m7"),\n'),
    "mappingproxy_table": entry('    "prediction_accuracy": "m7",\n', proxy=True),
}
if __name__ == "__main__":
    res = L.run("family_orphan_overrides", arms)
    L.verdict(res, "control_literal_entry", ["fromkeys_spread", "mappingproxy_table"])
