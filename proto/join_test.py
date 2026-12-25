"""join_test.py SRC CARD: every planted fault must be refused, the unchanged tree must pass"""
import re, shutil, sys, tempfile
from pathlib import Path
import join as J
S, C = Path(sys.argv[1]), Path(sys.argv[2]); fail = 0
def t(what, ok, d=""):
    global fail; fail += not ok; print("ok  " if ok else "FAIL", what, d)
base = {p.name: p.read_text() for p in S.iterdir()}; card = C.read_text()
def tree(ch={}, drop=(), c=card):
    d = Path(tempfile.mkdtemp()); (d / "s").mkdir()
    for n, x in {**base, **ch}.items():
        if n not in drop: (d / "s" / n).write_text(x)
    (d / "c.js").write_text(c); return d
def bad(**k):
    d = tree(**k); r = J.faults(d / "s", d / "c.js"); shutil.rmtree(d); return r
t("null: the unchanged tree passes", bad() == [])
v = base["values.js"]; t("a module edited, not built", any("not what the modules" in b for b in bad(ch={"values.js": v.replace("null", "nul1", 1)})))
t("the card edited by hand", any("not what the modules" in b for b in bad(c=card.replace("const VIEW_W", "const  VIEW_W", 1))))
t("a module order.txt does not name", any("not in order" in b for b in bad(ch={"stray.js": "const zz = 1;\n"})))
t("a missing module", any("no such module" in b for b in bad(drop=("legend.js",))))
t("a planted cycle", any("import cycle" in b for b in bad(ch={"values.js": 'import { Legend } from "./legend.js";\n' + v + "const zq = Legend;\n"})))
n = miss = 0; missed = []
import functools
J.code = functools.lru_cache(None)(J.code)
src = tree(); 
for m, x in base.items():
    for imp in J.IMPORT.finditer(x):
        L = imp[1].replace(" ", "").split(",")
        for k in L:
            rest = [q for q in L if q != k]; y = x.replace(imp[0], f'import {{ {", ".join(rest)} }} from "./{imp[2]}.js";\n' if rest else "")
            (src / "s" / m).write_text(y); r = J.faults(src / "s", src / "c.js"); n += 1
            if not any(f"uses {k} of" in b for b in r): miss += 1; missed.append(f"{m}:{k}")
    (src / "s" / m).write_text(x)
t(f"each of {n} imports, dropped alone, is missed", miss == 0, f"{miss} not seen {missed[:12]}")
# back: an edit of the card reaches its module and the tree passes again
d = tree(c=card.replace("const VIEW_W", "// a branch's edit\nconst VIEW_W", 1)); J.back(d / "s", d / "c.js")
t("back: a branch's edit of the card lands in its module", J.faults(d / "s", d / "c.js") == [] and "a branch's edit" in (d / "s/frame.js").read_text())
print("RESULT", "FAILED" if fail else "ok"); sys.exit(bool(fail))
