"""Map every D6 unit of translations/de.json to its JSON key path (one leaf per line).
Run from the export root: python3 dev/audit/rounds/round12/D6/s6/unitmap.py"""
import json, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
DE = "custom_components/heatpump_optimizer/translations/de.json"
def leaves(d, p=""):
    for k, v in d.items():
        if isinstance(v, dict): yield from leaves(v, f"{p}{k}/")
        else: yield p + k, v
def keyed_units():
    """(uid, key path, sentence): the instrument lists a JSON file's sentences leaf by leaf, in file order."""
    sys.path.insert(0, "tools/audit")
    import text_ledger as T
    rows = [u for u in units() if u[0].startswith(DE)]
    walk = [(k, s) for k, v in leaves(json.loads(Path(DE).read_text(encoding="utf-8"))) for s in T.sentences(v)]
    assert len(rows) == len(walk), (len(rows), len(walk))
    for (uid, _n, _k, text), (k, s) in zip(rows, walk):
        assert text == s[:200], (uid, k)
        yield uid, k, s
def units():
    """The instrument's own list over files.txt."""
    out = subprocess.run([sys.executable, "-I", "tools/audit/text_ledger.py", "units", "--dim", "D6", "--root", ".",
                          *(HERE / "files.txt").read_text().split()], capture_output=True, text=True, check=True).stdout
    for row in out.splitlines():
        uid, line, kind, text = row.split("\t", 3)
        yield uid, int(line), kind, text
if __name__ == "__main__":
    print(f"RESULT keyed_units={sum(1 for _ in keyed_units())} count")
