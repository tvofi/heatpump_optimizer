import sys, tempfile
from pathlib import Path
sys.path[:0] = [sys.argv[1] + "/tools/audit"]
from archscore.metrics import common, literal_clones as l
def read(*vals):
    with tempfile.TemporaryDirectory() as tmp:
        pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"; pkg.mkdir(parents=True)
        (pkg / "k.py").write_text('KINDS = ("a", "b", "c", "d")\n')
        for i, v in enumerate(vals):
            (pkg / f"m{i}.py").write_text(f"from . import k\nfrom x import outer, inner, leaf\nA = {v}\n")
        common.reset_caches(); common.load.cache_clear()
        return l.measure(Path(tmp))["value"]
L = "leaf(1, 2, 3, 4, 5, 6)"
for name, vals in {
    "a pair and a lone third inside no pair, by position": (f"outer({L}, 8)", f"outer({L}, 8)", L),
    "the same, by keyword": (f"outer(a={L}, d=8)", f"outer(a={L}, d=8)", L),
    "nested equal arms": ("leaf(a=list(k.KINDS))", "leaf(a=list(((k or k) and (k or k)).KINDS))"),
    "equal arms once a local label": ("leaf(a=list(k.KINDS))", "leaf(a=list((k if k else k).KINDS))"),
    "or with a falsy first": ("leaf(a=list(k.KINDS))", "leaf(a=list((None or k).KINDS))"),
    "subscripted": ("leaf(a=list(k.KINDS))", "leaf(a=list((k,)[0].KINDS))"),
}.items():
    print(read(*vals), name)
