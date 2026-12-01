"""Entity and platform tests for the new features.

    PYTHONPATH=tests/hastub python tests/entities.py

The entities are thin readers over ``coordinator.data``, so they are exercised
against a data dict rather than a live coordinator. That is deliberate: the
existing ``solar_alignment.py`` fixture has to know exactly which private
attributes a coordinator method touches, and it broke on every new attribute.
Testing the entities against their actual input — the published data — does not
have that problem.

What this catches that nothing else does:

* a platform added to ``PLATFORMS`` but not to ``PLATFORM_LIST``, or vice
  versa, which loads nothing and reports no error;
* an options menu entry with no handler behind it, which renders a menu row
  that does nothing;
* ``strings.json`` drifting from the translations, which had already happened
  twice by v2.7.0;
* an accumulating sensor declared ``MEASUREMENT``, which silently keeps it out
  of the Energy dashboard — the one place the integration's central claim
  should be visible.
"""
from __future__ import annotations

import subprocess
import ast
import asyncio
import json
import pathlib
import re
import os
import string
import sys
import tempfile
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path
from harness import Results
R = Results("ffz")
R.section("The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)")
# tests/features.py is frozen in place: no new span, no line growth, and new
# tests go to tests/features_<seam>.py, the seam its harness's module table
# names (dev/audit/harnesses/features_freeze.py states the rule, the manifest
# and the raise path). The live check is the harness's own `tree_refusals`;
# the null controls drive its `refusals` over scratch copies of the live
# text, each isolating one condition: span ids, lines, seam home.
# The manifest is a `*_budgets.json`, so budget-raise-gate refuses a PR that
# appends a span and re-records it in the same diff.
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
R.check(
    "the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, "
    "and unique span ids covering every span case_select.split yields from tests/features.py",
    sorted(_FFZ_MAN) == ["lines", "seam_pins", "spans"]
    and isinstance(_FFZ_MAN["lines"], int) and not isinstance(_FFZ_MAN["lines"], bool)
    and isinstance(_FFZ_MAN["seam_pins"], dict)
    and all(isinstance(v, list) for v in _FFZ_MAN["seam_pins"].values())
    and len(set(_FFZ_MAN["spans"])) == len(_FFZ_MAN["spans"])
    and {s.id for s in _ffz_spans} <= set(_FFZ_MAN["spans"]) and len(_ffz_spans) > 0,
    f"keys {sorted(_FFZ_MAN)}, {len(_FFZ_MAN.get('spans', []))} listed, {len(_ffz_spans)} live",
)

_ffz_lines = _FFZ_SRC.splitlines(keepends=True)
_ffz_close = max(i for i, ln in enumerate(_ffz_lines) if ln.startswith("sys.exit(R.close("))
_ffz_mid = _ffz_spans[len(_ffz_spans) // 2].first - 1  # 0-based index of a mid-file span's first line
_FFZ_PLANT = ['R.section("planted freeze probe")\n', 'R.check("planted", True)\n']
_ffz_loose = dict(_FFZ_MAN, lines=_FFZ_MAN["lines"] + 50)  # room for growth: only the span condition can refuse
_ffz_append = "".join(_ffz_lines[:_ffz_close] + _FFZ_PLANT + _ffz_lines[_ffz_close:])
_ffz_insert = "".join(_ffz_lines[:_ffz_mid] + _FFZ_PLANT + _ffz_lines[_ffz_mid:])
_ffz_dup = "".join(_ffz_lines[:_ffz_close] + [f"R.section({_ffz_spans[0].title!r})\n"] + _ffz_lines[_ffz_close:])
_ffz_r_append = _ffz.refusals(_ffz_append, _ffz_loose, {})
_ffz_r_insert = _ffz.refusals(_ffz_insert, _ffz_loose, {})
_ffz_r_dup = _ffz.refusals(_ffz_dup, _ffz_loose, {})
R.check(
    "null control (span ids): a section appended, inserted mid-file, or repeating an existing title "
    "is refused by name; the live text under the same manifest is not",
    len(_ffz_r_append) == 1 and _ffz_r_append[0].startswith("span:") and "'planted freeze probe'" in _ffz_r_append[0]
    and len(_ffz_r_insert) == 1 and "'planted freeze probe'" in _ffz_r_insert[0]
    and len(_ffz_r_dup) == 1 and f"'{_ffz_spans[0].title}#" in _ffz_r_dup[0]
    and _ffz.refusals(_FFZ_SRC, _ffz_loose, {}) == [],
    f"{_ffz_r_append} {_ffz_r_insert} {_ffz_r_dup}",
)

_ffz_tight = dict(_FFZ_MAN, lines=_FFZ_SRC.count("\n"))
_ffz_in = _ffz_spans[0].first  # 0-based index of the line after span 0's R.section line
_ffz_grown = "".join(_ffz_lines[:_ffz_in] + ["# planted line\n"] + _ffz_lines[_ffz_in:])
_ffz_comment = next(i for i in range(_ffz_in, _ffz_close) if _ffz_lines[i].lstrip().startswith("# "))
_ffz_shrunk = "".join(_ffz_lines[:_ffz_comment] + _ffz_lines[_ffz_comment + 1:])
_ffz_r_grown = _ffz.refusals(_ffz_grown, _ffz_tight, {})
R.check(
    "null control (lines): one line added inside an existing span is refused on `lines` alone; "
    "one line removed passes, so the freeze never refuses a move down",
    len(_ffz_r_grown) == 1 and _ffz_r_grown[0].startswith("lines:")
    and _ffz.refusals(_ffz_shrunk, _ffz_tight, {}) == []
    and _ffz.refusals(_FFZ_SRC, _ffz_tight, {}) == [],
    f"{_ffz_r_grown} {_ffz.refusals(_ffz_shrunk, _ffz_tight, {})}",
)

_FFZ_SEAM = ("import sys\nfrom harness import Results\nR = Results()\n"
             'R.section("planted dhw span")\n'
             "from custom_components.heatpump_optimizer import dhw_planner as _p\n"
             'R.check("planted", _p is not None)\n'
             'sys.exit(R.close("SEAM"))\n')
_ffz_r_wrong = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {"tests/features_model.py": _FFZ_SEAM})
_ffz_pinned = dict(_FFZ_MAN, seam_pins={"tests/features_model.py": ["planted dhw span"]})
_ffz_r_hdr = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {"tests/features_dhw.py": "import features\n" + _FFZ_SEAM})
_ffz_r_name = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {"tests/features_misc.py": _FFZ_SEAM})
R.check(
    "null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; "
    "in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and "
    "a script named for no seam are refused",
    len(_ffz_r_wrong) == 1 and _ffz_r_wrong[0].startswith("seam:")
    and "tests/features_dhw.py" in _ffz_r_wrong[0]
    and _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {"tests/features_dhw.py": _FFZ_SEAM}) == []
    and _ffz.refusals(_FFZ_SRC, _ffz_pinned, {"tests/features_model.py": _FFZ_SEAM}) == []
    and len(_ffz_r_hdr) == 1 and _ffz_r_hdr[0].startswith("header:")
    and len(_ffz_r_name) == 1 and "named for no seam" in _ffz_r_name[0],
    f"{_ffz_r_wrong} {_ffz_r_hdr} {_ffz_r_name}",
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

sys.path.insert(0, str(_FFZ_ROOT / "tools" / "policy"))
import budget_raise_gate as _ffz_brg  # noqa: E402

_ffz_relaunder = json.dumps(dict(_FFZ_MAN, lines=_ffz_append.count("\n"),
                                 spans=_ffz.measure(_ffz_append)["spans"]), indent=1) + "\n"
_ffz_raises = _ffz_brg.file_raises(_ffz.MANIFEST, _FFZ_MAN_TEXT, _ffz_relaunder)
_ffz_rules = _ffz_brg.SCHEMA.get(_ffz.MANIFEST)
_ffz_down = json.dumps(dict(_FFZ_MAN, lines=_FFZ_MAN["lines"] - 1), indent=1) + "\n"
_ffz_pin = json.dumps(dict(_FFZ_MAN, seam_pins={"tests/features_model.py": [_ffz_spans[0].id]}), indent=1) + "\n"
_ffz_drop = json.dumps(dict(_FFZ_MAN, spans=_FFZ_MAN["spans"][1:]), indent=1) + "\n"
R.check(
    "null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry, `lines` a cap "
    "and `spans` and every `seam_pins` list frozen, so a span appended and the manifest re-recorded in the "
    "same diff is a raise on both, a new pin and a dropped span id are raises, `lines` re-recorded down is "
    "routine, and an unchanged manifest is none",
    _ffz.MANIFEST.endswith(_ffz_brg.SUFFIX) and _ffz_rules is not None
    and _ffz_brg.kind_of(_ffz_rules, ("lines",)) == _ffz_brg.MAX
    and _ffz_brg.kind_of(_ffz_rules, ("spans",)) == _ffz_brg.FROZEN
    and _ffz_brg.kind_of(_ffz_rules, ("seam_pins", "tests/features_model.py")) == _ffz_brg.FROZEN
    and any(": lines:" in r for r in _ffz_raises)
    and any(": spans:" in r for r in _ffz_raises)
    and len(_ffz_brg.file_raises(_ffz.MANIFEST, _FFZ_MAN_TEXT, _ffz_pin)) == 1
    and len(_ffz_brg.file_raises(_ffz.MANIFEST, _FFZ_MAN_TEXT, _ffz_drop)) == 1
    and _ffz_brg.file_raises(_ffz.MANIFEST, _FFZ_MAN_TEXT, _ffz_down) == []
    and _ffz_brg.file_raises(_ffz.MANIFEST, _FFZ_MAN_TEXT, _FFZ_MAN_TEXT) == [],
    f"rules {_ffz_rules}; {str(_ffz_raises)[:500]}",
)

sys.exit(R.close("ENTITY CHECKS"))
