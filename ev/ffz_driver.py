import json, sys
from pathlib import Path
class _R:
    def __init__(s): s.res=[]
    def check(s, name, ok, detail=""):
        s.res.append((name.split(":")[0], bool(ok))); print(("ok  " if ok else "FAIL"), name[:90], "" if ok else str(detail)[:200])
    def section(s,*a,**k): pass
R=_R()
import importlib.util as _ffz_util  # noqa: E402
import importlib.util as _ffz_util  # noqa: E402

_FFZ_ROOT = Path(__file__).resolve().parents[1]

_ffz_spec = _ffz_util.spec_from_file_location(
    "hpo_features_freeze", _FFZ_ROOT / "dev" / "audit" / "harnesses" / "features_freeze.py")
_ffz = _ffz_util.module_from_spec(_ffz_spec)
_ffz_spec.loader.exec_module(_ffz)
_FFZ_SRC = (_FFZ_ROOT / _ffz.FROZEN_SCRIPT).read_text()
_FFZ_MAN_TEXT = (_FFZ_ROOT / _ffz.MANIFEST).read_text()
_FFZ_MAN = json.loads(_FFZ_MAN_TEXT)
_FFZ_LIVE = _ffz.tree_refusals(_FFZ_ROOT)
_ffz_spans = _ffz.cs.split(_FFZ_SRC)[2]
R.check(
    "tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, "
    "its line count is at or below the manifest's, and every seam script's spans are at home",
    _FFZ_LIVE == [],
    "; ".join(_FFZ_LIVE)[:900],
)
# Condition 4, the copy refusal (R11-ARBITER-PLANT): a fixture two scripts read
# lives in tests/plants.py and is imported.
# Control A plants a plant class's text in the live plan seam script.
# Control B gives that script features.py's `_DsArb`. Its own `_ds_split` is
# the same text over a differently written `_DsArb`, so it becomes a copy too.
# Control C drives the resolution rule alone.
import ast as _ffz_ast  # noqa: E402


def _ffz_stmt(text, name):
    """(first line, last line, source) of the one top-level def or class `name` in `text`."""
    (node,) = [n for n in _ffz_ast.parse(text).body
               if isinstance(n, (_ffz_ast.FunctionDef, _ffz_ast.ClassDef)) and n.name == name]
    return node.lineno, node.end_lineno, "".join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


_FFZ_PLANTS = (_FFZ_ROOT / _ffz.PLANTS).read_text()
_FFZ_PLAN_PATH = "tests/features_plan.py"
_FFZ_PLAN = (_FFZ_ROOT / _FFZ_PLAN_PATH).read_text()
_ffz_r_planted = _ffz.refusals(
    _FFZ_SRC, _FFZ_MAN, {_FFZ_PLAN_PATH: _FFZ_PLAN + "\n\n" + _ffz_stmt(_FFZ_PLANTS, "_PaCoord")[2]},
    plants_source=_FFZ_PLANTS)
_ffz_arb_first, _ffz_arb_last, _ = _ffz_stmt(_FFZ_PLAN, "_DsArb")
_ffz_plan_lines = _FFZ_PLAN.splitlines(keepends=True)
_ffz_plan_twin = "".join(_ffz_plan_lines[:_ffz_arb_first - 1] + [_ffz_stmt(_FFZ_SRC, "_DsArb")[2]]
                         + _ffz_plan_lines[_ffz_arb_last:])
_ffz_r_twin = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {_FFZ_PLAN_PATH: _ffz_plan_twin}, plants_source=_FFZ_PLANTS)
R.check(
    "null control (copy): a plant class's text planted in the plan seam script is refused by name; with "
    "features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, "
    "and the live script, whose `_DsArb` differs, holds",
    len(_ffz_r_planted) == 1 and _ffz_r_planted[0].startswith(f"copy: {_FFZ_PLAN_PATH}:")
    and " binds _PaCoord," in _ffz_r_planted[0]
    and len(_ffz_r_twin) == 2 and all(r.startswith("copy:") for r in _ffz_r_twin)
    and " binds _DsArb," in _ffz_r_twin[0] and " binds _ds_split," in _ffz_r_twin[1]
    and _FFZ_LIVE == [],
    f"{_ffz_r_planted} {_ffz_r_twin} {_FFZ_LIVE}"[:900],
)


def _ffz_copies(seam, frozen="", plants="K = 1\n\n\ndef f():\n    return K\n"):
    """The names `copies` refuses in the seam text, against a frozen text and a plants text."""
    plants_tree = _ffz_ast.parse(plants)
    return sorted(b for n in _ffz.copies(
        _ffz_ast.parse(seam), [_ffz_ast.parse(frozen), plants_tree],
        frozenset(b for m in plants_tree.body for b in _ffz._binds(m))) for b in _ffz._binds(n))


_FFZ_F = "\n\n\ndef f():\n    return K\n"
_ffz_c = {
    "import from plants": _ffz_copies("from plants import K" + _FFZ_F),
    "own K": _ffz_copies("K = 2" + _FFZ_F),
    "copied K": _ffz_copies("K = 1" + _FFZ_F),
    "K from elsewhere": _ffz_copies("from other import K" + _FFZ_F),
    "the frozen file's import": _ffz_copies("from other import K" + _FFZ_F, frozen="from other import K\n",
                                            plants="def f():\n    return K\n"),
    "K unbound": _ffz_copies(_FFZ_F),
    "f rewritten": _ffz_copies("K = 1\n\n\ndef f():\n    return K + 0\n"),
    "comments and layout": _ffz_copies("K = 1  # one\n\n\ndef f():  # the same\n\n    return (K)\n"),
}
R.check(
    "null control (copy, the resolution rule): a same-text def is a copy when the global it reads is "
    "imported from tests/plants.py, imported as tests/features.py imports it, copied beside it or bound "
    "nowhere; it is the script's own when that global is bound differently or the def's text differs",
    _ffz_c == {"import from plants": ["f"], "own K": [], "copied K": ["K", "f"], "K from elsewhere": [],
               "the frozen file's import": ["f"], "K unbound": ["f"], "f rewritten": ["K"],
               "comments and layout": ["K", "f"]},
    str(_ffz_c),
)

# `tree_refusals` is what reads tests/plants.py: a scratch tree whose seam script
# copies a binding only that file holds is refused with it, and held without it.
import tempfile as _ffz_tempfile  # noqa: E402

with _ffz_tempfile.TemporaryDirectory() as _ffz_tmp:
    _ffz_tests = Path(_ffz_tmp) / "tests"
    _ffz_tests.mkdir()
    (Path(_ffz_tmp) / _ffz.FROZEN_SCRIPT).write_text("X = 0\n")
    (Path(_ffz_tmp) / _ffz.MANIFEST).write_text(json.dumps({"lines": 1, "seam_pins": {}, "spans": []}))
    (_ffz_tests / "features_plan.py").write_text("K = 1\n")
    _ffz_tree_bare = _ffz.tree_refusals(Path(_ffz_tmp))
    (Path(_ffz_tmp) / _ffz.PLANTS).write_text("K = 1\n")
    _ffz_tree_plants = _ffz.tree_refusals(Path(_ffz_tmp))
R.check(
    "null control (copy, the tree read): a seam script's copy of a binding only tests/plants.py holds is "
    "refused once that file is in the tree, and not before",
    _ffz_tree_bare == [] and len(_ffz_tree_plants) == 1
    and _ffz_tree_plants[0].startswith("copy: tests/features_plan.py:1 binds K,"),
    f"{_ffz_tree_bare} {_ffz_tree_plants}",
)

sys.exit(0 if all(o for _,o in R.res) else 1)
