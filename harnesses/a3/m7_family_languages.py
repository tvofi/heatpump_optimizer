"""family_splits hole: the census sorts names in en and sv only, while the package ships six catalogues
(da, de, en, fi, nb, sv) and tests/entities.py checks the family runs in all six. A family split in
de, fi, nb or da reads 0.

Plant: one member of the ``prediction`` family (two members, one homed by ENTITY_FAMILY_OVERRIDES)
renamed in one catalogue so that it leads with another word and leaves the family's run.
Control: the rename in sv.json -> +1. Respelled: the same rename in de.json, fi.json, nb.json, da.json -> 0 each.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

FAMILY = "prediction"


def members(root):
    sys.path.insert(0, str(L.REPO / "tools" / "audit"))
    from archscore.metrics import family_splits as F
    rows = F.load_rows(root)
    ov = F.overrides(root)
    return sorted((p, k) for p, k, *_ in rows if ov.get(k, k.split("_")[0]) == FAMILY)


def rename(lang: str):
    def apply(root):
        p = root / L.PKG / "translations" / f"{lang}.json"
        d = json.loads(p.read_text())
        plat, key = members(root)[0]
        ent = d["entity"][plat][key]
        ent["name"] = "Aaa " + ent["name"]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2))
    return apply


if __name__ == "__main__":
    print("family members:", members(L.REPO))
    arms = {"baseline": None, "control_sv": rename("sv")}
    for lang in ("de", "fi", "nb", "da"):
        arms[f"{lang}_only"] = rename(lang)
    res = L.run("family_splits", arms)
    L.verdict(res, "control_sv", ["de_only", "fi_only", "nb_only", "da_only"])
