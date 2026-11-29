import sys, json
from pathlib import Path
root = Path(sys.argv[1]); man_override = sys.argv[2] if len(sys.argv) > 2 else None
src = (root/"tests/entities.py").read_text().splitlines(keepends=True)
start = next(i for i,l in enumerate(src) if l.startswith("import importlib.util as _ffz_util"))
end = next(i for i,l in enumerate(src) if i>start and "null control (laundering)" in l)
end = next(i for i in range(end, len(src)) if src[i].startswith(")"))
code = "".join(src[start:end+1]).replace("Path(__file__).resolve().parents[1]", repr(str(root)) and f"Path({str(root)!r})")
class R:
    @staticmethod
    def check(name, ok, detail=""):
        print(("ok  " if ok else "FAIL"), name[:60])
g = {"R": R, "Path": Path, "json": json, "sys": sys, "__name__": "x"}
sys.path.insert(0, str(root/"tests")); sys.path.insert(0, str(root/"tests/hastub"))
exec(compile(code, "snippet", "exec"), g)
