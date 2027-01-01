"""The finiteness sweep: a non-finite persisted leaf never reaches live state.

The class this closes: a non-finite (invalid) value in a persisted store is
installed onto the live/learned model. The round-5 fix (#1296/#1345) guarded
four named seams; the fifth — ``DhwProfileLearner.apply_cooling_rate`` — and its
sibling (``DefrostDerate.from_dict``'s ``duty`` grid) are the round-6 findings
(#1379, #1380). Guards placed per seam guard the seam a harness showed, while
the next sibling in the same store dict stays open.

The fix is one store-load boundary — ``QuarantiningStore.async_load`` scrubs
non-finite numeric leaves to ``None``, the loaders' absent-data default — and
this test is the property instrument that holds it closed. It has two arms:

**Arm 1 — the boundary set is derived from the tree, never carried.** The seam
set is every ``QuarantiningStore(...)`` construction in the package, found by
AST walk (the command below is the enumeration, not a list). Two assertions
make a new seam unable to escape silently:

* No raw ``Store(...)`` is constructed anywhere in the package — every store
  funnels through the boundary, so a store added on the raw class is refused.
* The number of loaders the reach arm drives equals the number of boundaries —
  a store added with no loader in this sweep leaves the counts unequal and the
  sweep refuses.

**Arm 2 — the reach sweep.** For every store, the healthy payload's numeric
leaves are substituted one at a time with each of the nine non-finite spellings
(``nan``/``+-inf``, the strings ``"NaN"``/``"Infinity"``/``"-Infinity"`` that
``float()`` turns into them, and the overflow/underflow floats). These are driven
through the **real** loader, and nothing non-finite may be reachable from
``_thermal_params`` (what the solver reads) or the published payload.

Null controls: the healthy payload through the same loaders reaches nothing
non-finite (the count is a property of the corrupt input, not of the load
path). A finite leaf below ``store.ABSURD`` is *not* scrubbed, so the boundary
refuses only what is non-finite or of a magnitude no writer produces.

**Arm 4 -- the class sweep (round 9, class P1).** Every leaf kind, every
container, and every int-like dict key is covered. Every store is populated
through its real saver at an aware clock with a configured zone (Home
Assistant's state; the hastub's default is neither). After the real loaders and
consumers run, an oracle checks everything the coordinator owns: no raise, and
nothing new that is non-finite, naive, of absurd magnitude, or text/container
where the healthy load held a number. The substitution and seeding rules are the
round-9 P1 RCA's, measured over the eleven judged instances its narrower
predecessors were green on.

**Arm 5 -- the store version seam (#1740).** Over Arm 1's construction set,
every store names its own version constant (no literal, none shared). Each
store is seeded at its own version (the control), one below it (a bump: the
migration hook), and one above it (a downgrade). Read through its real loader,
it surfaces each mismatch as a WARNING and a ``store_version`` repair issue. A
store read at a version above 1 overrides the default migration hook, so a
bump without a migration fails here.

**I1 pins (round 9, F9.1).** Five guards live outside the boundary above, each
correct already and each invisible to every closure script if deleted. They make
a direct call of the production symbol, not a store sweep, because I1 is
mutation-invisibility rather than a boundary defect.

Run (from the repository root):
    PYTHONPATH=tests/hastub python3 tests/finite_boundary.py
"""
from __future__ import annotations

import asyncio
import ast
import dataclasses
import datetime as _dt
import itertools
import json
import logging
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

for _t in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_t, "1")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests" / "hastub"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))

import numpy as np  # noqa: E402

from harness import record_owner, LEARNERS_CODE, learners_of, Results, FakeHass, FakeEntry, FakeState  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer import coordinator as _coord_mod  # noqa: E402
from heatpump_optimizer import store as _store  # noqa: E402
from heatpump_optimizer import store_schema as _store_schema  # noqa: E402
from heatpump_optimizer import price_tiles as _price_tiles_mod  # noqa: E402
from heatpump_optimizer import price_model as _price_model  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore, _sanitize  # noqa: E402
from homeassistant.util import dt as _dt_util  # noqa: E402
from homeassistant.helpers import storage as _storage  # noqa: E402

logging.disable(logging.CRITICAL)

R = Results("finite store-load boundary")
ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "heatpump_optimizer"
ENTRY_ID = "test_entry"

NONFINITE = [
    float("nan"), float("inf"), float("-inf"),
    "NaN", "Infinity", "-Infinity", 1e309, -1e309, 1e308,
]
#: Round 8 (#1518): a leaf that is not a number at all. The boundary above
#: passes it through by design (it is not non-finite), so the loader behind
#: it owns the refusal; ``"12,5"`` is the decimal-comma hand edit that took
#: every refresh down through ``MonthlyLedger.line``.
WRONG_TYPE = ["not_a_number", "12,5", [1.0, 2.0], {"k": 1.0}]
SUBSTITUTES = NONFINITE + WRONG_TYPE


# ---------------------------------------------------------------------------
# Arm 1 — the seam set is derived, not carried
# ---------------------------------------------------------------------------

#: The boundary's class and every subclass, read off the module that owns them,
#: so a store with its own migration is a boundary without being named here.
_QUARANTINE_CLASSES = frozenset(
    name for name, obj in vars(_store).items()
    if isinstance(obj, type) and issubclass(obj, QuarantiningStore)
)


def _boundary_sites(pkg: Path | None = None, root: Path | None = None) -> tuple[list[str], list[str]]:
    """Every ``QuarantiningStore(...)`` construction, and every reach for a raw ``Store``.

    The enumeration rule: walk the package's AST. A ``Call`` whose callee is the
    bare name ``QuarantiningStore`` or a subclass the store module defines is a
    store-load boundary. ``store.py`` alone may name Home Assistant's ``Store``,
    and only to import it unaliased and to base a top-level quarantine class on
    it. Any other mention is raw, whatever the code does with it, so no alias
    has to be followed. That includes a name, an attribute, an import, or a
    string with ``Store`` as one of its dotted parts, and outside ``store.py``
    any import or string of its module. A comment or a docstring's prose is neither.
    Residue: reflection that writes neither the class's name nor its module's
    (``__mro__``, a name joined at run time, source text handed to ``exec``).
    """
    pkg = PKG if pkg is None else pkg
    root = ROOT if root is None else root
    module = "homeassistant.helpers.storage"

    def names_store(node: ast.AST) -> bool:
        if isinstance(node, ast.Constant):
            return isinstance(node.value, str) and "Store" in node.value.replace(":", ".").split(".")
        return "Store" in (getattr(node, "id", None), getattr(node, "attr", None)) or (
            isinstance(node, ast.alias) and node.name == "Store")

    def names_module(node: ast.AST) -> bool:
        if isinstance(node, ast.ImportFrom):
            return node.module == module or (
                node.module == "homeassistant.helpers" and any(a.name == "storage" for a in node.names))
        return module in (getattr(node, "name", None), getattr(node, "value", None))

    quarantined: list[str] = []
    raw: list[str] = []
    for path in sorted(pkg.rglob("*.py")):
        rel = str(path.relative_to(root))
        tree = ast.parse(path.read_text(), filename=str(path))
        owner = path == pkg / "store.py"
        allowed: set[ast.AST] = set()
        for node in tree.body if owner else ():
            if isinstance(node, ast.ImportFrom) and node.module == module:
                allowed |= {a for a in node.names if a.asname is None}
            elif isinstance(node, ast.ClassDef) and node.name in _QUARANTINE_CLASSES:
                allowed |= {b.value if isinstance(b, ast.Subscript) else b for b in node.bases}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                    and node.func.id in _QUARANTINE_CLASSES:
                quarantined.append(f"{rel}:{node.lineno}")
            if node not in allowed and (names_store(node) or (not owner and names_module(node))):
                raw.append(f"{rel}:{node.lineno}")
    return quarantined, raw


_quarantined, _raw = _boundary_sites()
R.check(
    "no raw Store() is constructed outside the quarantine boundary",
    not _raw,
    f"raw={_raw}",
)
R.check(
    "the boundary set is non-empty (a rename erasing it must fail)",
    len(_quarantined) > 0,
    "the AST walk found no QuarantiningStore(...) construction",
)


def _check_boundary_spellings() -> list[str]:
    """Every planted route to a raw Store must be listed, and no null control may be."""
    import tempfile

    imp = "from homeassistant.helpers.storage import Store\n"
    mod = "from homeassistant.helpers import storage\n"
    call = "X = {}(None, 1, 'a')\n"
    base = imp + "class QuarantiningStore(Store[dict]):\n    pass\n"
    # Each plant is a package of its own. The one-arm plants name nothing any
    # other arm of the rule reads, so an arm dropped is a plant missed.
    plants: dict[str, dict[str, str]] = {
        "bare": {"a": imp + call.format("Store")},
        "attr": {"a": mod + call.format("storage.Store")},
        "dotted": {"a": "import homeassistant.helpers.storage\n"
                        + call.format("homeassistant.helpers.storage.Store")},
        "mod_alias": {"a": "import homeassistant.helpers.storage as st\n" + call.format("st.Store")},
        "sym_alias": {"a": "from homeassistant.helpers.storage import Store as _S\n" + call.format("_S")},
        "subclass": {"a": imp + "class _Raw(Store):\n    pass\n" + call.format("_Raw")},
        "sub_trans": {"a": imp + "class _R1(Store):\n    pass\nclass _R2(_R1):\n    pass\n" + call.format("_R2")},
        "sub_quarantine_name": {"a": imp + "class QuarantiningStore(Store):\n    pass\n"
                                         + call.format("QuarantiningStore")},
        "sub_in_function": {"a": imp + "def f():\n    class _L(Store):\n        pass\n    return _L(None, 1, 'a')\n"},
        "typed": {"a": imp + call.format("Store[dict]")},
        "assigned": {"a": mod + "S = storage.Store\n" + call.format("S")},
        "tuple": {"a": imp + "S, T = Store, 1\n" + call.format("S")},
        "conditional": {"a": imp + "S = Store if True else None\n" + call.format("S")},
        "boolean_callee": {"a": imp + call.format("(Store or None)")},
        "class_attr": {"a": imp + "class K:\n    cls = Store\n    def f(self):\n        return self.cls(None, 1, 'a')\n"},
        "self_attr": {"a": imp + "class K:\n    def f(self):\n        self._s = Store\n        return self._s(None, 1)\n"},
        "default": {"a": imp + "def f(cls=Store):\n    return cls(None, 1, 'a')\n"},
        "partial": {"a": imp + "from functools import partial\nX = partial(Store, None, 1)('a')\n"},
        "getattr": {"a": mod + "X = getattr(storage, 'Store')(None, 1, 'a')\n"},
        "sibling_import_alias": {"b": "from homeassistant.helpers.storage import Store as _S\n",
                                 "a": "from .b import _S\n" + call.format("_S")},
        "sibling_assigned": {"b": imp + "RawStore = Store\n", "a": "from . import b\n" + call.format("b.RawStore")},
        "sibling_alias_subclass": {"b": "from homeassistant.helpers.storage import Store as _S\n",
                                   "a": "from .b import _S\nclass _R(_S):\n    pass\n" + call.format("_R")},
        # one arm each: the class by name, attribute, import and string
        "only_name": {"a": "from .store import *\n" + call.format("Store")},
        "only_attr": {"a": "from homeassistant import helpers\n" + call.format("helpers.storage.Store")},
        "only_import": {"a": "from .store import Store as _S\n" + call.format("_S")},
        "only_string": {"a": "from . import store\nX = getattr(store, 'Store')(None, 1, 'a')\n"},
        "only_dotted_string": {"a": "from operator import attrgetter\nimport homeassistant.helpers as h\n"
                                    "X = attrgetter('storage.Store')(h)(None, 1, 'a')\n"},
        "only_colon_string": {"a": "import pkgutil\nX = pkgutil.resolve_name(\n"
                                   "    'homeassistant.helpers.storage:Store')(None, 1, 'a')\n"},
        # one arm each: the module, its class spelt at run time
        "only_module_star": {"a": "from homeassistant.helpers.storage import *\n"},
        "only_module_from": {"a": mod + "X = getattr(storage, 'St' + 'ore')(None, 1, 'a')\n"},
        "only_module_import": {"a": "import homeassistant.helpers.storage as s\nX = getattr(s, 'St' + 'ore')(None, 1)\n"},
        "only_module_string": {"a": "from importlib import import_module\n"
                                    "X = import_module('homeassistant.helpers.storage')\n"},
        # store.py itself: the import and the quarantine base, nothing else
        "owner_call": {"store": base + call.format("Store")},
        "owner_alias": {"store": base + "RawStore = Store\n"},
        "owner_import_alias": {"store": base + "from homeassistant.helpers.storage import Store as RawStore\n"},
        "owner_other_module": {"store": base + "from .b import Store\n"},
        "owner_subclass": {"store": base + "class _Raw(Store):\n    pass\n"},
        "owner_nested": {"store": base + "def f():\n    class QuarantiningStore(Store):\n        pass\n"},
        "owner_namesake": {"store": base, "sub/store": base},
    }
    nulls: dict[str, dict[str, str]] = {
        "owner": {"store": base + "from homeassistant.helpers.storage import UnsupportedStorageVersionError\n"
                                + call.format("QuarantiningStore")},
        "owner_plain_base": {"store": imp + "class QuarantiningStore(Store):\n    pass\n"
                                      + call.format("QuarantiningStore")},
        "quarantined": {"a": "from .store import QuarantiningStore as _Q\nclass _Mine(dict):\n    pass\nX = _Mine()\n"},
        "prose": {"a": '"""The Store. Its module, homeassistant.helpers.storage, is store.py\'s."""\n'
                       "from homeassistant.helpers import selector\nfrom .b import storage\n"
                       "X = {'Stores': selector, 'storage': storage}\n"},
    }
    bad: list[str] = []
    with tempfile.TemporaryDirectory() as td:
        for name, modules in {**plants, **nulls}.items():
            pkg = Path(td) / name
            for stem, src in modules.items():
                path = pkg / f"{stem}.py"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(src)
            quarantined, raw = _boundary_sites(pkg, pkg)
            if bool(raw) != (name in plants):
                bad.append(f"{'missed' if name in plants else 'false_pos'}:{name}")
            if name in nulls and bool(quarantined) != name.startswith("owner"):
                bad.append(f"quarantined:{name} {quarantined}")
    return bad


_boundary_bad = _check_boundary_spellings()
R.check(
    "boundary Arm 1 refuses every route to a raw Store outside store.py's import and quarantine base "
    "(null controls pass)",
    not _boundary_bad,
    f"bad={_boundary_bad}",
)


# ---------------------------------------------------------------------------
# The boundary refuses non-finite and preserves finite (unit level)
# ---------------------------------------------------------------------------

_SANITIZE_CASES = {
    "nan": float("nan"), "inf": float("inf"), "-inf": float("-inf"),
    "str-nan": "NaN", "str-inf": "Infinity", "str--inf": "-Infinity",
}
for _name, _bad in _SANITIZE_CASES.items():
    _scrubbed = _sanitize({"leaf": _bad, "nested": [[_bad], {"k": _bad}]})
    R.check(
        f"the boundary quarantines {_name} at every depth",
        _scrubbed == {"leaf": None, "nested": [[None], {"k": None}]},
        f"scrubbed={_scrubbed!r}",
    )

_finite_payload = _sanitize({"rate": 0.3, "big": 9.9e14, "label": "abc", "zero": 0.0, "flag": True, "n": 7,
                            "3": 1.0, "-2": 2.0})
R.check(
    "a finite payload round-trips unchanged (no over-refusal)",
    _finite_payload == {"rate": 0.3, "big": 9.9e14, "label": "abc", "zero": 0.0, "flag": True, "n": 7,
                        "3": 1.0, "-2": 2.0},
    f"kept={_finite_payload!r}",
)
_absurd = _sanitize({"f": 1e300, "i": 2 ** 64, "j": 10 ** 400, "s": "1e300", "1000000000000000": 1.0,
                     "k": [-1e15]})
R.check(
    "the boundary quarantines an absurd magnitude as it does a non-finite (class P1)",
    _absurd == {"f": None, "i": None, "j": None, "s": None, "k": [None]},
    f"scrubbed={_absurd!r}",
)
# The int arm's bound is inclusive, as the float arm's (``-1e15`` above):
# an int of magnitude exactly ``ABSURD`` is poisoned, one below is kept.
_int_edge = _sanitize({"at": int(_store.ABSURD), "neg": -int(_store.ABSURD), "below": int(_store.ABSURD) - 1})
R.check(
    "an int of magnitude exactly ABSURD is quarantined and one below is kept (the int bound is inclusive)",
    _int_edge == {"at": None, "neg": None, "below": int(_store.ABSURD) - 1},
    f"scrubbed={_int_edge!r}",
)
# The shortest instant leaf, ``YYYY-MM-DDTHH:MM`` (16 characters), is bounded
# beyond the clock and kept inside it. A date-only day key is no instant.
_bi_bound = _dt.datetime(2026, 1, 1, tzinfo=_dt.timezone.utc)
_bi_got = [_store._bound_instants(v, _bi_bound, "probe")
           for v in ("2030-01-01T00:00", "2025-06-01T12:00", "2030-01-01")]
R.check(
    "a minute-precision stamp (16 characters) beyond the clock is bounded; inside it, "
    "and a date-only key, are kept",
    _bi_got == ["2026-01-01T00:00:00", "2025-06-01T12:00", "2030-01-01"],
    f"bounded={_bi_got!r}",
)


# ---------------------------------------------------------------------------
# Arm 2 — the reach sweep, real loaders, real live-model scan
# ---------------------------------------------------------------------------

def _build_coord() -> HeatPumpOptimizerCoordinator:
    hass = FakeHass()
    cfg = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 180.0,
        # A displace sink: without one the stored curve learner is not loaded.
        const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
        # System identification on: without it a stored armed phase is refused.
        const.CONF_SYSID_ENABLED: True,
    }
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))


def _solve_prices_are_finite() -> None:
    """The solve's own price terms carry no per-step guard (#4708).

    ``dhw_planner._plan_dhw_min_cost`` and ``optimizer``'s terminal
    ``row_cost`` divide the horizon's prices by a COP without one. The
    coordinator guarantees them finite prices; this drives that guarantee over
    every input it is built from: the published rows, the tail past them, the
    risk sigma, the grid-fee entity and the export-price entity.
    """
    now = _dt.datetime(2026, 12, 1, tzinfo=_dt.timezone.utc)
    bads = (None, "n/a", *(float(t) for t in ("nan", "inf", "-inf")), "NaN", "Infinity", True)
    got: dict[str, tuple[bool, bool, bool]] = {}
    wired: dict[str, tuple[float, int, bool]] = {}
    # The control ``0.5`` proves each input is wired: the fee moves the price,
    # the trained prior fills the tail with a sigma.
    for bad in (0.5, *bads):
        for at in (0, 5):
            coord = _build_coord()
            coord._price_model.days = [60] * len(coord._price_model.days)
            coord._price_model.residual_var = [[0.04] * 24 for _ in coord._price_model.residual_var]
            coord.hass.states.set("sensor.fee", FakeState(str(bad), attributes={"unit_of_measurement": "SEK/kWh"}))
            coord._config = EntryConfig.from_mapping({
                **coord.entry.data,
                const.CONF_GRID_FEE_MODE: "entity",
                const.CONF_GRID_FEE_ENTITY: "sensor.fee",
                const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.fee",
                const.CONF_PV_EXPORT_PRICE: bad,
            })
            coord._prices = [
                {"starts_at": (now + _dt.timedelta(hours=h)).isoformat(), "total": bad if h == at else 1.0 + h / 24}
                for h in range(24)
            ]
            series = coord._price_series(192, now, 0)  # 48 h of quarters, 24 h published
            finite = series is None or all(np.isfinite(np.asarray(x, dtype=float)).all() for x in series)
            got[f"{bad!r}@{at}"] = (series is None, finite, math.isfinite(coord._pv_export_price()))
            if series is not None:
                wired[f"{bad!r}@{at}"] = (float(series[0][1]), int(series[1].sum()), float(series[2].max()) > 0.0)
    R.check(
        "a non-finite price, fee or export price never reaches the solve's price series (#4708)",
        all(finite and export for _, finite, export in got.values()),
        repr(got),
    )
    R.check(
        "and that drive reaches the fee, the tail and its sigma, and refuses where no price covers now (#4708)",
        wired == {
            "0.5@0": (0.5 + 0.5, 96, True), "0.5@5": (1.0 + 0.5, 96, True),
            # the dropped hour is covered by the row before it
            **{f"{bad!r}@5": (1.0, 96, True) for bad in bads},
        },
        repr(wired),
    )


async def _keep_a_kill(coord):
    """The pace of a computer that had one solve killed, as the coordinator stores it."""
    from heatpump_optimizer import boost, solve_gate, work
    solve_gate.gate_for(coord).pace = work.Pace(150000.0, 30.0, 1, 1, 2)
    await boost.keep_pace(coord.hass, coord.entry.entry_id, solve_gate.gate_for(coord))


def _healthy_payloads() -> dict[str, dict]:
    _storage._DISK.clear()
    _storage.SAVE_COUNTS.clear()
    coord = _build_coord()
    run = asyncio.run
    # A fresh coordinator persists an EMPTY ledger month map and draw
    # reservoir, so the sweep had no leaf to corrupt there and #1518's month
    # leaves went undriven. Book one line, one month mean and one draw
    # through the real writers, so those leaves exist to substitute.
    _when = _dt.datetime(2026, 1, 15, 12, 0, 0)
    coord._ledger.add(_when, "savings_baseline", kwh=2.0, sek=3.0)
    coord._ledger.observe_meta_mean(_when, "spot_price", 1.25)
    coord._ledger.observe_meta_mean(_when, "scenario_live_start", float(_when.timestamp()))
    coord._ledger.observe_meta_mean(_when, "scenario_backfill_basis", 123456.0)
    coord._dhw_learner.draw_stats.reservoirs["morning"] = [1.5, 2.5]
    run(learners_of(coord).async_save())
    run(coord._async_save_price_model())
    # #1512: the peak tracker persists its dated peaks in the accuracy store.
    # Seed three closed windows on two days so the sweep corrupts real peak
    # leaves and the shape arm below has labels to break.
    _tariff = coord._capacity_tariff()
    for _hour, _kw in ((6, 9.0), (7, 8.0), (30, 7.0), (31, 3.0)):
        coord._peak_tracker.observe(
            _dt.datetime(2026, 1, 1) + _dt.timedelta(hours=_hour), _kw, _tariff
        )
    run(coord._async_save_accuracy())
    run(coord._async_save_energy_totals())
    run(coord._async_save_manual_plan())
    run(coord._async_save_snapshots())
    run(coord._async_save_ledger())
    run(coord._dhw_learner.async_save_profile())
    run(coord._dhw_learner.async_save_draws())
    # Legionella's async_save is a no-op until a cycle has completed, so a
    # fresh coordinator persists nothing for it and the sweep would skip the
    # store's numeric leaf (``last_attempt_peak``). Seed one completed cycle
    # so that leaf is exercised like every other store's.
    coord._legionella.last_cycle = _dt.datetime(2026, 1, 1, 12, 0, 0)
    coord._legionella.attempt = _dt.datetime(2026, 1, 1, 12, 0, 0)
    coord._legionella.attempt_peak = 2.0
    run(coord._legionella.async_save())
    try:
        from heatpump_optimizer import boost, away
        run(boost.persist(coord))
        run(away.persist_override(coord, coord._away_state))
        run(boost.set_hybrid_source(coord, {"hybrid_source_enabled": True}, enabled=False, manual=True))
        run(_keep_a_kill(coord))
    except Exception as exc:  # pragma: no cover - diagnostic only
        print("note: boost/away persist skipped: %r" % (exc,))
    try:
        from heatpump_optimizer import pump_arbiter
        held = pump_arbiter.state_for(coord)
        held.written["dhw_setpoint"] = (55.0, _dt.datetime(2026, 1, 1, 12, 0, 0))
        run(pump_arbiter._persist(coord))
    except Exception as exc:  # pragma: no cover - diagnostic only
        print("note: pump_arbiter persist skipped: %r" % (exc,))
    from heatpump_optimizer import duty_switch
    duty_switch.record_for(coord).learner.directions["dhw_space"].book(
        _dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=_dt.timezone.utc), True, 480.0)
    # The learned hot-water approach's record (R11-OUTSIDE-DHW-APPROACH-LEARNER): samples, flag, tally.
    from heatpump_optimizer import dhw_approach
    duty_switch.record_for(coord).learner.approach = dhw_approach.Approach(
        (dhw_approach.Sample(12.0, True, False),), True, 1)
    run(duty_switch._persist(duty_switch.record_for(coord)))
    from heatpump_optimizer import off_restore
    _off = run(off_restore._armed_record(coord.hass, coord.entry))
    _off.armed.update({"heat_curve": None, "stand_in": 21.5})
    run(off_restore._save(_off))
    run(_save_room_history(coord))
    run(_save_fault_log(coord))
    run(_save_slab_state(coord))
    run(_save_tank_memory(coord))
    run(_save_room_source(coord))
    run(_save_notifier(coord))
    run(_save_debug(coord))
    from heatpump_optimizer import scenario_offer
    run(scenario_offer.async_mark_declined(coord.hass))
    disk = {k: json.loads(v) for k, v in _storage._DISK.items()}
    _storage._DISK.clear()
    _storage.SAVE_COUNTS.clear()
    return disk


def _leaf_paths(obj, path=()):
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(_leaf_paths(v, path + (k,)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(_leaf_paths(v, path + (i,)))
    else:
        out.append((path, obj))
    return out


def _set_path(obj, path, value):
    cur = obj
    for step in path[:-1]:
        cur = cur[step]
    cur[path[-1]] = value


_SKIP_TYPES = (str, bytes, bool, int, float, type(None))
_SEEN: set = set()


def _kind(obj) -> str:
    """``number`` for a real number, else the container or scalar kind."""
    if isinstance(obj, bool) or obj is None:
        return "other"
    if isinstance(obj, (int, float, np.integer, np.floating)):
        return "number"
    return "text" if isinstance(obj, str) else type(obj).__name__


def _walk_nonfinite(obj, label, depth=0, out=None, kinds=None):
    if out is None:
        out = []
    if kinds is not None:
        kinds[label] = _kind(obj)
    if depth > 5 or id(obj) in _SEEN:
        return out
    _SEEN.add(id(obj))
    if isinstance(obj, bool) or obj is None:
        return out
    if isinstance(obj, float):
        if not math.isfinite(obj):
            out.append(label)
        return out
    if isinstance(obj, (int, str, bytes)):
        return out
    if isinstance(obj, np.floating):
        if not math.isfinite(float(obj)):
            out.append(label)
        return out
    if isinstance(obj, np.ndarray):
        try:
            if obj.size and not np.all(np.isfinite(obj.astype(float))):
                out.append(label)
        except (TypeError, ValueError):
            pass
        return out
    if isinstance(obj, dict):
        for k, v in list(obj.items())[:80]:
            _walk_nonfinite(v, f"{label}[{k}]", depth + 1, out, kinds)
        return out
    if isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj[:80]):
            _walk_nonfinite(v, f"{label}[{i}]", depth + 1, out, kinds)
        return out
    if dataclasses.is_dataclass(obj):
        for f in dataclasses.fields(obj):
            _walk_nonfinite(getattr(obj, f.name, None), f"{label}.{f.name}", depth + 1, out, kinds)
        return out
    if hasattr(obj, "__dict__") and not callable(obj):
        mod = type(obj).__module__
        if mod.startswith("homeassistant") or mod.startswith("aiohttp"):
            return out
        for k, v in list(vars(obj).items())[:120]:
            if k.startswith("__"):
                continue
            _walk_nonfinite(v, f"{label}.{k}", depth + 1, out, kinds)
    return out


def _scan_model(coord, kinds=None):
    global _SEEN
    _SEEN = set()
    _SEEN.add(id(coord))
    _SEEN.add(id(coord.hass))
    _SEEN.add(id(coord.entry))
    _SEEN.add(id(getattr(coord, "_ctx", None)))
    return _walk_nonfinite(coord._thermal_params, "params", kinds=kinds)


def _type_drift(healthy_kinds, mutant_kinds):
    """Labels a healthy load held as a number and the mutant load holds as
    text or a container -- a wrong-type leaf the loader installed live."""
    return sorted(
        label for label, kind in mutant_kinds.items()
        if healthy_kinds.get(label) == "number" and kind not in ("number", "other")
    )


R.check(
    "the type-drift reader flags a number that loaded as text (its own control)",
    _type_drift({"p.x": "number", "p.y": "number"}, {"p.x": "text", "p.y": "number"}) == ["p.x"],
    "the reader under the reach arm's type check returned the wrong labels",
)


_RAISED = "<build_data_dict raised>"


def _scan_published(coord):
    try:
        pub = coord._build_data_dict()
    except Exception:
        return [_RAISED]
    global _SEEN
    _SEEN = set()
    return _walk_nonfinite(pub, "data")


#: The notifier's live state per coordinator, as the loader below installs it
#: and the saver writes it back (the notifier itself holds it per entry).
_NOTIFIERS: "weakref.WeakKeyDictionary[object, object]" = __import__("weakref").WeakKeyDictionary()


def _notifier_for(coord):
    from heatpump_optimizer.notifier import Notifier
    held = _NOTIFIERS.get(coord)
    if held is None:
        held = _NOTIFIERS[coord] = Notifier(
            coord.hass, coord.entry.entry_id, lambda coro: coro.close())
    return held


async def _load_notifier(coord):
    await _notifier_for(coord).async_load()


async def _save_notifier(coord):
    held = _notifier_for(coord)
    if not held._sent:  # a seed: one standing condition and a receipt
        held._sent = {"plan_stale": "stale", "receipt": "2026-01"}
    await held._async_save()


#: The debug collector, held where the production module keeps it per
#: coordinator, so the class sweep (Arm 4) reads what its loader installed.
def _debug_for(coord):
    from heatpump_optimizer import debugger
    held = debugger.collector_for(coord)
    if held is None:
        held = debugger._COLLECTORS[coord] = debugger.DebugCollector(
            coord.hass, coord.entry.entry_id, lambda coro: coro.close())
    return held


async def _load_debug(coord):
    await _debug_for(coord).async_load()


async def _save_debug(coord):
    """Seed two full rows -- the production row builder's, every field set -- and a snapshot.

    The second row's sample is unpriced, as the coordinator writes one for an
    interval no price covered (#2229; D15-s1-04): the ring keeps it on reload.
    Seeded only into a ring with no start: one the load bounded keeps what its
    loader kept, so a dropped row reads as lost, not re-seeded.
    """
    from types import SimpleNamespace
    from heatpump_optimizer import debugger
    from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
    held = _debug_for(coord)
    if held.started_at is None:
        at = _dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=_dt.timezone.utc)
        payload = {
            "mode": "auto", "current_action": {"mode": "heat", "power": 2.5, "heat_pump_on": True},
            "solve_time_ms": 40.0, "weather_forecast_stale_hours": 0.5,
            "indoor_temperature": 21.0, "outdoor_temperature": -3.0, "dhw_temperature": 50.0,
        }
        held.started_at = at
        held.rows = []
        for when, cost in ((at, 0.5), (at + _dt.timedelta(minutes=30), None)):
            tracker = AccuracyTracker()
            tracker.record(AccuracySample(
                when=when, predicted_power_kw=1.0, actual_power_kw=1.2, predicted_temp=21.0,
                actual_temp=21.2, predicted_cost=cost, actual_cost=0.6, outdoor_temp=-2.0,
                humidity=80.0, cop_residual=0.1))
            view = SimpleNamespace(accuracy=tracker, solve_failures=1, price_rows=96,
                                   integration_version="7.0.0")
            held.rows.append(debugger.cycle_row(view, payload, when, 12.5))
        held.snapshots = [{"t": at.isoformat(), "cycle": 0, "data": json.dumps(payload)}]
        from heatpump_optimizer import const, issued_forecasts
        held.issued_forecasts = [issued_forecasts.encode_row(
            at, 15, const.PRICE_SOURCE_TIBBER,
            {"prices": [1.0, 2.0], "price_known": [1, 0], "outdoor_temps": [0.0, 1.0],
             "wind_speeds": [2.0, 2.0], "precipitation": [0.0, 0.5],
             "solar_radiation": [100.0, 100.0], "humidity": [70.0, 75.0],
             "grid_fee": [0.2, 0.2], "snowfall": [0.0, 0.1]},
            price_sources=const.PRICE_SOURCES,
            weather_stale_h=0.5, weather_fabricated=True,
        )]
    await held.async_save()


async def _save_room_history(coord):
    """Seed every column: two rooms, one a thermostat, one a sensor, three closed rows."""
    from heatpump_optimizer import room_history, room_record
    from heatpump_optimizer.rooms import RoomReading
    rec = room_record._record_for(coord)
    rec.loaded, start = True, int(_dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=_dt.timezone.utc).timestamp()) // 60
    for k in range(4):
        rec.period, _ = room_history.note(
            rec.history, rec.period, start + 30 * k,
            [RoomReading("climate.a", 20.5, 21.0, k % 2 == 0, "heat"), RoomReading("sensor.b", 19.5)],
            room_history.House(-3.0, 28.0, 1.5, True))
    await room_record._persist(rec)


_FAULT_LOG_CONFIG = {const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fault_description"]}


async def _load_fault_log(coord):
    """The fault record's one loader: setup, which loads before it reads or subscribes."""
    from heatpump_optimizer import fault_log
    from heatpump_optimizer.entry_config import EntryConfig
    await fault_log.async_setup(coord.hass, coord.entry, EntryConfig.from_mapping(_FAULT_LOG_CONFIG), coord.tasks.spawn)


async def _load_slab_state(coord):
    """The slab record's one reader, the first seed, installed as the first cycle installs it (#4239)."""
    ctx = _coord_mod._ctx_of(coord)
    state = ctx._current_state
    seeds = await coord.slab_keep.async_first_seed(_dt_util.now(), state, ctx._thermal_params)
    vars(state).update(seeds)


async def _save_slab_state(coord):
    """Seed both fields: the live slab noted now, which the first note writes (#4239)."""
    ctx = _coord_mod._ctx_of(coord)
    await coord.slab_keep.async_note_cycle(ctx._current_state, ctx._thermal_params, _dt_util.now())


async def _load_tank_memory(coord):
    """The tank record's one reader, the first cycle's restore."""
    memory = _tank_memory_of(coord)
    await memory.async_restore()
    state = _coord_mod._ctx_of(coord)._current_state
    for tank, field in (("dhw", "dhw_temperature"), ("buffer", "buffer_tank_temperature")):
        if (kept := memory.records.get(tank)) is not None:
            setattr(state, field, kept.level_c)


async def _save_tank_memory(coord):
    """The live tank levels noted as real readings, which the first note writes."""
    from types import SimpleNamespace
    state = _coord_mod._ctx_of(coord)._current_state
    await _tank_memory_of(coord).async_note(_dt_util.now(), (
        (SimpleNamespace(ok=True, value=state.dhw_temperature), "sensor.tank"),
        (SimpleNamespace(ok=True, value=state.buffer_tank_temperature), "sensor.buffer")))


def _tank_memory_of(coord):
    from heatpump_optimizer import tank_memory
    return tank_memory.TankMemory(coord.hass, coord.entry.entry_id)


_ROOM_SOURCE_CFG = {
    const.CONF_ROOM_SOURCE_A_KIND: "masonry",
    const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.masonry_surf",
    const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.masonry_fire",
}


async def _save_room_source(coord):
    """Seed slot A's stored state and persist it to ``room_source`` store (#4244)."""
    from heatpump_optimizer import boost, room_source
    t0 = _dt_util.now()
    room_source._STATES[coord] = {
        "a": room_source.SlotState(
            release_kw=1.5, stored_kwh=15.0, core_lead_kwh=2.0,
            firing_since=t0 - _dt.timedelta(hours=1), ignition_surface_c=23.5, last_at=t0,
        ),
    }
    await boost.persist_room_source(coord, {**coord._config, **_ROOM_SOURCE_CFG}, throttle=False)


async def _save_fault_log(coord):
    """Seed every field: two closed rows (one late, one with no code), the tally and an open row."""
    from heatpump_optimizer import fault_log
    await _load_fault_log(coord)
    rec = fault_log._RECORDS[coord.entry]
    t0 = int(_dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=_dt.timezone.utc).timestamp())
    for t, text in ((t0, "E5"), (t0 + 40, None), (t0 + 60, ""), (t0 + 90, "P3, E5")):
        fault_log.note(rec.log, t, text, late=t == t0 + 40)
    rec.log.source, rec.log.since_s = "text", t0  # the seed's own clock: the host's may lie ahead
    await fault_log._save(rec)


def _disk_store_name(key: str) -> str:
    return _store_schema.store_name(key) or key.replace(const.DOMAIN + "_" + ENTRY_ID + "_", "")


def _disk_store_key(store: str) -> str:
    return f"{const.DOMAIN}_scenario_offer" if store == "scenario_offer" else f"{const.DOMAIN}_{ENTRY_ID}_{store}"


# The reach arm's wiring: which real loader consumes which store. This is the
# instrument's configuration, not the seam set — the seam set is Arm 1's AST
# walk, and the equality check below holds this map to it.
LOADERS = {
    "thermal_learning": lambda c: learners_of(c).async_load(),
    "price_model": lambda c: c._async_load_price_model(),
    "ledger": lambda c: c._async_load_ledger(),
    "accuracy": lambda c: c._async_load_accuracy(),
    "energy": lambda c: c._async_load_energy_totals(),
    "manual_plan": lambda c: c._async_load_manual_plan(),
    "snapshots": lambda c: c._async_load_snapshots(),
    "dhw_profile": lambda c: c._dhw_learner.async_load_profile(),
    "dhw_draws": lambda c: c._dhw_learner.async_load_draws(),
    "dhw_legionella": lambda c: c._legionella.async_load(),
    "boost": lambda c: __import__("heatpump_optimizer.boost", fromlist=["x"]).restore_session(c, c._adopt_away_override, c._config, c._entity_state),
    "away": lambda c: __import__("heatpump_optimizer.away", fromlist=["x"]).restore_override(c, c._adopt_away_override, c._config, c._entity_state),
    "hybrid_source": lambda c: __import__("heatpump_optimizer.boost", fromlist=["x"]).restore_session(c, c._adopt_away_override, {**c._config, "hybrid_source_enabled": True}, c._entity_state),
    "solve_pace": lambda c: __import__("heatpump_optimizer.boost", fromlist=["x"]).restore_pace(c.hass, c.entry.entry_id, __import__("heatpump_optimizer.solve_gate", fromlist=["x"]).gate_for(c)),
    "pump_duty": lambda c: __import__("heatpump_optimizer.pump_arbiter", fromlist=["x"])._load(c),
    "duty_switch": lambda c: (lambda m: m._load(m.record_for(c)))(__import__("heatpump_optimizer.duty_switch", fromlist=["x"])),
    "notifier": _load_notifier,
    "debug": _load_debug,
    "off_restore": lambda c: __import__("heatpump_optimizer.off_restore", fromlist=["x"])._armed_record(c.hass, c.entry),
    "room_history": lambda c: (lambda m: m._load(m._record_for(c), _dt_util.now()))(__import__("heatpump_optimizer.room_record", fromlist=["x"])),
    "fault_log": _load_fault_log,
    "slab_state": _load_slab_state,
    "tank_memory": _load_tank_memory,
    "room_source": lambda c: __import__("heatpump_optimizer.boost", fromlist=["x"]).restore_room_source(c, {**c._config, **_ROOM_SOURCE_CFG}),
    "scenario_offer": lambda c: __import__("heatpump_optimizer.scenario_offer", fromlist=["x"]).load_offer_state(c.hass),
}

R.check(
    "every derived boundary is wired to a loader in the reach sweep",
    len(LOADERS) == len(_quarantined),
    f"boundaries={len(_quarantined)} loaders={len(LOADERS)}",
)


# ---------------------------------------------------------------------------
# Arm 3 -- the publish sweep (#1541): every entity of every platform
# ---------------------------------------------------------------------------

def _published(ent) -> dict:
    """Every public property the integration defines on the entity's class
    chain, read the way Home Assistant's state write reads them. The stub
    ``Entity`` has no ``state_attributes``, so the rule is the package's own
    properties -- which is where a coordinator value enters a state write."""
    out: dict = {}
    for cls in type(ent).__mro__:
        if not cls.__module__.startswith("heatpump_optimizer"):
            continue
        for name, member in vars(cls).items():
            if isinstance(member, property) and not name.startswith("_") and name not in out:
                try:
                    out[name] = getattr(ent, name)
                except Exception as exc:  # a raise is a failed state write
                    out[name] = (_RAISED, type(exc).__name__)
    return out


def _numbers(value) -> list[float]:
    if isinstance(value, bool):
        return []
    if isinstance(value, (float, np.floating)):
        return [float(value)]
    if isinstance(value, dict):
        return [x for v in value.values() for x in _numbers(v)]
    if isinstance(value, (list, tuple)):
        return [x for v in value for x in _numbers(v)]
    return []


def _floats_poisoned(value, bad):
    """``value`` with every float leaf replaced by ``bad``; flags stay on."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (float, np.floating)):
        return bad
    if isinstance(value, dict):
        return {k: _floats_poisoned(v, bad) for k, v in value.items()}
    if isinstance(value, list):
        return [_floats_poisoned(v, bad) for v in value]
    return value


def _kinds_arm() -> None:
    """The domain predicates and the store-name lookup, pinned one by one.

    Each row is the smallest input on which one conjunct decides the answer
    alone, so replacing an ``and`` by an ``or`` (or dropping a return or a
    guard) flips a row. Rows test a value the parse accepts but the shape
    refuses, and a value of the right shape the parse refuses.
    """
    dom = _store_schema.Domain
    rows = [
        ("int refuses a float inside its range", dom("int", 0, 10), 1.5, False),
        ("int refuses an integer outside its range", dom("int", 0, 10), 11, False),
        ("int admits an integer inside its range", dom("int", 0, 10), 5, True),
        ("instant refuses a parsing value with a foreign separator",
         dom("instant"), "2026-01-01x10:00:00", False),
        ("instant refuses a value that does not parse", dom("instant"), "xxxxxxxxxxT", False),
        ("instant admits the T separator", dom("instant"), "2026-01-01T10:00:00", True),
        ("day refuses a ten-character value that does not parse",
         dom("day"), "2026-13-45", False),
        ("day refuses a compact date of another length", dom("day"), "20260101", False),
        ("day refuses a non-padded date strptime reads", dom("day"), "2026-1-5", False),
        ("day refuses an ISO week date of ten characters", dom("day"), "2026-W01-1", False),
        ("day admits an ISO day", dom("day"), "2026-01-31", True),
        ("month refuses a seven-character value that does not parse",
         dom("month"), "2026-13", False),
        ("month refuses a value of another length", dom("month"), "202601", False),
        ("month admits an ISO month", dom("month"), "2026-01", True),
        # R11-SEAM-store: a value spelling a number is text, a map key is not.
        ("real refuses a value that spells a number", dom("real"), "1.5", False),
        ("int refuses a value that spells an integer", dom("int", 0, 10), "5", False),
    ]
    keys = [
        ("a real key is read as the number it spells", dom("real", 0.0, 2.0), "1.5", True),
        ("an int key outside its range is refused", dom("int", 0, 10), "11", False),
    ]
    bad = [
        label for label, domain, value, want in rows + keys
        if _store_schema.in_domain(domain, value, (label, domain, value, want) in keys) is not want
    ]
    R.check("each kind's shape and parse conjuncts decide alone", not bad, f"{bad}")

    # The day rule's domain (R11-SEAM-store-cells-loaders-P2 block): a generated
    # corpus of every day 2000..2030 as the writer stores it (date.isoformat),
    # and of each seventh day spelt every other way a parse may read it. The
    # rule admits a value exactly when it is a writer's day.
    writer, day = set(), _dt.date(2000, 1, 1)
    while day.year < 2031:
        writer.add(day.isoformat())
        day += _dt.timedelta(days=1)
    corpus = sorted(writer)
    for text in corpus[::7]:
        y, m, d = text.split("-")
        when = _dt.date.fromisoformat(text)
        iy, iw, wd = when.isocalendar()
        corpus += [f"{y}-{int(m)}-{int(d)}", f"{y}-{m}-{int(d)}", f"{y}-{int(m)}-{d}", f"{y}{m}{d}",
                   f"{y}/{m}/{d}", f" {text}", f"{text} ", f"{text}T00:00", f"+{text}", f"{text}\n",
                   f"{iy}-W{iw:02d}-{wd}", f"{iy}W{iw:02d}{wd}", f"{y}-{when.timetuple().tm_yday:03d}",
                   "".join(chr(0xFF10 + int(c)) if c.isdigit() else c for c in text)]
    corpus += ["", "x", "2026-02-30", None, 2, True, b"2026-01-01", ["2026-01-01"]]
    day_rule = _price_model.is_iso_day
    wrong = [v for v in corpus if day_rule(v) != (isinstance(v, str) and v in writer)]
    shared = [v for v in corpus if _store_schema.in_domain(dom("day"), v) != (v is not None and v != "" and day_rule(v))]
    print(f"RESULT day_rule_corpus={len(corpus)} count")
    R.check(
        "the day rule admits exactly the writer's days, and the store's day domain is that rule",
        len(writer) == 11323 and not wrong and not shared, f"wrong={wrong[:5]} shared={shared[:5]}",
    )

    # The debug row's accuracy-sample declarations are the sample's own fields,
    # read off the production row (AccuracySample.as_dict), never another
    # accuracy-store path (lead_sigma, draw, promises) re-keyed under it.
    from heatpump_optimizer.accuracy import AccuracySample
    row = AccuracySample(when=_dt.datetime(2026, 1, 1, tzinfo=_dt.timezone.utc), predicted_power_kw=1.0,
                         actual_power_kw=1.0, predicted_temp=21.0, actual_temp=21.0, predicted_cost=None,
                         actual_cost=None, outdoor_temp=0.0).as_dict()
    sample_paths = {k for k in _store_schema.DOMAINS["debug"] if k.startswith("rows/#/accuracy_sample/")}
    R.check(
        "the debug row declares exactly the accuracy sample's own fields under accuracy_sample",
        sample_paths == {f"rows/#/accuracy_sample/{k}" for k in row},
        f"{sorted(sample_paths ^ {f'rows/#/accuracy_sample/{k}' for k in row})}",
    )

    # A stored [value, samples] fold: a non-positive value is not one a fold
    # wrote, at either floor of the count; the least positive value is (null).
    pair = LEARNERS_CODE._learned_pair
    verdicts = {}
    for entry, least in (([0.0, 5], 1), ([0.0, 0], 0), ([-1.0, 5], 1), ([5e-324, 1], 1), ([5e-324, 0], 0)):
        try:
            verdicts[(tuple(entry), least)] = pair(entry, least=least) == entry
        except ValueError:
            verdicts[(tuple(entry), least)] = False
    R.check(
        "a stored fold with a zero or negative value is dropped and the least positive one is kept",
        verdicts == {((0.0, 5), 1): False, ((0.0, 0), 0): False, ((-1.0, 5), 1): False,
                     ((5e-324, 1), 1): True, ((5e-324, 0), 0): True},
        f"{verdicts}",
    )

    name = next(iter(_store_schema.DOMAINS))
    got = _store_schema.store_name(f"{const.DOMAIN}_{ENTRY_ID}_{name}")
    R.check(
        "a store key names its DOMAINS entry, and a foreign key names none",
        got == name and _store_schema.store_name("no_such_entry_key") is None,
        f"{got!r}",
    )

    seen: list[str] = []

    class _Tap(logging.Handler):
        def emit(self, record):
            seen.append(record.getMessage())

    tap, log = _Tap(), _store._LOGGER
    old, floor = log.level, logging.root.manager.disable
    logging.disable(logging.NOTSET)
    log.addHandler(tap)
    log.setLevel(logging.DEBUG)
    try:
        holder = type("_Holder", (), {"key": f"{const.DOMAIN}_{ENTRY_ID}_thermal_learning"})()
        _store._log_off_domain(holder, {"cop_scale": 99.0})
        off_logged = len(seen)
        _store._log_off_domain(holder, {"cop_scale": 1.0})
        clean_logged = len(seen) - off_logged
    finally:
        log.removeHandler(tap)
        log.setLevel(old)
        logging.disable(floor)
    R.check(
        "the off-domain diagnostic logs an out-of-domain field and stays silent on a clean one",
        off_logged == 1 and clean_logged == 0 and "cop_scale" in seen[0],
        f"off={off_logged} clean={clean_logged} {seen}",
    )


def _publish_setup():
    """A built coordinator, its healthy payload with every ``reading_ok`` flag
    set, and its optimizer config: the input both publish sweeps start from."""
    start = _dt.datetime(2026, 1, 15, 0, 0, tzinfo=_dt.timezone.utc)
    coord = _build_coord()
    coord._prices = [
        {"total": 0.7, "starts_at": (start + _dt.timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (start + _dt.timedelta(hours=h)).isoformat(), "temperature": 2.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    coord._forecast_arrays()
    healthy = coord._build_data_dict()
    healthy["reading_ok"] = {k: True for k in healthy.get("reading_ok") or {}}
    coord.entry.runtime_data = coord
    opt = getattr(coord, "_ctx", coord)._opt_config
    return coord, healthy, opt


def _publish_arm() -> None:
    """Every float the coordinator publishes set non-finite; every entity of
    every registered platform must still publish finite values in process.

    The platform set is ``PLATFORM_LIST``, the list the integration forwards
    to Home Assistant, so a platform added there is swept without an edit
    here. ``reading_ok`` flags are all set, so the gated temperatures reach
    their entities, and the comfort target is poisoned too, because the
    thermostat's ``target_temperature`` reads it rather than the data dict.
    """
    import importlib
    import heatpump_optimizer as integration

    coord, healthy, opt = _publish_setup()
    target = opt.target_temp
    for platform in integration.PLATFORM_LIST:
        module = importlib.import_module(f"heatpump_optimizer.{platform}")
        entities: list = []
        coord.data = healthy
        asyncio.run(module.async_setup_entry(coord.hass, coord.entry, entities.extend))
        before = {id(e): _published(e) for e in entities}
        leaks: list[str] = []
        reach = 0
        for bad in (float("nan"), float("inf"), float("-inf")):
            coord.data, opt.target_temp = _floats_poisoned(healthy, bad), bad
            for ent in entities:
                after = _published(ent)
                reach += after != before[id(ent)]
                leaks += [
                    f"{type(ent).__name__}.{name}" for name, v in after.items()
                    if (isinstance(v, tuple) and v[:1] == (_RAISED,))
                    or any(not math.isfinite(x) for x in _numbers(v))
                ]
            opt.target_temp = target
        R.check(
            f"every {platform} entity publishes finite values from non-finite input (#1541)",
            not leaks,
            f"entities={len(entities)} leaks={sorted(set(leaks))}",
        )
        if any(_numbers(v) for pub in before.values() for v in pub.values()):
            R.check(
                f"the poisoned input reaches a published {platform} value (the arm is not vacuous)",
                reach > 0,
                "no published value moved when every float input went non-finite",
            )
        print(f"RESULT publish_{platform}_entities={len(entities)} count")
        print(f"RESULT publish_{platform}_leaks={len(leaks)} count")


def _no_rewrap_check() -> None:
    """The base wraps a published property once. A subclass that re-exports an
    inherited, already-scrubbed property in its own namespace must reuse that
    wrapper, not stack a second one per level (``_finite_scrubbed``)."""
    from heatpump_optimizer import sensor

    parent = sensor.CurrentPriceSensor
    alias = type("_AliasedPrice", (parent,), {"native_value": parent.native_value})
    R.check(
        "an inherited scrubbed property re-exported by a subclass is not wrapped twice",
        alias.native_value.fget is parent.native_value.fget,
        "the subclass's native_value was re-wrapped around the parent's wrapper",
    )


def _scrub_mro_check() -> None:
    """The scrub covers the property Home Assistant resolves (D7-s2-51).

    Three placements test the same NaN-returning ``native_value``. First is on
    a mixin whose runtime base is ``object`` (the sensor platform's
    ``_SensorMixinBase``) that a package entity inherits. Second is on an
    entity subclass defined outside the package (this module -- the case a
    package-only rule exempted, #2238's catch-up note). Third is on the entity
    class itself, the null control the old ``__dict__`` rule already scrubbed.
    Home Assistant's own default is
    the fourth arm: inherited, it is left unwrapped."""
    from homeassistant.components.sensor import SensorEntity
    from heatpump_optimizer import sensor

    def nan(self):
        return float("nan")

    mixin = type("_NanMixin", (), {"native_value": property(nan),
                                   "__module__": sensor.__name__})
    probes = {
        "a package mixin with runtime base object": type(
            "_MixinProbe", (mixin, sensor.HeatPumpOptimizerSensorBase),
            {"__module__": sensor.__name__}),
        "an entity subclass defined outside the package": type(
            "_OutsideProbe", (sensor.HeatPumpOptimizerSensorBase,),
            {"native_value": property(nan)}),
        "the entity class itself (null control)": type(
            "_OwnProbe", (sensor.HeatPumpOptimizerSensorBase,),
            {"native_value": property(nan), "__module__": sensor.__name__}),
    }
    for label, cls in probes.items():
        value = cls.native_value.fget(object.__new__(cls))
        R.check(f"a NaN native_value on {label} is published as None",
                value is None, f"published {value!r}")
    # The stub's SensorEntity declares no native_value (upstream's is a
    # cached_property reading _attr_native_value), so the default is modelled
    # by its owner's module: a property Home Assistant's package owns.
    ha_default = type("_HaDefault", (), {
        "native_value": property(nan), "__module__": "homeassistant.components.sensor"})
    plain = type("_DefaultProbe", (sensor.HeatPumpOptimizerSensorBase, ha_default),
                 {"__module__": sensor.__name__})
    R.check(
        "Home Assistant's own native_value default is not wrapped by the scrub",
        "native_value" not in vars(plain)
        and plain.native_value is vars(ha_default)["native_value"],
        f"vars={sorted(n for n in vars(plain) if not n.startswith('__'))}",
    )


def _native_alias_check() -> None:
    """The climate entity's temperatures live once, under the native names,
    and the pre-native spelling is served only where the core reads it.

    Home Assistant 2026.11 moved the climate temperature API to the native
    names and made the old ones deprecated wrappers, which log for every
    class still defining them. Meanwhile, the floor hacs.json declares has no
    native names and reads only the old ones. One stub entity, defining only
    the native members, is built against a base class of each shape. Without
    the native names, the three old names must be the scrubbed native members
    (a NaN reads None through the old name). With them, the class must carry
    none of the old names, so the core's deprecation scan finds nothing to
    report."""
    from homeassistant.helpers.entity import Entity
    from heatpump_optimizer import climate
    from heatpump_optimizer.entity import HeatPumpOptimizerEntity

    def default(self):
        return "base default"

    def unit(self):
        return getattr(self, "_attr_temperature_unit", "base default")

    old = {"current_temperature": property(default),
           "target_temperature": property(default),
           "temperature_unit": property(unit)}
    native = {"native_current_temperature": property(default),
              "native_target_temperature": property(default),
              "native_temperature_unit": property(default)}
    module = {"__module__": "homeassistant.components.climate"}
    bases = {
        "without": type("_PreNativeClimate", (Entity,), {**old, **module}),
        "with": type("_NativeClimate", (Entity,), {**old, **native, **module}),
    }
    members = {
        "native_current_temperature": property(lambda self: float("nan")),
        "native_target_temperature": property(lambda self: 21.0),
        "_attr_native_temperature_unit": "\u00b0C",
        "__module__": climate.__name__,
    }
    legacy = ("current_temperature", "target_temperature", "temperature_unit",
              "_attr_temperature_unit")
    pre = type("_PreNativeProbe", (HeatPumpOptimizerEntity, bases["without"]), dict(members))
    ent = object.__new__(pre)
    read = (pre.current_temperature.fget(ent), pre.target_temperature.fget(ent),
            pre.temperature_unit.fget(ent))
    R.check(
        "on a core without native climate names the old names read the "
        "scrubbed native values",
        read == (None, 21.0, "\u00b0C"),
        f"read {read!r}",
    )
    R.check(
        "on a core without native climate names each old name is the native "
        "member object itself",
        vars(pre).get("current_temperature") is vars(pre)["native_current_temperature"]
        and vars(pre).get("target_temperature") is vars(pre)["native_target_temperature"],
        f"vars={sorted(n for n in vars(pre) if not n.startswith('__'))}",
    )
    post = type("_NativeProbe", (HeatPumpOptimizerEntity, bases["with"]), dict(members))
    carried = sorted(n for n in legacy if n in vars(post))
    R.check(
        "on a core with native climate names the class carries none of the old names",
        not carried,
        f"carried {carried}",
    )


#: A bool is not a number (the round-10 mandate's bool policy) and a numeric
#: string is text: either at a number state's source must publish None.
_NOT_NUMBERS = (True, "21.5")
#: The state properties Home Assistant reads as a number.
_NUMBER_STATES = ("native_value", "native_current_temperature", "native_target_temperature")
#: Payload sections the healthy payload does not build (no solve has run, no
#: month has settled), seeded so the entities reading them publish a number
#: and the census reaches them. A sensor declaring ``_payload_path`` is
#: seeded from that declaration instead, so a new one needs no row here.
_NUMBER_STATE_SEEDS = {
    "savings_months": [{"estimated": True, "savings_sek": 12.345}],
    "current_action": {"setpoint": 21.456, "power": 1.234, "dhw_power": 0.321,
                       "heat_pump_on": True},
    "accuracy": {"temperature_mae": 0.432},
    "pv": {"forecast_surplus_kwh": 3.21},
    "dhw_draw_stats": {"mon": {"p90_kwh": 4.567}},
}
#: Number states with no payload leaf to substitute, each with its reason.
_NUMBER_STATE_COMPUTED = {
    "PredictedIndoorTempSensor": "predicted_next_room_temp off the coordinator's "
    "own model, not a payload leaf; read through _as_float",
}


def _numbers_replaced(value, probe):
    """``value`` with every int and float leaf replaced by ``probe``."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float, np.integer, np.floating)):
        return probe
    if isinstance(value, dict):
        return {k: _numbers_replaced(v, probe) for k, v in value.items()}
    if isinstance(value, list):
        return [_numbers_replaced(v, probe) for v in value]
    return value


def _seeded(healthy: dict, entities: list) -> dict:
    """``healthy`` with _NUMBER_STATE_SEEDS merged in, and every declared
    ``_payload_path`` holding a number (an integer for an integer count)."""
    data = {**healthy}
    for key, seed in _NUMBER_STATE_SEEDS.items():
        base = data.get(key)
        data[key] = {**base, **seed} if isinstance(base, dict) and isinstance(seed, dict) else seed
    for ent in entities:
        path = getattr(type(ent), "_payload_path", ())
        if not path:
            continue
        node = data
        for key in path[:-1]:
            node[key] = dict(node.get(key) or {})
            node = node[key]
        if node.get(path[-1]) is None:
            node[path[-1]] = 7 if getattr(type(ent), "_payload_types", ()) == (int,) else 21.456
    return data


def _number_state_arm() -> None:
    """Every entity whose state is a number publishes None, or the number it
    published before, when every number in the payload is a bool or a numeric
    string (D7-s2-60, #2242). It publishes never the bool, never the text,
    never either read as a number (``True`` as 1, ``'21.5'`` as 21.5), and
    never a raise. "The number it published before" is a state that does not
    read the substituted leaf; a seeded value that happens to equal the
    probe's reading (1) is the one coincidence this oracle cannot see, so no
    seed is 1.

    The same input drives every sibling: the payload the publish sweep builds,
    seeded where no solve has run, each int and float leaf replaced, on every
    entity of every platform. Its preconditions are asserted, not assumed: a
    sensor whose state class or unit says it publishes a number and whose
    seeded state is still not one is refused, unless _NUMBER_STATE_COMPUTED
    names why it has no leaf. An entry there that the census reaches is
    stale."""
    coord, healthy, _opt = _publish_setup()
    import importlib
    import heatpump_optimizer as integration

    def number(value) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    states = reached = 0
    bad: list[str] = []
    unreached: set[str] = set()
    for platform in integration.PLATFORM_LIST:
        module = importlib.import_module(f"heatpump_optimizer.{platform}")
        entities: list = []
        coord.data = healthy
        asyncio.run(module.async_setup_entry(coord.hass, coord.entry, entities.extend))
        seeded = _seeded(healthy, entities)
        coord.data = seeded
        before = {id(e): _published(e) for e in entities}
        for ent in entities:
            numeric = (getattr(ent, "_attr_state_class", None) is not None
                       or getattr(ent, "_attr_native_unit_of_measurement", None))
            if numeric and "native_value" in before[id(ent)] \
                    and not number(before[id(ent)]["native_value"]):
                unreached.add(type(ent).__name__)
        for probe in _NOT_NUMBERS:
            coord.data = _numbers_replaced(seeded, probe)
            for ent in entities:
                after = _published(ent)
                for name in _NUMBER_STATES:
                    if not number(before[id(ent)].get(name)):
                        continue
                    states += probe is True
                    got = after.get(name)
                    if got is None:
                        reached += 1
                    elif not number(got) or got != before[id(ent)][name]:
                        bad.append(f"{type(ent).__name__}.{name}: {probe!r} -> {got!r}")
    coord.data = healthy
    R.check(
        "every number state publishes None, never the bool or the text, from a "
        "bool or text payload (#2242)",
        not bad and states > 0,
        f"states={states} bad={sorted(bad)}",
    )
    R.check(
        "the bool and text payloads reach a published number state (the arm is not vacuous)",
        reached > 0,
        "no number state went to None when every number became a bool or text",
    )
    R.check(
        "every number-state sensor publishes a number on the seeded payload, or "
        "is named computed, and no computed entry is reached (the census's reach)",
        unreached == set(_NUMBER_STATE_COMPUTED),
        f"unreached-unnamed={sorted(unreached - set(_NUMBER_STATE_COMPUTED))} "
        f"stale={sorted(set(_NUMBER_STATE_COMPUTED) - unreached)}",
    )
    print(f"RESULT number_states={states} count")
    print(f"RESULT number_state_escapes={len(bad)} count")
    # The census substitutes every leaf at once, so a part of a composed
    # number (the step's space and DHW ask) is masked by its sibling's guard:
    # each part is pinned alone here, beside its healthy control.
    from heatpump_optimizer.entity import commanded_power_kw
    parts = {
        "space True": ({"power": True, "dhw_power": 0.5}, None),
        "space text": ({"power": "1.5", "dhw_power": 0.5}, None),
        "dhw True": ({"power": 1.5, "dhw_power": True}, None),
        "dhw text": ({"power": 1.5, "dhw_power": "0.5"}, None),
        "healthy (control)": ({"power": 1.5, "dhw_power": 0.5}, 2.0),
    }
    wrong = {k: got for k, (action, want) in parts.items()
             if (got := commanded_power_kw(action)) != want}
    R.check(
        "commanded_power_kw refuses a bool or text part on either channel, and "
        "adds two numbers (#2242)",
        not wrong, f"{wrong}",
    )
    _owner_pins()


def _owner_pins() -> None:
    """Sites of this group's owners that the census cannot single out, each
    driven alone through the production symbol (#2379 round 1: they
    survived every driver). Each row is (what, got, want)."""
    import types as _types
    from heatpump_optimizer import climate, sensor
    from heatpump_optimizer.entity import payload_number, zone_setpoint_attributes

    def climate_temp(data):
        ent = object.__new__(climate.HeatPumpOptimizerClimate)
        ent.coordinator = _types.SimpleNamespace(data=data, last_update_success=True)
        return climate.HeatPumpOptimizerClimate.native_current_temperature.fget(ent)

    def starts(lifetime):
        ent = object.__new__(sensor.CompressorStartsSensor)
        ent.coordinator = _types.SimpleNamespace(
            data={"insight": {"compressor_starts": {"lifetime": lifetime}}},
            last_update_success=True)
        return sensor.CompressorStartsSensor.native_value.fget(ent)

    ok = {"upper_floor_temperature": True}
    rows = [
        # The upper-floor thermometer wins over the payload's indoor copy.
        ("climate current_temperature reads the measured upper floor first",
         climate_temp({"reading_ok": ok, "upper_floor_temperature": 20.5,
                       "indoor_temperature": 19.0}), 20.5),
        ("climate current_temperature falls back to the indoor copy",
         climate_temp({"reading_ok": ok, "upper_floor_temperature": True,
                       "indoor_temperature": 19.0}), 19.0),
        # A numpy integer is the int it holds; a numpy bool is still a bool.
        ("payload_number reads numpy.int64(7) as 7", payload_number(np.int64(7)), 7),
        ("payload_number refuses numpy.bool_(True)", payload_number(np.bool_(True)), None),
        # A published zero price is not a price: the contract's is used.
        ("_gap_energy_rate falls back to the contract price at a zero spot price",
         sensor._gap_energy_rate({"current_price": 0.0}, {"contract_fixed_price": 0.8}), 0.8),
        ("_gap_energy_rate keeps a positive spot price (control)",
         sensor._gap_energy_rate({"current_price": 0.5}, {"contract_fixed_price": 0.8}), 0.5),
        ("zone_setpoint_attributes keeps upper and lower apart",
         zone_setpoint_attributes({"upper_setpoint": 21.0, "lower_setpoint": 19.0}),
         {"upper_floor_setpoint": 21.0, "lower_floor_setpoint": 19.0}),
        ("Compressor Starts publishes an integer count", starts(5), 5),
        ("Compressor Starts refuses a float count", starts(5.0), None),
    ]
    for what, got, want in rows:
        R.check(f"{what} (#2379)", got == want and type(got) is type(want),
                f"got {got!r}, want {want!r}")


# ---------------------------------------------------------------------------
# Arm 4 -- the class sweep (round 9, class P1): every leaf kind, every store
# populated, every live object scanned
# ---------------------------------------------------------------------------
#
# Arm 2 holds one sub-property closed: nothing NON-FINITE reaches live state.
# The class is wider: "a non-finite OR MALFORMED value crosses a
# persisted-store boundary with no guard". At 1936d5ca Arm 2 was green over
# eleven instances of it, as measured by the round-9 P1 RCA seat. It
# substituted numeric leaves only, and its seeding left the snapshot ring, the
# frequency map, the capacity envelope, boost, away and the manual plan with
# no leaf to substitute. Moreover, it read only ``_thermal_params`` and the
# publish dict, so a wrong type, a naive instant or an absurd magnitude
# installed on any other learner was invisible. This arm measures the class
# property:
#
#   * seeding: every store written by its real saver after its sections are
#     populated, at an AWARE clock with a CONFIGURED zone -- Home
#     Assistant's state (its ``dt_util.now()`` is always aware and its
#     ``DEFAULT_TIME_ZONE`` is never None). The hastub's default is neither,
#     and under it a loader that resolved a naive stamp into a zone would
#     break the stub's own naive round trips (F3.1's recorded control), so
#     the arm sets both, and only for its own duration;
#   * substitution: every leaf AND every container, by kind -- numbers get
#     the non-finite, wrong-type and magnitude spellings; strings holding an
#     aware instant get the same instant naive; every int-like dict key gets
#     an absurd one;
#   * oracle, after the real loaders and the real consumers (publish, the
#     snapshot restore path): no raise. Over EVERY object the coordinator owns
#     (its attributes, and the per-coordinator registries the package keeps at
#     module level), nothing new is non-finite, naive, of absurd magnitude, or
#     text/container where the healthy load held a number.
#
# Its limits, stated so nobody reads more into a zero: a finite value inside
# the representable range but outside a field's physical domain (duty 1.5,
# a decile of 12) is not refused. The magnitude oracle refuses only what
# no writer can produce (>= 1e15). Likewise, a loader that discards more than
# the corrupt leaf (a whole grid for one bad cell) is data loss, not a crash
# or a poison, and is not measured here. Both stay per-seam in their instance
# PRs; a declared-domain barrier is card C1 (F9.3).

_A4_NOW = _dt.datetime(2026, 1, 15, 12, 0, 0, 0, tzinfo=_dt.timezone(_dt.timedelta(hours=1)))
_A4_ABSURD = 1e15
_A4_NUM = [float("nan"), float("inf"), "NaN", 1e309, None, "garbage", "12,5", [], {},
           1e300, -1e300, 2 ** 64]
_A4_STR = [None, 7, 1.5, "garbage", [], {}]
_A4_BOOL = ["false", None, "garbage"]
_A4_NONE = ["garbage", 1.5, "NaN", [], {}]
_A4_DICT = [None, "x", 3.0, []]
_A4_LIST = [None, "x", 3.0, {}]


def _a4_instant(value):
    """The aware datetime an ISO date-time string holds, else None."""
    if not isinstance(value, str) or len(value) < 16 or value[10:11] != "T":
        return None
    try:
        return _dt.datetime.fromisoformat(value)
    except ValueError:
        return None


def _a4_subs(value) -> list:
    if isinstance(value, bool):
        return _A4_BOOL
    if isinstance(value, (int, float)):
        return _A4_NUM
    if isinstance(value, str):
        inst = _a4_instant(value)
        naive = [inst.replace(tzinfo=None).isoformat()] if inst and inst.tzinfo else []
        return _A4_STR + naive
    if value is None:
        return _A4_NONE
    if isinstance(value, dict):
        return _A4_DICT
    if isinstance(value, list):
        return _A4_LIST
    return []


def _a4_seams(obj, path=()):
    """(path, value) for every leaf and non-root container; ("key", path, k)
    for every int-like dict key. Scalar lists are sampled first and last."""
    out = []
    if isinstance(obj, dict):
        if path:
            out.append((path, obj))
        for k, v in obj.items():
            if isinstance(k, str) and k.lstrip("-").isdigit():
                out.append((("<key>",) + path + (k,), None))
            out.extend(_a4_seams(v, path + (k,)))
    elif isinstance(obj, list):
        if path:
            out.append((path, obj))
        idx = range(len(obj))
        if len(obj) > 2 and all(not isinstance(x, (dict, list)) for x in obj):
            idx = [0, len(obj) - 1]
        for i in idx:
            out.extend(_a4_seams(obj[i], path + (i,)))
    else:
        out.append((path, obj))
    return out


def _a4_mutants(healthy):
    for path, value in _a4_seams(healthy):
        if path[:1] == ("<key>",):
            mutant = json.loads(json.dumps(healthy))
            cur = mutant
            for step in path[1:-1]:
                cur = cur[step]
            cur[str(10 ** 15)] = cur.pop(path[-1])
            yield path, "key->1e15", mutant
            continue
        for sub in _a4_subs(value):
            mutant = json.loads(json.dumps(healthy))
            try:
                _set_path(mutant, path, sub)
            except (KeyError, IndexError, TypeError):
                continue
            yield path, sub, mutant


def _a4_seed(enrich=None) -> dict[str, dict]:
    """Every store, every section populated, written by its real saver.

    ``enrich`` (Arm 6) fills what the populated defaults leave uniform or
    empty, before the savers run."""
    import importlib
    _storage._DISK.clear()
    _storage.SAVE_COUNTS.clear()
    coord = _build_coord()
    t0 = _A4_NOW - _dt.timedelta(days=1)
    run = asyncio.run
    coord._ledger.add(t0, "savings_baseline", kwh=2.0, sek=3.0)
    coord._ledger.observe_meta_mean(t0, "spot_price", 1.25)
    coord._ledger.observe_meta_mean(t0, "scenario_live_start", float(t0.timestamp()))
    coord._ledger.observe_meta_mean(t0, "scenario_backfill_basis", 123456.0)
    coord._dhw_learner.draw_stats.reservoirs["morning"] = [1.5, 2.5]
    tariff = coord._capacity_tariff()
    for hour, kw in ((6, 9.0), (7, 8.0), (30, 7.0), (31, 3.0)):
        coord._peak_tracker.observe(
            _dt.datetime(2026, 1, 1, tzinfo=_A4_NOW.tzinfo) + _dt.timedelta(hours=hour), kw, tariff
        )
    learners_of(coord).freq_map.observe(50.0, 2.0, 20.0, 100.0)
    learners_of(coord).capacity_envelope[-1] = [6.0, 3]
    coord._defrost.observe_duty(0.0, 85.0, 0.1, 1)
    learners_of(coord).curve_learner._last_step_at = t0.isoformat()
    coord._comfort_learner.last_update = t0
    coord._legionella.last_cycle = t0
    coord._legionella.attempt = t0
    coord._legionella.attempt_peak = 2.0
    from heatpump_optimizer.accuracy import AccuracySample
    for tracker in (coord._accuracy, coord._dhw_accuracy):
        tracker.record(AccuracySample(
            when=t0, predicted_power_kw=1.0, actual_power_kw=1.2, predicted_temp=21.0,
            actual_temp=21.2, predicted_cost=0.5, actual_cost=0.6, outdoor_temp=-2.0,
            humidity=80.0, cop_residual=0.1,
        ))
    coord._immersion_events.append(t0.isoformat())
    coord._fuse_advisor = {"month": "2026-01", "current_fuse_a": 25, "candidate_fuse_a": 20,
                           "candidate_kw": 13.8, "feasible": True, "comfort_shortfall_c": 0.0,
                           "worst_margin_kw": 2.5, "cost_delta_sek_month": -30.0}
    coord._fuse_advisor_due = t0
    # Two days, so a probe on one day's cell has a neighbour to leave alone.
    _price_tiles_mod.book(coord).update({"target_plus_1": {
        "overrides": {"target_temp": 22.0, "comfort_temp_day": 22.0},
        "days": [{"day": "2025-12-31", "sum": 61.5, "count": 3},
                 {"day": "2026-01-01", "sum": 40.0, "count": 2}],
        "min_room_temperature": 20.4, "computed_at": t0.isoformat()}})
    if enrich is not None:
        enrich(coord, t0)
    coord._snapshot_ring.take(t0, coord._learner_snapshot_payloads(), coord._accuracy.summary(), True)
    for name in sorted(dir(coord)):
        if name.startswith("_async_save_"):
            try:
                run(getattr(coord, name)())
            except TypeError:
                continue  # a saver that needs arguments is not a store flush
    run(learners_of(coord).async_save())
    run(coord._dhw_learner.async_save_profile())
    run(coord._dhw_learner.async_save_draws())
    run(coord._legionella.async_save())
    boost = importlib.import_module("heatpump_optimizer.boost")
    boost.held_for(coord).set("dhw", True, _A4_NOW)
    run(boost.persist(coord))
    away = importlib.import_module("heatpump_optimizer.away")
    coord._away_state.override_active = True
    coord._away_state.override_return_iso = (_A4_NOW + _dt.timedelta(hours=20)).isoformat()
    run(away.persist_override(coord, coord._away_state))
    # Both hybrid flags off their defaults, so a loader keeping either default is seen.
    run(boost.set_hybrid_source(coord, {"hybrid_source_enabled": True}, enabled=False, manual=True))
    run(_keep_a_kill(coord))
    arbiter = importlib.import_module("heatpump_optimizer.pump_arbiter")
    # Every slot the record holds, so each (value, at) declaration is swept.
    record = importlib.import_module("heatpump_optimizer.arbiter_record")
    arbiter.state_for(coord).written.update({
        "mode": (sorted(record.OWN_MODES)[0], t0), "dhw_setpoint": (55.0, t0),
        "space_setpoint": (21.0, t0), "silent": (True, t0),
        **{key: (1, t0) for key in sorted(record.NIGHT_KEYS)}})
    arbiter.state_for(coord).night_before["silent"] = False  # stored beside the switch's first write
    run(arbiter._persist(coord))
    duty = importlib.import_module("heatpump_optimizer.duty_switch")
    duty.record_for(coord).learner.directions["dhw_space"].book(t0, True, 480.0)
    approach = importlib.import_module("heatpump_optimizer.dhw_approach")
    duty.record_for(coord).learner.approach = approach.Approach((approach.Sample(12.0, True, False),), True, 1)
    run(duty._persist(duty.record_for(coord)))
    off = importlib.import_module("heatpump_optimizer.off_restore")
    held = run(off._armed_record(coord.hass, coord.entry))
    # As async_arm writes them: None for a fixed neutral, else the entity beside
    # its baseline (D15-s1-04); a bare number is an earlier release's entry.
    held.armed.update({"heat_curve": None, "stand_in": {"entity_id": "number.stand_in", "value": 21.5},
                       "earlier": 20.5})
    run(off._save(held))
    run(_save_room_history(coord))
    run(_save_fault_log(coord))
    run(_save_slab_state(coord))
    run(_save_tank_memory(coord))
    run(_save_room_source(coord))
    run(_save_notifier(coord))
    run(_save_debug(coord))
    run(importlib.import_module("heatpump_optimizer.scenario_offer").async_mark_declined(coord.hass))
    disk = {k: json.loads(v) for k, v in _storage._DISK.items()}
    _storage._DISK.clear()
    return disk


def _a4_owned(coord) -> list[tuple[str, object]]:
    """Everything the coordinator owns: its attributes, and each value a
    package module keeps for it in a module-level mapping keyed by it."""
    out = [(f"coord.{k}", v) for k, v in vars(coord).items()
           if k not in ("hass", "entry", "_ctx", "_listeners", "logger", "config_entry",
                        "_snapshot_ring")]
    # The ring holds snapshots as opaque payloads by design (restored only
    # through the loaders the restore consumer below drives, and scanned there).
    ring = getattr(coord, "_snapshot_ring", None)
    if ring is not None:
        out += [(f"ring.{k}", v) for k, v in vars(ring).items() if k != "snapshots"]
    for name, module in list(sys.modules.items()):
        if not name.startswith("heatpump_optimizer."):
            continue
        for gname, gval in list(vars(module).items()):
            for owner in (coord, record_owner(coord)) if hasattr(gval, "get") and hasattr(gval, "keys") and not isinstance(gval, type) else ():
                try:
                    held = gval.get(owner)
                except TypeError:
                    continue
                if held is not None:
                    out.append((f"{name.rsplit('.', 1)[-1]}.{gname}", held))
    return out


def _a4_walk(obj, label, found, seen, depth=0):
    if depth > 7 or id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj, bool) or obj is None or isinstance(obj, bytes):
        return
    if isinstance(obj, (int, float, np.integer, np.floating)):
        x = float(obj) if not isinstance(obj, int) else obj
        if isinstance(x, float) and not math.isfinite(x):
            found.add(("nonfinite", label))
        elif abs(x) >= _A4_ABSURD:
            found.add(("magnitude", label))
        found.add(("number", label))
        return
    if isinstance(obj, _dt.datetime):
        if obj.tzinfo is None:
            found.add(("naive", label))
        return
    if isinstance(obj, str):
        inst = _a4_instant(obj)
        if inst is not None and inst.tzinfo is None:
            found.add(("naive", label))
        found.add(("text", label))
        return
    if isinstance(obj, np.ndarray):
        if obj.dtype.kind in "fiu" and obj.size:
            arr = obj.astype(float)
            if not np.all(np.isfinite(arr)):
                found.add(("nonfinite", label))
            elif np.any(np.abs(arr) >= _A4_ABSURD):
                found.add(("magnitude", label))
        return
    if isinstance(obj, dict):
        for k, v in list(obj.items())[:200]:
            if isinstance(k, (int, np.integer)) and not isinstance(k, bool) and abs(int(k)) >= _A4_ABSURD:
                found.add(("magnitude", f"{label}<key>"))
            _a4_walk(v, f"{label}[{k}]", found, seen, depth + 1)
        return
    if isinstance(obj, (list, tuple)) or type(obj).__name__ == "deque":
        items = list(obj)
        found.add(("container", label))
        for i, v in enumerate(items[:200]):
            _a4_walk(v, f"{label}[{i}]", found, seen, depth + 1)
        return
    if callable(obj) and not hasattr(obj, "__dict__"):
        return
    if not (type(obj).__module__ or "").startswith("heatpump_optimizer"):
        return
    if dataclasses.is_dataclass(obj):
        items = [(f.name, getattr(obj, f.name, None)) for f in dataclasses.fields(obj)]
    else:
        items = list(getattr(obj, "__dict__", {}).items())
    for k, v in items[:300]:
        if not k.startswith("__"):
            _a4_walk(v, f"{label}.{k}", found, seen, depth + 1)


def _a4_scan(coord, published) -> set:
    found: set = set()
    seen = {id(coord.hass), id(coord.entry)}
    for label, value in _a4_owned(coord):
        _a4_walk(value, label, found, seen)
    _a4_walk(published, "data", found, set())
    return found


def _a4_verdict(healthy: set, mutant: set) -> set:
    """The oracle: what the mutant load installed that the healthy one did not."""
    bad = {(k, l) for (k, l) in mutant - healthy if k in ("nonfinite", "naive", "magnitude")}
    numbers = {l for (k, l) in healthy if k == "number"}
    bad |= {("type", l) for (k, l) in mutant if k in ("text", "container") and l in numbers}
    # peak_threshold_kw publishes +inf for "no ceiling yet" (a documented sentinel).
    return {(k, l) for (k, l) in bad if l != "data[peak_threshold_kw]"}


_A4_PLANT = {("number", "p.n"), ("number", "p.t"), ("naive", "p.d"), ("magnitude", "p.m"),
             ("nonfinite", "p.f"), ("text", "p.t")}
R.check(
    "the class oracle flags a planted naive, magnitude, non-finite and number-turned-text "
    "label, and nothing on the healthy set (its own control)",
    {k for k, _l in _a4_verdict({("number", "p.n"), ("number", "p.t")}, _A4_PLANT)}
    == {"naive", "magnitude", "nonfinite", "type"}
    and not _a4_verdict(_A4_PLANT, _A4_PLANT - {("text", "p.t")}),
    "the verdict under the class arm returned the wrong kinds",
)


def _a4_load(key: str, payload: dict) -> tuple[list[str], set]:
    _storage._DISK.clear()
    _storage.SAVE_COUNTS.clear()
    _storage._DISK[key] = json.dumps(payload)
    coord = _build_coord()
    coord.entry.runtime_data = coord
    loader = LOADERS[_disk_store_name(key)]
    escapes: list[str] = []
    try:
        asyncio.run(loader(coord))
    except Exception as exc:  # noqa: BLE001 -- the escape is the measurement
        escapes.append(f"loader:{type(exc).__name__}")
    # Snapshot restore reads the ring the snapshot loader filled; for every
    # other store it is a no-op, so it runs for all of them (derived, not wired).
    if key.endswith("_snapshots"):
        asyncio.run(LOADERS["thermal_learning"](coord))
    published = None
    for cname, call in (
        ("best_restore", lambda: coord._snapshot_ring.best_restore()),
        ("restore_service", lambda: asyncio.run(coord.async_restore_learned_snapshot())),
        ("publish", coord._build_data_dict),
    ):
        try:
            result = call()
            if cname == "publish":
                published = result
        except Exception as exc:  # noqa: BLE001
            escapes.append(f"{cname}:{type(exc).__name__}")
    _storage._DISK.clear()
    return escapes, _a4_scan(coord, published)


def _class_arm() -> None:
    import time
    t_start = time.monotonic()
    # Home Assistant's state, for this arm's duration only: an aware clock AND
    # a configured zone. Under the stub's default (naive clock, no zone) the
    # arm would refuse the stub's own healthy naive stamps, and a loader that
    # resolved one into UTC would break every naive round trip (F3.1's
    # recorded control, forward-carried from #1647).
    zone_before = _dt_util.DEFAULT_TIME_ZONE
    _dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    _dt_util.freeze(_A4_NOW)
    try:
        disk = _a4_seed()
        empty = sorted(
            f"{_disk_store_name(k)}:{'/'.join(map(str, p))}"
            for k, v in disk.items() for p, c in _a4_seams(v)
            if p[:1] != ("<key>",) and isinstance(c, (dict, list)) and not c
        )
        seams: dict[str, set] = {}
        mutants = 0
        null_bad: list[str] = [
            f"{k}: the boundary rewrote a healthy payload"
            for k, v in disk.items() if _sanitize(v) != v
        ]
        for key in sorted(disk):
            store = _disk_store_name(key)
            esc0, healthy = _a4_load(key, disk[key])
            if esc0 or _a4_verdict(healthy, healthy):
                null_bad.append(f"{store}: {esc0}")
            naive0 = {l for (k, l) in healthy if k in ("naive", "magnitude", "nonfinite")}
            if naive0 - {"data[peak_threshold_kw]"}:
                null_bad.append(f"{store}: healthy load holds {sorted(naive0)[:3]}")
            for path, sub, mutant in _a4_mutants(disk[key]):
                mutants += 1
                esc, found = _a4_load(key, mutant)
                why = sorted(set(esc) | {k for (k, _l) in _a4_verdict(healthy, found)})
                if why:
                    pstr = "/".join("#" if isinstance(p, int) else str(p) for p in path)
                    seams.setdefault(f"{store}:{pstr} {','.join(why)}", set()).add(
                        sub if isinstance(sub, str) else json.dumps(sub) if not (
                            isinstance(sub, float) and not math.isfinite(sub)) else repr(sub))
    finally:
        _dt_util.freeze(None)
        _dt_util.DEFAULT_TIME_ZONE = zone_before
    for seam, subs in sorted(seams.items()):
        print(f"  SEAM {seam} subs={sorted(map(str, subs))[:6]}")
    print(f"RESULT class_mutants={mutants} count")
    print(f"RESULT class_seams={len(seams)} count")
    print(f"RESULT class_unseeded_sections={len(empty)} count")
    for section in empty:
        print(f"  UNSEEDED {section}")
    print(f"RESULT class_arm_seconds={time.monotonic() - t_start:.1f}")
    R.check(
        "the class sweep drove every seeded store (it cannot go green by skipping)",
        mutants > 0 and len(disk) == len(LOADERS),
        f"mutants={mutants} stores={len(disk)} loaders={len(LOADERS)}",
    )
    R.check(
        "the healthy populated stores load clean through every loader and consumer (null control)",
        not null_bad,
        f"{null_bad}",
    )
    R.check(
        "no single-leaf malformation of a store raises, or installs a non-finite, naive, "
        "absurd-magnitude or wrong-type value anywhere the coordinator owns (class P1)",
        not seams,
        f"seams={len(seams)}",
    )


# ---------------------------------------------------------------------------
# Arm 5 -- the instant bound (round 9, persisted future instant)
# ---------------------------------------------------------------------------

def _instants(obj, path=()):
    """Every string leaf that reads as a date AND a time (longer than a date)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _instants(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _instants(v, path + (i,))
    elif isinstance(obj, str) and len(obj) > 10:
        try:
            when = _dt.datetime.fromisoformat(obj)
        except ValueError:
            return
        yield path, when


def _utc(when, zone=_dt.timezone.utc):
    """``when`` as an aware UTC instant; a naive one is wall time in ``zone``."""
    aware = when if when.tzinfo is not None else when.replace(tzinfo=zone)
    return aware.astimezone(_dt.timezone.utc)


def _with_instants(payload, when, zone):
    """The payload with every instant leaf, and two probes, set to ``when``.

    ``when`` is aware; each naive leaf is written as its wall time in
    ``zone``, the zone the store's loader reads a naive instant in
    (``QuarantiningStore``'s ``naive_zone``). The leaf thus names the same
    instant whatever zone the host or Home Assistant is configured in.
    """
    naive = when.astimezone(zone).replace(tzinfo=None).isoformat()
    out = json.loads(json.dumps(payload))
    for path, _w in list(_instants(out)):
        _set_path(out, path, naive)
    if isinstance(out, dict):
        out["__instant_probe"] = naive
        out["__instant_probe_aware"] = _utc(when).isoformat()
    return out


#: Stores whose instants no system bound governs (``lead=None``), each with
#: its reason. An opt-out not listed here, or a listed one that no longer
#: opts out, fails the arm: an exemption is reviewed, never inferred.
LEAD_OPT_OUTS = {
    "away": "the user-set return time; no system maximum exists",
    "hybrid_source": "two user switches and no instant: nothing to bound",
    "solve_pace": "counts and speeds of past solves and no instant: nothing to bound",
    "notifier": "a manual plan's expiry, the owner's instant, is a key; bounding it rewrites the key",
    "scenario_offer": "three offer/decline booleans and no instant: nothing to bound",
}


def _declared_ahead(key, data) -> dict:
    """Path -> how far past its store's lead a field's declaration lets it lie
    (``Domain.ahead_h``), read off the declaration, aliases resolved."""
    return {
        path: _dt.timedelta(hours=domain.ahead_h)
        for path, is_key, domain, _v in _store_schema.stored_fields(_store_schema.store_name(key) or "", data)
        if not is_key and domain is not None and domain.ahead_h
    }


def _instant_arm(by_name) -> None:
    """No stored instant reaches a loader beyond the clock plus its store's lead.

    Every store, through its real loader: each instant leaf -- and a probe leaf,
    so a store with none is still driven -- written 400 days ahead of the clock
    that reads it back. What ``QuarantiningStore.async_load`` hands the loader
    is recorded. None of its instants may lie beyond now plus that store's
    declared lead, or past it by the field's own declared ``ahead_h`` -- in
    every store holding the field, an embedding one included (D1-s2-01). A
    lead of ``None`` is an opt-out, printed. Null controls: an honest payload
    comes back byte-identical, and so does an instant one minute inside a
    store's lead, or a field's, so a lead cannot be dropped to zero unseen.
    """
    # An aware clock, so the instant the arm names is one instant under any
    # host or configured zone; the stub hands it out in the configured zone.
    t0 = _dt.datetime(2026, 6, 1, 12, 0, 0, tzinfo=_dt.timezone.utc)
    seen: list = []
    planned: dict = {}
    original = QuarantiningStore.async_load

    async def _recording(self):
        key = str(getattr(self, "key", None) or getattr(self, "_key", ""))
        # ``None`` reads a naive leaf on the bound's own clock, UTC.
        zone = getattr(self, "_naive_zone", _dt.timezone.utc) or _dt.timezone.utc
        written = None
        if key in planned:
            healthy, when = planned[key]
            written = _with_instants(healthy, when, zone)
            _storage._DISK[key] = json.dumps(written)
        data = await original(self)
        seen.append((key, getattr(self, "_lead", _dt.timedelta(0)), data, zone, written))
        return data

    def _load(name, key, healthy=None, when=None, payload=None):
        """Load ``key`` through ``name``'s loader: ``payload`` as given, or
        ``healthy`` with its instants set to ``when`` in the store's zone."""
        seen.clear()
        planned.clear()
        _storage._DISK.clear()
        if payload is None:
            planned[key] = (healthy, when)
            payload = _with_instants(healthy, when, _dt.timezone.utc)
        _storage._DISK[key] = json.dumps(payload)
        asyncio.run(LOADERS[name](_build_coord()))
        _storage._DISK.clear()
        planned.clear()
        return [r[:4] + ((r[4] if r[4] is not None else payload),) for r in seen if r[0] == key]

    escaped, opted_out, rewritten, lead_lost, driven, checked = [], [], [], [], 0, 0
    ahead_written: list = []
    QuarantiningStore.async_load = _recording
    _dt_util.freeze(t0)
    try:
        for name in LOADERS:
            if name not in by_name:
                continue
            key, healthy = by_name[name]
            records = _load(name, key, healthy, t0 + _dt.timedelta(days=400))
            driven += bool(records)
            for _key, lead, data, zone, _w in records:
                if lead is None:
                    opted_out.append(name)
                    continue
                bound = t0 + lead
                ahead = _declared_ahead(key, data)
                for path, when in _instants(data):
                    checked += 1
                    if _utc(when, zone) > bound + ahead.get(path, _dt.timedelta(0)):
                        escaped.append(f"{name}:{'/'.join(map(str, path))}")
            for _key, lead, data, _z, honest in _load(name, key, healthy, t0 - _dt.timedelta(hours=1)):
                if json.dumps(data, sort_keys=True) != json.dumps(honest, sort_keys=True):
                    rewritten.append(name)
                if lead:
                    inside_at = t0 + lead - _dt.timedelta(minutes=1)
                    for _k, _l, kept, _z2, inside in _load(name, key, healthy, inside_at):
                        if json.dumps(kept, sort_keys=True) != json.dumps(inside, sort_keys=True):
                            lead_lost.append(name)
        # What an honest clock wrote, the same clock reads back unchanged: the
        # real writers of the two stores that hold legitimate futures, at
        # their longest lead, so a lead dropped to zero cannot go unseen.
        _storage._DISK.clear()
        writer = _build_coord()
        from heatpump_optimizer import boost as _boost, const as _acc
        _boost.held_for(writer).set("dhw", True, _dt_util.now())
        asyncio.run(_boost.persist(writer))
        _far = max(_acc.LEAD_BUCKETS)
        writer._accuracy.note_lead_prediction(t0 + _dt.timedelta(hours=_far), _far, 21.0)
        asyncio.run(writer._async_save_accuracy())
        # D1-s2-01: the snapshot ring embeds the accuracy learner, due and all,
        # through the real writer the heartbeat calls.
        writer._snapshot_ring.take(
            _dt_util.now(), writer._learner_snapshot_payloads(), writer._accuracy.summary(), True)
        asyncio.run(writer._async_save_snapshots())
        written = {n: by_name[n][0] for n in ("boost", "accuracy", "snapshots")}
        wrote = {n: json.loads(_storage._DISK[k]) for n, k in written.items()}
        for name, key in written.items():
            for _k, _l, kept, zone, _w in _load(name, key, payload=wrote[name]):
                if json.dumps(kept, sort_keys=True) != json.dumps(wrote[name], sort_keys=True):
                    lead_lost.append(f"{name} (writer round trip)")
                if any(_utc(w, zone) > t0 for _p, w in _instants(wrote[name])):
                    ahead_written.append(name)
        ahead_written = sorted(set(ahead_written))
    finally:
        QuarantiningStore.async_load = original
        _dt_util.freeze(None)
    R.check(
        "no stored instant reaches a loader beyond the clock plus its store's lead",
        not escaped,
        f"escaped={escaped[:8]} of {len(escaped)}",
    )
    R.check(
        "the instant sweep drove every loader and checked instants (not vacuous)",
        driven == len(LOADERS) and checked >= 2 * (driven - len(LEAD_OPT_OUTS)),
        f"driven={driven} loaders={len(LOADERS)} instants_checked={checked}",
    )
    R.check(
        "every lead opt-out is a listed, reasoned one, and every listed one opts out",
        set(opted_out) == set(LEAD_OPT_OUTS),
        f"opted_out={sorted(set(opted_out))} listed={sorted(LEAD_OPT_OUTS)}",
    )
    R.check(
        "an honest payload comes back byte-identical (null control)",
        not rewritten,
        f"rewritten={rewritten}",
    )
    R.check(
        "each writer round trip carries an instant ahead of the clock (not vacuous)",
        ahead_written == ["accuracy", "boost", "snapshots"],
        f"ahead_written={ahead_written}",
    )
    R.check(
        "an instant inside its store's lead survives the load (a lead is not lost)",
        not lead_lost,
        f"lead_lost={lead_lost}",
    )
    print(f"RESULT instant_escaped_total={len(escaped)} count")
    print(f"RESULT instant_stores_driven={driven} count")
    print(f"RESULT instant_leaves_checked={checked} count")
    print(f"RESULT instant_lead_opt_outs={sorted(set(opted_out))}")


def _store_rules_arm(by_name) -> None:
    """The rules ``store.py`` owns for every store: the load prelude, the save
    digest and the report rules (R10-STORE).

    Prelude (D7-s4-81): a document that is valid JSON but not a mapping, under
    every store's key, through every real loader -- ``LOADERS``, which the
    reach sweep holds equal to the derived boundary set -- starts afresh and
    raises nothing. Digest (ARCH2-s2 P3): ``async_save_if_changed`` skips only
    the exact payload this store last accepted, forgets it on any other write,
    and retries a failed one. Report rules (ARCH3-s6 P3): ``quarantines`` is
    the next load's scrub, poisoned keys included; ``off_domain`` reads every
    field of a foreign key's document as undeclared.
    """
    raised = []
    for name, loader in LOADERS.items():
        if name not in by_name:
            continue
        key = by_name[name][0]
        for document in ([1], "x", 7):
            _storage._DISK.clear()
            _storage._DISK[key] = json.dumps(document)
            try:
                asyncio.run(loader(_build_coord()))
            except Exception as exc:  # noqa: BLE001 - the escape is the finding
                raised.append(f"{name}<-{document!r}: {type(exc).__name__}")
    _storage._DISK.clear()
    R.check(
        "a store holding JSON that is not a mapping fails no loader (load_mapping, D7-s4-81)",
        not raised,
        f"raised={raised[:6]} of {len(raised)}",
    )
    print(f"RESULT store_non_mapping_raises={len(raised)} count")

    # A stored key spelled like a trie declaration ("" holds a leaf's Domain,
    # "~" a map key's) is data. One corrupt leaf so keyed must not raise out
    # of the load and drop the whole store, here or in a store embedding it
    # (#2375's review). store_fuzz never generates the shape.
    iso = "2026-01-01T12:00:00+00:00"
    acc_key, acc_healthy = by_name["accuracy"]
    snap_key = by_name["snapshots"][0]
    shapes = {
        '"" key at an instant leaf': lambda a: a.__setitem__("samples", [{"t": {"": iso}}]),
        '"" key holding a list': lambda a: a.__setitem__("samples", [{"t": {"": [iso]}}]),
        '"~" key holding an instant': lambda a: a.__setitem__("lead_sigma", {"~": iso}),
    }
    lost = []
    for label, corrupt in shapes.items():
        doc = json.loads(json.dumps(acc_healthy))
        corrupt(doc["accuracy"])
        ring = {"snapshots": [{"taken_at": iso, "healthy": True,
                               "learners": {"accuracy": doc["accuracy"]}}]}
        for key, payload, kept in (
            (acc_key, doc, lambda c: len(c._peak_tracker.peaks) == len(acc_healthy["peaks"]["peaks"])),
            (snap_key, ring, lambda c: len(c._snapshot_ring.snapshots) == 1),
        ):
            _storage._DISK.clear()
            _storage._DISK[key] = json.dumps(payload)
            coord = _build_coord()
            try:
                asyncio.run(LOADERS[_store_schema.store_name(key)](coord))
            except Exception as exc:  # noqa: BLE001 - the escape is the finding
                lost.append(f"{label} in {_store_schema.store_name(key)}: {type(exc).__name__}")
                continue
            if not kept(coord):
                lost.append(f"{label} in {_store_schema.store_name(key)}: the store was dropped")
    _storage._DISK.clear()
    R.check(
        'a stored "" or "~" key is data, not a step into the declaration: '
        "the store and an embedding one still load",
        not lost and len(acc_healthy["peaks"]["peaks"]) == 2,
        f"lost={lost}",
    )

    async def _digest_run() -> list:
        st = QuarantiningStore(None, 1, f"{const.DOMAIN}_{ENTRY_ID}_digest_probe")
        key = st._store_key
        _storage.SAVE_COUNTS.clear()
        counts = []
        await st.async_save_if_changed({"a": 1})
        await st.async_save_if_changed({"a": 1})
        counts.append(_storage.SAVE_COUNTS.get(key, 0))  # 1: the repeat skipped
        await st.async_save({"b": 2})
        await st.async_save_if_changed({"a": 1})
        counts.append(_storage.SAVE_COUNTS.get(key, 0))  # 3: a plain save forgot it
        failing = QuarantiningStore(None, 1, f"{const.DOMAIN}_{ENTRY_ID}_digest_fail")
        disk_save, full = _storage.Store.async_save, [failing._store_key]

        async def _once_full(self, data):
            if self._key in full:
                full.remove(self._key)
                raise OSError("disk full")
            await disk_save(self, data)
        _storage.Store.async_save = _once_full
        try:
            try:
                await failing.async_save_if_changed({"c": 3})
            except OSError:
                pass
            await failing.async_save_if_changed({"c": 3})
        finally:
            _storage.Store.async_save = disk_save
        counts.append(_storage.SAVE_COUNTS.get(failing._store_key, 0))  # 1: retried
        _storage._DISK.clear()
        _storage.SAVE_COUNTS.clear()
        return counts

    counts = asyncio.run(_digest_run())
    R.check(
        "the save digest skips only the payload its store last accepted, "
        "forgets it on a plain save and retries a failed one (ARCH2-s2 P3)",
        counts == [1, 3, 1],
        f"save counts {counts} (want [1, 3, 1])",
    )

    acc_key = by_name["accuracy"][0]
    probes = {
        "clean": ({"a": [1, "x"]}, False),
        "non-finite leaf": ({"a": [float("inf")]}, True),
        "poisoned key": ({"1e300": 1}, True),
    }
    wrong = [label for label, (doc, want) in probes.items() if _store.quarantines(doc) is not want]
    foreign = _store_schema.off_domain("no_such_store_key", {"x": 1, "y": [2]})
    R.check(
        "quarantines() is the next load's scrub, keys included; a foreign key declares nothing",
        not wrong and foreign == ["x", "x", "y", "y/0"] and _store_schema.off_domain(acc_key, {}) == [],
        f"wrong={wrong} foreign={foreign}",
    )


# ---------------------------------------------------------------------------
# Arm 6 -- the declared domain (round 9, class P1, card C1)
# ---------------------------------------------------------------------------

# Arm 4 refuses poison and magnitude; it cannot refuse a finite value outside
# the domain only the field's writer knows (a duty of 1.5, a decile of 12). It
# also misses a loader that drops a whole valid grid for one bad cell. This arm
# reads each stored field's domain from ``store.DOMAINS`` and measures, through
# the real loaders and the real savers (what a store holds after a load is what
# its saver writes from the live model).
#
#   * coverage: every leaf and map key the rich seed's savers write has a
#     declared domain (no allow-list: an undeclared field is refused), and
#     the seed itself lies in its declarations;
#   * out/in: every bounded field (and bounded key) substituted just outside
#     its domain comes back inside it. Substituted with a fresh value inside
#     its domain, it comes back as that value (the probe reaches live state, so
#     a green out-probe is not a field the loader never read);
#   * blast radius: one bad cell in a grid costs that cell, not its
#     neighbours, unless the declaration names the grid ``whole`` and why;
#   * null control: the healthy seed round-trips unchanged.

def _a6_enrich(coord, t0) -> None:
    """Arm 6's rich seed: every section a saver can write, with distinct values.

    Direct state sets (the Arm 4 idiom) where a learner's update path would
    need hours of history; the savers that write them are the real ones.
    """
    from heatpump_optimizer.manual_plan import ManualOverride
    from heatpump_optimizer.comfort_learning import OverrideEvent
    ld = t0.date().isoformat()
    grid = [[round(0.05 + 0.1 * i + 0.03 * j, 4) for j in range(2)] for i in range(6)]
    derate = coord._defrost
    derate.duty = grid
    derate.factors = [[round(0.6 + 0.05 * i + 0.02 * j, 4) for j in range(2)] for i in range(6)]
    for name in ("counts", "duty_counts", "duty_events"):
        setattr(derate, name, [[i + j + 1 for j in range(2)] for i in range(6)])
    for day in (1, 2, 5, 6):  # weekdays and a weekend, so both shape rows learn
        when = t0 - _dt.timedelta(days=day)
        coord._price_model.observe_day(when, [0.5 + 0.1 * ((h * (day + 3)) % 11) for h in range(24)])
        coord._price_model.observe_day_quarters(
            when, [0.5 + 0.05 * ((q * (day + 2)) % 7) for q in range(96)])
    coord._price_learner.days_seen = {ld, "2026-01-13"}
    coord._price_learner.quarter_days_seen = {ld}
    for decile, kw in ((2, 3.0), (5, 5.5), (8, 8.0)):
        learners_of(coord).freq_map.observe(30.0 + 5 * decile, kw, 20.0, 100.0)
    # Counts behind the learned ratios: one nothing was learned for gives way at the load (#5070), and no probe of it would land.
    learners_of(coord).buffer_cooling_samples, learners_of(coord).cop_samples = 6, 7
    learners_of(coord).solar_aperture["n"] = 8.0
    learners_of(coord).capacity_envelope[3] = [7.5, 2]
    learners_of(coord).cop_baseline[(4, False)] = [3.1, 5]
    learners_of(coord).cop_baseline[(4, True)] = [2.4, 3]
    learners_of(coord).internal_gains_profile = [round(0.2 + 0.01 * h, 3) for h in range(24)]
    coord._snow_accum_last = t0
    coord._last_heavy_snow = t0
    for cusum in (learners_of(coord).vent_cusum, learners_of(coord).cop_health_cusum):
        cusum.stat = 0.3
        cusum.evidence = ["a reading"]
        cusum.last_fed = t0
    # The seed's colder bucket as a measured floor at partial load: the fold
    # seeds it with no capping sample, count 0 (#1955 fold e; D15-s1-05).
    learners_of(coord).capacity_envelope[-1] = [6.0, 0]
    # The space tracker's sample for an interval no price covered: the
    # coordinator records it unpriced (#2229; D15-s1-04); the DHW one stays priced.
    import dataclasses
    coord._accuracy.samples[-1] = dataclasses.replace(
        coord._accuracy.samples[-1], predicted_cost=None, actual_cost=None)
    for tracker in (coord._accuracy, coord._dhw_accuracy):
        tracker.lead_sigma = {3.0: 0.4, 6.0: 0.7}
        tracker.lead_counts = {3.0: 4, 6.0: 2}
        tracker.note_lead_prediction(t0 + _dt.timedelta(hours=3), 3.0, 21.5)
    coord._comfort_learner.record_override(OverrideEvent(
        when=t0, delta_c=1.0, indoor_temp=20.0, planned_setpoint=21.0, relative_price=0.8))
    coord._ledger.add(t0 - _dt.timedelta(days=40), "spot", kwh=3.0, sek=4.0)
    coord._month_reports["2025-12"] = coord._freeze_month_report("2025-12")
    coord._score_day = {"day": ld, "kwh": 2.0, "sek": 3.0, "spot_sum": 4.0, "spot_h": 2.0,
                        "bought": {"0.5": [1.0, 0.5], "2.5": [1.0, 2.5]}, "free_streak": 1.0}
    coord._operation_score = 72.0
    coord._start_counter.months["2026-01"] = 3
    coord._start_counter.lifetime = 9
    coord._energy_totals_since = ld
    coord._legionella.disinfect.owned = ["switch.immersion"]
    coord._manual_override = ManualOverride(
        space_slots=[(_A4_NOW + _dt.timedelta(hours=1), _A4_NOW + _dt.timedelta(hours=2))],
        dhw_slots=None, expires_at=_A4_NOW + _dt.timedelta(hours=6), created_at=t0)
    coord._away_state.migrated_helpers = True
    learners_of(coord).flow_bias.bias_k, learners_of(coord).flow_bias.samples = 2.5, 4
    # The draw window with a learned floor (R11-OUTSIDE-HONEST-METERED-FLOOR,
    # Bankaifan #3529), so every draw/ leaf is driven, the floor's included.
    from heatpump_optimizer.draw_range import DrawRange
    draw = DrawRange(config=(1.0, 5.0), floor_kw=1.5, floor_since=2, overdraws=1)
    draw.samples.extend([(1.25, 1.0), (1.75, 1.5), (2.5, 2.0)])
    draw.commands.extend([(35.5, 55.0), (40.5, 55.0), (45.5, 55.0)])
    draw.idle.extend([0.125, 0.375])
    draw.ceiling.extend([(3.25, t0.timestamp() - 3600.0, "probe")])
    coord._accuracy.draw = draw
    learners_of(coord).measured_cop.record(3.17, True, 52.5, t0 - _dt.timedelta(hours=2))
    learner = coord._dhw_learner
    for name, low in (("hourly_profile", 0.5), ("profile_weekday", 0.75), ("profile_weekend", 0.25)):
        # Dyadic, mean exactly 1: the loader's renormalisation is the identity
        # on it (an arbitrary learned profile moves an ulp).
        setattr(learner, name, [low if h % 2 else 2.0 - low for h in range(24)])
    learner.draw_stats.reservoirs["evening"] = [3.5, 4.5, 2.0]
    # Populate the per-zone emitter learner so its persisted leaves are probed.
    elr = learners_of(coord).emitter_learner
    elr.ensure_specs(coord._ctx._thermal_params)
    elr.count, elr.zone_counts, elr.excess_sum, elr.excess_weight, elr.excess_max = 5, [3], 50.0, 5.0, 15.0
    elr.on_residuals, elr.off_residuals = [0.05], [-0.05]


def _a6_savers():
    import importlib

    def mod(name):
        return importlib.import_module("heatpump_optimizer." + name)

    def _save_pace(c):
        # What the loader installed, as if not yet on disk: keep_pace skips an unchanged pace.
        gate = mod("solve_gate").gate_for(c)
        gate.pace_saved = mod("work").Pace(kills=9)
        return mod("boost").keep_pace(c.hass, c.entry.entry_id, gate)

    return {
        "thermal_learning": lambda c: learners_of(c).async_save(),
        "price_model": lambda c: c._async_save_price_model(),
        "ledger": lambda c: c._async_save_ledger(),
        "accuracy": lambda c: c._async_save_accuracy(),
        "energy": lambda c: c._async_save_energy_totals(),
        "manual_plan": lambda c: c._async_save_manual_plan(),
        "snapshots": lambda c: c._async_save_snapshots(),
        "dhw_profile": lambda c: c._dhw_learner.async_save_profile(),
        "dhw_draws": lambda c: c._dhw_learner.async_save_draws(),
        "dhw_legionella": lambda c: c._legionella.async_save(),
        "boost": lambda c: mod("boost").persist(c),
        "away": lambda c: mod("away").persist_override(c, c._away_state),
        "hybrid_source": lambda c: mod("boost").set_hybrid_source(c, {"hybrid_source_enabled": True}),
        "solve_pace": _save_pace,
        "pump_duty": lambda c: mod("pump_arbiter")._persist(c),
        "duty_switch": lambda c: mod("duty_switch")._persist(mod("duty_switch").record_for(c)),
        "notifier": _save_notifier,
        "debug": _save_debug,
        "off_restore": lambda c: mod("off_restore")._save(mod("off_restore")._RECORDS[c.entry]),
        "room_history": lambda c: mod("room_record")._persist(mod("room_record")._record_for(c)),
        "fault_log": lambda c: mod("fault_log")._save(mod("fault_log")._RECORDS[c.entry]),
        "slab_state": _save_slab_state,
        "tank_memory": _save_tank_memory,
        "room_source": lambda c: mod("boost").persist_room_source(c, {**c._config, **_ROOM_SOURCE_CFG}, throttle=False),
        "scenario_offer": lambda c: mod("scenario_offer").async_save_offer_state(
            c.hass, c.hass.data.get(mod("scenario_offer")._CACHE_KEY)
        ),
    }


def _a6_roundtrip(store: str, payload, savers) -> tuple[object, list[str]]:
    """What ``store`` holds after its loader reads ``payload`` and its saver writes."""
    key = _disk_store_key(store)
    _storage._DISK.clear()
    _storage._DISK[key] = json.dumps(payload)
    coord = _build_coord()
    coord.entry.runtime_data = coord
    escapes = []
    try:
        asyncio.run(LOADERS[store](coord))
        if store == "ledger":  # the fuse advisor's own reader of this store
            loaded = asyncio.run(_coord_mod._stored_fuse_advisor(coord._ledger_store))
            coord._fuse_advisor, coord._fuse_advisor_due = loaded or ({}, None)
        if store == "snapshots":  # the ring is opaque until a restore reads it
            asyncio.run(coord.async_restore_learned_snapshot())
        _storage._DISK.clear()
        for name in _A6_RESTORED if store == "snapshots" else (store,):
            asyncio.run(savers[name](coord))
    except Exception as exc:  # noqa: BLE001 -- the escape is the measurement
        escapes.append(type(exc).__name__)
    after = {_disk_store_name(k): json.loads(v)
             for k, v in _storage._DISK.items()}
    _storage._DISK.clear()
    if store == "snapshots":
        return after, escapes
    return after.get(store), escapes


#: What a snapshot restore writes back: the ring, and every learner store it
#: restores (a snapshot's learner payloads are opaque in the ring by design).
_A6_RESTORED = ("snapshots", "thermal_learning", "dhw_profile", "dhw_draws", "price_model",
                "accuracy")


def _a6_probes(domain):
    """(out, in) substitutes for a bounded domain: just outside, freshly inside."""
    if domain.kind == "choice" and domain.choices and all(isinstance(x, float) for x in domain.choices):
        return [max(domain.choices) + 1.0], list(domain.choices[:1])
    if domain.kind == "choice":
        return ["zz-no-such-choice"], list(domain.choices[-1:])
    if domain.kind not in ("real", "int"):
        return [], []
    lo, hi = domain.lo, domain.hi
    span = (hi - lo) if math.isfinite(lo) and math.isfinite(hi) else 2.0
    step = max(1, round(span / 2)) if domain.kind == "int" else span / 2
    outs = [v for v, ok in ((hi + step, math.isfinite(hi)), (lo - step, math.isfinite(lo))) if ok]
    inside = lo + span * 0.37 if math.isfinite(lo) else hi - 1.37 if math.isfinite(hi) else 1.37
    inside = min(max(round(inside) if domain.kind == "int" else inside, lo), hi)
    # A domain unbounded below admits a negative value, and a loader that
    # floors it at zero (the signed cost totals, F9.3 review) is refused only
    # by an in-probe below zero.
    below = [min(hi, 0.0) - (2 if domain.kind == "int" else 1.37)] if not math.isfinite(lo) else []
    return outs, [inside] + below


def _a6_off(store: str, payload, restored: bool = False) -> list[str]:
    """Fields off their declaration; ``restored``: a snapshot load's write-back."""
    if restored:
        return [f"{name}:{o}" for name, held in payload.items()
                for o in _a6_off(name, held) if not (name == "snapshots" and "/learners/" in o)]
    return [
        "/".join(map(str, p)) + ("~" if k else "")
        for p, k, d, v in _store_schema.stored_fields(store, payload)
        if d is None or not _store_schema.in_domain(d, v, k)
    ]


def _a6_get(obj, path):
    for step in path:
        obj = obj[step]
    return obj


def _a6_grid(path, seed):
    """The grid a cell belongs to (its innermost numeric list), or None."""
    parent = _a6_get(seed, path[:-1]) if path and isinstance(path[-1], int) else None
    # A grid is a list of more than one number of one type; a mixed
    # ``[ratio, count]`` pair is one entry, and the entry is the unit a bad
    # cell may cost.
    numeric = isinstance(parent, list) and len(parent) > 1 and len({type(x) for x in parent}) == 1 \
        and type(parent[0]) in (int, float)
    return path[:-1] if numeric else None


def _a6_lost(seed, after, grid, cell) -> int:
    """Cells of ``grid`` other than ``cell`` that a load changed."""
    try:
        before, now = _a6_get(seed, grid), _a6_get(after, grid)
    except (KeyError, IndexError, TypeError):
        return len(_a6_get(seed, grid))
    if not isinstance(now, list):
        return len(before) - 1
    if len(now) == len(before):
        return sum(1 for i, (a, b) in enumerate(zip(before, now)) if i != cell and a != b)
    # An entry list the loader re-ranks or shortens: count survivors, not places.
    kept = [x for i, x in enumerate(before) if i != cell]
    for x in now:
        if x in kept:
            kept.remove(x)
    return len(kept)


def _a6_sampled(seed, path) -> bool:
    """Grid rows and cells first and last only (the P1 RCA's cut): a middle
    cell is loaded by the same line as its ends."""
    for i, step in enumerate(path):
        if isinstance(step, int) and 0 < step < len(_a6_get(seed, path[:i])) - 1:
            return False
    return True


#: Bad values for a ``whole`` cost probe, kept where the field's domain refuses them.
_A6_WRONG = (None, "x", [1])
_A6_GONE = object()  # a leaf the load dropped

#: The cell-only declarations whose bad value costs other leaves, each with the
#: most other leaves it costs. Empty since R11-SEAM-store-cells-loaders-P2 gave
#: each entry the cell half of the sweep recorded at #3714 a ``whole=`` reason
#: or a loader that keeps its neighbours. The sweep refuses a cell-only field
#: missing here that costs any other leaf, one listed here whose cost grew past
#: its entry, and an entry whose field no longer costs one (stale: delete it).
_A6_CELL_SPENT: dict[str, int] = {}


def _a6_cell_refusals(cell: dict) -> list[str]:
    """The cell-only declarations ``cell`` (label -> measured cost) refuses
    against :data:`_A6_CELL_SPENT`."""
    out = []
    for label, cost in sorted(cell.items()):
        known = _A6_CELL_SPENT.get(label, 0)
        if cost > known:
            out.append(f"{label} costs {cost} other leaves, declared cell-only (recorded {known})")
    out += [f"{label} recorded at {cost}, and no bad value costs another leaf (stale)"
            for label, cost in sorted(_A6_CELL_SPENT.items()) if label in cell and not cell[label]]
    out += [f"{label} recorded, and no cell-only field of that name was swept (stale)"
            for label in sorted(_A6_CELL_SPENT) if label not in cell]
    return out


#: How an ``order_free`` reason names the sibling list its loader pairs it with by index.
_A6_ZIPPED = re.compile(r"zipped with `([^`/]+)`")


def _a6_partner(domain) -> str | None:
    found = _A6_ZIPPED.search(domain.order_free)
    return found.group(1) if found else None


def _a6_order_free_refusals(domains) -> list[str]:
    """Every ``order_free`` marker in ``domains`` (``store.DOMAINS``'s shape)
    the sweep refuses, by declaration and never by a seed's shape
    (R11-SEAM-store-cells part 0). The marker excuses a moved survivor, so it
    is admitted only where position is no leaf's identity:

    (a) A flat terminal list: one ``#``, the last segment. A ``#/#`` grid
        indexes a coordinate. A fixed-index row is declared per index
        (``/0``, ``/1``), so the marker cannot be written there.
    (b) No ``whole=``: a grid normalised or indexed jointly is positional.
    (c) Every other flat cell-only list of its record is marked too, or is a
        marked list's zipped partner. Two index-aligned lists of one record
        are positional (a promise's ``room`` and ``cost`` per step).
    (d) A named partner is a flat list of the same record. Its own marker,
        if any, names this list back.
    """
    out = []
    for store, table in sorted(domains.items()):
        for key, d in sorted(table.items()):
            if isinstance(d, str) or not d.order_free:
                continue
            label, parts = f"{store}:{key}", key.split("/")
            if parts.count("#") != 1 or parts[-1] != "#" or len(parts) < 2:
                out.append(f"(a) {label} order_free, and not a flat terminal list")
            if d.whole:
                out.append(f"(b) {label} order_free beside whole={d.whole!r}")
            prefix, name = "/".join(parts[:-2] + [""]), parts[-2]
            siblings = {k[len(prefix):-2]: v for k, v in table.items()
                        if k.startswith(prefix) and k.endswith("/#") and not isinstance(v, str)
                        and "/" not in k[len(prefix):-2] and k[len(prefix):-2] not in (name, "#", "")}
            partner = _a6_partner(d)
            paired = {partner} | {_a6_partner(v) for v in siblings.values() if v.order_free}
            out += [f"(c) {label} order_free beside the cell-only list `{n}`, neither marked "
                    f"nor a marked list's zipped partner (index-aligned)"
                    for n, v in sorted(siblings.items())
                    if n not in paired and not v.whole and not v.order_free]
            mate = siblings.get(partner) if partner is not None else None
            if partner is not None and mate is None:
                out.append(f"(d) {label} zipped with `{partner}`, no flat list of its record")
            elif mate is not None and mate.order_free and _a6_partner(mate) != name:
                out.append(f"(d) {label} zipped with `{partner}`, whose own marker does not name it back")
    return out


def _a6_order_free_lists(path, domain) -> tuple:
    """The list (and its zipped partner) an ``order_free`` cell belongs to."""
    if not domain.order_free:
        return ()
    partner = _a6_partner(domain)
    return (tuple(path[:-1]),) + ((tuple(path[:-2]) + (partner,),) if partner else ())


def _a6_rows(obj, lists):
    try:
        cols = [_a6_get(obj, p) for p in lists]
    except (KeyError, IndexError, TypeError):
        return []
    return [json.dumps(row) for row in zip(*cols)] if all(isinstance(c, list) for c in cols) else []


def _a6_multiset_lost(seed, after, lists, cell) -> int:
    """Elements of an order-free list (index-zipped rows, for a pair) other
    than the probed ``cell`` that a load lost, compared as multisets.

    A moved survivor costs nothing; a missing one costs one. A surplus copy
    of a survivor costs one too: a loader filled the dropped place with a
    neighbour (``_a6_lost``'s survivor shape). One surplus element equal to
    no survivor is the probed cell's own repair.
    """
    kept = Counter(r for i, r in enumerate(_a6_rows(seed, lists)) if i != cell)
    have = Counter(_a6_rows(after, lists) if after is not None else [])
    extra = have - kept
    copies = sum(n for r, n in extra.items() if r in kept)
    fresh = sum(n for r, n in extra.items() if r not in kept)
    return sum((kept - have).values()) + copies + max(0, fresh - 1)


def _a6_whole_cost(store: str, seed, path, domain, savers) -> int:
    """The most leaves of ``store`` other than ``path`` that one bad value at
    ``path`` changes through the real loader and saver: what a ``whole``
    declaration licenses, measured (R11-OUTSIDE-HONEST-METERED-FLOOR carry 2).
    An ``order_free`` list (and its zipped partner) is compared as a multiset
    of its elements, every other leaf by path."""
    cost = 0
    before = dict(_leaf_paths(seed))
    lists = _a6_order_free_lists(path, domain)
    for sub in [v for v in _a6_probes(domain)[0] + list(_A6_WRONG) if not _store_schema.in_domain(domain, v)]:
        mutant = json.loads(json.dumps(seed))
        _set_path(mutant, path, sub)
        after, esc = _a6_roundtrip(store, mutant, savers)
        if esc or after is None:
            return len(before)
        now = dict(_leaf_paths(after))
        cost = max(cost, sum(1 for k in before.keys() | now.keys()
                             if k != tuple(path) and not any(k[:len(p)] == p for p in lists)
                             and before.get(k, _A6_GONE) != now.get(k, _A6_GONE))
                   + (_a6_multiset_lost(seed, after, lists, path[-1]) if lists else 0))
    return cost


def _a6_store(store, seed, savers, out):
    """Drive one store's declared fields; append refusals to ``out``."""
    for path, is_key, domain, value in _store_schema.stored_fields(store, seed):
        if domain is None or not _a6_sampled(seed, path):
            continue
        # A ``whole`` declaration is a licence for a bad cell to cost its
        # neighbours, so one no bad value uses is over-broad; a cell-only
        # declaration licenses no such cost, so one a bad value spends is
        # under-declared. The snapshot ring is skipped: its learner leaves
        # alias the stores measured here, and a restore writes those stores,
        # not the ring.
        if not is_key and store != "snapshots":
            label = f"{store}:{'/'.join('#' if isinstance(p, int) else str(p) for p in path)}"
            cost = _a6_whole_cost(store, seed, path, domain, savers)
            side = out["whole"] if domain.whole else out["cell"]
            side[label] = max(side.get(label, 0), cost)
        outs, ins = _a6_probes(domain)
        label = f"{store}:{'/'.join('#' if isinstance(p, int) else str(p) for p in path)}"
        label += "~" if is_key else ""
        for sub in outs + ins + ([None] if _a6_grid(path, seed) and not is_key else []):
            mutant = json.loads(json.dumps(seed))
            if is_key:
                parent = _a6_get(mutant, path[:-1])
                text = str(sub) if domain.kind != "int" else str(int(sub))
                if text in parent:
                    continue  # the fresh key is already a sibling's
                parent[text] = parent.pop(path[-1])
            else:
                _set_path(mutant, path, sub)
            after, esc = _a6_roundtrip(store, mutant, savers)
            out["driven"] += 1
            if esc:
                out["refused"].add(f"{label} raised {esc} on {sub!r}")
                continue
            off = _a6_off(store, after, store == "snapshots") if after is not None else []
            after = after.get("snapshots") if store == "snapshots" and after else after
            if sub in outs and off:
                out["refused"].add(f"{label} held {sub!r} out of domain: {off[:2]}")
            grid = _a6_grid(path, seed) if not is_key else None
            if sub not in ins and grid and not domain.whole:
                lost = _a6_lost(seed, after, grid, path[-1])
                if lost:
                    out["refused"].add(f"{label} bad cell {sub!r} cost {lost} neighbour(s)")
            if sub in ins and not is_key and not domain.unread:
                try:
                    held = _a6_get(after, path)
                except (KeyError, IndexError, TypeError):
                    held = "<gone>"
                # Back as the seed (never read), or with its sign lost (floored).
                lost_sign = all(isinstance(x, (int, float)) for x in (held, sub)) and (held < 0) != (sub < 0)
                if held != sub and (held == value or lost_sign):
                    out["unreached"].add(f"{label} in-domain {sub!r} came back {held!r}")


def _duty_night_bounds_check() -> None:
    """The duty record's loader admits a night register exactly where its
    declaration does, at each edge of the clock field and one past it: the
    domain sweep's probes land far outside (R11-SEAM-store-cells part 5)."""
    from heatpump_optimizer import arbiter_record
    rows = []
    for slot in sorted(arbiter_record.NIGHT_KEYS):
        for key in (f"written/{slot}/0", f"night_before/{slot}"):
            domain = _store_schema.DOMAINS["pump_duty"][key]
            for value in (int(domain.lo) - 1, int(domain.lo), int(domain.hi), int(domain.hi) + 1):
                rows.append((key, value, arbiter_record.writable(slot, value), _store_schema.in_domain(domain, value)))
    split = [r for r in rows if r[2] != r[3]]
    R.check(
        "the duty record's loader admits a night register exactly where store.py declares it, "
        "at each clock edge and one past it",
        not split and {r[2] for r in rows} == {True, False} and len(rows) == 8 * len(arbiter_record.NIGHT_KEYS),
        f"rows={len(rows)} split={split[:4]}",
    )


#: The pair reason and the clock edges, as literals. Reading either off the
#: declaration stays green when that declaration is reverted to its base line.
_DUTY_PAIR = "an unreadable value or time drops the slot's (value, at) pair"
_DUTY_EDGES = {
    "night_start_hour": (0, 23), "night_end_hour": (0, 23),
    "night_start_minute": (0, 59), "night_end_minute": (0, 59),
}


def _duty_written_pair_check() -> None:
    """Each value field the three line-reverts touch is declared to drop its
    pair, and the loader does drop it, against literals rather than the table."""
    from heatpump_optimizer import arbiter_record
    table = _store_schema.DOMAINS["pump_duty"]
    keys = ("written/silent/0", *(f"written/{slot}/0" for slot in _DUTY_EDGES))
    bare = [k for k in keys if table[k].whole != _DUTY_PAIR]
    split = []
    for slot, (lo, hi) in _DUTY_EDGES.items():
        domain = table[f"written/{slot}/0"]
        for value in (lo - 1, lo, hi, hi + 1):
            inside = lo <= value <= hi
            if arbiter_record.writable(slot, value) is not inside or _store_schema.in_domain(domain, value) is not inside:
                split.append((slot, value))
    at = "2026-01-10T06:00:00+00:00"
    doc = {"written": {
        "mode": ["heat", at], "silent": ["on", at],
        "night_start_hour": [24, at], "night_start_minute": [0, at],
        "night_end_hour": [6, at], "night_end_minute": [60, at],
    }}
    _storage._DISK.clear()
    _storage._VERSIONS.clear()
    saved = arbiter_record.store_of(FakeHass({}), "pair")
    asyncio.run(saved.async_save(doc))
    held = arbiter_record.ArbiterState()
    asyncio.run(arbiter_record.load_record(
        held, lambda: arbiter_record.store_of(FakeHass({}), "pair"), FakeHass({})))
    loaded = {slot: value for slot, (value, _at) in held.written.items()}
    R.check(
        "a bad silent value or an out-of-clock night register drops that slot's (value, at) pair, "
        "and those value fields are declared whole for that reason",
        not bare and not split and loaded == {"mode": "heat", "night_start_minute": 0, "night_end_hour": 6},
        f"bare={bare} split={split[:4]} loaded={loaded}",
    )


#: The peak list's planted marker: the loader pairs it with its labels by index.
_A6_PEAKS_ZIPPED = "the billed-peak mean ranks the peaks, zipped with `peak_days`"


def _a6_order_free_arm(seeds, savers) -> dict:
    """The order-free marker's admission and cost comparison, each driven by
    its own planted control (R11-SEAM-store-cells part 0)."""
    from heatpump_optimizer import tariff

    def marked(*keys):
        table = {store: dict(t) for store, t in _store_schema.DOMAINS.items()}
        for store, key, *why in keys:
            table[store][key] = table[store][key]._replace(order_free=why[0] if why else "planted")
        return _a6_order_free_refusals(table)

    def refused(tag, label, *keys):
        return any(r.startswith(f"({tag}) {label} ") for r in marked(*keys))

    peaks, closed = ("accuracy", "peaks/peaks/#", _A6_PEAKS_ZIPPED), ("accuracy", "peaks/closed_peaks/#")
    admission = {
        "(a) a #/# grid": refused("a", "accuracy:defrost/factors/#/#", ("accuracy", "defrost/factors/#/#")),
        "(a) a fixed-index row": refused(
            "a", "pump_duty:written/dhw_setpoint/0", ("pump_duty", "written/dhw_setpoint/0")),
        "(b) a jointly normalised grid": refused(
            "b", "price_model:model/shapes/#/#", ("price_model", "model/shapes/#/#")),
        "(b) an hour-indexed list": refused(
            "b", "thermal_learning:internal_gains_profile/#", ("thermal_learning", "internal_gains_profile/#")),
        "(c) a step-indexed promise": refused(
            "c", "accuracy:accuracy/promises/*/room/#", ("accuracy", "accuracy/promises/*/room/#")),
        "(c) peaks, partner unnamed": refused(
            "c", "accuracy:peaks/peaks/#", ("accuracy", "peaks/peaks/#"), closed),
        "(d) a partner outside the record": refused(
            "d", "accuracy:peaks/peaks/#", ("accuracy", "peaks/peaks/#", "zipped with `no_such`"), closed),
        "(d) a partner not naming it back": refused(
            "d", "accuracy:peaks/peaks/#", peaks, closed, ("accuracy", "peaks/peak_days/#")),
    }
    admitted = marked(peaks, closed, ("dhw_draws", "reservoirs/*/#"), ("accuracy", "accuracy/draw/idle/#"),
                      ("price_model", "days_seen/#"), ("price_model", "quarter_days_seen/#"))
    # The comparison, per loader. A ring: its real loader, one dropping the
    # whole reservoir, one filling the dropped place with a neighbour's copy,
    # one repairing it. The peaks: a loader dropping peak i with label j
    # (i != j), and the same marker with no partner named.
    draws, cell = seeds["dhw_draws"], ("reservoirs", "evening", 0)
    ring = _store_schema.DOMAINS["dhw_draws"]["reservoirs/*/#"]._replace(order_free="planted")
    real = LOADERS["dhw_draws"]

    def planted(change):
        async def load(c):
            await real(c)
            change(c._dhw_learner.draw_stats.reservoirs["evening"])
        return load

    costs = {"ring unmarked": _a6_whole_cost("dhw_draws", draws, cell, ring._replace(order_free=""), savers)}
    for name, change in (("ring", None), ("ring dropped whole", lambda r: r.clear()),
                         ("ring with a copy", lambda r: r.append(r[0])),
                         ("ring with a repair", lambda r: r.append(0.5))):
        LOADERS["dhw_draws"] = planted(change) if change else real
        try:
            costs[name] = _a6_whole_cost("dhw_draws", draws, cell, ring, savers)
        finally:
            LOADERS["dhw_draws"] = real
    stored = tariff._stored_peaks

    def mispaired(values, days):
        bad = [i for i, v in enumerate(values) if not _store_schema.in_domain(_store_schema.DOMAINS["accuracy"]["peaks/peaks/#"], v)]
        if bad and isinstance(days, list) and len(days) > 1:
            i, j = bad[0], (bad[0] + 1) % len(days)
            values, days = [v for k, v in enumerate(values) if k != i], [d for k, d in enumerate(days) if k != j]
        return stored(values, days)

    acc, peak = seeds["accuracy"], _store_schema.DOMAINS["accuracy"]["peaks/peaks/#"]
    costs["peaks"] = _a6_whole_cost("accuracy", acc, ("peaks", "peaks", 0), peak._replace(order_free=peaks[2]), savers)
    costs["peaks unzipped"] = _a6_whole_cost(
        "accuracy", acc, ("peaks", "peaks", 0), peak._replace(order_free="planted"), savers)
    tariff._stored_peaks = mispaired
    try:
        costs["peaks mispaired"] = _a6_whole_cost(
            "accuracy", acc, ("peaks", "peaks", 0), peak._replace(order_free=peaks[2]), savers)
    finally:
        tariff._stored_peaks = stored
    # Every flat cell-only list, the marker planted on it alone: the domain
    # the admission decides, printed for the reviewer to sort by meaning.
    flat = {f"{store}:{key}": marked((store, key)) for store, table in sorted(_store_schema.DOMAINS.items())
            for key, d in sorted(table.items()) if not isinstance(d, str) and not d.whole
            and key.endswith("/#") and key.count("#") == 1}
    return {"refused": _a6_order_free_refusals(_store_schema.DOMAINS), "admission": admission, "flat": flat,
            "admitted": admitted, "costs": costs, "ring": len(draws["reservoirs"]["evening"])}


def _a6_order_free_checks(of) -> None:
    for line in of["refused"]:
        print(f"  ORDER_FREE {line}")
    for name, cost in sorted(of["costs"].items()):
        print(f"  ORDER_FREE_COST {name} {cost} other leaves")
    for label, refusals in sorted(of["flat"].items()):
        print(f"  ORDER_FREE_ALONE {label} {refusals[0][:3] if refusals else 'admitted'}")
    print(f"RESULT domain_order_free_flat={len(of['flat'])} count")
    print(f"RESULT domain_order_free_refused={len(of['refused'])} count")
    R.check(
        "every order_free marker store.DOMAINS declares is admitted: a flat terminal list, "
        "no whole=, its record's other cell-only lists marked or its zipped partner",
        not of["refused"],
        f"refused={of['refused']}",
    )
    R.check(
        "the order-free admission refuses each planted marker by its own clause, and admits "
        "the rings the rule calls order-free (R11-SEAM-store-cells part 0, its controls)",
        all(of["admission"].values()) and not of["admitted"],
        f"missed={[k for k, v in of['admission'].items() if not v]} admitted={of['admitted']}",
    )
    c = of["costs"]
    R.check(
        "an order-free ring costs nothing for a moved survivor, and still costs a loader that "
        "drops it whole (every other element) or fills the dropped place with a neighbour's "
        "copy (one; Carry: R11-SEAM-store-cells item survivor-dup-control); a repaired cell "
        "equal to no survivor is the cell's own",
        c["ring"] == 0 and c["ring dropped whole"] == of["ring"] - 1 and c["ring with a copy"] == 1
        and c["ring with a repair"] == 0 and c["ring unmarked"] > 0,
        f"costs={c} ring={of['ring']}",
    )
    R.check(
        "a zipped order-free pair costs nothing for a moved (peak, label) row, and costs a "
        "loader that drops peak i with label j; unzipped, the shifted labels cost",
        c["peaks"] == 0 and c["peaks mispaired"] > 0 and c["peaks unzipped"] > 0,
        f"costs={c}",
    )


#: Each subtree :func:`_a6_kept_arm` removes, as the load at the base wrote it back.
_A6_ABSENT = {
    "away override": {"active": False, "migrated_helpers": True, "return_time": None},
    "comfort": {"configured_weight": 5.0, "evidence": 0.0, "history": [], "last_update": None,
                "learned_weight": 5.0, "overrides": 0},
    "days seen": [], "fuse advice": {}, "ledger months": {}, "month reports": {}, "score day": {},
    "tile overrides": None,
}


#: Days that parse as a date but are not the ISO day the writer stores, each
#: sorting after every real day: non-padded, and an ISO week date, which
#: ``date.fromisoformat`` reads from Python 3.11.
_A6_LOOSE_DAYS = ["2026-1-5", "2026-W01-1"]
#: A seen-set at its retention.
_A6_FULL_DAYS = [(_dt.date(2025, 1, 1) + _dt.timedelta(days=i)).isoformat()
                 for i in range(_price_model.DAYS_SEEN_RETENTION)]


def _a6_kept_arm(seeds, savers) -> dict:
    """Each loader R11-SEAM-store-cells-loaders-P2 changed, through the real
    loader and saver. A present row plants one bad leaf in a populated
    subtree: its record goes and every other record stays. An absent row
    removes the subtree: the load is what it was before the change (the D12
    null control, its values held as literals)."""
    def back(store, change):
        mutant = json.loads(json.dumps(seeds[store]))
        change(mutant)
        return _a6_roundtrip(store, mutant, savers)[0] or {}

    def without(d, *keys):
        return {k: v for k, v in d.items() if k not in keys}

    led, acc, away = seeds["ledger"], seeds["accuracy"], seeds["away"]
    month, report = led["ledger"]["months"]["2026-01"], led["month_reports"]["2025-12"]
    book, tile, comfort = led["score_day"], led["price_tiles"]["target_plus_1"], acc["comfort"]
    reset = {**comfort, "learned_weight": comfort["configured_weight"], "evidence": 0.0, "overrides": 0}
    row = {"t": "x", **{k: 1.0 for k in ("delta_c", "indoor_temp", "planned_setpoint", "relative_price")}}
    present = {
        "ledger: a bad line costs its line only": (back("ledger", lambda m: m["ledger"]["months"]["2026-01"][
            "lines"].update(grid={"kwh": "x", "sek": 1.0}))["ledger"]["months"].get("2026-01"), month),
        "ledger: a bad meta mean costs its mean only": (back("ledger", lambda m: m["ledger"]["months"]["2026-01"][
            "meta"].update(bad={"sum": 1.0, "count": "x"}))["ledger"]["months"].get("2026-01"), month),
        "receipt: a bad start count costs itself": (back("ledger", lambda m: m["month_reports"]["2025-12"].update(
            compressor_starts="x"))["month_reports"].get("2025-12"), without(report, "compressor_starts")),
        "receipt: a bad comparison costs the comparison": (back("ledger", lambda m: m["month_reports"]["2025-12"][
            "contract_comparison"].update(kwh="x"))["month_reports"].get("2025-12"),
            without(report, "contract_comparison")),
        "receipt: a stored receipt that is no mapping is dropped alone": (back("ledger", lambda m: m[
            "month_reports"].update({"2025-11": [1]}))["month_reports"], led["month_reports"]),
        "receipt: a bad reconciling line drops the receipt": (back("ledger", lambda m: m["month_reports"]["2025-12"][
            "lines"]["spot"].update(kwh="x"))["month_reports"].get("2025-12"), None),
        "book: a bad energy cell zeroes its pair, and the prices that split it go with it": (back(
            "ledger", lambda m: m["score_day"].update(kwh="x"))["score_day"],
            {**without(book, "bought"), "kwh": 0.0, "sek": 0.0}),
        "book: a bad price's cell drops that price only": (back("ledger", lambda m: m["score_day"]["bought"].update(
            {"0.5": [1.0, "x"]}))["score_day"], {**book, "bought": without(book["bought"], "0.5")}),
        "book: a bad day keeps the free-day streak": (back("ledger", lambda m: m["score_day"].update(day="x"))[
            "score_day"], {"free_streak": book["free_streak"]}),
        "tiles: a bad override keeps its sibling": (back("ledger", lambda m: m["price_tiles"]["target_plus_1"][
            "overrides"].update(target_temp="x"))["price_tiles"]["target_plus_1"].get("overrides"),
            without(tile["overrides"], "target_temp")),
        "price model: an unparseable day is dropped alone from either seen-set": (
            (lambda after: [after["days_seen"], after["quarter_days_seen"]])(back("price_model", lambda m: (
                m["days_seen"].append("x"), m["quarter_days_seen"].append(2)))),
            [seeds["price_model"]["days_seen"], seeds["price_model"]["quarter_days_seen"]]),
        "price model: a day the store's day domain refuses is dropped alone from either seen-set": (
            (lambda after: [after["days_seen"], after["quarter_days_seen"]])(back("price_model", lambda m: (
                m["days_seen"].extend(_A6_LOOSE_DAYS), m["quarter_days_seen"].extend(_A6_LOOSE_DAYS)))),
            [seeds["price_model"]["days_seen"], seeds["price_model"]["quarter_days_seen"]]),
        "price model: a refused day evicts no real day from a full seen-set": (
            back("price_model", lambda m: m.update(days_seen=_A6_FULL_DAYS + _A6_LOOSE_DAYS))["days_seen"],
            _A6_FULL_DAYS),
        "comfort: an estimator reset keeps the history and its clock": (back("accuracy", lambda m: m["comfort"].update(
            evidence="x"))["comfort"], reset),
        "comfort: a bad history row is dropped alone": (back("accuracy", lambda m: m["comfort"]["history"].append(
            row))["comfort"], comfort),
        "away: an unreadable migration flag keeps the override": (without(back("away", lambda m: m.update(
            migrated_helpers=None)), "migrated_helpers"), without(away, "migrated_helpers")),
    }
    absent = {
        "ledger months": back("ledger", lambda m: m["ledger"].pop("months"))["ledger"].get("months"),
        "month reports": back("ledger", lambda m: m.pop("month_reports")).get("month_reports"),
        "score day": back("ledger", lambda m: m.pop("score_day")).get("score_day"),
        "tile overrides": back("ledger", lambda m: m["price_tiles"]["target_plus_1"].pop("overrides"))[
            "price_tiles"]["target_plus_1"].get("overrides"),
        "fuse advice": back("ledger", lambda m: m.pop("fuse_advisor")).get("fuse_advisor"),
        "days seen": back("price_model", lambda m: m.pop("days_seen")).get("days_seen"),
        "comfort": back("accuracy", lambda m: m.pop("comfort")).get("comfort"),
        "away override": back("away", lambda m: m.clear()),
    }
    return {"present": present, "absent": absent}


def _domain_arm() -> None:
    import time
    t_start = time.monotonic()
    zone_before = _dt_util.DEFAULT_TIME_ZONE
    _dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    _dt_util.freeze(_A4_NOW)
    savers = _a6_savers()
    out = {"driven": 0, "refused": set(), "unreached": set(), "whole": {}, "cell": {}}
    try:
        disk = _a4_seed(enrich=_a6_enrich)
        seeds = {_disk_store_name(k): v for k, v in disk.items()}
        undeclared = sorted({o for s, v in seeds.items() for o in _a6_off(s, v)})
        # A document an earlier release wrote, before R10-HOTFIX-COP-UNMEASURED
        # renamed the COP watch's keys (85ee2bfb, shape kept), and the ring's
        # snapshots of one: declared, never read, gone at the next save (D15-s1-04).
        tl = seeds["thermal_learning"]
        legacy_tl = {**tl, **{k.replace("_measured", ""): tl[k]
                              for k in ("cop_baseline_measured", "cop_health_cusum_measured")}}
        legacy_ring = json.loads(json.dumps(seeds["snapshots"]))
        for snap in legacy_ring["snapshots"]:
            snap["learners"]["thermal_learning"] = legacy_tl
        legacy_fields = sum(1 for p, *_ in _store_schema.stored_fields("thermal_learning", legacy_tl)
                            if p and p[0] in ("cop_baseline", "cop_health_cusum"))
        legacy_off = _a6_off("thermal_learning", legacy_tl) + _a6_off("snapshots", legacy_ring)
        legacy_back = _a6_roundtrip("thermal_learning", legacy_tl, savers)
        roundtrip = sorted(s for s, v in seeds.items() if s != "snapshots"
                           and _a6_roundtrip(s, v, savers) != (v, []))
        # A restore writes back only what a snapshot carries, so its null is
        # the ring unchanged and every store it restored inside its domain.
        restored, esc = _a6_roundtrip("snapshots", seeds["snapshots"], savers)
        roundtrip += esc + _a6_off("snapshots", restored, True) + (
            ["snapshots ring"] if restored.get("snapshots") != seeds["snapshots"] else [])
        planted = json.loads(json.dumps(seeds["energy"]))
        planted["zz_planted"] = 1.0
        control = _a6_off("energy", planted)
        # _close_score_day's free-day branch writes a book with no day, only
        # the #908 streak; a restart before the next fold must keep it.
        streak = {**seeds["ledger"], "score_day": {"free_streak": 3.0}}
        streak_back = (_a6_roundtrip("ledger", streak, savers)[0] or {}).get("score_day")
        for store in sorted(seeds):
            _a6_store(store, seeds[store], savers, out)
        # The cost probe's own control, through the same sweep: a ``whole``
        # planted on a cell-only leaf (the overdraw count) is refused, and the
        # configuration that keys the draw record is not.
        fields = _store_schema.stored_fields
        planted = ("accuracy", "draw", "overdraws")
        _store_schema.stored_fields = lambda name, payload: [
            (p, k, d._replace(whole="planted") if p == planted and d else d, v)
            for p, k, d, v in fields(name, payload)]
        control_out = {"driven": 0, "refused": set(), "unreached": set(), "whole": {}, "cell": {}}
        try:
            _a6_store("accuracy", seeds["accuracy"], savers, control_out)
        finally:
            _store_schema.stored_fields = fields
        whole_control = [control_out["whole"].get(f"accuracy:accuracy/draw/{leaf}")
                         for leaf in ("overdraws", "config/#")]
        # The cell half's control: the configuration that keys the draw record,
        # planted cell-only, is refused.
        keyed = ("accuracy", "draw", "config", 0)
        _store_schema.stored_fields = lambda name, payload: [
            (p, k, d._replace(whole="") if p[:3] == keyed[:3] and d else d, v)
            for p, k, d, v in fields(name, payload)]
        cell_out = {"driven": 0, "refused": set(), "unreached": set(), "whole": {}, "cell": {}}
        try:
            _a6_store("accuracy", seeds["accuracy"], savers, cell_out)
        finally:
            _store_schema.stored_fields = fields
        cell_control = [r for r in _a6_cell_refusals(cell_out["cell"])
                        if r.startswith("accuracy:accuracy/draw/config/# ")]
        order_free = _a6_order_free_arm(seeds, savers)
        kept = _a6_kept_arm(seeds, savers)
    finally:
        _dt_util.freeze(None)
        _dt_util.DEFAULT_TIME_ZONE = zone_before
    fields = sum(len(_store_schema.stored_fields(s, v)) for s, v in seeds.items())
    for line in sorted(out["refused"]):
        print(f"  DOMAIN {line}")
    for line in sorted(out["unreached"]):
        print(f"  UNREACHED {line}")
    print(f"RESULT domain_stores={len(seeds)} count")
    print(f"RESULT domain_fields={fields} count")
    print(f"RESULT domain_probes={out['driven']} count")
    print(f"RESULT domain_refused={len(out['refused'])} count")
    print(f"RESULT domain_unreached={len(out['unreached'])} count")
    unused = sorted(k for k, v in out["whole"].items() if not v)
    for line in unused:
        print(f"  WHOLE {line} declared whole, and no bad value costs more than the cell")
    for label, cost in sorted(out["whole"].items()):
        print(f"  COST {label} {cost} other leaves (whole)")
    print(f"RESULT domain_whole_fields={len(out['whole'])} count")
    print(f"RESULT domain_whole_unused={len(unused)} count")
    spent = [k for k, v in out["cell"].items() if v]
    cell_refused = _a6_cell_refusals(out["cell"])
    for line in cell_refused:
        print(f"  CELL {line}")
    print(f"RESULT domain_cell_fields={len(out['cell'])} count")
    print(f"RESULT domain_cell_spent={len(spent)} count")
    print(f"RESULT domain_cell_refused={len(cell_refused)} count")
    print(f"RESULT domain_arm_seconds={time.monotonic() - t_start:.1f}")
    R.check(
        "every store the rich seed writes is seeded, and every field it writes is declared "
        "in store.DOMAINS and lies in its declaration (no allow-list)",
        len(seeds) == len(LOADERS) and not undeclared,
        f"stores={sorted(seeds)} off={undeclared[:6]}",
    )
    R.check(
        "an earlier release's COP watch keys, in its document and the ring's snapshots of it, "
        "are declared, and the loader reads none of them (D15-s1-04)",
        legacy_fields > 0 and not legacy_off and legacy_back == (tl, []),
        f"fields={legacy_fields} off={legacy_off[:6]} escaped={legacy_back[1]}",
    )
    R.check(
        "a planted undeclared field is refused (the coverage check's own control)",
        control == ["zz_planted~", "zz_planted"],
        f"control={control}",
    )
    R.check(
        "the healthy rich seed round-trips unchanged through every loader and saver (null control)",
        not roundtrip,
        f"changed={roundtrip}",
    )
    R.check(
        "a day-less score_day book (the free-day close's streak) survives a reload (#908)",
        streak_back == {"free_streak": 3.0},
        f"came back {streak_back!r}",
    )
    R.check(
        "the domain sweep drove every bounded field (it cannot go green by skipping)",
        out["driven"] > 0,
        f"probes={out['driven']}",
    )
    R.check(
        "no stored field substituted just outside its declared domain is held live, and "
        "no one bad grid cell costs its neighbours (class P1, card C1)",
        not out["refused"],
        f"refused={len(out['refused'])}",
    )
    R.check(
        "every whole= declaration is used: some bad value of the field costs more than its own "
        "cell through the real loader (R11-OUTSIDE-HONEST-METERED-FLOOR carry 2)",
        out["whole"] and not unused,
        f"whole={len(out['whole'])} unused={unused}",
    )
    R.check(
        "the whole sweep refuses a whole planted on a cell-only leaf (the overdraw count), and "
        "measures a cost on the configuration that keys the draw record (its own control)",
        whole_control[0] == 0 and (whole_control[1] or 0) > 0,
        f"overdraws={whole_control[0]} config={whole_control[1]}",
    )
    R.check(
        "no cell-only declaration costs another leaf beyond its recorded entry: a bad value "
        "the declaration says costs only its cell keeps every other leaf (#3714 review)",
        out["cell"] and not cell_refused,
        f"cell={len(out['cell'])} refused={cell_refused}",
    )
    R.check(
        "the cell sweep refuses the configuration that keys the draw record when it is "
        "planted cell-only (its own control)",
        len(cell_control) == 1,
        f"refused={cell_control}",
    )
    _a6_order_free_checks(order_free)
    wrong = {k: f"{got!r} != {want!r}" for k, (got, want) in kept["present"].items() if got != want}
    R.check(
        "a bad leaf in a populated store subtree costs only its own record through the real "
        "loader: a ledger line or mean, a receipt field, a day-book pair, a tile override, a "
        "seen day, the comfort estimator or a history row, the away flag (R11-SEAM-store-cells P2)",
        len(kept["present"]) == 16 and not wrong,
        f"wrong={wrong}",
    )
    print(f"  KEPT_ABSENT {kept['absent']}")
    R.check(
        "with each such subtree absent the load is what it was before the change (D12 null control)",
        kept["absent"] == _A6_ABSENT,
        f"absent={kept['absent']}",
    )
    R.check(
        "every in-domain probe reaches live state (the out-probes are not vacuous)",
        not out["unreached"],
        f"unreached={len(out['unreached'])}",
    )
    from heatpump_optimizer import dhw_learning
    R.check(
        "the DHW profile's declared ceiling is dhw_learning's own (a literal, since that "
        "module imports the store)",
        _store_schema.DOMAINS["dhw_profile"]["hourly_profile/#"].hi == dhw_learning.DHW_PROFILE_MAX_INTENSITY,
        f"declared={_store_schema.DOMAINS['dhw_profile']['hourly_profile/#'].hi}",
    )
    _overflow_sites()
    _finite_float_census()
    _number_door_arm()


def _overflow_sites() -> None:
    """The float() sites a Python int past a double reaches in production.

    orjson (storage, config entries, HTTP) never yields such an int and the
    store boundary scrubs one, so these are the ones fed by what orjson does
    not parse: entity attributes and service-call fields (the F3.3 lead,
    D1-s5-03's shape). ``const.finite_float`` is the one coercion the
    coordinator's forecast reads, ``freq_control`` and ``inputs`` share
    (D7-s2-58). Each must refuse it as unreadable, not raise.
    """
    from heatpump_optimizer import const as _ff_const, wood_fuel
    huge = 10 ** 400
    got = {}
    for name, call, want in (
        ("const.finite_float", lambda: _ff_const.finite_float(huge, 1.5), 1.5),
        ("wood_fuel._wood_slots_error",
         lambda: wood_fuel._wood_slots_error([{"liters": huge}], []), "invalid_wood_slots"),
    ):
        try:
            got[name] = call() == want
        except Exception as exc:  # noqa: BLE001 -- the raise is the defect
            got[name] = type(exc).__name__
    R.check(
        "an int past a double refuses as unreadable at each attribute- or service-fed float() site",
        all(v is True for v in got.values()),
        f"{got}",
    )


_REPLAY_ALONE = "the export loads this file with no sibling, so it writes the owner's rule out (tests/debug_collect.py compares)"
#: Hand-written reads of a number that are not the owners', each with its site
#: count and why it is none of theirs to do. The count is part of the entry, so a
#: second read in a listed function is a new one; an entry with no site is stale.
_HAND_READ_DISPOSITIONS: dict[str, tuple[int, str]] = {
    "assistant.py::_shown_value": (1, "a bit-length test on a value it prints"),
    "cop_law.py::derated_cop": (2, "scalar or array: the solver's own numbers"),
    "debugger.py::_arbiter_cell": (1, "a flag's trace cell is 1 or 0"),
    "debugger.py::_finite": (1, "which leaves of an exported tree finite_float scrubs"),
    "draw_range.py::_cell": (1, "how a cell of our own row is spelled"),
    "entity.py::_finite_foreign": (1, "which leaves of a published tree are scrubbed"),
    "heat_price.py::_finite": (1, "one pass over a series of plain floats; any other goes to finite_float"),
    "lockstep.py::ranked_starts": (1, "the solver's own scores; the handler is the objective's"),
    "replay_doc.py::_collect_strings": (1, _REPLAY_ALONE),
    "replay_doc.py::_number": (1, _REPLAY_ALONE),
    "replay_doc.py::_pv_value": (1, _REPLAY_ALONE),
    "replay_doc.py::_scan_leaf": (1, _REPLAY_ALONE),
    "replay_doc.py::clean_value": (1, _REPLAY_ALONE),
    "replay_doc.py::json_decimal_places": (2, _REPLAY_ALONE),
    "replay_doc.py::numeric": (2, _REPLAY_ALONE),
    "replay_doc.py::text_ok": (1, _REPLAY_ALONE),
    "room_history.py::_times": (1, "a column of whole numbers in text this module packed; int() of text only raises ValueError"),
    "room_history.py::_unpack": (1, "a column of whole numbers in text this module packed; int() of text only raises ValueError"),
    "store.py::_poisoned": (2, "the opposite question: whether text spells a number no writer stores"),
    "store_schema.py::in_domain": (1, "a JSON key, always text, read by its declared kind"),
    "thermal_model.py::partload_factor": (2, "scalar or array: the solver's own numbers"),
    "zone_physics.py::_run_span": (1, "scalar or array: the solver's own numbers"),
}
#: Probe -> the owner's answer with default 1.5 (the round-10 bool policy:
#: True is not a number; text is read when it is a finite number).
_FINITE_FLOAT_PROBES = (
    (None, 1.5), (0, 0.0), (2.5, 2.5), (np.float32(1.5), 1.5), (np.int64(4), 4.0),
    ("2.5", 2.5), ("", 1.5), ("warm", 1.5), ("nan", 1.5), ("inf", 1.5),
    (float("nan"), 1.5), (float("-inf"), 1.5), (10 ** 400, 1.5),
    (True, 1.5), (False, 1.5), (np.bool_(True), 1.5), (b"3", 1.5), ([1], 1.5),
)


_NUMERIC = frozenset({"int", "float", "Real", "Number", "Integral", "Rational", "number", "floating", "integer"})
_READS = frozenset({"float", "int", "asarray", "array", "float64", "fromiter", "isfinite"})
_REFUSALS = frozenset({"TypeError", "ValueError", "OverflowError", "ArithmeticError"})
_CATCH_ALL = frozenset({"Exception", "BaseException"})


def _last_name(node: ast.AST | None) -> str | None:
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else None


def _names_in(node: ast.AST | None) -> set[str]:
    return set() if node is None else {name for n in ast.walk(node) if (name := _last_name(n))}


def _is_hand_read(node: ast.AST, numeric: set[str]) -> bool:
    """Whether ``node`` decides by hand if a value is a number: the census's rule.

    A conversion whose failure is caught here (``try`` or ``suppress``; under a handler of
    everything only one that is a statement's whole value, as such a handler round a
    service call or a solve guards no read), a test of a value's type against a numeric one, or a conversion straight
    off an entity's state or a ``raw``/``stored``/``saved`` value, which raises.
    """
    def converts(body: list[ast.stmt]) -> bool:
        # A builtin named but not called is handed on: ``map(float, raw)``, ``(int if whole else float)(raw)``.
        return any(
            (isinstance(n, ast.Call) and n.args and _last_name(n.func) in _READS)
            or (isinstance(n, ast.Name) and n.id in ("float", "int") and isinstance(n.ctx, ast.Load))
            for st in body for n in ast.walk(st))

    if isinstance(node, (ast.Try, ast.TryStar)):
        caught = set().union(*(_names_in(h.type) if h.type else _CATCH_ALL for h in node.handlers))
        whole = [st for st in node.body if isinstance(value := getattr(st, "value", None), ast.Call)
                 and _last_name(value.func) in _READS]
        return converts(node.body) if caught & _REFUSALS else bool(caught & _CATCH_ALL) and converts(whole)
    if isinstance(node, (ast.With, ast.AsyncWith)):
        quiet = set().union(*(_names_in(i.context_expr) for i in node.items))
        return "suppress" in quiet and bool(quiet & (_REFUSALS | _CATCH_ALL)) and converts(node.body)
    if isinstance(node, ast.Call) and _last_name(node.func) in ("isinstance", "issubclass") and len(node.args) == 2:
        return bool(_names_in(node.args[1]) & numeric)
    if isinstance(node, ast.Compare):
        sides = [node.left, *node.comparators]
        return (any(isinstance(s, ast.Call) and _last_name(s.func) == "type" for s in sides)
                and any(_names_in(s) & numeric for s in sides if not isinstance(s, ast.Call)))
    if isinstance(node, ast.MatchClass):
        return _last_name(node.cls) in numeric
    if isinstance(node, ast.Call) and _last_name(node.func) in ("float", "int") and node.args:
        read = node.args[0].values[0] if isinstance(node.args[0], ast.BoolOp) else node.args[0]
        source = read.func.value if isinstance(read, ast.Call) and _last_name(read.func) == "get" else read
        source = source.value if isinstance(source, ast.Subscript) else source
        return _last_name(source) in ("state", "attributes") and isinstance(source, ast.Attribute) or (
            isinstance(source, ast.Name) and source.id in ("raw", "stored", "saved") and source is not read)
    return False


def _hand_reads(sources: dict[str, str]) -> Counter[str]:
    """``module::function`` -> how many reads in it decide by hand what a number is."""
    found: Counter[str] = Counter()
    for name, text in sources.items():
        tree = ast.parse(text)
        # A module's own name for the numeric types counts as they do.
        numeric = set(_NUMERIC) | {t.id for st in tree.body if isinstance(st, ast.Assign) and isinstance(st.value, ast.Tuple)
                                   and _names_in(st.value) & _NUMERIC for t in st.targets if isinstance(t, ast.Name)}

        def walk(node: ast.AST, where: str) -> None:
            for child in ast.iter_child_nodes(node):
                if _is_hand_read(child, numeric):
                    found[f"{name}::{where or '<module>'}"] += 1
                scope = isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                walk(child, f"{where}.{child.name}".lstrip(".") if scope else where)
        walk(tree, "")
    return found


#: One hand-written read each, in every spelling the rule must see.
_HAND_READ_PLANTS = (
    "try:\n        x = float(v)\n    except ValueError:\n        x = None",
    "try:\n        x = float(v)\n    except (TypeError, ValueError):\n        x = None",
    "try:\n        x = int(v)\n    except (TypeError, ValueError, OverflowError) as err:\n        x = None",
    "try:\n        x = [float(i) for i in v]\n    except TypeError:\n        x = None",
    "try:\n        x = list(map(float, v))\n    except ValueError:\n        x = None",
    "try:\n        x = (int if w else float)(v)\n    except ValueError:\n        x = None",
    "try:\n        x = np.asarray(v, dtype=float)\n    except ValueError:\n        x = None",
    "try:\n        x = math.isfinite(v)\n    except TypeError:\n        x = False",
    "try:\n        x = float(v)\n    except ArithmeticError:\n        x = None",
    "try:\n        x = float(v)\n    except Exception:\n        x = None",
    "try:\n        x = float(v)\n    except:\n        x = None",
    "try:\n        x = float(v)\n    except* ValueError:\n        x = None",
    "with suppress(ValueError):\n        x = float(v)",
    "with contextlib.suppress(TypeError, ValueError):\n        x = int(v)",
    "x = v if isinstance(v, (int, float)) else None",
    "x = v if isinstance(v, int | float) else None",
    "x = v if isinstance(v, float) else None",
    "x = v if isinstance(v, numbers.Real) else None",
    "x = v if isinstance(v, np.floating) else None",
    "x = v if isinstance(v, _PLAIN) else None",
    "x = v if type(v) in (int, float) else None",
    "x = v if type(v) is float else None",
    "x = v if float is type(v) else None",
    "x = v if issubclass(type(v), int) else None",
    "match v:\n        case float():\n            x = v",
    "x = float(v.state)",
    "x = float(hass.states.get(v).state)",
    "x = int(v.attributes.get('mode') or 0)",
    "x = float(v.attributes['power'])",
    "raw = v\n    x = float(raw['kw'])",
    "stored = v\n    x = int(stored.get('n', 0))",
)
#: None of these decides what a number is.
_HAND_READ_CLEAN = (
    "x = finite_float(v)", "x = typed_number(v)", "x = finite_float(v.state)", "x = float(v)", "x = float(v.room_temperature)",
    "x = isinstance(v, (str, dict))", "x = isinstance(v, bool)", "x = type(v) is dict",
    "try:\n        x = date.fromisoformat(v)\n    except ValueError:\n        x = None",
    "try:\n        x = float(v)\n    except KeyError:\n        x = None",
    "try:\n        x = send(float(v))\n    except Exception:\n        x = None",
    "with suppress(KeyError):\n        x = float(v)",
)


def _finite_float_census() -> None:
    """One door for a number from outside (D7-s2-58, #2239; round 13, ADR-R13-016).

    ``const.finite_float`` and the readers built on it, ``typed_number``,
    ``typed_int``, ``finite_floats`` and ``stored_count``, decide what a number is.
    Sites that decided it by hand differed on a bool, text, NaN and an int past a
    double. The census returns every such site (``_is_hand_read``), refuses one that
    is no owner and has no disposition, refuses a stale or outgrown disposition, and
    drives the owner on the probe table. Its preconditions are asserted: each
    planted spelling is returned, and no clean one is."""
    from heatpump_optimizer.const import finite_float
    found = _hand_reads({p.name: p.read_text() for p in sorted(PKG.glob("*.py"))})
    owners = {"const.py::finite_float", "const.py::typed_number", "const.py::typed_int"}
    stray = {site: n for site, n in sorted(found.items()) if site not in owners and site not in _HAND_READ_DISPOSITIONS}
    moved = {site: (n, found[site]) for site, (n, _why) in _HAND_READ_DISPOSITIONS.items() if found[site] != n}

    def reads(body: str) -> int:
        return _hand_reads({"m.py": f"_PLAIN = (int, float)\n\n\ndef plant(v, w=None):\n    {body}\n    return x\n"})["m.py::plant"]

    missed = [body for body in _HAND_READ_PLANTS if reads(body) < 1]
    extra = [body for body in _HAND_READ_CLEAN if reads(body)]
    R.check(
        "every finite-float coercion is const.finite_float or a dispositioned site, in any "
        "spelling: each planted one is found and no clean one is (D7-s2-58, ADR-R13-016)",
        not stray and not moved and owners <= set(found) and not missed and not extra,
        f"stray={stray} moved={moved} owners_missing={sorted(owners - set(found))} missed={missed} extra={extra}",
    )
    wrong = {}
    for probe, want in _FINITE_FLOAT_PROBES:
        got = finite_float(probe, 1.5)
        if not (got == want and type(got) is float):
            wrong[repr(probe)] = got
    R.check(
        "const.finite_float reads a real number or numeric text, and nothing else "
        "-- not a bool, bytes, NaN, an infinity or an int past a double",
        not wrong and finite_float(None) is None,
        f"wrong={wrong}",
    )
    print(f"RESULT hand_written_number_reads={sum(found.values())} count")


def _number_door_arm() -> None:
    """What each place does with a number it cannot read (round 13, ADR-R13-016).

    The door says what a number is; what its absence means is the place's own:
    refused, the value in force kept, or the absent-data default. Each row drives the
    production function with every unreadable value and one good one (null control)."""
    from types import SimpleNamespace as NS
    from heatpump_optimizer import (
        accuracy, assistant, boost, config_flow, debugger, defrost, dhw_draws, dhw_learning, dhw_planner, diagnosis,
        diagnostics, duty_legs, emitter_learning, grid_fee, inputs, notifier, pump_slots, scenario_offer, tariff,
        thermal_learning, thermal_model, topology,
    )
    nan, inf = float("nan"), float("inf")
    params = thermal_model.ThermalParameters.from_config({})
    model = thermal_model.ThermalModel(params)
    start = _dt.datetime(2026, 1, 10, tzinfo=_dt.timezone.utc)

    def promise(**over):
        plan = {"room": [20.0, 20.0], "space": [1.0], "dhw": [], "prices": [1.0], **over}
        return accuracy.plan_promise(start, 0.25, plan["room"], plan["space"], plan["dhw"], plan["prices"]) is not None

    def gains(hour, profile=(0.5,) * 24):
        p = dataclasses.replace(params, internal_gains_profile=list(profile))
        return thermal_model.ThermalModel(p).internal_gains_at(hour)

    def mass(name):
        def clamped(value):
            p = thermal_model.ThermalParameters()
            setattr(p, name, value)
            p.clamp()
            return getattr(p, name)
        return clamped

    def scalar(stored):
        held = []
        got = thermal_learning._stored_learner(stored, "cop_scale", "cop_samples", held.append)
        return got, held

    def cooling(stored):
        held = dhw_learning.StandbyCooling(lambda: params, lambda **_k: None, lambda: None)
        held.load({"cooling_rate": 0.5, "cooling_samples": 5, **stored})
        return held.rate != held.configured, held.samples

    def profile_rate(value):
        learner = dhw_learning.DhwProfileLearner(
            NS(), "e1", lambda: params, publish=lambda **_k: None, frozen=lambda *_a, **_k: None,
            heating_active=lambda: False, external_heat_active=lambda: False)
        was = learner.standby.rate
        learner.apply_payload({"cooling_rate": value})
        return learner.standby.rate != was

    def matrices(value):
        spec = emitter_learning.zone_specs(params)[0]
        learner = emitter_learning.EmitterLearner()
        emitter_learning._load_learner(learner, {
            "zones": {spec.zone_id: {"fingerprint": list(spec.ua_fingerprint), "count": 5}},
            "precision": [[value]], "rhs": [1.0], "prior_scales": [1.0], "pump_off_confirmed": True, "count": 5}, params)
        return learner.count

    def derate(ratio=0.85, outdoor=1.0):
        held = defrost.DefrostDerate()
        held.observe(outdoor, 85.0, ratio)
        held.observe_duty(outdoor, 85.0, ratio)
        return sum(map(sum, held.counts)) + sum(map(sum, held.duty_counts))

    def humid(value):
        held = defrost.DefrostDerate()
        for _ in range(20):
            held.observe(1.0, 85.0, 0.7)
        return held.factor(1.0, value) == held.factor(1.0, None)

    def ratio_of(value):
        return accuracy.delivered_ratio(NS(predicted_power_kw=value, actual_power_kw=2.0))

    def ready(value):
        p = thermal_model.ThermalParameters.from_config({"dhw_enabled": True})
        p.dhw_window_ready_energy = {"06:00-08:00": (value, 8)}
        planner = dhw_planner.DhwPlanner(thermal_model.ThermalModel(p), NS(dt_hours=0.25))
        floors = [planner._dhw_window_floors(q, [(6.0, 8.0)], np.array([6.0, 6.25]), None, 0.25, 2, None)
                  for q in (p, dataclasses.replace(p, dhw_window_ready_energy=None))]
        return repr(floors[0]) != repr(floors[1])

    def input_state(value):
        hass = FakeHass({"sensor.out": FakeState(value, last_updated=_dt_util.utcnow(), unit=None)})
        got = inputs.InputReader(hass, {"outdoor_temp_entity": "sensor.out"}).read("outdoor_temp_entity")
        return got.value, got.problem == "not_numeric"

    def night(value):
        with mock.patch.object(pump_slots, "slot_entity", lambda _c, _s: "number.x"):
            return pump_slots.observed(NS(states=NS(get=lambda _e: NS(state=value))), {}, next(iter(pump_slots.NIGHT_KEYS)))

    def place(value):
        held = object.__new__(HeatPumpOptimizerCoordinator)
        held._ctx = NS(_config=NS(solar_location={"latitude": value, "longitude": 18.0}))
        held.hass = NS(config=NS(latitude=59.5, longitude=17.5), data={})
        return held._solar_location()

    def cold(value):
        return bool(notifier._comfort({"min_temperature": 18.0, "horizon": {"t": ["x"], "room": [value], "space_reason": ["x"]}}))

    number = config_flow.selector.NumberSelector(config_flow.selector.NumberSelectorConfig(min=0, max=10))
    window = const.CONF_PEAK_TARIFF_WINDOW
    hour_plan = {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}
    state = thermal_model.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)
    number_bad = (10 ** 400, nan, inf, -inf, True, None, "x")
    typed_bad = (*number_bad, "1")
    rows: dict[str, tuple] = {  # name: (call, unreadable values, what they give, good value, what it gives)
        "boost: a disinfection due time is no due time": (
            lambda v: boost._due_inside_horizon(NS(data={"dhw_legionella_due_in_hours": v, "horizon_hours": 24.0})),
            number_bad, False, 5, True),
        "config form: a value stretches no bound": (
            lambda v: config_flow._widen_to_fit(number, [v]) is not None, number_bad, False, 12, True),
        "config form: a metering window is the default": (
            lambda v: config_flow._peak_window_as_int({window: v}, {}, {})[window],
            [v for v in number_bad if v is not None], const.DEFAULT_PEAK_TARIFF_WINDOW, "15", 15),
        "grid page: a metering window shows the default": (
            lambda v: grid_fee.peak_window_shown({window: v}), number_bad, str(const.DEFAULT_PEAK_TARIFF_WINDOW), 15.0, "15"),
        "solar location: the home's place stands in": (place, number_bad, (59.5, 17.5), "60", (60.0, 18.0)),
        "trace cell: a gap": (lambda v: debugger.trace_cell("sensor.t", v), number_bad, debugger.TRACE_GAP, "1.5", "1.5"),
        "tank rate of a snapshot: the rate in force stays": (profile_rate, number_bad, False, 0.5, True),
        "tank rate, its count unreadable: neither is taken": (
            lambda v: cooling({"cooling_samples": v}), (10 ** 400, nan, "x", 10 ** 12, True, 2.5), (False, 0), 7, (True, 7)),
        "learned scalar, its count unreadable: nothing is applied (D1-s3-87)": (
            lambda v: scalar({"cop_scale": 1.25, "cop_samples": v}), ("bad", 10 ** 12, "3.5", nan, -1, True), (None, []), 5, (5, [1.25])),
        "learned scalar, unreadable: nothing is applied": (
            lambda v: scalar({"cop_scale": v, "cop_samples": 5}), ("nan", *number_bad), (None, []), 1.25, (5, [1.25])),
        "hot-water window quantile: the profile mean stands": (ready, number_bad, False, 9.0, True),
        "diagnosis: an unmeasured input blames nothing": (
            lambda v: diagnosis.attribute(model, state, hour_plan, {"outdoor_temp": v}, 21.0)["contributions"] != {},
            number_bad, False, 15.0, True),
        "switch prices: that direction costs nothing": (
            lambda v: duty_legs.priced_pair([v, 1.0]), number_bad, (0.0, 1.0), 2, (2.0, 1.0)),
        "emitter evidence: no seed": (
            lambda v: emitter_learning.seed_scales_from_evidence({"position": v}, params) is not None, number_bad, False, 0.5, True),
        "emitter matrices: the learner starts afresh (D1-s3-76)": (matrices, (*typed_bad, False), 0, 2.0, 5),
        "numeric entity: not numeric": (input_state, [v for v in number_bad if v is not None], (None, True), "4", (4.0, False)),
        "scenario form: an error": (lambda v: scenario_offer._finite_field({}, {"x": v}, "x"), number_bad, None, "2", 2.0),
        "thermal mass: the floor": (mass("room_thermal_mass"), number_bad, thermal_model.THERMAL_MASS_FLOOR, 9, 9.0),
        "window area: the floor": (mass("window_area"), number_bad, thermal_model.POSITIVE_PARAM_FLOOR, 9, 9.0),
        "plan promise, a room step: no promise": (lambda v: promise(room=[v, 20.0]), typed_bad, False, 21, True),
        "plan promise, a price: no promise": (lambda v: promise(prices=[v]), typed_bad, False, 2, True),
        "plan promise, a tank step: no promise": (lambda v: promise(dhw=[v]), typed_bad, False, 2, True),
        "internal gains, no hour: the configured gain": (gains, (None, nan, inf, -inf, 10 ** 400), params.internal_gains, 7.5, 0.5),
        "internal gains, no gain for the hour: the configured gain": (
            lambda v: gains(3.0, [v] * 24), number_bad, params.internal_gains, 0.25, 0.25),
        "delivered ratio: none (D2-s2-73)": (ratio_of, number_bad, None, 1.0, 0.5),
        "defrost, no ratio or duty: nothing is folded": (derate, number_bad, 0, 0.85, 2),
        "defrost, no outdoor reading: nothing is folded": (lambda v: derate(outdoor=v), number_bad, 0, 2, 2),
        "defrost, no humidity: read as the dry bucket, as an absent one": (humid, number_bad, True, 85.0, False),
        "peak list: no peak (D7-s3-78)": (lambda v: tariff._stored_peaks([v], None), typed_bad, [], 2, [(2.0, "")]),
        "draw reservoir: no draw": (
            lambda v: dhw_draws.DrawStats.from_dict({"reservoirs": {"w": [v]}}).reservoirs["w"], typed_bad, [], 2, [2.0]),
        "input age past its limit: no verdict": (
            lambda v: diagnostics._over_age({"problem": "p", "age_minutes": v, "max_age_minutes": 0}), typed_bad, False, 1, True),
        "form field step: none": (lambda v: assistant._number_widget_spec({"step": v})["step"], typed_bad, None, 2, 2.0),
        "cold notice, a room step: no warning": (cold, typed_bad, False, 17, True),
        "night register: no reading": (night, number_bad, None, "7.0", 7),
        "sensor advisor: a hole is dropped": (
            lambda v: topology.rank_sensor_advisor({}, [v, 2.0]) == topology.rank_sensor_advisor({}, [2.0]), typed_bad, True, 9.0, False),
        "store scrub: the leaf goes (D7-s3-80)": (
            _sanitize, (10 ** 400, nan, inf, "nan", np.float32(nan), np.float64(inf), np.int64(10 ** 16)), None, np.float32(2.5), 2.5),
    }

    def said(call, value):
        try:
            return call(value)
        except Exception as exc:  # noqa: BLE001 -- a raise is the defect
            return type(exc).__name__

    wrong = [f"{name}: {str(v)[:12]} -> {got!r}" for name, (call, bad, want, _g, _w) in rows.items()
             for v in bad if (got := said(call, v)) != want]
    lost = [f"{name}: {good!r} -> {got!r}" for name, (call, _b, _w, good, want) in rows.items() if (got := said(call, good)) != want]
    R.check(
        f"each of {len(rows)} places does its own thing with a number it cannot read, and raises nowhere (D1-s3-77, D1-s3-86)",
        not wrong, "; ".join(wrong)[:1500])
    R.check("... null control: the good value is read at every one of them", not lost, "; ".join(lost)[:1500])


# ---------------------------------------------------------------------------
# I1 -- deletable-guard pins (round 9, F9.1): five guards whose deletion no
# closure script notices. Each is one direct call of the production symbol
# (not a store-boundary sweep), because I1 is mutation-invisibility, not a
# boundary defect -- the boundary above is already correct at every one of
# these sites.
# ---------------------------------------------------------------------------

def _i1_pins_arm() -> None:
    from heatpump_optimizer.coordinator import _dhw_inlet_c
    from heatpump_optimizer.inputs import InputReader
    from heatpump_optimizer.flow_lift import FlowCurveBias
    from heatpump_optimizer.price_model import PriceShapeModel, HOURS_PER_DAY
    from heatpump_optimizer.dhw_draws import DrawStats
    from heatpump_optimizer.ledger import MonthlyLedger

    # D3-s1-01: _dhw_inlet_c's lower plausibility bound is inclusive
    # (coordinator.py:1371, `-5.0 <= value <= 35.0`). CMP_BOUND C0043 turns it
    # into `-5.0 < value`, which no closure script notices.
    now = _dt_util.utcnow()
    hass = FakeHass({"sensor.inlet": FakeState("-5.0", last_updated=now, unit=None)})
    inlet = _dhw_inlet_c(InputReader(hass, {}), "sensor.inlet")
    R.check(
        "_dhw_inlet_c keeps the inclusive lower plausibility bound (-5.0 is valid)",
        inlet == -5.0,
        f"got {inlet!r}",
    )

    # D3-s2-01 (weakened(low)): FlowCurveBias.from_dict's isfinite guard is
    # the one store-parser guard QuarantiningStore leaves reachable
    # (flow_lift.py:210). GUARD_OFF S34 lets a non-finite stored bias survive
    # into ``bias_k`` instead of restoring to inert.
    learner = FlowCurveBias.from_dict({"bias_k": float("nan"), "samples": 5})
    R.check(
        "FlowCurveBias.from_dict restores to inert on a non-finite stored bias_k",
        learner.bias_k == 0.0 and learner.samples == 0,
        f"bias_k={learner.bias_k!r} samples={learner.samples!r}",
    )

    # D3-s2-02: PriceShapeModel.from_dict's residual_var restore keeps a
    # legitimate stored variance (price_model.py:368, `max(0.0, float(v))`).
    # CLAMP_DROP S19 replaces the per-value parse with a literal 0.0, so a
    # real recorded variance is silently zeroed with the gate green.
    var = [[2.5] * HOURS_PER_DAY, [1.0] * HOURS_PER_DAY]
    model = PriceShapeModel.from_dict({"residual_var": var})
    R.check(
        "PriceShapeModel.from_dict keeps a legitimate stored residual_var value",
        model.residual_var[0][0] == 2.5,
        f"residual_var[0][0]={model.residual_var[0][0]!r}",
    )

    # D3-s3-02: DrawStats.from_dict's open-occurrence parse keeps a
    # legitimate stored value (dhw_draws.py:136,
    # `max(0.0, float(data.get("open_kwh", 0.0)))`). CLAMP_DROP M19 replaces
    # it with a literal 0.0, zeroing a real open draw with the gate green.
    draws = DrawStats.from_dict({"open_kwh": 2.5})
    R.check(
        "DrawStats.from_dict keeps a legitimate stored open_kwh value",
        draws._open_kwh == 2.5,
        f"_open_kwh={draws._open_kwh!r}",
    )

    # D3-s3-03: MonthlyLedger.add's non-finite guard is the only thing
    # keeping a NaN amount from ever reaching a month entry (ledger.py:117).
    # GUARD_OFF M21 (`if False:`) lets it through, creating a month whose
    # kwh/sek line is NaN, unnoticed by any closure script.
    ledger = MonthlyLedger()
    when = _dt.datetime(2026, 1, 15, 12, tzinfo=_dt.timezone.utc)
    ledger.add(when, "spot", kwh=float("nan"), sek=1.0)
    R.check(
        "MonthlyLedger.add drops a non-finite amount before any month is created",
        not ledger.months,
        f"months={ledger.months!r}",
    )


# ---------------------------------------------------------------------------
# Arm 5 -- the store version seam (#1740, R9-EG-B4)
# ---------------------------------------------------------------------------

def _version_names() -> list[tuple[str, str | None]]:
    """(site, version constant) per ``QuarantiningStore(...)`` construction.

    Arm 1's enumeration rule; the version is the second positional argument or
    ``version=``, and a literal (or anything not a name) reads as ``None``.
    """
    out: list[tuple[str, str | None]] = []
    for path in sorted(PKG.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in _QUARANTINE_CLASSES):
                continue
            arg = node.args[1] if len(node.args) > 1 else next(
                (k.value for k in node.keywords if k.arg == "version"), None)
            name = arg.id if isinstance(arg, ast.Name) else (
                arg.attr if isinstance(arg, ast.Attribute) else None)
            out.append((f"{path.relative_to(ROOT)}:{node.lineno}", name))
    return out


def _load_admission_arm(by_name) -> None:
    """What the one load boundary admits: a flag that is a flag, an instant in any spelling, and the wait of a save.

    Round 12's D1-s2-71 to D1-s2-74, each over every store the table declares rather than the ones found.
    """
    now = _dt_util.as_utc(_dt_util.now())
    ahead = now + _dt.timedelta(days=400)

    async def _loaded(name, doc, **kw):
        key = f"heatpump_optimizer_adm_{name}"
        _storage._DISK[key] = json.dumps(doc)
        store = _store.QuarantiningStore(FakeHass(), 1, key, **kw)
        return await store.async_load()

    def _nest(path, value):
        for seg in reversed(path.split("/")):
            value = [value] if seg == "#" else {("k" if seg == "*" else seg): value}
        return value

    def _leaf(doc, path):
        for seg in path.split("/"):
            doc = doc[0] if seg == "#" else doc["k" if seg == "*" else seg]
        return doc

    fields = [(name, path, domain) for name, table in _store_schema.DOMAINS.items() for path, domain in table.items()
              if isinstance(domain, _store_schema.Domain) and "~" not in path and not any(s.isdigit() for s in path.split("/"))]
    flags = [(n, p) for n, p, d in fields if d.kind == "flag"]
    truthy = [(n, p, bad) for n, p in flags for bad in ("false", "true", "", 1, 0, [], {"a": 1})
              if bad not in ({"a": 1}, []) and _leaf(asyncio.run(_loaded(n, _nest(p, bad))), p) is not None]
    kept = [(n, p) for n, p in flags for good in (True, False) if _leaf(asyncio.run(_loaded(n, _nest(p, good))), p) is not good]
    R.check("a stored flag that is not a boolean reads as absent in every store, and a boolean as itself (D1-s2-73)",
            len(flags) > 20 and not truthy and not kept, f"{len(flags)} flags, admitted {truthy[:4]}, lost {kept[:4]}")

    coord = _build_coord()
    from heatpump_optimizer import away as _aw, boost as _bo, scenario_offer as _so, snapshots as _sn
    entry_id = coord.entry.entry_id
    prefix = f"heatpump_optimizer_{entry_id}_"
    adopted: dict = {}

    async def _text_flags(word):
        _storage._DISK.clear()
        _storage._DISK[prefix + "away"] = json.dumps({"active": word, "migrated_helpers": word})
        _storage._DISK[prefix + "boost"] = json.dumps({"ignore_extheat_block": word})
        _storage._DISK[prefix + "snapshots"] = json.dumps({"drift_inputs_healthy": word, "alarmed": word})
        _storage._DISK[_so._OFFER_STORE_KEY] = json.dumps(dict.fromkeys(("install_declined", "connect_offered", "connect_declined"), word))
        await _aw.restore_override(coord, lambda p: adopted.update(p) or _aw.apply_override_payload(_aw.AwayState(), p), {}, lambda _e: (None, {}))
        await _bo.restore(coord)
        await coord._async_load_snapshots()
        offer = await _so.load_offer_state(coord.hass)
        return [adopted["active"], _bo.held_for(coord).ignore_extheat_block, coord._snapshot_ring._drift_inputs_healthy,
                coord._snapshot_ring.alarmed, *offer.values()]

    got = {repr(word): asyncio.run(_text_flags(word)) for word in ("false", True)}
    R.check("the four loaders read the text 'false' as no flag set, and true as set (D1-s2-73)",
            got == {"'false'": [False] * 7, "True": [True] * 7} and _sn.SnapshotRing.from_dict({})._drift_inputs_healthy is True
            and _sn.SnapshotRing.from_dict({"drift_inputs_healthy": "false"})._drift_inputs_healthy is False, str(got))

    late = []
    real_zone = _dt_util.DEFAULT_TIME_ZONE
    instants = [(n, p, d) for n, p, d in fields if d.kind == "instant" and n not in LEAD_OPT_OUTS]
    try:
        for zone in (_dt.timezone(_dt.timedelta(hours=-8)), _dt.timezone.utc, _dt.timezone(_dt.timedelta(hours=9))):
            _dt_util.DEFAULT_TIME_ZONE = zone
            for wall, off in ((ahead.replace(tzinfo=None), ""), (ahead.replace(tzinfo=None), "+00:00"),
                              (now.astimezone(zone).replace(tzinfo=None) + _dt.timedelta(minutes=30), ""),
                              (now.replace(tzinfo=None) - _dt.timedelta(minutes=5), "")):
                for text in (wall.isoformat() + off, "  " + wall.isoformat() + off + " ", wall.strftime("%Y%m%dT%H%M%S") + off,
                             *([wall.strftime("%Y-%m-%dT%H"), wall.strftime("%Y-%m-%d"), wall.strftime("%G-W%V-%u")] if wall.year > now.year else [])):
                    for n, p, d in instants:
                        value = _leaf(asyncio.run(_loaded(n, _nest(p, text))), p)
                        for reader in (_dt.timezone.utc, zone):
                            when = None if value is None else _store.stored_instant(value, reader)
                            if when is not None and when > _dt_util.as_utc(_dt_util.now()) + _dt.timedelta(hours=d.ahead_h):
                                late.append((zone.utcoffset(None).total_seconds() / 3600, n, p, text, value))
    finally:
        _dt_util.DEFAULT_TIME_ZONE = real_zone
    honest = (now - _dt.timedelta(days=2)).isoformat(" ")
    moved = [(n, p) for n, p, _d in instants if _leaf(asyncio.run(_loaded(n, _nest(p, honest))), p) != honest]
    R.check("no declared instant is ahead of the clock after a load, however it is spelled and whichever zone a naive one "
            "is read in; one behind the clock comes back as written (D1-s2-72)",
            len(instants) > 25 and not late and not moved, f"{len(instants)} fields, ahead {len(late)} {late[:3]}, moved {moved[:3]}")

    east = _dt.timezone(_dt.timedelta(hours=9))
    walls = [(_dt_util.as_utc(_dt_util.now()).astimezone(east) + _dt.timedelta(minutes=m)).replace(tzinfo=None).isoformat() for m in (-5, 30)]
    stated = [asyncio.run(_loaded("energy", {"last_tick": wall}, naive_zone=east))["last_tick"] for wall in walls]
    R.check("a store that states its loader's zone holds a naive instant to the clock in that zone alone (D1-s2-72)",
            stated[0] == walls[0] and walls[0] < stated[1] < walls[1], str((walls, stated)))

    huge = {"since_s": 10**14, "dropped": 0, "episodes": [[1, 10**14, "E1", False]], "open": [10**14, "E1"], "codes": {"E1": [1, 1, 10**14]}}
    doc = asyncio.run(_loaded("fault_log", huge))
    draw = asyncio.run(_loaded("accuracy", {"accuracy": {"draw": {"ceiling": [[1.0, ahead.timestamp()]]}}}))
    from heatpump_optimizer import fault_log as _fl
    log = _fl.loaded(doc, int(now.timestamp()))
    epochs = [doc["since_s"], doc["episodes"][0][1], doc["open"][0], doc["codes"]["E1"][2]]
    R.check("a fault time or a draw-ceiling time past the clock is held to it, and the fault view reads (D1-s2-71)",
            max(epochs) <= _dt_util.now().timestamp() and draw["accuracy"]["draw"]["ceiling"][0][1] is None
            and isinstance(_fl.stored(log), dict), str((epochs, draw)))

    async def _raced(first, second):
        """What a save by ``second`` did while a load by ``first`` was suspended: (before it landed, after)."""
        real, gate = Store.async_load, asyncio.Event()

        async def _slow(self):
            await gate.wait()
            return await real(self)

        Store.async_load = _slow
        try:
            reading = asyncio.create_task(first.async_load())
            await asyncio.sleep(0)
            saving = asyncio.create_task(second.async_save({"x": 1}))
            for _ in range(5):
                await asyncio.sleep(0)
            early = saving.done()
            gate.set()
            await asyncio.gather(reading, saving)
        finally:
            Store.async_load = real
        return early, json.loads(_storage._DISK[second._store_key])

    from homeassistant.helpers.storage import Store
    make = lambda key: _store.QuarantiningStore(FakeHass(), 1, key)  # noqa: E731
    one = make("heatpump_optimizer_race_a")
    waits = {"the same object": asyncio.run(_raced(one, one)), "another of the key": asyncio.run(_raced(make("heatpump_optimizer_race_b"), make("heatpump_optimizer_race_b"))),
             "another key": asyncio.run(_raced(make("heatpump_optimizer_race_c"), make("heatpump_optimizer_race_d")))}
    R.check("a save waits for the load of its key whichever store object runs it, and for no other key's (D1-s2-74)",
            waits == {"the same object": (False, {"x": 1}), "another of the key": (False, {"x": 1}), "another key": (True, {"x": 1})}, str(waits))
    _storage._DISK.clear()


def _bounded_waits() -> None:
    """A wait repeated 1000 times by one store raises, so a peek that never stops asking fails its check and does not hang the script."""
    real = QuarantiningStore.async_wait_for_read

    async def wait(self):
        self.waits = getattr(self, "waits", 0) + 1
        if self.waits > 1000:
            raise RuntimeError(f"{self._store_key}: waited 1000 times for one read")
        await real(self)

    QuarantiningStore.async_wait_for_read = wait


async def _peek_alone(read_first: bool) -> object:
    """How often a peek waits when no read is in flight, or how it failed."""
    store = QuarantiningStore(FakeHass(), 1, "heatpump_optimizer_peek")
    if read_first:
        await store.async_load()
    before = getattr(store, "waits", 0)
    try:
        await store.async_peek()
    except Exception as err:  # noqa: BLE001 -- the outcome is the check
        return repr(err)
    return getattr(store, "waits", 0) - before


async def _beside_a_read(call) -> tuple[bool, int, str]:
    """(done before the read in flight landed, waits, how it ended) of one ``call`` made during a read."""
    from homeassistant.helpers.storage import Store as _BaseStore

    store, real, gate = QuarantiningStore(FakeHass(), 1, "heatpump_optimizer_peek"), _BaseStore.async_load, asyncio.Event()

    async def _slow(self):
        await gate.wait()
        return await real(self)

    _BaseStore.async_load = _slow
    try:
        reading = asyncio.create_task(store.async_load())
        await asyncio.sleep(0)
        other = asyncio.create_task(call(store))
        for _ in range(5):
            await asyncio.sleep(0)
        early = other.done()
        gate.set()
        ended = (await asyncio.gather(reading, other, return_exceptions=True))[1]
    finally:
        _BaseStore.async_load = real
    return early, getattr(store, "waits", 0), repr(ended) if isinstance(ended, Exception) else "landed"


def _peek_waits_arm() -> None:
    """A peek or a save waits for a read in flight, once, and for no other (#1869, D1-s2-74)."""
    key = "heatpump_optimizer_peek"
    for name, run, want in (
        ("a peek after a landed read does not wait for it again (#1869)", lambda: _peek_alone(True), 0),
        ("a peek before any read does not wait for one (#1869)", lambda: _peek_alone(False), 0),
        ("a peek during a read waits for it, once (#1869)", lambda: _beside_a_read(lambda s: s.async_peek()), (False, 1, "landed")),
        ("a save during a read waits for it, once (D1-s2-74)", lambda: _beside_a_read(lambda s: s.async_save({"x": 1})), (False, 1, "landed")),
    ):
        _store._READS.clear()
        _storage._DISK[key] = json.dumps({"y": 2})
        got = asyncio.run(run())
        R.check(name, got == want, str(got))
    _store._READS.clear()
    _storage._DISK.pop(key, None)


def _migrating_peek_arm(by_name) -> None:
    """A peek that migrates a document saves from inside its own read, with the owner's load parked on it (#1869, #4496)."""
    from homeassistant.helpers.storage import Store as _BaseStore

    key, healthy = by_name["ledger"]
    real, parked = _BaseStore.async_load, []
    _storage._DISK[key], _storage._VERSIONS[key] = json.dumps(healthy), 1

    async def _shared(self):
        if parked:
            return await parked[0]
        parked.append(asyncio.get_running_loop().create_future())
        await asyncio.sleep(0)  # the owner's load starts here
        parked[0].set_result(data := await real(self))
        return data

    async def _both():
        store = _store.LedgerStore(FakeHass(), 2, key)
        tasks = [asyncio.create_task(read()) for read in (store.async_peek, store.async_load)]
        return sum(t.exception() is None for t in (await asyncio.wait(tasks, timeout=2))[0])

    _BaseStore.async_load = _shared
    try:
        landed = asyncio.run(_both())
    finally:
        _BaseStore.async_load = real
        _storage._DISK.clear()
        _storage._VERSIONS.pop(key, None)
    R.check("a peek that migrates its document lands with the owner's load parked on it (#1869, #4496)",
            landed == 2, f"reads landed: {landed} of 2")


def _kept_document_arm(by_name) -> None:
    """Who may lift the block a failed read sets on a store's document (#4496).

    Only a read its owner installs, or a user's undo. Driven on the
    production routes: the fuse advisor's own read of the ledger, landed and
    failed and beside the owner's, the factory reset (refused) and its undo, and
    a cancelled retry.
    """
    from types import SimpleNamespace
    from heatpump_optimizer import coordinator as cm
    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers.storage import Store as _BaseStore

    real = _BaseStore.async_load
    failing: set[str] = set()

    async def _faulty(self):
        if self._key in failing:
            raise HomeAssistantError("Input/output error")
        return await real(self)

    async def _hang(self):
        await asyncio.sleep(3600)

    def _unread(name):
        """A coordinator whose loader of ``name`` hit a failed read; the fault has cleared since."""
        key, healthy = by_name[name]
        _storage._DISK.clear()
        _storage._DISK[key] = json.dumps(healthy)
        coord = _build_coord()
        coord.entry.runtime_data = coord
        failing.add(key)
        asyncio.run(LOADERS[name](coord))
        failing.clear()
        return coord, key, json.dumps(healthy)

    def _blocked_warnings() -> dict[str, tuple[int, int]]:
        """Per end of a fresh install's owner's read: WARNINGs once it is over, and after two saves behind it."""
        from heatpump_optimizer import log_latch
        out, told = {}, []
        tap = logging.Handler(logging.WARNING)
        tap.emit = lambda record: told.append(record.getMessage())

        async def _drive(end):
            _store._UNREAD.clear()
            store = _store.QuarantiningStore(FakeHass(), 1, f"heatpump_optimizer_{end}_energy")
            for read in end.split(", then "):
                _BaseStore.async_load = _hang if read == "cancelled" else _faulty
                task = asyncio.create_task(store.async_load())
                await asyncio.sleep(0)
                if read == "cancelled":
                    task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            over = len(told)
            for value in (1.0, 2.0):
                await store.async_save({"space_cost": value})
            return over, len(told)

        floor = logging.root.manager.disable
        logging.disable(logging.NOTSET)
        for log in (log_latch._LOGGER, _store._LOGGER):
            log.addHandler(tap)
        try:
            for end in ("cancelled", "fails", "fails, then cancelled", "lands"):
                told.clear()
                failing.clear()
                failing.update({f"heatpump_optimizer_{end}_energy"} if end.startswith("fails") else ())
                out[end] = asyncio.run(_drive(end))
        finally:
            failing.clear()
            _BaseStore.async_load = _faulty
            for log in (log_latch._LOGGER, _store._LOGGER):
                log.removeHandler(tap)
            logging.disable(floor)
        return out

    newer = [_storage.UnsupportedStorageVersionError] if _store._DOWNGRADE else []

    async def _overlap(store, shared, order, mine, theirs, last) -> bool:
        """The owner's read (ends as ``mine``) beside the advisor's (as ``theirs``), then a save; did the owner's land?

        ``shared`` is Home Assistant's store: a second load of the instance awaits the first one's future, bare,
        so it gets that one's error and cancels it when cancelled. Without it each load reads for itself.
        """
        ends, gates, parked = {"owner": mine, "advisor": theirs}, {}, []
        for who in ends:
            gates[who] = asyncio.Event()

        async def _read(self):
            who = asyncio.current_task().get_name()
            if shared and parked and not parked[-1].done():
                return await parked[-1]
            parked.append(future := asyncio.get_running_loop().create_future())
            try:
                await gates[who].wait()
                if ends[who] == "newer":
                    raise newer[0](self._key, 2, 1)
                if ends[who] == "fails":
                    raise HomeAssistantError("Input/output error")
                data = await real(self)
                future.set_result(data)
                return data
            except BaseException as err:
                if not future.done():
                    future.set_exception(err)
                    future.exception()
                raise

        async def _own():
            await store.async_load()
            return True

        async def _turns():
            for _ in range(10):
                await asyncio.sleep(0)

        def _start(who):
            tasks[who] = asyncio.create_task(_own() if who == "owner" else cm._stored_fuse_advisor(store), name=who)

        async def _end(who):
            if ends[who] == "cancelled":
                tasks[who].cancel()
            gates[who].set()
            await _turns()

        tasks: dict[str, asyncio.Task] = {}
        _BaseStore.async_load = _read
        try:
            _start("advisor" if order == "advisor first" else "owner")
            await _turns()
            if order == "owner over":
                await _end("owner")
            _start("owner" if order == "advisor first" else "advisor")
            await _turns()
            for who in ("advisor", "owner") if last == "owner" else ("owner", "advisor"):
                if not tasks[who].done():
                    await _end(who)
            ended, _ = await asyncio.wait_for(asyncio.gather(*(
                tasks[who] for who in ("owner", "advisor")), return_exceptions=True), 5)
        finally:
            _BaseStore.async_load = _faulty
        await store.async_save({"a": 1})
        return ended is True

    got = {}
    _BaseStore.async_load = _faulty
    try:
        coord, key, stored = _unread("ledger")
        asyncio.run(cm._stored_fuse_advisor(coord._ledger_store))
        asyncio.run(coord._async_save_ledger())
        got["the fuse advisor's read, then the ledger's save"] = _storage._DISK[key] == stored

        coord, key, stored = _unread("accuracy")
        docs = asyncio.run(cm._async_store_documents(coord))
        again = asyncio.run(cm._async_store_documents(coord))
        got["the reset reads the stored document, twice"] = (
            docs["accuracy"] == again["accuracy"] == json.loads(stored) and _storage._DISK[key] == stored)

        async def _yes(*_a, **_k):
            return True

        async def _written():
            return {"accuracy": {"mode": "auto"}}

        coord.hass.config_entries = SimpleNamespace(async_unload=_yes, async_setup=_yes)
        before = dict(_storage._DISK)
        done = asyncio.run(cm.async_factory_reset(coord, cm.FACTORY_RESET_SCOPES[-1]))
        got["a reset with a store unread is refused whole"] = (
            done is False and _storage._DISK == before and not coord._snapshot_ring.snapshots)
        asyncio.run(cm._async_rewrite_entry(coord, _written, None))
        got["an undo's own write lands"] = _storage._DISK[key] == json.dumps({"mode": "auto"})
        health = []
        for reading in (None, "dead sensor"):
            well, unloaded = _build_coord(), []
            well.hass.config_entries = SimpleNamespace(async_unload=lambda _e: unloaded.append(1) or _yes(), async_setup=_yes)
            well._inputs_unhealthy = lambda: "read late" if unloaded else reading
            asyncio.run(cm.async_factory_reset(well, cm.FACTORY_RESET_SCOPES[1]))
            health.append((len(unloaded), well._snapshot_ring.snapshots[-1]["healthy"]))
        got["an undo point carries the inputs' health from before the unload"] = health == [(1, True), (1, False)]

        coord, key, stored = _unread("accuracy")
        store = coord._accuracy_store
        asyncio.run(store.async_save_if_changed({"a": 1}))
        blocked = _storage._DISK[key] == stored
        asyncio.run(store.async_load())
        asyncio.run(store.async_save_if_changed({"a": 1}))
        got["a payload a blocked save refused is written once a read lands"] = (
            blocked and _storage._DISK[key] == json.dumps({"a": 1}))

        coord, key, stored = _unread("ledger")
        asyncio.run(LOADERS["ledger"](coord))
        failing.add(key)
        advice = cm._stored_fuse_advisor(coord._ledger_store)
        got["a failed read that installs nothing blocks no healthy store"] = asyncio.run(advice) is None
        told: list[str] = []
        tap = logging.Handler()
        tap.emit = lambda record: told.append(record.getMessage())
        floor = logging.root.manager.disable
        logging.disable(logging.NOTSET)
        _store._LOGGER.addHandler(tap)
        try:
            landed = asyncio.run(coord._ledger_store.async_read_landed())
            quiet = not told
            _store._UNREAD[key] = "unread"
            unread = asyncio.run(coord._ledger_store.async_read_landed())
            _store._UNREAD.pop(key)
        finally:
            _store._LOGGER.removeHandler(tap)
            logging.disable(floor)
        got["a reset is told which store is unread, and nothing of a read one"] = (
            landed is True and quiet and unread is False and len(told) == 1 and key in told[0])
        failing.clear()
        asyncio.run(coord._ledger_store.async_save({"a": 1}))
        got["a failed read that installs nothing blocks no healthy store"] &= _storage._DISK[key] == json.dumps({"a": 1})

        coord, key, stored = _unread("accuracy")
        store = coord._accuracy_store

        async def _cancelled():
            _BaseStore.async_load = _hang
            task = asyncio.create_task(store.async_load())
            await asyncio.sleep(0)
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            _BaseStore.async_load = _faulty
            await store.async_save({"a": 1})

        asyncio.run(_cancelled())
        got["a cancelled retry leaves the document kept"] = _storage._DISK[key] == stored
        got["a save an unread document blocks is said once, and a cancelled read alone is not"] = (
            _blocked_warnings() == {"cancelled": (0, 1), "fails": (1, 1), "fails, then cancelled": (1, 1), "lands": (0, 0)})
        overlaps = list(itertools.product(
            (True, False), ("owner first", "advisor first", "owner over"),
            ("lands", "fails", "cancelled", *(["newer"] if newer else [])),
            ("lands", "fails", "cancelled"), ("owner", "advisor")))
        outcomes = set()
        for case in overlaps:
            coord, key, stored = _unread("ledger")
            _store._UNREAD.clear()
            _store._NEWER_ON_DISK.clear()
            landed = asyncio.run(_overlap(coord._ledger_store, *case))
            outcomes.add(landed)
            got[f"overlap {case}"] = (_storage._DISK[key] == stored) is not landed
            if case[1] != "advisor first" and case[2] == "lands":  # nor may a later peek, cancelled, break the read
                got[f"overlap {case}"] &= landed
        got["the overlaps end both ways"] = outcomes == {True, False}
    finally:
        _BaseStore.async_load = real
        _storage._DISK.clear()
        _store._UNREAD.clear()
        _store._NEWER_ON_DISK.clear()
    R.check("after a failed read only the owner's own landed read, or a user's undo, may replace the stored document, "
            "whatever other read of it is under way (#4496)",
            all(got.values()) and len(got) == 11 + len(overlaps), str({k: v for k, v in got.items() if not v}))

    # A healthy undo point holds a promise due later: its document's own lead applies there too.
    key = by_name["snapshots"][0]
    now = _dt_util.now()
    due = (now + _dt.timedelta(hours=6)).isoformat()
    ring = {"snapshots": [{"taken_at": now.isoformat(), "healthy": True, "learners": {}, "before_reset": {
        "stores": {"accuracy": {"accuracy": {"lead_pending": [[due, 12, 21.0]]}}}}}]}
    _storage._DISK[key] = json.dumps(ring)
    asyncio.run(LOADERS["snapshots"](_build_coord()))
    declared = {p.rpartition("/")[2] for p in _store_schema.DOMAINS["snapshots"] if "/before_reset/stores/" in p}
    R.check("a healthy undo point is not rewritten, and every store a reset keeps in one is declared (#4481)",
            _storage._DISK[key] == json.dumps(ring) and declared == {name for name, _ in cm._FACTORY_VOID},
            f"{_storage._DISK[key][:200]} {sorted(declared)}")
    _storage._DISK.clear()


def _boundary_notes_arm(by_name) -> None:
    """What the load rewrites: epoch stamps bounded, the bound saved back, each scrub logged once.

    Through every real loader, on documents its own writer produced.

    * Epoch stamps (#4482). Every leaf whose declaration names a unit is set
      400 days ahead. The loader must be handed none ahead. The census control:
      a leaf holding a number of an epoch's size (seconds or minutes, alone or
      comma-joined) must be declared one, so a new stamp cannot go unbounded.
      The room ring's ``times`` and the draw map's ``start_min`` column are
      their loaders' (``features_inputs.py``, ``features_surface.py``).
    * Saved back (#4481). After that load no stamp on disk is ahead, ISO or
      epoch, except in a store declaring ``ahead_told``, kept as written. A
      naive stamp is read in its store's ``naive_zone``, as its loader reads
      it, under the configured zone and under one far from UTC.
    * Logged (#4483). One poisoned leaf, or a root that is no mapping, is named
      in exactly one WARNING with the store's key; a healthy document in none.
    """
    t0 = _dt.datetime(2026, 6, 1, 12, 0, 0, tzinfo=_dt.timezone.utc)
    far = t0 + _dt.timedelta(days=400)
    ranges = ((1.0, 1.5e9, 4e9), (60.0, 2.5e7, 6.6e7))
    owned = {("room_history", ("times",)), ("accuracy", ("accuracy", "draw", "map_rows", "start_min"))}
    seen: list = []
    handed: list = []

    class _Tap(logging.Handler):
        def emit(self, record):
            if record.levelno >= logging.WARNING:
                seen.append(record.getMessage())

    def _cells(value):
        parts = value.split(",") if isinstance(value, str) else [value]
        for part in parts:
            try:
                yield float(part)
            except (TypeError, ValueError):
                continue

    def _put(doc, path, value):
        for seg in path[:-1]:
            doc = doc[seg]
        doc[path[-1]] = value

    def _epochs(name, doc):
        return [(p, d, v) for p, is_key, d, v in _store_schema.stored_fields(name, doc)
                if not is_key and d is not None and d.epoch_s and v not in (None, "")]

    def _late(name, doc):
        return ["/".join(map(str, p)) for p, d, v in _epochs(name, doc)
                if any(c * d.epoch_s > t0.timestamp() for c in _cells(v))]

    original = QuarantiningStore.async_load

    async def _recording(self):
        data = await original(self)
        handed.append((self._store_key, self._lead, self._naive_zone or _dt.timezone.utc, data))
        return data

    def _run(name, key, doc):
        handed.clear()
        seen.clear()
        _storage._DISK.clear()
        _storage._DISK[key] = json.dumps(doc)
        coord = _build_coord()
        coord.entry.runtime_data = coord
        asyncio.run(LOADERS[name](coord))
        return next(d for k, _l, _z, d in handed if k == key), json.loads(_storage._DISK[key])

    undeclared, late, unsaved, told = [], [], [], []
    undriven = {(name, pattern) for name, table in _store_schema.DOMAINS.items() for pattern, d in table.items()
                if not isinstance(d, str) and d.epoch_s}
    declared = len(undriven)
    unlogged: list[str] = []
    tap, log = _Tap(), logging.getLogger(_store._LOGGER.name)
    floor = logging.root.manager.disable
    logging.disable(logging.NOTSET)
    log.addHandler(tap)
    QuarantiningStore.async_load = _recording
    _dt_util.freeze(t0)
    configured = _dt_util.DEFAULT_TIME_ZONE
    try:
        for name in LOADERS:
            key, healthy = by_name[name]
            doc = json.loads(json.dumps(healthy))
            if name == "accuracy":  # the draw record's stamps, which the healthy seed leaves unset
                past = t0.timestamp() - 3600.0
                doc["accuracy"]["draw"] = {
                    "ceiling": [[3.25, past, "probe"]], "sweep": {"start_s": past, "last_s": past},
                    "map_rows": {"start_min": f"{int(past // 60) - 30},{int(past // 60)}"},
                    "approach": {"entered_s": past, "ended_s": past, "seen_s": past}}
            for path, is_key, dom, value in _store_schema.stored_fields(name, doc):
                if is_key or isinstance(value, bool) or (dom is not None and dom.epoch_s):
                    continue
                if any(lo <= c <= hi for c in _cells(value) for _u, lo, hi in ranges) and (name, path) not in owned:
                    undeclared.append(f"{name}:{'/'.join(map(str, path))}")
            for path, dom, value in _epochs(name, doc):
                undriven = {(n, p) for n, p in undriven if n != name or len(p.split("/")) != len(path) or not all(
                    seg in ("*", "#", str(at)) for seg, at in zip(p.split("/"), path))}
                stamp = int(far.timestamp() // dom.epoch_s)
                _put(doc, path, stamp)
            if _epochs(name, doc):
                got, disk = _run(name, key, doc)
                late += [f"{name}:{p}" for p in _late(name, got)]
                # Each reads as the clock in its own unit: seconds, or minutes.
                late += [f"{name}:{'/'.join(map(str, p))}={v}" for p, _d, v in _epochs(name, got)
                         if not all(int(c) in (int(t0.timestamp()), int(t0.timestamp() // 60)) for c in _cells(v))]
                unsaved += [f"{name}:{p}" for p in _late(name, disk)]
            iso = _with_instants(healthy, far, _dt.timezone.utc)
            if name not in LEAD_OPT_OUTS:
                if name == "pump_duty":  # a closed row, which the healthy seed has none of
                    iso["log"] = [{"start": far.isoformat(), "verdict": "ok"}]
                keeps = any(d is not None and d.ahead_told for _p, _k, d, _v in _store_schema.stored_fields(name, iso))
                told += [name] * keeps
                for home in (configured, ZoneInfo("Asia/Kolkata")):
                    _dt_util.DEFAULT_TIME_ZONE = home
                    _got, disk = _run(name, key, iso)
                    if keeps:
                        unsaved += [f"{name}@{home}: told, yet saved over"] * (disk != iso)
                        continue
                    lead, zone = next((ld, z) for k, ld, z, _d in handed if k == key)
                    ahead = _declared_ahead(key, disk)
                    unsaved += [f"{name}:{'/'.join(map(str, p))}@{home}" for p, when in _instants(disk)
                                if _utc(when, zone) > t0 + lead + ahead.get(p, _dt.timedelta(0))]
                _dt_util.DEFAULT_TIME_ZONE = configured
            poisoned = {**json.loads(json.dumps(healthy)), "planted": "NaN"}
            many = {**healthy, **{f"planted{i}": "NaN" for i in range(7)}}
            for what, bad, wanted in (("leaf", poisoned, 1), ("leaves", many, 1), ("root", [1], 1), ("healthy", healthy, 0)):
                got, _disk = _run(name, key, bad)
                if what == "root" and got is not None:
                    unlogged.append(f"{name}: a list root was handed on as {got!r}")
                if what == "leaves" and not (" 7 stored" in seen[0] and seen[0].count("/planted") == 5):
                    unlogged.append(f"{name}: {seen[:1]}")
                lines = [m for m in seen if key in m and "ahead of the clock" not in m]
                if len(lines) != wanted:
                    unlogged.append(f"{name}<-{what}: {lines}")
    finally:
        QuarantiningStore.async_load = original
        _dt_util.DEFAULT_TIME_ZONE = configured
        _dt_util.freeze(None)
        log.removeHandler(tap)
        logging.disable(floor)
        _storage._DISK.clear()
    R.check("no stored epoch stamp reaches a loader ahead of the clock, and every one is declared (#4482)",
            not late and not undeclared and not undriven and declared >= 10,
            f"late={late} undeclared={undeclared} undriven={undriven}")
    R.check("a bounded instant is saved back, so no later boot re-opens its window; an ahead_told store is kept (#4481)",
            not unsaved and sorted(told) == ["energy", "pump_duty", "slab_state", "tank_memory"], f"unsaved={unsaved} told={told}")
    R.check("each load that scrubs a leaf or refuses its root logs one WARNING naming the store, a healthy one none (#4483)",
            not unlogged, f"{len(unlogged)}: {unlogged[:4]}")
    # The leaf rules, value by value: (declaration, stored, read as).
    now = t0.timestamp()
    seconds = _store_schema.Domain("real", epoch_s=1.0)
    unset = seconds._replace(ahead_unset=True)
    rules = [
        (seconds, now + 5.0, now), (seconds, int(now) + 5, int(now)), (seconds, now - 5.0, now - 5.0), (seconds, True, True),
        (seconds, None, None), (unset, now + 5.0, None), (unset, now, now), (unset, now - 5.0, now - 5.0),
        (_store_schema.Domain("instant"), "2026-06-01T12:00:00Z", "2026-06-01T12:00:00Z"),
        (_store_schema.Domain("instant"), "2026-06-01T12:00:01Z", "2026-06-01T12:00:00+00:00"),
    ]
    wrong = [(d.kind, str(v)[:30], str(got)[:30]) for d, v, want in rules
             for got in [_store._bound_leaf(v, d, t0, _dt.timezone.utc)] if (got, type(got)) != (want, type(want))]
    R.check("a stamp ahead reads as the clock in its own type, or unset where an age is taken from it; "
            "one at the clock, inside it, or no stamp passes untouched (#4482)", not wrong, f"wrong={wrong}")
    unset_fields = {p for table in _store_schema.DOMAINS.values() for p, d in table.items() if getattr(d, "ahead_unset", False)}
    R.check("the ceiling samples and the approach clock, whose ages are read, are the fields read as unset when ahead (#4482)",
            {p.split("draw/")[-1] for p in unset_fields}
            == {"ceiling/#/1", "approach/entered_s", "approach/ended_s", "approach/seen_s"}, str(sorted(unset_fields)))
    scrubbed = _store._rewritten(
        {"a": [{"b": float("nan"), "c": 1}, 2.0], "k": 3, "same": {"x": None}}, {"a": [{"b": None, "c": 1}, 2.0], "same": {"x": None}})
    R.check("the scrub's log names each rewritten leaf and each dropped key, and nothing else (#4483)",
            scrubbed == ["/a/0/b", "/k"], str(scrubbed))
    # The load names an undeclared field in its DEBUG line; a healthy document in none.
    key, healthy = by_name["price_model"]
    named: list = []
    log_off, _store._log_off_domain = _store._log_off_domain, lambda st, data: named.extend(
        _store_schema.off_domain(st._key, data))
    try:
        for doc in (healthy, {**healthy, "undeclared": 1}):
            _storage._DISK[key] = json.dumps(doc)
            asyncio.run(QuarantiningStore(FakeHass(), 1, key).async_load())
            named.append("|")
    finally:
        _store._log_off_domain = log_off
        _storage._DISK.clear()
    R.check("a load hands its document to the off-domain log, a healthy one naming nothing (F9.3)",
            named == ["|", "undeclared", "undeclared", "|"], str(named))  # the key and its value
    print(f"RESULT epoch_stamp_fields_driven={declared - len(undriven)} count")


def _unread_arm(by_name) -> None:
    """A store whose read raised is not saved over in that process (#4496).

    Home Assistant re-raises an unreadable file's ``OSError`` as
    ``HomeAssistantError`` (``util/json.load_json``, re-raised by
    ``Store._async_load_data``); only corrupt JSON is moved aside and reads as
    none. Every loader then starts from its defaults in memory, and a save of
    those replaced the intact document. Each store is seeded with its healthy
    payload. Its real loader reads it once while the base ``Store`` raises that
    error. The instance that read it saves, then a fresh one of the key (away's
    writer builds its own). The document must be the seeded bytes after the
    load and after both saves, and a WARNING must name the key. The control: a
    read that lands clears the mark, and the next save lands.
    """
    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers.storage import Store as _BaseStore

    seen: list[tuple[int, str]] = []

    class _Tap(logging.Handler):
        def emit(self, record):
            seen.append((record.levelno, record.getMessage()))

    reads: list = []
    real_base_load = _BaseStore.async_load
    real_load = QuarantiningStore.async_load
    failing: set[str] = set()

    async def _faulty(self):
        if self._key in failing:
            failing.discard(self._key)
            raise HomeAssistantError(f"Error reading {self._key}: [Errno 5] Input/output error")
        return await real_base_load(self)

    async def _recording(self):
        reads.append(self)
        return await real_load(self)

    tap, log = _Tap(), logging.getLogger(_store._LOGGER.name.rpartition(".")[0])  # store and log_latch
    old, floor = log.level, logging.root.manager.disable
    logging.disable(logging.NOTSET)
    log.addHandler(tap)
    log.setLevel(logging.DEBUG)
    _BaseStore.async_load = _faulty
    QuarantiningStore.async_load = _recording
    overwritten: list[str] = []
    unwarned: list[str] = []
    unsaved: list[str] = []
    again: list[str] = []
    try:
        for name, loader in LOADERS.items():
            key, healthy = by_name[name]
            _storage._DISK.clear()
            _storage._VERSIONS.clear()
            reads.clear()
            seen.clear()
            failing.clear()
            failing.add(key)
            _storage._DISK[key] = json.dumps(healthy)
            coord = _build_coord()
            coord.entry.runtime_data = coord
            try:
                asyncio.run(loader(coord))
            except Exception:  # noqa: BLE001 -- a loader may let the read error escape
                pass
            mine = [s for s in reads if s._key == key]
            if failing or not mine:
                overwritten.append(f"{name}:unread-not-injected")
                continue
            st = mine[0]
            after_load = _storage._DISK.get(key)
            asyncio.run(st.async_save({"overwritten": True}))
            after_own = _storage._DISK.get(key)
            fresh = QuarantiningStore(coord.hass, st._version, key)
            asyncio.run(fresh.async_save({"overwritten": "fresh"}))
            after_fresh = _storage._DISK.get(key)
            for when, got in (("load", after_load), ("save", after_own), ("fresh-save", after_fresh)):
                if got != json.dumps(healthy):
                    overwritten.append(f"{name}@{when}")
            if not any(lvl >= logging.WARNING and key in msg for lvl, msg in seen):
                unwarned.append(name)
            # The control: the next read lands, so the store saves again.
            asyncio.run(st.async_load())
            asyncio.run(st.async_save({"after": "reread"}))
            if _storage._DISK.get(key) != json.dumps({"after": "reread"}):
                unsaved.append(name)
            # A second outage is told again, and each failure reaches the loader
            # as itself; a version no migration reads is a read, so it saves on.
            for error in (HomeAssistantError, NotImplementedError):
                seen.clear()

                async def _raise(self, error=error):  # the first outage's text: only a cleared latch tells it again
                    raise error(f"Error reading {self._key}: [Errno 5] Input/output error")

                _BaseStore.async_load = _raise
                try:
                    asyncio.run(st.async_load())
                    raised = None
                except Exception as exc:  # noqa: BLE001 -- the type is what is checked
                    raised = type(exc)
                _BaseStore.async_load = _faulty
                kept = error is HomeAssistantError
                warned = sum(lvl >= logging.WARNING and key in msg for lvl, msg in seen)
                if (raised, warned, key in _store._UNREAD) != (error, int(kept), kept):
                    again.append(f"{name}<-{error.__name__}: raised={raised} warned={warned}")
    finally:
        _BaseStore.async_load = real_base_load
        QuarantiningStore.async_load = real_load
        log.removeHandler(tap)
        log.setLevel(old)
        logging.disable(floor)
        _storage._DISK.clear()
        _storage._VERSIONS.clear()
        _store._NEWER_ON_DISK.clear()
        getattr(_store, "_UNREAD", set()).clear()
    R.check(
        "a store whose read raised (HomeAssistantError over an OSError) keeps the "
        "document on disk through its loader and the next save, by its own "
        "instance or a fresh one of the key (#4496)",
        not overwritten,
        f"overwritten={overwritten} stores={len(LOADERS)}",
    )
    R.check(
        "a store whose read raised logs a WARNING naming its key (#4496)",
        not unwarned,
        f"unwarned={unwarned}",
    )
    R.check(
        "after a read landed, the next failure raises to its loader and is told once more; "
        "a version no migration reads raises too, and blocks no save (#4496)",
        not again, f"again={again[:4]} of {len(again)}",
    )
    R.check(
        "a store re-read once the fault clears saves again (the control, #4496)",
        not unsaved,
        f"unsaved={unsaved}",
    )


def _version_arm(by_name) -> None:
    """Every store's version mismatch is surfaced, and a bump carries a migration.

    A store's loader catches a failed load and resets at DEBUG (legionella
    re-stamps its last cycle), so a version mismatch the store does not surface
    is invisible. Each store is seeded with its healthy payload stamped at its
    own version (the control: nothing surfaced), one below (what a bump leaves
    on disk: the migration hook) and one above (a downgrade: Home Assistant's
    UnsupportedStorageVersionError). Each seeded store is then read through
    its real loader.
    """
    names = _version_names()
    literal = [site for site, name in names if name is None]
    R.check(
        "every store's version is a named constant, never a literal (#1740)",
        not literal and len(names) == len(_quarantined),
        f"literal={literal} constructions={len(names)} boundaries={len(_quarantined)}",
    )
    used: dict[str, list[str]] = {}
    for site, name in names:
        used.setdefault(name or "", []).append(site)
    shared = {n: s for n, s in used.items() if n and len(s) > 1}
    R.check(
        "no two stores share a version constant, so a bump migrates one store (#1740)",
        not shared,
        f"shared={shared}",
    )

    seen: list[tuple[int, str]] = []

    class _Tap(logging.Handler):
        def emit(self, record):
            seen.append((record.levelno, record.getMessage()))

    reads: list = []
    real_load = QuarantiningStore.async_load

    async def _recording(self):
        reads.append(self)
        return await real_load(self)

    def _surfaced(coord, key: str, newer: bool) -> tuple[bool, bool]:
        warned = any(lvl >= logging.WARNING and key in msg for lvl, msg in seen)
        issued = any(
            # #3798: a newer document's sentence is its own key; an older one keeps store_version.
            kw.get("translation_key") == ("store_version_newer" if newer else "store_version")
            and kw.get("translation_placeholders", {}).get("store") == key
            for _d, _i, kw in getattr(coord.hass, "issues", None) or []
        )
        return warned, issued

    # The package's logger: a latched warning is ``log_latch``'s own record.
    tap, log = _Tap(), logging.getLogger(_store.__package__)
    old, floor = log.level, logging.root.manager.disable
    logging.disable(logging.NOTSET)
    log.addHandler(tap)
    log.setLevel(logging.DEBUG)
    QuarantiningStore.async_load = _recording
    stores: dict[str, object] = {}
    noisy: list[str] = []
    unsurfaced: list[str] = []
    overwritten: list[str] = []
    try:
        for name, loader in LOADERS.items():
            key, healthy = by_name[name]
            for lag in (0, 1, -1):
                _storage._DISK.clear()
                _storage._VERSIONS.clear()
                reads.clear()
                seen.clear()
                _storage._DISK[key] = json.dumps(healthy)
                if lag:
                    _storage._VERSIONS[key] = stores[key]._version - lag
                coord = _build_coord()
                coord.entry.runtime_data = coord
                try:
                    asyncio.run(loader(coord))
                except Exception as exc:  # noqa: BLE001 -- an escape is a finding too
                    unsurfaced.append(f"{name}@{lag}:raised {type(exc).__name__}")
                    continue
                if not lag:
                    stores[key] = next(s for s in reads if s._key == key)
                if lag == 1:
                    # The control: a bump's reset is saved at this release's
                    # version, so read-only is a downgrade's alone.
                    st = next(s for s in reads if s._key == key)
                    asyncio.run(st.async_save(healthy))
                    if _storage._VERSIONS.get(key) != stores[key]._version:
                        overwritten.append(f"{name}@bump:unsaved")
                if lag == -1:
                    # A downgrade: the newer release's document must survive
                    # the load (legionella saves inside its own) and the next
                    # save, so reinstalling that release finds it intact.
                    newer = stores[key]._version + 1
                    after_load = (_storage._VERSIONS.get(key), _storage._DISK.get(key))
                    st = next(s for s in reads if s._key == key)
                    asyncio.run(st.async_save({"overwritten": True}))
                    after_save = (_storage._VERSIONS.get(key), _storage._DISK.get(key))
                    for when, got in (("load", after_load), ("save", after_save)):
                        if got != (newer, json.dumps(healthy)):
                            overwritten.append(f"{name}@{when}:version={got[0]}")
                    # The user's way out: once the document no longer reads
                    # newer (deleted, or replaced), a fresh load saves again.
                    _storage._VERSIONS[key] = stores[key]._version
                    asyncio.run(st.async_load())
                    _storage._DISK.pop(key, None)
                    asyncio.run(st.async_save(healthy))
                    if key not in _storage._DISK:
                        overwritten.append(f"{name}@reload:unsaved")
                warned, issued = _surfaced(coord, key, lag < 0)
                # One below a store with its own migration is that migration's,
                # no mismatch: it surfaces nothing. features.py pins what it migrates to.
                migrated = lag == 1 and type(stores[key])._async_migrate_func is not (
                    QuarantiningStore._async_migrate_func)
                if (not lag or migrated) and (warned or issued):
                    noisy.append(name)
                elif lag and not migrated and not (warned and issued):
                    unsurfaced.append(f"{name}@{lag}:warned={warned},issued={issued}")
    finally:
        QuarantiningStore.async_load = real_load
        log.removeHandler(tap)
        log.setLevel(old)
        logging.disable(floor)
        _storage._DISK.clear()
        _storage._VERSIONS.clear()
        _store._NEWER_ON_DISK.clear()
    R.check(
        "a store read at its own version, or one its own migration reads, surfaces nothing (the control)",
        not noisy and len(stores) == len(LOADERS),
        f"noisy={noisy} stores={len(stores)} loaders={len(LOADERS)}",
    )
    R.check(
        "every store's version mismatch, older or newer, logs a WARNING and raises "
        "a repair issue naming its key (#1740)",
        not unsurfaced,
        f"unsurfaced={unsurfaced}",
    )
    R.check(
        "a downgraded store keeps the newer release's document through its load and "
        "the next save, so reinstalling that release finds it intact; a bumped "
        "store, and one re-read once the newer document is gone, still saves (#1869)",
        not overwritten,
        f"overwritten={overwritten}",
    )
    default = getattr(QuarantiningStore, "_async_migrate_func", None)
    unmigrated = sorted(
        k for k, s in stores.items()
        if s._version > 1 and getattr(type(s), "_async_migrate_func", None) is default
    )
    R.check(
        "a store whose version exceeds 1 overrides the default migration hook, so a "
        "bump without a migration fails here (#1740)",
        not unmigrated,
        f"unmigrated={unmigrated}",
    )

    # The default hook's branches, directly: a major mismatch surfaces, older
    # or newer, and a minor-only one (same major) does not -- Home Assistant
    # then reads the document as stored on the NotImplementedError the hook
    # raises either way. Newer matters at the floor hacs.json declares, which has no
    # UnsupportedStorageVersionError and hands a downgrade to this hook; the
    # stub models only the later releases' refusal, so this drives it here.
    verdicts = []
    for major in (1, 2, 3):
        # A fresh hass per call: the registry keeps one issue per id, so a
        # shared one would read a second surfacing as the first.
        probe_hass = FakeHass()
        probe = QuarantiningStore(probe_hass, 2, f"{const.DOMAIN}_{ENTRY_ID}_version_probe")
        try:
            asyncio.run(probe._async_migrate_func(major, 1, {}))
            verdicts.append("returned")
        except NotImplementedError:
            verdicts.append("not-implemented")
        except Exception as exc:  # noqa: BLE001 -- a base without the hook
            verdicts.append(type(exc).__name__)
        verdicts.append(len(getattr(probe_hass, "issues", None) or []))
    R.check(
        "the default hook raises NotImplementedError and surfaces a major mismatch "
        "older or newer, not a minor-only one",
        verdicts == ["not-implemented", 1, "not-implemented", 0, "not-implemented", 1],
        f"verdicts={verdicts}",
    )
    # The floor's route: no refusal class, the hook is handed the newer
    # document. Once it has seen one, the store must not save over it either.
    fkey = f"{const.DOMAIN}_{ENTRY_ID}_version_floor_save"
    floor = QuarantiningStore(FakeHass(), 2, fkey)
    try:
        asyncio.run(floor._async_migrate_func(3, 1, {}))
    except NotImplementedError:
        pass
    _storage.SAVE_COUNTS.pop(fkey, None)
    asyncio.run(floor.async_save({"overwritten": True}))
    floor_saves = _storage.SAVE_COUNTS.pop(fkey, 0)
    _store._NEWER_ON_DISK.discard(fkey)
    # The control: a minor-only mismatch at this store's own major is no
    # downgrade, so it marks nothing and the save lands.
    try:
        asyncio.run(floor._async_migrate_func(2, 2, {}))
    except NotImplementedError:
        pass
    asyncio.run(floor.async_save({"minor": True}))
    minor_saves = _storage.SAVE_COUNTS.pop(fkey, 0)
    _storage._DISK.pop(fkey, None)
    _storage._VERSIONS.pop(fkey, None)
    R.check(
        "a store whose hook was handed a newer document (the declared floor's "
        "downgrade) does not save over it (#1869)",
        floor_saves == 0 and minor_saves == 1,
        f"saves after the hook saw a newer major={floor_saves}; after a "
        f"minor-only mismatch={minor_saves} (want 1)",
    )
    # The ledger's own hook migrates a v1 document alone. Any other major (a
    # newer one the declared floor hands it on a downgrade) or a v1 document
    # that is not a mapping falls through to the default's refusal. It never
    # enters migrate_ledger_v1 and never yields a silent None.
    ledger_verdicts = []
    for major, data in ((3, {}), (1, []), (1, {})):
        probe = _store.LedgerStore(FakeHass(), 2, f"{const.DOMAIN}_{ENTRY_ID}_ledger_hook_probe")
        try:
            out = asyncio.run(probe._async_migrate_func(major, 1, data))
            ledger_verdicts.append("returned" if out is not None else "None")
        except NotImplementedError:
            ledger_verdicts.append("not-implemented")
        except Exception as exc:  # noqa: BLE001 -- a fall-through into the v1 migration
            ledger_verdicts.append(type(exc).__name__)
    R.check(
        "the ledger store migrates only a v1 mapping; a newer major and a v1 "
        "non-mapping reach the default hook's NotImplementedError",
        ledger_verdicts == ["not-implemented", "not-implemented", "returned"],
        f"verdicts={ledger_verdicts}",
    )
    # A downgrade leaves the store as Home Assistant's own exception, after the
    # surfacing: the loaders catch any exception alike, so only the type tells
    # a re-raise from a fall-through that fails on unbound data.
    dkey = f"{const.DOMAIN}_{ENTRY_ID}_version_downgrade"
    _storage._DISK[dkey] = json.dumps({"v": 1.0})
    _storage._VERSIONS[dkey] = 3
    try:
        asyncio.run(QuarantiningStore(FakeHass(), 2, dkey).async_load())
        escaped = "returned"
    except BaseException as exc:  # noqa: BLE001 -- the type is the measurement
        escaped = type(exc).__name__
    _storage._DISK.clear()
    _storage._VERSIONS.clear()
    R.check(
        "a downgrade leaves the store as UnsupportedStorageVersionError (#1740)",
        escaped == "UnsupportedStorageVersionError",
        f"escaped={escaped}",
    )

    # A store that does migrate: Home Assistant saves the migration's result
    # from inside the load, while async_save waits for the read in flight --
    # its own. That write-back must not wait on itself.
    class _Migrating(QuarantiningStore):
        async def _async_migrate_func(self, old_major_version, old_minor_version, old_data):
            if old_major_version == 1:
                return {**old_data, "migrated": True}
            return await super()._async_migrate_func(old_major_version, old_minor_version, old_data)

    mkey = f"{const.DOMAIN}_{ENTRY_ID}_version_migrating"
    _storage._DISK[mkey] = json.dumps({"v": 1.0})
    _storage._VERSIONS[mkey] = 1

    async def _migrate_load():
        return await asyncio.wait_for(_Migrating(FakeHass(), 2, mkey).async_load(), 5)

    try:
        got = asyncio.run(_migrate_load())
    except BaseException as exc:  # noqa: BLE001 -- a timeout is the measurement
        got = type(exc).__name__
    saved_at = _storage._VERSIONS.get(mkey)
    _storage._DISK.clear()
    _storage._VERSIONS.clear()
    R.check(
        "a store that migrates loads the migrated payload and saves it at its own "
        "version, without waiting on its own read (#1740)",
        got == {"v": 1.0, "migrated": True} and saved_at == 2,
        f"got={got!r} saved_at={saved_at}",
    )
    # The other side of that exemption: a save from any OTHER task still waits
    # for the read in flight (D1-s2-52). The cycle writers wait before building
    # their payload, so they do not pin async_save's own wait; this does.
    wkey = f"{const.DOMAIN}_{ENTRY_ID}_version_writer"
    orig_load = _storage.Store.async_load

    async def _race():
        gate = asyncio.Event()

        async def _gated(self):
            await gate.wait()
            return await orig_load(self)

        _storage.Store.async_load = _gated
        st = QuarantiningStore(FakeHass(), 1, wkey)
        load = asyncio.create_task(st.async_load())
        await asyncio.sleep(0)
        save = asyncio.create_task(st.async_save({"v": 2.0}))
        for _ in range(3):
            await asyncio.sleep(0)
        early = _storage.SAVE_COUNTS.get(wkey, 0)
        gate.set()
        await asyncio.wait_for(asyncio.gather(load, save), 5)
        return early, _storage.SAVE_COUNTS.get(wkey, 0)

    try:
        early, late = asyncio.run(_race())
    except BaseException as exc:  # noqa: BLE001 -- a hang is the measurement
        early, late = type(exc).__name__, None
    finally:
        _storage.Store.async_load = orig_load
        _storage._DISK.clear()
        _storage.SAVE_COUNTS.pop(wkey, None)
    R.check(
        "a save from another task waits for the store's read in flight, and lands after it",
        early == 0 and late == 1,
        f"saves before the read landed={early} after={late}",
    )
    _version_floor_import()
    _version_concurrent_reads()
    print(f"RESULT store_version_unsurfaced={len(unsurfaced)} count")


def _version_floor_import() -> None:
    """``store.py`` imports at the floor hacs.json declares, where Home Assistant has no
    ``UnsupportedStorageVersionError`` (it arrives in 2026.3).

    The stub defines the class, so every other check here imports a tree the
    floor cannot: the module is executed afresh, beside the live one, with
    the class taken out of the stub -- the floor's shape. An import that
    fails fails every module that persists anything, and the integration
    with them (#1869's nightly-ha floor arm).
    """
    import importlib.util

    import homeassistant.exceptions as _ha_exceptions

    name = "heatpump_optimizer._store_at_floor"
    spec = importlib.util.spec_from_file_location(name, PKG / "store.py")
    held = _ha_exceptions.__dict__.pop("UnsupportedStorageVersionError")
    try:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        got = f"ok:{module.QuarantiningStore.__name__}:{module._DOWNGRADE}"
    except Exception as exc:  # noqa: BLE001 -- the failure is the measurement
        got = f"{type(exc).__name__}: {exc}"
    finally:
        _ha_exceptions.UnsupportedStorageVersionError = held
        sys.modules.pop(name, None)
    R.check(
        "store.py imports at the declared floor, which has no "
        "UnsupportedStorageVersionError (#1869)",
        got == "ok:QuarantiningStore:()",  # () proves the class was gone
        f"got={got}",
    )


def _version_concurrent_reads() -> None:
    """Two reads in flight, and a reader whose read has landed.

    Home Assistant's ``Store.async_load`` parks a second concurrent load on
    the first's future (``_load_future``, at the declared floor and since); the stub has no
    such dedupe, so it is wrapped in one here. A migration's write-back from
    the first read must not wait on the second, which waits on the first. And
    once a task's read has landed, that task is a writer like any other: its
    save waits for a read another task has in flight.
    """
    key = f"{const.DOMAIN}_{ENTRY_ID}_version_concurrent"
    orig_load = _storage.Store.async_load

    class _Migrating(QuarantiningStore):
        async def _async_migrate_func(self, old_major_version, old_minor_version, old_data):
            return {**old_data, "migrated": True}

    async def _two_loaders():
        gate, pending = asyncio.Event(), {}

        async def _deduped(self):
            if id(self) in pending:
                return await asyncio.shield(pending[id(self)])
            pending[id(self)] = future = asyncio.get_running_loop().create_future()
            try:
                await gate.wait()
                result = await orig_load(self)
            except BaseException as exc:
                future.set_exception(exc)
                raise
            finally:
                pending.pop(id(self), None)
            future.set_result(result)
            return result

        _storage.Store.async_load = _deduped
        st = _Migrating(FakeHass(), 2, key)
        first = asyncio.create_task(st.async_load())
        await asyncio.sleep(0)
        second = asyncio.create_task(st.async_load())
        await asyncio.sleep(0)
        gate.set()
        return await asyncio.wait_for(asyncio.gather(first, second), 5)

    _storage._DISK[key] = json.dumps({"v": 1.0})
    _storage._VERSIONS[key] = 1
    try:
        got = asyncio.run(_two_loaders())
    except BaseException as exc:  # noqa: BLE001 -- a hang is the measurement
        got = type(exc).__name__
    finally:
        _storage.Store.async_load = orig_load
        _storage._DISK.clear()
        _storage._VERSIONS.clear()
        _storage.SAVE_COUNTS.pop(key, None)
    want = {"v": 1.0, "migrated": True}
    R.check(
        "two concurrent loads of a migrating store both land: the write-back "
        "does not wait on the second read, parked on the first (#1869)",
        got == [want, want],
        f"got={got!r}",
    )

    async def _landed_reader():
        hold, gate, go = {"on": False}, asyncio.Event(), asyncio.Event()

        async def _gated(self):
            if hold["on"]:
                await gate.wait()
            return await orig_load(self)

        _storage.Store.async_load = _gated
        st = QuarantiningStore(FakeHass(), 1, wkey)

        async def _writer():
            await st.async_load()  # this task's own read lands ...
            await go.wait()
            await st.async_save({"v": 2.0})  # ... so this save waits for another's

        writer = asyncio.create_task(_writer())
        for _ in range(3):
            await asyncio.sleep(0)
        hold["on"] = True
        other = asyncio.create_task(st.async_load())
        await asyncio.sleep(0)
        go.set()
        for _ in range(3):
            await asyncio.sleep(0)
        early = _storage.SAVE_COUNTS.get(wkey, 0)
        gate.set()
        await asyncio.wait_for(asyncio.gather(writer, other), 5)
        return early, _storage.SAVE_COUNTS.get(wkey, 0)

    wkey = f"{key}_writer"
    _storage.SAVE_COUNTS.pop(wkey, None)
    try:
        early, late = asyncio.run(_landed_reader())
    except BaseException as exc:  # noqa: BLE001 -- a hang is the measurement
        early, late = type(exc).__name__, None
    finally:
        _storage.Store.async_load = orig_load
        _storage._DISK.clear()
        _storage.SAVE_COUNTS.pop(wkey, None)
    R.check(
        "a task whose read has landed saves after another task's read in flight, "
        "not before it (#1869)",
        early == 0 and late == 1,
        f"saves before the read landed={early} after={late}",
    )


def _main() -> int:
    _bounded_waits()
    _peek_waits_arm()
    disk = _healthy_payloads()
    by_name = {}
    for k, v in disk.items():
        by_name[_disk_store_name(k)] = (k, v)

    model_poison = 0
    published_poison = 0
    loader_escape = 0
    type_drift = 0
    refresh_escape = 0
    stores_swept = 0

    _ledger_leaves = [
        p for p, _v in _leaf_paths(by_name.get("ledger", ("", {}))[1])
        if p[:2] == ("ledger", "months")
    ]
    R.check(
        "the ledger payload carries month line and meta leaves to corrupt (#1518)",
        any("lines" in p for p in _ledger_leaves) and any("meta" in p for p in _ledger_leaves),
        f"ledger month leaves={_ledger_leaves}",
    )

    for name, loader in LOADERS.items():
        if name not in by_name:
            R.check(f"loader {name} has a healthy payload to corrupt", False, "no payload")
            continue
        key, healthy = by_name[name]
        leaves = _leaf_paths(healthy)
        stores_swept += 1
        _storage._DISK[key] = json.dumps(healthy)
        coord = _build_coord()
        asyncio.run(loader(coord))
        healthy_kinds: dict = {}
        _scan_model(coord, healthy_kinds)
        _storage._DISK.clear()
        for path, val in leaves:
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                continue
            for sub in SUBSTITUTES:
                mutant = json.loads(json.dumps(healthy))
                try:
                    _set_path(mutant, path, sub)
                except (KeyError, IndexError, TypeError):
                    continue
                blob = json.dumps(mutant)
                _storage._DISK[key] = blob
                _storage.SAVE_COUNTS.clear()
                coord = _build_coord()
                try:
                    asyncio.run(loader(coord))
                except Exception:
                    loader_escape += 1
                    _storage._DISK.clear()
                    continue
                kinds: dict = {}
                bad = _scan_model(coord, kinds)
                pbad = _scan_published(coord)
                if _type_drift(healthy_kinds, kinds):
                    type_drift += 1
                if bad:
                    model_poison += 1
                if pbad[:1] == [_RAISED]:
                    refresh_escape += 1
                elif pbad:
                    published_poison += 1
                _storage._DISK.clear()

    R.check(
        "no non-finite value reaches the live thermal model",
        model_poison == 0,
        f"model_poison_total={model_poison}",
    )
    R.check(
        "no non-finite value reaches the published payload",
        published_poison == 0,
        f"published_poison_total={published_poison}",
    )
    R.check(
        "no corrupt leaf makes the next refresh's publication raise (#1518)",
        refresh_escape == 0,
        f"refresh_escape_total={refresh_escape}",
    )
    R.check(
        "no wrong-type leaf is installed where the live model holds a number",
        type_drift == 0,
        f"type_drift_total={type_drift}",
    )
    R.check(
        "no loader raised on a quarantined payload",
        loader_escape == 0,
        f"loader_escape_total={loader_escape}",
    )

    # #1512 shape arm: the accuracy store's peak list in the shape a store
    # written before ``peak_days`` has (no labels), and malformed label lists,
    # through the real loader. Each must load without raising, keep only
    # finite peaks, and give every peak exactly one string label.
    shape_bad = []
    acc_key, acc_healthy = by_name["accuracy"]
    shapes = {
        "pre-#1512 store, no labels": None,
        "labels not a list": "2026-01-01",
        "labels of the wrong type": [1, None, ["x"]],
        "fewer labels than peaks": ["2026-01-01"],
    }
    for label, days in shapes.items():
        mutant = json.loads(json.dumps(acc_healthy))
        peaks = mutant["peaks"]
        # A string, not float("nan"): json.dumps writes the float as a bare
        # NaN token, which Home Assistant's orjson Store (and the stub, since
        # round-9 D1-s1-51) refuses whole, so the loader would see no store.
        peaks["peaks"] = list(peaks["peaks"]) + ["NaN"]
        if days is None:
            peaks.pop("peak_days", None)
        else:
            peaks["peak_days"] = days
        _storage._DISK[acc_key] = json.dumps(mutant)
        _storage.SAVE_COUNTS.clear()
        coord = _build_coord()
        try:
            asyncio.run(LOADERS["accuracy"](coord))
        except Exception as exc:
            shape_bad.append(f"{label}: raised {type(exc).__name__}")
            _storage._DISK.clear()
            continue
        tracker = coord._peak_tracker
        if not (
            len(tracker.peaks) == len(acc_healthy["peaks"]["peaks"])
            and len(tracker.peak_days) == len(tracker.peaks)
            and all(isinstance(d, str) for d in tracker.peak_days)
            and all(math.isfinite(p) for p in tracker.peaks)
        ):
            shape_bad.append(f"{label}: {tracker.peaks} {tracker.peak_days}")
        _storage._DISK.clear()
    R.check(
        "the peak store loads its pre-#1512 and malformed label shapes: "
        "finite peaks only, one string label each, no raise",
        not shape_bad and len(acc_healthy["peaks"]["peaks"]) == 2,
        f"{shape_bad} healthy peaks {acc_healthy['peaks']}",
    )

    # Null control: the healthy payloads reach nothing non-finite either — the
    # zero above is the corrupt input, not a sweep that skips its work.
    for key, healthy in by_name.values():
        _storage._DISK[key] = json.dumps(healthy)
        _storage.SAVE_COUNTS.clear()
        coord = _build_coord()
        asyncio.run(LOADERS[_disk_store_name(key)](coord))
        bad = _scan_model(coord)
        R.check(
            f"healthy payload {key!r} leaves the model finite (null control)",
            not bad,
            f"bad={bad[:4]}",
        )
        _storage._DISK.clear()

    print(f"RESULT store_boundaries={len(_quarantined)} count")
    print(f"RESULT raw_store_calls={len(_raw)} count")
    print(f"RESULT stores_swept={stores_swept} count")
    print(f"RESULT model_poison_total={model_poison} count")
    print(f"RESULT published_poison_total={published_poison} count")
    print(f"RESULT loader_escape_total={loader_escape} count")
    print(f"RESULT type_drift_total={type_drift} count")
    print(f"RESULT refresh_escape_total={refresh_escape} count")
    _instant_arm(by_name)
    _store_rules_arm(by_name)
    _class_arm()
    _domain_arm()
    _duty_night_bounds_check()
    _duty_written_pair_check()
    _kinds_arm()
    _publish_arm()
    _no_rewrap_check()
    _scrub_mro_check()
    _native_alias_check()
    _number_state_arm()
    _i1_pins_arm()
    _version_arm(by_name)
    _unread_arm(by_name)
    _boundary_notes_arm(by_name)
    _kept_document_arm(by_name)
    _migrating_peek_arm(by_name)
    _load_admission_arm(by_name)
    _solve_prices_are_finite()
    return R.close("FINITE BOUNDARY CHECKS")


if __name__ == "__main__":
    sys.exit(_main())
