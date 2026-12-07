"""Reviewer's driver: exec tests/entities.py's survivor-record and routing
checks (from the survived.json writer block to the token-mask block) of the
tree in cwd, against that tree's tests/mutation_table.py; exit 1 on any red."""
import sys, os, re, json, tempfile, subprocess, pathlib, inspect as _inspect, io as _io
import contextlib as _contextlib, shutil as _mut_shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path
root = Path.cwd()
sys.path[:0] = [str(root / "tests"), str(root / "tests/hastub")]
from throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_environ, throwaway_git_init
import mutation_table as _mut
_re = re
src = (root / "tests/entities.py").read_text().splitlines(keepends=True)
def find(s):
    return next(i for i, l in enumerate(src) if l.startswith(s))
wj_s = find("def _workflow_job(text: str, name: str)")
wj = "".join(src[wj_s:wj_s + 6])
a = find("# The measuring half writes `survived.json`")
b = find("# The token never reaches a log unmasked")
fails = []
class R:
    @staticmethod
    def check(name, ok, detail=""):
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
        if not ok:
            fails.append(name)
_NIGHTLY_YML = (root / ".github/workflows/nightly.yml").read_text()
g = dict(globals())
exec(wj, g)
g["_ml_push"] = g["_workflow_job"](_NIGHTLY_YML, "mutation-ledger-push")
m1 = find("# The writer's grant grows by exactly that one file")
m2 = find("_sv_main_src = _inspect.getsource(_mut.main)")
exec(compile("".join(src[a:m1]), "entities-writer", "exec"), g)
exec(compile("".join(src[m2:b]), "entities-routing", "exec"), g)
print(f"DRIVER: {len(fails)} red")
sys.exit(1 if fails else 0)
