#!/usr/bin/env python3
"""R12 D7 M1: holes in tests/structure.py's floor counters (counts, not timings).

Metric: the named structure.py budget row (dead_top_level_symbols,
dead_methods, name_kept_members, coordinator_private_reach,
import_cycle_modules, unloaded_package_imports) as ``structure.measure()``
computes it, on a temp COPY of the integration with one planted defect.

Each case runs three kinds of arm on fresh copies of the package:
  baseline  -- the tree as it is;
  control   -- the defect spelled the way the counter is meant to see it:
               the row MUST move (proves the harness and the counter work);
  hole:<x>  -- the same defect in a realistic respelling: the row does NOT
               move (the hole). Several respellings per case.
The count's key is structure.py's own row, read from ``measure()['metrics']``
of the production module; the planted rows are printed from its tables.

Run (from the repository root):
  PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case <name>
  PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --list
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (tolerance 0):
every row 0 at baseline (name_kept_members 37); control arms move; hole arms
do not. Machine: any Linux, stdlib only. Default stubs the rows no measured row reads
(seam cut, clones, class spans; see stub_unrelated); --full runs all of
measure() per arm (~30 s CPU each) and reads the same target rows.
Never edits the tree in place: every plant goes into tempfile.mkdtemp().
"""
import os

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

import argparse  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
import structure as S  # noqa: E402

PKG_REL = Path("custom_components") / "heatpump_optimizer"
TC = ("from __future__ import annotations\n\nfrom typing import TYPE_CHECKING, Any, cast\n\n"
      "if TYPE_CHECKING:\n    from .coordinator import HeatPumpOptimizerCoordinator\n\n")


def build(edits: dict) -> Path:
    """A temp copy of the package's .py files with ``edits`` applied.

    edits: rel -> str (new file / full replace) or list of (old, new) replaces,
    each old string required to occur exactly once.
    """
    tmp = Path(tempfile.mkdtemp(prefix="m1holes-"))
    src = ROOT / PKG_REL
    dst = tmp / PKG_REL
    for p in src.rglob("*.py"):
        q = dst / p.relative_to(src)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
    for rel, edit in edits.items():
        q = dst / rel
        if isinstance(edit, str):
            q.write_text(edit)
            continue
        text = q.read_text()
        for old, new in edit:
            if text.count(old) != 1:
                raise SystemExit(f"plant anchor not unique in {rel}: {old!r} x{text.count(old)}")
            text = text.replace(old, new)
        q.write_text(text)
    return tmp


class _NoTypes:
    computed: list = []

    def __init__(self, _pkg) -> None:
        pass


def stub_unrelated(metrics: list) -> None:
    """Default (no --full): stub the rows no measured row reads, so an arm costs seconds.

    ``measure()`` still runs its own code for every row named in ``metrics``:
    dead_top_level_symbols reads bound_references + dynamic_reference_audit,
    dead_methods/name_kept_members read ReceiverTypes + dead_members,
    coordinator_private_reach reads CoordinatorRoles + private_reach_sites,
    import_cycle_modules and unloaded_package_imports their own functions.
    None of them reads the seam cut, the clone census or the class spans.
    """
    S.seam_metrics = lambda *a, **k: {"seam_cut_total": 0, "seam_rows": [], "internal_call_edges": 0,
                                      "cross_edges": 0, "cross_seam_fraction": 0.0}
    S.duplicate_clones = lambda *a, **k: []
    S.in_function_copies = lambda *a, **k: []
    S.class_excess = lambda *a, **k: (0, {})
    if not {"dead_methods", "name_kept_members"} & set(metrics):
        S.ReceiverTypes = _NoTypes
        S.dead_members = lambda *a, **k: ([], [])


def measure(edits: dict) -> dict:
    tmp = build(edits)
    saved = S.REPO_ROOT, S.PACKAGE_DIR
    S.REPO_ROOT, S.PACKAGE_DIR = tmp, tmp / PKG_REL
    try:
        return S.measure()
    finally:
        S.REPO_ROOT, S.PACKAGE_DIR = saved
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# plants

LIVE_CLASS = '''"""Plant: a run tally."""


class RunTally:
    def __init__(self) -> None:
        self.total = 0.0

    def add(self, kwh: float) -> None:
        self.total += kwh

    def {name}(self) -> float:
        return round(self.total, 3)


def tally(values: list[float]) -> float:
    t = RunTally()
    for v in values:
        t.add(v)
    return t.total
'''

CLAMP = """

def {name}(power_kw: float, cap_kw: float) -> float:
    return min(max(power_kw, 0.0), cap_kw)
"""

PR_HEAD = TC + "from dataclasses import replace\nfrom functools import partial\n\n"

CASES = {
    # -- dead_top_level_symbols: a load from dead code counts as live --------
    "dead_top_from_dead_code": dict(
        metric="dead_top_level_symbols", table="dead_symbols", focus="plant_dt.py",
        control={"plant_dt.py": '"""Plant."""\n\n\nclass StaleWindow:\n    def __init__(self, start: float, end: float) -> None:\n'
                 '        self.start = start\n        self.end = end\n\n\ndef _depth_a(node):\n    return 0\n'},
        holes={
            "class_names_itself_in_its_body": {"plant_dt.py": '"""Plant."""\nfrom __future__ import annotations\n\n\nclass StaleWindow:\n'
                '    def __init__(self, start: float, end: float) -> None:\n        self.start = start\n        self.end = end\n\n'
                '    def __or__(self, other: StaleWindow) -> StaleWindow:\n        return StaleWindow(min(self.start, other.start), max(self.end, other.end))\n'},
            "two_dead_functions_call_each_other": {"plant_dt.py": '"""Plant."""\n\n\ndef _depth_a(node):\n'
                '    return 0 if node is None else 1 + _depth_b(node.child)\n\n\ndef _depth_b(node):\n'
                '    return 0 if node is None else 1 + _depth_a(node.child)\n'},
        }),
    # -- scope-blind resolution: a local/param of the same name keeps a dead symbol / unused import
    "scope_blind_name_load": dict(
        metric="dead_top_level_symbols,unloaded_package_imports", table="dead_symbols,unused_imports", focus="plant_sc.py",
        control={"plant_sc.py": '"""Plant."""\nfrom .tariff import threshold\n\n\ndef headroom(cap_kw: float, load_kw: float) -> float:\n'
                 '    return max(cap_kw - load_kw, 0.0)\n\n\ndef clip(power_kw: float, spare_kw: float, limit: float) -> float:\n    return min(power_kw, spare_kw, limit)\n'},
        holes={
            "param_named_like_symbol_and_import": {"plant_sc.py": '"""Plant."""\nfrom .tariff import threshold\n\n\n'
                'def headroom(cap_kw: float, load_kw: float) -> float:\n    return max(cap_kw - load_kw, 0.0)\n\n\n'
                'def clip(power_kw: float, headroom: float, threshold: float) -> float:\n    return min(power_kw, headroom, threshold)\n'},
        }),
    # -- HA convention names exempt by name, in any module / any class ---------
    "ha_convention_by_name": dict(
        metric="dead_top_level_symbols,dead_methods", table="dead_symbols,dead_methods", focus="plant_cv|datetime.py|const.py",
        control={"plant_cv.py": '"""Plant: a helper module, not a platform."""\n\n\nasync def async_setup_helpers(hass, entry) -> bool:\n    return True\n',
                 "plant_cv_cls.py": LIVE_CLASS.format(name="setup_done")},
        holes={
            "module_fn_named_async_setup_entry": {"plant_cv.py": '"""Plant: a helper module, not a platform."""\n\n\n'
                'async def async_setup_entry(hass, entry, async_add_entities) -> bool:\n    return True\n',
                "plant_cv_cls.py": LIVE_CLASS.format(name="async_setup")},
            "method_named_is_on_on_plain_class": {"plant_cv_cls.py": LIVE_CLASS.format(name="is_on")},
            "platform_dropped_from_PLATFORM_LIST": {"__init__.py": [("    Platform.SWITCH,\n    Platform.DATETIME,\n]",
                                                                 "    Platform.SWITCH,\n]")]},
        },
        fixed="scoped_ha_exemption"),
    # -- dead_methods / name_kept: a unique member kept by a builtin's method name
    "member_kept_by_external_type_name": dict(
        metric="dead_methods,name_kept_members,dead_top_level_symbols", table="dead_methods,name_kept,dead_symbols", focus="plant_ext.py",
        control={"plant_ext.py": LIVE_CLASS.format(name="rounded_total") + CLAMP.format(name="clamp_power")},
        holes={
            "dead_method_named_get": {"plant_ext.py": LIVE_CLASS.format(name="get") + CLAMP.format(name="clamp_power")},
            "dead_method_named_strip": {"plant_ext.py": LIVE_CLASS.format(name="strip") + CLAMP.format(name="clamp_power")},
            "dead_function_named_clip": {"plant_ext.py": LIVE_CLASS.format(name="rounded_total") + CLAMP.format(name="clip")},
        }),
    # -- unloaded_package_imports: any string word exempts a binding ---------
    "unloaded_import_named_in_any_string": dict(
        metric="unloaded_package_imports", table="unused_imports", focus="plant_ui.py",
        control={"plant_ui.py": '"""Plant: per-step price helpers."""\nfrom .tariff import threshold\n\n\ndef step(x: float) -> float:\n    return x\n'},
        holes={
            "docstring_mentions_the_word": {"plant_ui.py": '"""Plant: per-step price helpers; the threshold is the tariff\'s."""\n'
                'from .tariff import threshold\n\n\ndef step(x: float) -> float:\n    return x\n'},
            "log_message_mentions_the_word": {"plant_ui.py": '"""Plant: per-step price helpers."""\nimport logging\n\n'
                'from .tariff import threshold\n\n_LOGGER = logging.getLogger(__name__)\n\n\ndef step(x: float) -> float:\n'
                '    _LOGGER.debug("no threshold for %s", x)\n    return x\n'},
        }),
    # -- import graph / import census: edges spelled other than `from .m import`
    "import_edges_not_from_dot_module": dict(
        metric="import_cycle_modules,unloaded_package_imports", table="import_cycles,unused_imports", focus="plant_",
        control={"plant_a.py": '"""Plant."""\nfrom .plant_b import g\n\n\ndef f() -> int:\n    return g() + 1\n',
                 "plant_b.py": '"""Plant."""\nfrom .plant_a import f\nfrom .tariff import threshold\n\n\ndef g() -> int:\n    return 1\n\n\ndef h() -> int:\n    return f()\n'},
        holes={
            "absolute_self_import": {"plant_a.py": '"""Plant."""\nfrom .plant_b import g\n\n\ndef f() -> int:\n    return g() + 1\n',
                "plant_b.py": '"""Plant."""\nfrom custom_components.heatpump_optimizer.plant_a import f\n'
                              'from custom_components.heatpump_optimizer.tariff import threshold\n\n\ndef g() -> int:\n    return 1\n\n\ndef h() -> int:\n    return f()\n'},
            "deferred_import_by_call": {"plant_a.py": '"""Plant."""\nfrom .plant_b import g\n\n\ndef f() -> int:\n    return g() + 1\n',
                "plant_b.py": '"""Plant."""\nimport importlib\n\n\ndef g() -> int:\n    return 1\n\n\n'
                              'def h() -> int:\n    return importlib.import_module(".plant_a", __package__).f()\n'},
            "package_root_name_import": {"__init__.py": [("_LAZY_ATTRS = {", "from .plant_c import ROW_LIMIT  # noqa: E402\n\n_LAZY_ATTRS = {")],
                "plant_c.py": '"""Plant."""\nfrom . import HeatPumpOptimizerConfigEntry\n\nROW_LIMIT = 4\n\n\n'
                              'def entry_of(e: HeatPumpOptimizerConfigEntry) -> int:\n    return ROW_LIMIT\n'},
        }),
    # -- coordinator_private_reach: the role engine's binding forms ----------
    "private_reach_role_not_bound": dict(
        metric="coordinator_private_reach", table="private_reach", focus="plant_pr.py",
        control={"plant_pr.py": PR_HEAD + 'def _row_count(coord, now=None) -> int:\n    return len(coord._prices or ())\n\n\n'
                 'def schedule(coordinator: HeatPumpOptimizerCoordinator) -> Any:\n    return _row_count(coordinator)\n'},
        holes={
            "handed_on_through_partial": {"plant_pr.py": PR_HEAD + 'def _row_count(coord, now=None) -> int:\n    return len(coord._prices or ())\n\n\n'
                'def schedule(coordinator: HeatPumpOptimizerCoordinator) -> Any:\n    return partial(_row_count, coordinator)\n'},
            "handed_to_executor_job": {"plant_pr.py": PR_HEAD + 'def _row_count(coord, now=None) -> int:\n    return len(coord._prices or ())\n\n\n'
                'async def schedule(hass, coordinator: HeatPumpOptimizerCoordinator) -> Any:\n'
                '    return await hass.async_add_executor_job(_row_count, coordinator)\n'},
            "annotated_local": {"plant_pr.py": PR_HEAD + 'def rows(hass, entry_id: str) -> int:\n'
                '    coord: HeatPumpOptimizerCoordinator = hass.data["heatpump_optimizer"][entry_id]\n    return len(coord._prices or ())\n'},
            "cast_local": {"plant_pr.py": PR_HEAD + 'def rows(hass, entry_id: str) -> int:\n'
                '    coord = cast("HeatPumpOptimizerCoordinator", hass.data["heatpump_optimizer"][entry_id])\n    return len(coord._prices or ())\n'},
            "tuple_unpacked_runtime_data": {"plant_pr.py": PR_HEAD + 'def rows(entry) -> int:\n'
                '    coord, options = entry.runtime_data, entry.options\n    return len(coord._prices or ()) + len(options)\n'},
            "entity_coordinator_hop": {"plant_pr.py": PR_HEAD + 'def rows(entities: list[Any]) -> int:\n'
                '    return sum(len(ent.coordinator._prices or ()) for ent in entities)\n'},
        }),
    "private_reach_ctx_slot_write": dict(
        metric="coordinator_private_reach", table="private_reach", focus="plant_pw.py",
        control={"plant_pw.py": PR_HEAD + 'def poke(coord: HeatPumpOptimizerCoordinator, prices: list) -> None:\n    coord._prices = prices\n'},
        holes={
            "foreign_write_of_ctx": {"plant_pw.py": PR_HEAD + 'def poke(coord: HeatPumpOptimizerCoordinator, config: dict) -> None:\n'
                '    coord._ctx = replace(coord._ctx, _config=config)\n'},
            "foreign_delete_of_ctx": {"plant_pw.py": PR_HEAD + 'def poke(coord: HeatPumpOptimizerCoordinator) -> None:\n    del coord._ctx\n'},
        }),
}


def rows(result: dict, table: str, focus: str) -> list:
    out = []
    for t in table.split(","):
        for row in result["tables"].get(t, []):
            if any(f in repr(row) for f in focus.split("|")):
                out.append((t, row))
    return out


# Modules Home Assistant itself imports and reads a convention name off: the
# integration's __init__, the platforms it forwards (PLATFORM_LIST), and the
# by-name discoveries (config_flow, diagnostics, repairs).
def ha_loaded_modules() -> set:
    import ast
    init = ast.parse((S.PACKAGE_DIR / "__init__.py").read_text())
    plats = {n.attr.lower() for node in init.body if isinstance(node, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "PLATFORM_LIST" for t in node.targets)
             for n in ast.walk(node.value) if isinstance(n, ast.Attribute)}
    return {"__init__", "config_flow", "diagnostics", "repairs"} | plats


def scoped_ha_exemption() -> None:
    """The counter fixed in memory: a convention name is exempt only in a module HA loads."""
    def is_dead_symbol(key, bound, exempt):
        mod = Path(key[0]).stem
        conv = key[1] in S.HA_CONVENTION_NAMES and mod in ha_loaded_modules()
        return not conv and key not in bound and key not in exempt
    S.is_dead_symbol = is_dead_symbol


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=sorted(CASES))
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-baseline", action="store_true")
    ap.add_argument("--full", action="store_true", help="run every row of measure() (slow)")
    a = ap.parse_args()
    if a.list or not a.case:
        print("\n".join(sorted(CASES)))
        return 0
    case = CASES[a.case]
    metrics = case["metric"].split(",")
    if not a.full:
        stub_unrelated(metrics)
    t0, c0 = time.time(), time.process_time()
    arms = ([("baseline", {})] if not a.no_baseline else []) + [("control", case["control"])] + \
        [(f"hole:{k}", v) for k, v in case["holes"].items()]
    for arm, edits in arms:
        r = measure(edits)
        vals = " ".join(f"{m}={r['metrics'][m]}" for m in metrics)
        print(f"RESULT case={a.case} arm={arm} {vals}")
        for t, row in rows(r, case["table"], case["focus"]):
            print(f"    row {t}: {row}")
        sys.stdout.flush()
    if case.get("fixed"):
        saved = S.is_dead_symbol
        globals()[case["fixed"]]()
        for arm, edits in arms:
            r = measure(edits)
            print(f"RESULT case={a.case} arm={arm}+counter_fixed_in_memory:{case['fixed']} "
                  + " ".join(f"{m}={r['metrics'][m]}" for m in metrics))
            for t, row in rows(r, case["table"], case["focus"]):
                print(f"    row {t}: {row}")
        S.is_dead_symbol = saved
    tf = time.process_time() - c0
    print(f"RESULT thread_factor={tf / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0  (not read: counts are load-immune)")
    print(f"# wall {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
