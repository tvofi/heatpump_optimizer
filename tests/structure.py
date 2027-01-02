#!/usr/bin/env python3
"""The structural ratchet of the decomposition program (#193), PR-0.

Measures the integration's STRUCTURE -- shapes an AST can see, never values
-- and ratchets it against the committed budget table in
``tests/structure_budgets.json`` (the ``tests/stress_budgets.json`` idea
applied to counts instead of timings). The program this pins is the
coordinator decomposition planned on #193: PRs that follow may only move
these numbers down. Anything that pushes one up fails here, with the delta.

Every metric is a COUNT (plus one fraction) computed with stdlib ``ast``
over ``custom_components/heatpump_optimizer/**/*.py``, and every one comes
with file:line evidence printed above its RESULT line. Counts do not care
about box load, so there is no timing guard here; the thread pin below is
the toolkit's habit, not a measurement.

Metrics (definitions, one line each; the code is the authority):

  methods_over_200 /          functions (methods included, nested included)
  methods_over_150            whose span is more than 200 / 150 lines
  max_class_loc               the largest class span in the integration --
                              the coordinator's while it is the largest
                              class (coordinator_loc, equal to it at every
                              measured point, merged in by #1738). It prices
                              the largest class only, and falls when a method
                              moves out verbatim: class_excess_loc is the row
                              that prices both
  class_excess_loc            every class's span past GOD_CLASS_LOC_LIMIT,
                              summed, the coordinator's span counting its
                              coordinator.py helpers (#1686's units). Growth
                              in ANY class over the limit moves it (D7-s1-01:
                              1201 lines into the second-largest class moved
                              no row); a method cut verbatim into a helper
                              leaves it where it was, so only lines that go --
                              copies merged, dead code deleted -- lower it
                              (#2285's review). A class under the limit costs
                              nothing, so a new small class is free
  inherited_excess_loc        what each class's in-package bases add to its
                              span past that limit, summed: a method moved
                              into a mixin leaves class_excess_loc and lands
                              here (D7-k1-27). The two rows sum to the excess
                              of every class's in-package MRO
  module_excess_loc           every module's span past MODULE_LOC_LIMIT,
                              summed: a module-level function in no class and
                              under the function thresholds is priced
                              (D7-s1-04)
  max_method_loc              the largest function span in the integration --
                              the WORST offender, not a count of offenders
                              (#374). Reads 0 when nothing exceeds
                              MONSTER_LIMITS[1], because the metric is the top
                              of the ``monsters`` table and that table starts
                              at 150; a re-record to 0 then makes the next
                              function over 150 fail at once, so the
                              truncation tightens the gate and cannot hide a
                              149-line method behind it
  max_cc                      the largest cyclomatic complexity in the
                              integration, same shape, off ``cc_scores``

  Why there is a max_* and deliberately NO sum_cc (#374). The four threshold
  counts above (methods_over_150/200, functions_cc_over_15/25) price a
  function CROSSING a line and nothing after it: once a function is counted
  it can grow without bound and no key in the budget table moves. That makes
  the worst function in the tree the cheapest place in the codebase to put new
  complexity, which is the agentic-complexity vector stated literally. The
  worked example below is AS OF #374 (841fe0f^) and every number in it is that
  snapshot's, not today's: with methods_over_200 at 14 and functions_cc_over_25
  at 11, ``optimize`` could go 540 -> 1,080 lines and CC 87 -> 174 with all 22
  budgets unmoved.
  ``max_class_loc`` already did exactly this job for the one shape family that
  had it.

  ``sum_cc`` is the obvious next proposal and it is REFUSED, for a reason that
  belongs here rather than only in #374. Cyclomatic complexity is 1 + decision
  points PER FUNCTION, so splitting a CC-87 function into a parent plus four
  CC-20 helpers yields about 100 where there was 87 -- five function bodies
  each paying their own +1, and the parent still branching to dispatch. A sum
  ratchet would therefore FAIL the exact refactor #224 exists to perform, and
  a metric that punishes the decomposition programme is worse than no metric.
  The maxima have the opposite sign and that is why they are worth having
  while #224 is in flight: splitting ``optimize`` drives max_cc 87 -> ~43 and
  max_method_loc 540 -> 483, so the ratchet rewards the programme and then
  asks for the gain to be recorded.

  Accepted and stated: a max metric bounds the worst offender, not the second.
  The RUNNER-UP can still grow to the leader's value invisibly
  (simulate_trajectory_batch CC 43 -> 86, _optimize_with_dhw 483 -> 539 LOC),
  gaps of 44 and 57 today and shrinking as #224 lands. Pretending otherwise
  would make this the same kind of half-blind gate it exists to fix.
  coordinator_attrs /         distinct attributes stored on the coordinator,
  coordinator_multiassigned   and those stored by more than one function --
                              wherever the store is: in its methods, in a
                              helper, or in another module holding it, which
                              the census used to drop (#1738). The
                              coordinator is found by role, not by name
                              (``CoordinatorRoles``)
  duplication_copies          clone classes of functions sharing a window of
                              DUP_WINDOW_STATEMENTS statements of one block,
                              at least DUP_MIN_NODES AST nodes, normalized
                              (a function's own names renamed in order of use,
                              ``mod.X`` read as ``X``, a string a placeholder)
                              and compared PACKAGE-wide; each class counts its
                              members past the first -- the copies that would
                              go if the logic were shared (#1738 arm a)
  in_function_copies          the same window written at two or more
                              non-overlapping places of ONE function and in no
                              other (R11 D7-s1-02): duplication_copies joins
                              functions, so a copy inside one function moved
                              no row. Keyed by place; each window counts its
                              places past the first
  functions_cc_over_25 /      cyclomatic complexity 1 + decision points
  functions_cc_over_15        (if/elif, for, while, ternary, except, assert,
                              boolean operator terms beyond the first, each
                              comprehension clause and its ifs, each match
                              case), counted over the whole function span
                              including nested defs
  const_modules_over_50       modules reading more than 50 distinct names of
                              ``.const``, through ``from .const import`` or a
                              binding of the module (``const.X``): a
                              re-spelling moves nothing (D7-s1-01)
  import_cycle_modules        modules in a cycle of the package's import
                              graph, function-scope imports in and imports
                              under ``if TYPE_CHECKING:`` out (#1738)
  unloaded_package_imports    ``from .<module> import N`` bindings the
                              importing module never loads, that no other
                              module re-imports from it and that no string in
                              it names (R11 D7-s1-03): dead_top_level_symbols
                              counts definitions, and a binding nothing reads
                              keeps its definition live by name alone
  dead_nested_functions       functions defined inside another function that
                              nothing live calls (D7-k1-12); a row of its own,
                              because no top-level name goes with one
  dead_top_level_symbols      top-level defs/classes/assignments no load in
                              the integration resolves to (dunder, HA entry
                              points, HA convention constants and
                              ConfigFlow/OptionsFlow subclasses excluded --
                              Home Assistant finds those by convention, not by
                              import). A load resolves through the module's
                              own bindings and its imports, not by bare name
                              (``bound_references``, #1538), and ``from .m
                              import *`` binds m's public names (#1738); the
                              four constants a runtime ``getattr`` assembles
                              are exempted by name, with their proof
                              re-checked on every run (``DYNAMIC_REFERENCES``)
  dead_methods                class members -- methods AND properties -- no
                              live attribute load reaches (#1395, #1686,
                              D7-s3-02). The receiver decides whose member a
                              load reaches: ``self.n`` in class C reaches C's
                              in-package family only, an untyped ``x.n`` every
                              class's ``n``, and a bare name ``n`` is a local
                              that reaches none. Live is REACHABILITY: a load
                              counts from module-level code, a module-level
                              function, a dunder, a Home Assistant convention
                              member (``HA_CONVENTION_METHODS``, and
                              ``HA_ENTITY_METHODS`` where the class is one
                              HA instantiates) or a live
                              member, so a member reached only from its own
                              body, or from dead members, is dead. The live
                              members an untyped load of a name two classes
                              define keeps alive are name_kept_members: the
                              shape this cannot decide, counted. A receiver the
                              source types -- an annotation, a constructor, a
                              return annotation, an attribute every store of
                              which types (``ReceiverTypes``, D7-s3-01) --
                              reaches its class's family only
  name_kept_members           the live members dead_methods keeps only
                              because an untyped ``x.n`` loads a name another
                              class also defines. Each may be dead; the row
                              only falls, so a new one types its receiver or
                              is deleted (R10-N-structure-blind)
  coordinator_private_reach   ``<coordinator>._x`` reads, plus
                              PRIVATE_WRITE_WEIGHT x each write (a store, a
                              delete, an in-place mutation of what the slot
                              holds), anywhere outside the coordinator's
                              methods and helpers (#1738 arm b)
  coordinator_module_reach    the same reach from the other classes of
                              ``coordinator.py`` (D7-s1-02): the context that
                              publishes and the view diagnostics reads
  seam_cut_total              the sum over the seams (dhw / learning / fetch /
                              grid / views; a unit's seam is its entry in
                              ``tests/seam_map.json``, #1539) of what an
                              extraction of the seam would have to make
                              explicit: each (seam, attribute) pair crossing
                              the ownership boundary in either direction (an
                              attribute is owned by a seam when one of its
                              units stores it), plus each (seam, callee) pair
                              crossing it -- once, however often it is read,
                              so an alias buys nothing (O19); a property read,
                              or a bound method handed on uncalled, is a call;
                              a call is also the reads its callee hands on --
                              through its return value, an exception, or an
                              argument it stores into or calls
                              (``StateFlow``) -- and the edge is dropped only
                              for a callee doing nothing else; each constant
                              spelling of an access is read as the access
                              (``_OneSpelling``). The units are the coordinator's
                              methods and ``coordinator.py``'s module-level
                              helpers handed the coordinator, priced alike
                              (#1686): a body moved into ``_helper(self, ...)``
                              used to leave the cut. The per-seam rows print
                              as evidence

  Retired by #1738 (its pre-study's decision R3-2, where each one's
  perturbation evidence is recorded): classes_over_300,
  attrbag_classes_over_30, internal_call_edges and coordinator_methods;
  coordinator_loc, merged into max_class_loc; cross_seam_edges and the five
  cut_<seam> rows, into seam_cut_total; duplication_blocks, replaced by
  duplication_copies; and local_imports, replaced by import_cycle_modules.

Run:

    python tests/structure.py             ratchet: metrics vs budgets, exit 1
                                          on any worsening, exit 2 on any
                                          improvement that is not yet recorded
                                          (#350 / #808). Those are not the
                                          same report. A row main has
                                          not re-recorded since it came in is
                                          judged by main's own measured trees,
                                          not its number (unsettled_caps,
                                          P808).
    python tests/structure.py --record    recompute and WRITE the budget table
                                          (run this on a clean tree, at the
                                          SHA recorded in ``recorded_at``).
                                          REFUSES if any metric would move the
                                          wrong way; every metric is

    python tests/structure.py --record --allow-regression="<reason>"
                                          record anyway, for a stated reason
                                          that belongs in the COMMIT message.
                                          Raising a budget to buy a genuine new
                                          production feature is legitimate, but
                                          needs the repository OWNER's explicit
                                          confirmation before the push

Expected at the recorded baseline (tolerance 0 on every count): exactly the
numbers in ``tests/structure_budgets.json``. Baseline SHA: the commit in that
file's ``recorded_at``. Every number here is a count, immune to box load.

Wired into ``tests/run.sh`` (lane_units) and ``tests/derive_closures.sh``.
This script READS the whole integration, so its measured closure is large by
design: touching any integration file puts this lane in scope.
"""
from __future__ import annotations

import os

# The toolkit's thread pin (tools/audit/README.md): set before anything else
# is imported. Nothing here imports numpy and no RESULT below is a timing,
# but the habit is cheap and it keeps this script's environment identical to
# every other lane script on the box.
for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import argparse  # noqa: E402
import ast  # noqa: E402
import copy  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tarfile  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from collections.abc import Collection  # noqa: E402
from functools import lru_cache  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import NamedTuple  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_ROOT / "custom_components" / "heatpump_optimizer"
BUDGET_FILE = REPO_ROOT / "tests" / "structure_budgets.json"

# The class the whole program (#193) is about. The coordinator_* rows and the
# seam cut price it wherever its role reaches (``CoordinatorRoles``).
COORDINATOR_CLASS_NAME = "HeatPumpOptimizerCoordinator"

GOD_CLASS_LOC_LIMIT = 300
MONSTER_LIMITS = (200, 150)
# The duplication window (#369, #1738): DUP_WINDOW_STATEMENTS statements of one
# block, carrying at least DUP_MIN_NODES AST nodes, compared after
# normalization across the whole package. It replaced DUP_BLOCK_LINES' text
# windows of 10 normalized lines, which a re-wrap moved (8 of their 14 rows
# were parameter lists) and which saw only copies inside one module, so a
# copy placed in another module cost nothing.
DUP_WINDOW_STATEMENTS = 2
DUP_MIN_NODES = 30
CC_LIMITS = (25, 15)
CONST_FANOUT_LIMIT = 50
# The module span past which a module's lines are priced (owner, 2026-11-18;
# D7-s1-04): module_excess_loc sums each module's lines beyond it.
MODULE_LOC_LIMIT = 2000

# The seam partition of #193's plan of record. A coordinator method's seam is
# its entry in SEAM_MAP_FILE, never its name (#1539): bucketing by name let a
# pure rename move the seam cut count. A method the map does not name is refused,
# so a new or renamed method is assigned to a seam in a diff a reviewer sees.
SEAM_LABELS = ("dhw", "learning", "fetch", "grid", "views")
SEAM_MAP_FILE = REPO_ROOT / "tests" / "seam_map.json"

# The SEED rule only (``--seed-seam-map``), no longer the measurement: a method
# belongs to the FIRST seam whose regex matches its name, everything else is
# core -- a method named _fetch_dhw_prices is a dhw method, not a fetch one.
SEAM_REGEXES: list[tuple[str, re.Pattern[str]]] = [
    ("dhw", re.compile(r"dhw|hot_water|legionella|draw")),
    ("learning", re.compile(r"learn|reanchor|drift|curve|comfort|cop")),
    ("fetch", re.compile(r"fetch|tibber|weather|solar|price")),
    ("grid", re.compile(r"grid|peak|fuse|power|outage|tariff|ledger")),
    ("views", re.compile(r"view|build_data|publish|payload")),
]

PACKAGE_DOTTED = "custom_components.heatpump_optimizer"
TYPING_MODULES = ("typing", "typing_extensions")
#: The annotation heads whose value ``CoordinatorRoles`` looks inside, and the
#: builtins that hand on what their argument holds.
MAPPING_HEADS = frozenset({"dict", "Dict", "Mapping", "MutableMapping", "defaultdict", "OrderedDict"})
COLLECTION_HEADS = frozenset({
    "list", "List", "tuple", "Tuple", "set", "Set", "frozenset", "FrozenSet", "deque",
    "Sequence", "MutableSequence", "Collection", "Iterable", "Iterator", "Generator",
    "AsyncIterable", "AsyncIterator", "AsyncGenerator", "KeysView", "ValuesView",
})
COLLECTING_CALLS = frozenset({"list", "tuple", "set", "frozenset", "sorted", "reversed", "iter"})

# Builtin container/scalar attribute names: an untyped ``x.name`` load of one
# of these may hit a builtin object, so it never proves a package member
# uniquely reached (D7-k1-7).
BUILTIN_ATTRS = frozenset().union(
    *(dir(t) for t in (str, bytes, dict, list, set, frozenset, tuple, int, float, object))
)

# Modules Home Assistant itself imports and reads module-level convention names
# off (plus the platforms forwarded in ``__init__.py``'s ``PLATFORM_LIST``).
HA_BASE_LOADED_MODULES = frozenset({"__init__", "config_flow", "diagnostics", "repairs"})

# Names Home Assistant loads by convention (it imports the module and looks
# these up, or scans for subclasses), so "no integration module imports it"
# does not mean dead. Keyed on the module being in ``ha_loaded_modules()``.
# Entries naming no top-level symbol in the package (or only a method covered
# by ``HA_CONVENTION_METHODS``) are omitted (D7-k1-1).
HA_CONVENTION_NAMES = {
    "async_setup",
    "async_setup_entry",
    "async_unload_entry",
    "async_migrate_entry",
    "async_remove_entry",
    "async_get_config_entry_diagnostics",
    # Home Assistant loads ``repairs.py`` by convention and looks this up
    # when the user clicks Fix on an issue (#408).
    "async_create_fix_flow",
    # Module-level constants the HA framework reads off platform modules.
    "CONFIG_SCHEMA",
    "PARALLEL_UPDATES",
}

# The method-shaped twin of ``HA_CONVENTION_NAMES`` (#1395). Home Assistant
# imports the module, instantiates the class (an entity, the coordinator, a
# config-flow handler) and looks the name up on the INSTANCE, so no module in
# the package ever writes ``self.native_value()`` or ``x.is_on()`` and the
# method screen would call every one of them dead. Each entry says which
# convention it is; ``async_step_*`` is a family, matched by prefix below.
HA_CONVENTION_METHODS = {
    # DataUpdateCoordinator's own template method.
    "_async_update_data",
    # Store's migration hook: its _async_load_data calls it on a version
    # mismatch (QuarantiningStore's default, #1740).
    "_async_migrate_func",
    # Entity platform APIs, called by HA on the entity instance.
    "async_press",
    "async_set_hvac_mode",
    "async_set_preset_mode",
    "async_set_temperature",
    "async_set_value",
    "async_turn_on",
    "async_turn_off",
    "is_on",
    "native_current_temperature",
    "hvac_action",
    # ClimateEntity state HA reads off the instance (D7-s3-02: the member
    # census now counts properties, so these two must be named).
    "hvac_mode",
    "preset_mode",
    # Entity properties the platform reads as attributes.
    "native_value",
    "extra_state_attributes",
    "native_unit_of_measurement",
    "device_info",
    "entity_registry_enabled_default",
    # ConfigFlow / OptionsFlow: the flow engine dispatches on the step name.
    "async_get_options_flow",
}
HA_CONVENTION_METHOD_PREFIXES = ("async_step_",)

# Which external HA base family makes each convention method a root (D7-k1-1).
HA_COORDINATOR_METHODS = frozenset({"_async_update_data"})
HA_STORE_METHODS = frozenset({"_async_migrate_func"})
HA_FLOW_METHODS = frozenset({"async_get_options_flow"})
HA_FLOW_BASES = frozenset({"ConfigFlow", "OptionsFlow", "RepairsFlow"})
HA_ENTITY_CLASS_ATTRS = frozenset({
    "_enable_turn_on_off_backwards_compat",
    "_unrecorded_attributes",
})
HA_FLOW_CLASS_ATTRS = frozenset({"VERSION", "MINOR_VERSION"})
HA_RECORD_DECORATORS = frozenset({"dataclass", "define", "frozen", "attrs"})
HA_RECORD_BASES = frozenset({
    "NamedTuple", "TypedDict", "Enum", "IntEnum", "StrEnum", "Flag", "IntFlag", "Protocol",
})


def is_ha_convention_method(name: str) -> bool:
    """Whether HA reaches ``name`` on an instance by convention, not import."""
    return (
        name in HA_CONVENTION_METHODS
        or name.startswith(HA_CONVENTION_METHOD_PREFIXES)
    )


def _ha_family_bases(pkg: Package, key: tuple[str, str]) -> set[str]:
    """External base names across ``key``'s in-package family."""
    return set().union(*(pkg.external_bases(owner) for owner in pkg.family(key)))


def is_ha_method_root(pkg: Package, key: tuple[str, str], name: str) -> bool:
    """Whether ``(mod, cls, name)`` is an HA convention method on a matching HA family."""
    ext = _ha_family_bases(pkg, key)
    has_entity = any(b.endswith(HA_ENTITY_BASE_SUFFIX) for b in ext)
    if name in HA_COORDINATOR_METHODS:
        return "DataUpdateCoordinator" in ext
    if name in HA_STORE_METHODS:
        return "Store" in ext
    if name in HA_FLOW_METHODS or name.startswith(HA_CONVENTION_METHOD_PREFIXES):
        return bool(ext & HA_FLOW_BASES)
    if name in HA_CONVENTION_METHODS or name in HA_ENTITY_METHODS:
        return has_entity
    return False


def ha_loaded_modules(trees: list[tuple[Path, ast.Module]]) -> frozenset[str]:
    """Modules HA imports directly: entry modules plus ``__init__.PLATFORM_LIST``."""
    by_mod = {p.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", "."): t for p, t in trees}
    loaded = set(HA_BASE_LOADED_MODULES)
    init = by_mod.get("__init__")
    if init is None:
        return frozenset(loaded)
    const_platforms: set[str] = set()
    const_tree = by_mod.get("const")
    if const_tree is not None:
        for node in const_tree.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                tgts = node.targets if isinstance(node, ast.Assign) else [node.target]
                if any(isinstance(t, ast.Name) and t.id == "PLATFORMS" for t in tgts) and node.value:
                    const_platforms |= {
                        c.value.lower() for c in ast.walk(node.value)
                        if isinstance(c, ast.Constant) and isinstance(c.value, str)
                    }
    for node in init.body:
        if not isinstance(node, (ast.Assign, ast.AnnAssign)) or node.value is None:
            continue
        tgts = node.targets if isinstance(node, ast.Assign) else [node.target]
        if not any(isinstance(t, ast.Name) and t.id == "PLATFORM_LIST" for t in tgts):
            continue
        for sub in ast.walk(node.value):
            if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name) and sub.value.id == "Platform":
                loaded.add(sub.attr.lower())
            elif isinstance(sub, ast.Name) and sub.id == "PLATFORMS":
                loaded |= const_platforms
            elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                loaded.add(sub.value.lower())
    return frozenset(loaded)


# HA-read members of an ENTITY, keyed on (name, the class is one HA
# instantiates) -- not on the name alone (#1395's D7-s3-02 named ``available``
# among the HA-read properties; D7-s3-01's typed receivers took away the
# shared-name load that had kept them alive by luck, and ec263d82's tree read
# every one of them, and what they read, as dead).
#
# THE KEY, because a one-field key blinds. ``HA_CONVENTION_METHODS`` is keyed
# on the member name and silences every class's member of that name; an
# ``available`` the ast cannot attach to an entity -- ``OpenMeteoSolar``'s, a
# plain class's -- is not a convention, and an entry that covered it would hide
# that member's death for good. So this set is matched with the class: a
# member is a root here only when its class's family derives from an external
# base HA names ``*Entity`` (Entity, SensorEntity, BinarySensorEntity,
# ButtonEntity, ClimateEntity, SwitchEntity ...), which is also what carries
# the entity mixins in ``entity.py``, whose own bases are in-package. The
# suffix is HA's own naming convention rather than a list that goes stale on
# the next platform. ``entity_self_check`` pins both halves of the separation.
# ``async_added_to_hass``: the platform awaits it on every entity it adds
# (``helpers/entity_platform.py``), so an entity's override is a root too.
HA_ENTITY_METHODS = frozenset({"available", "native_target_temperature", "async_added_to_hass"})
HA_ENTITY_BASE_SUFFIX = "Entity"


def is_property_getter(node: ast.AST) -> bool:
    """Whether a class-body function is a ``@property`` (or a sibling accessor).

    No longer a boundary of the member census: a property is a member like any
    other (D7-s3-02). Kept as the predicate the round-9 D7 finder harnesses
    patch (``dev/audit/rounds/round9/D7/s3``), so they still run at both ends.
    """
    return any(
        (isinstance(d, ast.Name) and d.id == "property")
        or (isinstance(d, ast.Attribute) and d.attr in ("setter", "getter", "deleter"))
        for d in getattr(node, "decorator_list", [])
    )


# Symbols no static scan can see, because the name is assembled at runtime.
# An EXPLICIT, RE-CHECKED allowlist -- not a widening of what "referenced"
# means (``dynamic_reference_audit`` says why that trade is refused).
#
# ``thermal_model.py`` reads config keys off a table of bare suffix strings
# and resolves each with ``getattr(const, f"CONF_{conf}")``, so the ``CONF_``
# prefix never appears as a token and no census over names can find these
# four. #338 -- "Ten dead symbols go, four dynamic-lookup constants stay
# proven alive" -- proved them alive with a runtime sentinel and deliberately
# kept them, and the gate went on reporting them dead: a merged PR's evidence
# and the standing gate disagreeing, with nothing reconciling them (#364).
# This table is that reconciliation, and every run re-checks the proof.
#
#   (module, symbol) -> (proof module, the bare string, the getattr prefix, why)
DYNAMIC_REFERENCES: dict[tuple[str, str], tuple[str, str, str, str]] = {
    ("const.py", "CONF_BUFFER_TANK_LOSS"): (
        "thermal_model.py", "BUFFER_TANK_LOSS", "CONF_",
        "#338: _tabled_values row buffer_tank_heat_loss, sentinel-proven alive",
    ),
    ("const.py", "CONF_SOLAR_UPPER_FRACTION"): (
        "thermal_model.py", "SOLAR_UPPER_FRACTION", "CONF_",
        "#338: _tabled_values row solar_upper_fraction, sentinel-proven alive",
    ),
    ("const.py", "CONF_HOUSE_HEAT_LOSS_SCALE"): (
        "thermal_model.py", "HOUSE_HEAT_LOSS_SCALE", "CONF_",
        "#338: _tabled_values row house_heat_loss_scale, sentinel-proven alive",
    ),
    ("const.py", "CONF_LOWER_FLOOR_LOSS_RATIO"): (
        "thermal_model.py", "LOWER_FLOOR_LOSS_RATIO", "CONF_",
        "#338: _tabled_values row lower_floor_loss_ratio, sentinel-proven alive",
    ),
}

# Every metric is a count that only moves down. There used to be two more
# categories here -- FRACTION_METRICS, compared inside a +-0.005 band, and
# NEVER_RERECORDED, carried forward untouched by --record -- with one member
# between them, cross_seam_fraction. Both retired on 2026-09-10 with that
# metric: a ratio of cross-seam call edges to all call edges falls when a
# class tangles and RISES when a cohesive part leaves it (the legionella guard
# removes 17 edges of which 6 cross a seam), so it refused the one move it was
# built to price. The ratio's own numerator was budgeted as cross_seam_edges
# until #1738 folded it into seam_cut_total, which ratchets like every other
# row and falls on that move. The seam table still prints the ratio as
# evidence; nothing budgets it.


# ---------------------------------------------------------------------------
# small AST helpers


def module_trees() -> list[tuple[Path, ast.Module]]:
    """Every integration module, parsed, in a stable order."""
    out = []
    for path in sorted(PACKAGE_DIR.rglob("*.py")):
        out.append((path, ast.parse(path.read_text(), filename=str(path))))
    return out


def span_loc(node: ast.AST) -> int:
    """Source span in lines (the def/class line through the last line)."""
    return node.end_lineno - node.lineno + 1  # type: ignore[attr-defined]


def all_functions(tree: ast.AST) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    return [
        n
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def nested_spans(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[tuple[int, int]]:
    """(start, end) of every def/class nested directly or deeply in fn.

    Decorator lines belong to the nested definition, not the parent, so the
    span starts at the earliest decorator.
    """
    spans = []
    for child in ast.walk(fn):
        if child is fn:
            continue
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            starts = [d.lineno for d in getattr(child, "decorator_list", [])]
            spans.append((min(starts + [child.lineno]), child.end_lineno))
    return spans


def module_references(tree: ast.Module) -> set[str]:
    """Every name this module references, for the dead-METHOD screen.

    Every name anyone reads, plus every name any import binds: an import is a
    reference even when the name is then used only as an attribute of the
    module. Attribute names count too -- coarse, but this is a screen for
    accidental deadness, not a linker. A load of name N from inside the body of
    a top-level function also called N is recursion, not a reference from
    elsewhere, so it does not count.

    **Both halves of an aliased import count** (#364). ``import x as y`` binds
    ``y``, but it also *names* ``x``, and ``x`` is the definition that would go
    if this screen were believed. Recording only ``asname`` made every aliased
    import in the tree invisible to the census -- the hole #281's panel had
    already corrected in the D7 audit harness, about this same symbol, without
    anyone checking the production gate for it. ``grid_fee.max_abs_component``
    is imported at ``coordinator.py:353`` as ``grid_fee_max_abs_component`` and
    called on every planning cycle of a grid-fee install; the gate called it
    dead.

    A symbol reached only through a runtime lookup is NOT handled here -- see
    ``DYNAMIC_REFERENCES``. Widening what "referenced" means for every symbol
    in the tree, so that four constants come out right, is the trade this
    function deliberately does not make.
    """
    own_fn_ranges: dict[str, tuple[int, int]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            own_fn_ranges[node.name] = (node.lineno, node.end_lineno)

    referenced: set[str] = set()

    def note_reference(name: str, lineno: int) -> None:
        span = own_fn_ranges.get(name)
        if span and span[0] <= lineno <= span[1]:
            return  # the symbol's own body: recursion, not a reference
        referenced.add(name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            note_reference(node.id, node.lineno)
        elif isinstance(node, ast.Attribute):
            note_reference(node.attr, node.lineno)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                note_reference(alias.name.split(".")[-1], node.lineno)
                if alias.asname:
                    note_reference(alias.asname, node.lineno)

    return referenced


def type_checking_guards(tree: ast.Module) -> frozenset[str]:
    """The tests in ``tree`` that are ``typing.TYPE_CHECKING``, as source text (D7-s1-01).

    An alias of the flag or of ``typing`` is the flag. A name the module also
    binds another way is not: ``TYPE_CHECKING = True`` makes the block under
    it code that runs, and another module's flag of that name is its own.
    """
    flags: set[str] = set()
    other: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                bound = alias.asname or alias.name
                if isinstance(node, ast.Import) and alias.name in TYPING_MODULES:
                    flags.add(f"{bound}.TYPE_CHECKING")
                elif isinstance(node, ast.ImportFrom) and node.level == 0 \
                        and node.module in TYPING_MODULES and alias.name == "TYPE_CHECKING":
                    flags.add(bound)
                else:
                    other.add(bound)
        elif isinstance(node, (ast.Name, ast.Attribute)) and isinstance(node.ctx, ast.Store):
            other.add(ast.unparse(node))
    return frozenset(flags - other)


def runtime_children(node: ast.AST, guards: frozenset[str]) -> list[ast.AST]:
    """``node``'s child nodes, less the branch a type-checking guard keeps from running."""
    if isinstance(node, ast.If):
        test, runs_else = node.test, True
        while isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            test, runs_else = test.operand, not runs_else
        if ast.unparse(test) in guards:
            return list(node.orelse if runs_else else node.body)
    return list(ast.iter_child_nodes(node))


def runtime_nodes(tree: ast.Module) -> list[ast.AST]:
    """``ast.walk`` over ``tree`` without what only a type checker reads."""
    guards = type_checking_guards(tree)
    out: list[ast.AST] = [tree]
    for node in out:
        out.extend(runtime_children(node, guards))
    return out


def _is_main_guard_if(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "__name__"
    )


def _iter_target_names(target: ast.AST):
    """Every ``ast.Name.id`` bound by a plain, tuple, list or starred target."""
    if isinstance(target, ast.Name):
        yield target.id
    elif isinstance(target, (ast.Tuple, ast.List)):
        for elt in target.elts:
            yield from _iter_target_names(elt)
    elif isinstance(target, ast.Starred):
        yield from _iter_target_names(target.value)


def _iter_module_walrus(node: ast.AST):
    """Every ``ast.NamedExpr`` target at module scope (not inside nested defs/classes)."""
    stack = [node]
    while stack:
        cur = stack.pop()
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        if isinstance(cur, ast.NamedExpr) and isinstance(cur.target, ast.Name):
            yield cur.target.id, cur.lineno
        stack.extend(ast.iter_child_nodes(cur))


def _top_level_bindings(tree: ast.Module) -> list[tuple[str, int, ast.AST]]:
    """``(name, lineno, node)`` for every module-scope binding outside ``TYPE_CHECKING`` (D7-k1-11)."""
    out: list[tuple[str, int, ast.AST]] = []
    guards = type_checking_guards(tree)

    def walk_body(stmts: list[ast.stmt]) -> None:
        for node in stmts:
            if isinstance(node, ast.If) \
                    and len(runs := runtime_children(node, guards)) < len(list(ast.iter_child_nodes(node))):
                walk_body(runs)
                continue
            if isinstance(node, (ast.If, ast.Try, ast.With, ast.AsyncWith)) and not _is_main_guard_if(node):
                if isinstance(node, (ast.With, ast.AsyncWith)):
                    for item in node.items:
                        if item.optional_vars is not None:
                            for name in _iter_target_names(item.optional_vars):
                                out.append((name, node.lineno, node))
                    walk_body(node.body)
                    continue
                if isinstance(node, ast.If):
                    for name, line in _iter_module_walrus(node.test):
                        out.append((name, line, node))
                walk_body(node.body)
                walk_body(getattr(node, "orelse", []))
                for handler in getattr(node, "handlers", []):
                    walk_body(handler.body)
                walk_body(getattr(node, "finalbody", []))
                continue
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.append((node.name, node.lineno, node))
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    for name in _iter_target_names(target):
                        out.append((name, node.lineno, node))
                for name, line in _iter_module_walrus(node.value):
                    out.append((name, line, node))
            elif isinstance(node, ast.AnnAssign):
                for name in _iter_target_names(node.target):
                    out.append((name, node.lineno, node))
                if node.value is not None:
                    for name, line in _iter_module_walrus(node.value):
                        out.append((name, line, node))
            else:
                for name, line in _iter_module_walrus(node):
                    out.append((name, line, node))

    walk_body(tree.body)
    return out


def top_level_names(tree: ast.Module) -> set[str]:
    """The names a module's own top-level statements bind."""
    return {name for name, _line, _node in _top_level_bindings(tree)}


def _is_package_dotted(name: str) -> bool:
    return name == PACKAGE_DOTTED or name.startswith(PACKAGE_DOTTED + ".")


def _normalized_import_from(node: ast.ImportFrom, mod: str) -> str | None:
    """Relative package module path (``""`` for package root), or ``None`` if external."""
    if node.level > 0:
        package = mod.split(".")[:-1]
        base = package[:len(package) - node.level + 1]
        return ".".join(base + ([node.module] if node.module else []))
    if node.module and _is_package_dotted(node.module):
        return node.module[len(PACKAGE_DOTTED) + 1:]
    return None


def _importlib_aliases(tree: ast.Module) -> tuple[set[str], set[str]]:
    """``(importlib_module_aliases, import_module_fn_aliases)`` in ``tree``."""
    mod_aliases: set[str] = set()
    fn_aliases: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "importlib":
                    mod_aliases.add(alias.asname or "importlib")
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "importlib":
            for alias in node.names:
                if alias.name == "import_module":
                    fn_aliases.add(alias.asname or "import_module")
    return mod_aliases, fn_aliases


def _resolve_import_module_arg(arg: str, mod: str) -> str | None:
    """Target package module name for a literal ``import_module`` string, or ``None``."""
    if arg.startswith("."):
        dots = len(arg) - len(arg.lstrip("."))
        tail = arg[dots:]
        package = mod.split(".")[:-1]
        base = package[:max(0, len(package) - dots + 1)]
        return ".".join(base + ([tail] if tail else [])) or "__init__"
    if _is_package_dotted(arg):
        return arg[len(PACKAGE_DOTTED) + 1:] or "__init__"
    return None


def _static_text(e: ast.AST, mod: str) -> str | None:
    """The text ``e`` spells out of literals and ``__package__``, or ``None``."""
    if isinstance(e, ast.Constant):
        return e.value if isinstance(e.value, str) else None
    if isinstance(e, ast.Name) and e.id == "__package__":
        return ".".join([PACKAGE_DOTTED, *mod.split(".")[:-1]])
    if isinstance(e, ast.FormattedValue):
        return _static_text(e.value, mod) if e.conversion == -1 and e.format_spec is None else None
    parts = e.values if isinstance(e, ast.JoinedStr) else \
        [e.left, e.right] if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add) else []
    texts = [_static_text(p, mod) for p in parts]
    return "".join(texts) if texts and None not in texts else None


def _import_edge_modules(node: ast.AST, mod: str, mods: set[str] | dict,
                         il_mods: set[str], il_fns: set[str]) -> set[str]:
    """Package module targets referenced by an import or ``import_module``/``__import__``/``_lazy`` call.

    A dynamic import counts where its call spells the module's name out
    (``_static_text``); a name computed any other way has no edge.
    """
    edges: set[str] = set()
    if isinstance(node, ast.ImportFrom):
        src = _normalized_import_from(node, mod)
        if src is None:
            return edges
        if node.module:
            if src in mods:
                edges.add(src)
            elif not src:
                for alias in node.names:
                    target = alias.name
                    edges.add(target if target in mods else "__init__")
            elif f"{src}.__init__" in mods:
                for alias in node.names:
                    target = f"{src}.{alias.name}"
                    edges.add(target if target in mods else f"{src}.__init__")
            elif "." in src and src.rsplit(".", 1)[0] in mods:
                edges.add(src.rsplit(".", 1)[0])
            else:
                edges.add(src)
        else:
            fallback = f"{src}.__init__" if src and f"{src}.__init__" in mods else (src or "__init__")
            for alias in node.names:
                target = f"{src}.{alias.name}" if src else alias.name
                edges.add(target if target in mods else fallback)
    elif isinstance(node, ast.Import):
        for alias in node.names:
            if _is_package_dotted(alias.name):
                sub = alias.name[len(PACKAGE_DOTTED) + 1:] or "__init__"
                edges.add(sub if sub in mods else sub.rsplit(".", 1)[0])
    elif isinstance(node, ast.Call):
        f = node.func
        is_imp_call = (
            (isinstance(f, ast.Attribute) and f.attr == "import_module"
             and isinstance(f.value, ast.Name) and f.value.id in il_mods)
            or (isinstance(f, ast.Name) and (f.id in il_fns or f.id == "__import__"))
        )
        named = node.args[0] if node.args else \
            next((k.value for k in node.keywords if k.arg == "name"), None)
        text = _static_text(named, mod) if is_imp_call and named is not None else None
        if text is not None:
            target = _resolve_import_module_arg(text, mod)
            if target is not None:
                edges.add(target if target in mods else target.rsplit(".", 1)[0])
        elif isinstance(f, ast.Name) and f.id in ("_lazy", "_async_lazy"):
            idx = 0 if f.id == "_lazy" else 1
            if len(node.args) > idx and isinstance(node.args[idx], ast.Constant) \
                    and isinstance(node.args[idx].value, str):
                name = node.args[idx].value
                edges.add(name if name in mods else name.rsplit(".", 1)[0])
    return edges


def _is_builtin_literal(node: ast.AST) -> bool:
    """Whether ``node`` evaluates directly to a Python builtin literal or container."""
    return isinstance(node, (
        ast.Constant, ast.JoinedStr, ast.FormattedValue,
        ast.List, ast.Tuple, ast.Set, ast.Dict,
        ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp,
    ))


BUILTIN_TYPE_NAMES = frozenset({
    "str", "bytes", "bytearray", "dict", "list", "set", "frozenset",
    "tuple", "int", "float", "bool",
})


def _is_builtin_type_ann(node: ast.AST | None) -> bool:
    """Whether an annotation unambiguously names a builtin container/scalar type."""
    if node is None:
        return False
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        try:
            return _is_builtin_type_ann(ast.parse(node.value, mode="eval").body)
        except SyntaxError:
            return False
    if isinstance(node, ast.Name):
        return node.id in BUILTIN_TYPE_NAMES
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
        return node.value.id in BUILTIN_TYPE_NAMES
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left = _is_builtin_type_ann(node.left)
        right = _is_builtin_type_ann(node.right)
        left_none = isinstance(node.left, ast.Constant) and node.left.value is None
        right_none = isinstance(node.right, ast.Constant) and node.right.value is None
        return (left and (right or right_none)) or (right and left_none)
    return False


def _external_import_names(tree: ast.Module) -> set[str]:
    """Top-level names bound by non-package imports."""
    ext: set[str] = set()
    guards = type_checking_guards(tree)
    for node in tree.body:
        stmts = runtime_children(node, guards) if isinstance(node, ast.If) else [node]
        for st in stmts:
            if isinstance(st, ast.Import):
                for a in st.names:
                    if not _is_package_dotted(a.name):
                        ext.add((a.asname or a.name).split(".")[0])
            elif isinstance(st, ast.ImportFrom) and st.level == 0:
                if not (st.module and _is_package_dotted(st.module)):
                    for a in st.names:
                        if a.name != "*":
                            ext.add(a.asname or a.name)
    return ext


def _scope_bindings(fn: ast.AST) -> tuple[set[str], set[str], set[str]]:
    """``(locals, globals, builtin_typed_locals)`` declared directly inside function/lambda ``fn``."""
    bound: set[str] = set()
    globs: set[str] = set()
    builtin_typed: set[str] = set()
    other_typed: set[str] = set()
    if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        a = fn.args
        for p in (*a.posonlyargs, *a.args, *a.kwonlyargs):
            bound.add(p.arg)
            if isinstance(fn, ast.Lambda) or not _is_builtin_type_ann(p.annotation):
                other_typed.add(p.arg)
            else:
                builtin_typed.add(p.arg)
        for p in (a.vararg, a.kwarg):
            if p is not None:
                bound.add(p.arg)
                other_typed.add(p.arg)

    def scan(ch: ast.AST) -> None:
        if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
            bound.add(ch.name)
            other_typed.add(ch.name)
            return
        if isinstance(ch, ast.ClassDef):
            bound.add(ch.name)
            other_typed.add(ch.name)
            return
        if isinstance(ch, ast.Lambda):
            return
        if isinstance(ch, ast.Global):
            globs.update(ch.names)
            return
        if isinstance(ch, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            # Walrus inside a comprehension binds in this enclosing scope.
            for sub in ast.walk(ch):
                if isinstance(sub, ast.NamedExpr) and isinstance(sub.target, ast.Name):
                    bound.add(sub.target.id)
                    other_typed.add(sub.target.id)
            return
        if isinstance(ch, ast.Assign):
            for t in ch.targets:
                for name in _iter_target_names(t):
                    bound.add(name)
                    other_typed.add(name)
        elif isinstance(ch, ast.AnnAssign):
            for name in _iter_target_names(ch.target):
                bound.add(name)
                if _is_builtin_type_ann(ch.annotation):
                    builtin_typed.add(name)
                else:
                    other_typed.add(name)
        elif isinstance(ch, ast.AugAssign):
            for name in _iter_target_names(ch.target):
                bound.add(name)
                other_typed.add(name)
        elif isinstance(ch, (ast.For, ast.AsyncFor)):
            for name in _iter_target_names(ch.target):
                bound.add(name)
                other_typed.add(name)
        elif isinstance(ch, ast.withitem) and ch.optional_vars is not None:
            for name in _iter_target_names(ch.optional_vars):
                bound.add(name)
                other_typed.add(name)
        elif isinstance(ch, ast.ExceptHandler) and ch.name:
            bound.add(ch.name)
            other_typed.add(ch.name)
        elif isinstance(ch, ast.NamedExpr) and isinstance(ch.target, ast.Name):
            bound.add(ch.target.id)
            other_typed.add(ch.target.id)
        elif isinstance(ch, (ast.Import, ast.ImportFrom)):
            for alias in ch.names:
                if alias.name != "*":
                    name = (alias.asname or alias.name).split(".")[0]
                    bound.add(name)
                    other_typed.add(name)
        elif isinstance(ch, (ast.MatchAs, ast.MatchStar)) and ch.name:
            bound.add(ch.name)
            other_typed.add(ch.name)
        elif isinstance(ch, ast.MatchMapping) and ch.rest:
            bound.add(ch.rest)
            other_typed.add(ch.rest)
        for sub in ast.iter_child_nodes(ch):
            scan(sub)

    if isinstance(fn, ast.Lambda):
        scan(fn.body)
    else:
        for stmt in fn.body:
            scan(stmt)
    return bound - globs, globs, builtin_typed - other_typed - globs


def _module_scope_loads(tree: ast.Module) -> tuple[set[str], list[tuple[ast.Attribute, frozenset[str], frozenset[str]]]]:
    """Scope-aware module-binding ``Name`` loads and ``Attribute`` loads in ``tree`` (D7-k1-2, D7-k1-7)."""
    name_loads: set[str] = set()
    attr_loads: list[tuple[ast.Attribute, frozenset[str], frozenset[str]]] = []

    def visit(node: ast.AST, inner: frozenset[str], builtin_locals: frozenset[str]) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for deco in node.decorator_list:
                visit(deco, inner, builtin_locals)
            for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                visit(d, inner, builtin_locals)
            for p in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs,
                      node.args.vararg, node.args.kwarg):
                if p is not None and p.annotation is not None:
                    visit(p.annotation, inner, builtin_locals)
            if node.returns is not None:
                visit(node.returns, inner, builtin_locals)
            locals_, globs, btyped = _scope_bindings(node)
            next_inner = (inner - globs) | locals_
            next_btyped = (builtin_locals - locals_ - globs) | btyped
            for stmt in node.body:
                visit(stmt, next_inner, next_btyped)
            return
        if isinstance(node, ast.Lambda):
            for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                visit(d, inner, builtin_locals)
            locals_, globs, btyped = _scope_bindings(node)
            visit(node.body, (inner - globs) | locals_, (builtin_locals - locals_ - globs) | btyped)
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            comp_inner = set(inner)
            comp_btyped = set(builtin_locals)
            for i, gen in enumerate(node.generators):
                visit(gen.iter, frozenset(comp_inner), frozenset(comp_btyped))
                tgts = set(_iter_target_names(gen.target))
                comp_inner |= tgts
                comp_btyped -= tgts
                for cond in gen.ifs:
                    visit(cond, frozenset(comp_inner), frozenset(comp_btyped))
            for field_name in ("elt", "key", "value"):
                val = getattr(node, field_name, None)
                if val is not None:
                    visit(val, frozenset(comp_inner), frozenset(comp_btyped))
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id not in inner:
                name_loads.add(node.id)
            return
        if isinstance(node, ast.Attribute):
            attr_loads.append((node, inner, builtin_locals))
            visit(node.value, inner, builtin_locals)
            return
        for ch in ast.iter_child_nodes(node):
            visit(ch, inner, builtin_locals)

    visit(tree, frozenset(), frozenset())
    return name_loads, attr_loads


def _explicit_string_refs(tree: ast.Module) -> set[str]:
    """String-named references in the exact roles ``unloaded_package_imports`` allows (D7-k1-3):
    ``__all__`` elements, ``getattr``/``hasattr``/``setattr``/``delattr`` name args,
    patch-target dotted strings, and PEP 484/563 forward-ref annotation strings."""
    refs: set[str] = set()

    def add_ann_string(node: ast.AST | None) -> None:
        if node is None:
            return
        for sub in ast.walk(node):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                try:
                    parsed = ast.parse(sub.value, mode="eval").body
                except SyntaxError:
                    continue
                refs.update(n.id for n in ast.walk(parsed) if isinstance(n, ast.Name))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            tgts = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == "__all__" for t in tgts) and node.value:
                refs.update(
                    c.value for c in ast.walk(node.value)
                    if isinstance(c, ast.Constant) and isinstance(c.value, str)
                )
            if isinstance(node, ast.AnnAssign):
                add_ann_string(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            add_ann_string(node.returns)
            for p in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs,
                      node.args.vararg, node.args.kwarg):
                if p is not None:
                    add_ann_string(p.annotation)
        elif isinstance(node, ast.ClassDef):
            for base in node.bases:
                add_ann_string(base)
        elif isinstance(node, ast.Call):
            fn_name = (
                node.func.id if isinstance(node.func, ast.Name)
                else node.func.attr if isinstance(node.func, ast.Attribute)
                else ""
            )
            if fn_name in ("getattr", "hasattr", "setattr", "delattr") and len(node.args) >= 2:
                if isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                    refs.add(node.args[1].value)
            elif fn_name == "patch" and node.args and isinstance(node.args[0], ast.Constant) \
                    and isinstance(node.args[0].value, str):
                parts = node.args[0].value.split(".")
                if parts and all(p.isidentifier() for p in parts):
                    refs.add(parts[-1])
            elif fn_name == "object" and isinstance(node.func, ast.Attribute) \
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "patch" \
                    and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) \
                    and isinstance(node.args[1].value, str):
                refs.add(node.args[1].value)
            elif fn_name in ("append", "extend") and isinstance(node.func, ast.Attribute) \
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "__all__":
                refs.update(
                    c.value for a in node.args for c in ast.walk(a)
                    if isinstance(c, ast.Constant) and isinstance(c.value, str)
                )
    return refs


def bound_references(trees: list[tuple[Path, ast.Module]]) -> set[tuple[str, str]]:
    """``(rel, name)`` of every top-level symbol a load resolves to (#1538, D7-k1-2, D7-k1-7).

    The dead-symbol screen used to ask whether a symbol's NAME was read
    anywhere (``module_references``), so ``grid_fee.is_valid_spec`` was live
    because config_flow reads ``dhw_schedule``'s function of that name, and ten
    module ``_LOGGER``s were live because other modules read theirs. A load now
    resolves the way Python resolves it:

    1. ``N`` in the defining module, outside ``N``'s own body (recursion) and
       not shadowed by an enclosing parameter, local or comprehension target;
    2. ``A`` wherever ``from .m import N as A`` (or the absolute package form)
       bound it, through re-exports, and ``N`` wherever ``from .m import *``
       did (#1738);
    3. ``m.N`` where ``m`` is bound to the defining module;
    4. ``x.N`` where ``x`` is neither a package module binding, an external
       import binding, a builtin literal/container, nor ``self``/``cls``
       reaches every top-level ``N``.
    """
    mods = {p.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", "."): (p, t)
            for p, t in trees}
    tops = {(m, n) for m, (_p, t) in mods.items() for n in top_level_names(t)}
    sym_bind, mod_bind = import_bindings(
        {m: (str(p), t) for m, (p, t) in mods.items()})

    def resolve(mod: str, name: str) -> tuple[str, str]:
        seen = set()
        while (mod, name) not in tops and (mod, name) in sym_bind and (mod, name) not in seen:
            seen.add((mod, name))
            mod, name = sym_bind[(mod, name)]
        return mod, name

    found: set[tuple[str, str]] = set()
    untyped: set[str] = set()
    for mod, (_p, tree) in mods.items():
        ext_imports = _external_import_names(tree)
        own = {n.name: (n.lineno, n.end_lineno) for n in tree.body
               if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

        def walk(node: ast.AST, inner: frozenset[str], btyped: frozenset[str],
                 imported: dict[str, tuple[tuple[str, str], ...]]) -> None:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for deco in node.decorator_list:
                    walk(deco, inner, btyped, imported)
                for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                    walk(d, inner, btyped, imported)
                for p in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs,
                          node.args.vararg, node.args.kwarg):
                    if p is not None and p.annotation is not None:
                        walk(p.annotation, inner, btyped, imported)
                if node.returns is not None:
                    walk(node.returns, inner, btyped, imported)
                locals_, globs, bt = _scope_bindings(node)
                ni = (inner - globs) | locals_
                nb = (btyped - locals_ - globs) | bt
                own_imports = {**{k: v for k, v in imported.items() if k not in locals_ and k not in globs},
                               **{name: symbols for name, found in scope_imports(node, mod, mods).items()
                                  if (symbols := tuple(f for f in found if f[1] is not None))}}
                for stmt in node.body:
                    walk(stmt, ni, nb, own_imports)
                return
            if isinstance(node, ast.Lambda):
                for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                    walk(d, inner, btyped, imported)
                locals_, globs, bt = _scope_bindings(node)
                walk(node.body, (inner - globs) | locals_, (btyped - locals_ - globs) | bt,
                     {k: v for k, v in imported.items() if k not in locals_})
                return
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                ci, cb = set(inner), set(btyped)
                for gen in node.generators:
                    walk(gen.iter, frozenset(ci), frozenset(cb), imported)
                    tgts = set(_iter_target_names(gen.target))
                    ci |= tgts
                    cb -= tgts
                    imported = {k: v for k, v in imported.items() if k not in tgts}
                    for cond in gen.ifs:
                        walk(cond, frozenset(ci), frozenset(cb), imported)
                for fn_ in ("elt", "key", "value"):
                    val = getattr(node, fn_, None)
                    if val is not None:
                        walk(val, frozenset(ci), frozenset(cb), imported)
                return
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                if node.id in imported:
                    found.update(resolve(*src) for src in imported[node.id])
                elif node.id not in inner:
                    span = own.get(node.id)
                    if not (span and span[0] <= node.lineno <= span[1]):
                        found.add(resolve(mod, node.id))
                return
            if isinstance(node, ast.Attribute):
                base_name = node.value.id if isinstance(node.value, ast.Name) else None
                if base_name is not None and base_name not in inner and (mod, base_name) in mod_bind:
                    found.add(resolve(mod_bind[(mod, base_name)], node.attr))
                elif (
                    base_name not in ("self", "cls")
                    and not _is_builtin_literal(node.value)
                    and not (base_name is not None and base_name not in inner and base_name in ext_imports)
                    and not (base_name is not None and base_name in btyped)
                ):
                    untyped.add(node.attr)
                walk(node.value, inner, btyped, imported)
                return
            for ch in ast.iter_child_nodes(node):
                walk(ch, inner, btyped, imported)

        walk(tree, frozenset(), frozenset(), {})
    found |= {key for key in tops if key[1] in untyped}
    return {(str(mods[m][0].relative_to(REPO_ROOT)), n) for m, n in found if m in mods}


def _local_import_loads(fn: ast.AST, bound: str) -> bool:
    """Whether ``bound`` is loaded inside ``fn`` (not shadowed by a deeper scope)."""
    def visit(node: ast.AST, inner: frozenset[str]) -> bool:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(visit(d, inner) for d in node.decorator_list):
                return True
            if any(visit(d, inner) for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None))):
                return True
            for p in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs,
                      node.args.vararg, node.args.kwarg):
                if p is not None and p.annotation is not None and visit(p.annotation, inner):
                    return True
            if node.returns is not None and visit(node.returns, inner):
                return True
            locals_, globs, _bt = _scope_bindings(node)
            ni = (inner - globs) | locals_
            return any(visit(st, ni) for st in node.body)
        if isinstance(node, ast.Lambda):
            if any(visit(d, inner) for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None))):
                return True
            locals_, globs, _bt = _scope_bindings(node)
            return visit(node.body, (inner - globs) | locals_)
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            ci = set(inner)
            for gen in node.generators:
                if visit(gen.iter, frozenset(ci)):
                    return True
                ci |= set(_iter_target_names(gen.target))
                if any(visit(c, frozenset(ci)) for c in gen.ifs):
                    return True
            return any(
                visit(getattr(node, k), frozenset(ci))
                for k in ("elt", "key", "value") if getattr(node, k, None) is not None
            )
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            return node.id == bound and node.id not in inner
        return any(visit(ch, inner) for ch in ast.iter_child_nodes(node))

    if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return any(visit(st, frozenset()) for st in fn.body)
    return visit(fn, frozenset())


def unloaded_package_imports(trees: list[tuple[Path, ast.Module]]) -> list[tuple[str, int, str]]:
    """``(rel, line, bound name)`` per import nothing reads (R11 D7-s1-03), the package's own modules or any other
    (D7-s3-76); only ``import <this package>...`` is left out.

    A binding ``from <module> import N [as A]`` or ``import N [as A]`` is unused
    when three things hold. The importing scope never loads
    ``A`` (a parameter/local/comprehension target named ``A`` is not a load,
    D7-k1-2; a function-local import is checked inside its own function). No
    module imports ``A`` from it (a re-export, read off ``import_bindings``'
    own symbol bindings). No string in an explicit reference role names ``A``
    (``__all__``, a ``getattr``/``hasattr``/``setattr``/``delattr`` name arg, a
    patch target, or a string annotation, D7-k1-3). A star import binds no one
    name, so it is never a row.
    """
    mods = {p.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", "."): (p, t)
            for p, t in trees}
    sym_bind, _mod_bind = import_bindings({m: (str(p), t) for m, (p, t) in mods.items()})
    reexported = set(sym_bind.values())
    out = []
    for mod, (path, tree) in mods.items():
        mod_loads, _attrs = _module_scope_loads(tree)
        explicit = _explicit_string_refs(tree)

        def check_imports(node: ast.AST, enc_fn: ast.AST | None) -> None:
            if isinstance(node, ast.ImportFrom) and node.module != "__future__" or \
                    isinstance(node, ast.Import) and not any(_is_package_dotted(a.name) for a in node.names):
                for alias in node.names:
                    bound = (alias.asname or alias.name).split(".")[0]
                    if alias.name == "*" or bound in explicit or (mod, bound) in reexported:
                        continue
                    loaded = bound in mod_loads if enc_fn is None else _local_import_loads(enc_fn, bound)
                    if not loaded:
                        out.append((str(path.relative_to(REPO_ROOT)), node.lineno, bound))
                return
            next_fn = node if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else enc_fn
            for ch in ast.iter_child_nodes(node):
                check_imports(ch, next_fn)

        check_imports(tree, None)
    return sorted(out)


def is_dead_symbol(key: tuple[str, str], bound: set[tuple[str, str]],
                   exempt: set[tuple[str, str]],
                   *, ha_loaded: frozenset[str] | None = None) -> bool:
    """No load resolves to ``(rel, name)``, and no HA-module convention or proof exempts it."""
    allowed = HA_BASE_LOADED_MODULES if ha_loaded is None else ha_loaded
    mod = Path(key[0]).stem
    conv = key[1] in HA_CONVENTION_NAMES and mod in allowed
    return not conv and key not in bound and key not in exempt


def dynamic_reference_audit(
    trees: list[tuple[Path, ast.Module]],
    top_level_defs: dict[tuple[str, str], int],
    referenced: set[tuple[str, str]],
    entries: dict[tuple[str, str], tuple[str, str, str, str]] | None = None,
) -> tuple[set[tuple[str, str]], list[str]]:
    """Check every ``DYNAMIC_REFERENCES`` entry, and say which still hold.

    Returns ``(exempt, problems)``: the ``(rel, name)`` keys whose proof holds
    and which the dead-symbol screen should therefore skip, and one message per
    entry whose proof does not hold. A non-empty ``problems`` fails the run --
    an allowlist nobody re-checks is how a genuinely dead symbol gets kept
    alive in silence, which would be strictly worse than the false positives
    this list exists to remove.

    Four things are checked per entry, and each one is a way for the list to
    rot:

    1. the symbol still exists at top level in the module named;
    2. it is still statically unreferenced -- an entry that is no longer doing
       any work must go, so the list never grows a member it does not need;
    3. the bare string that names it is still a string literal in the module
       named as the proof site;
    4. that same module still assembles the name, ``getattr(x, f"PREFIX{..}")``
       with this entry's prefix.

    3 and 4 are the pair #338 proved with a runtime sentinel. They are checked
    at four hand-written ``(symbol, proof site, literal, prefix)`` addresses
    and nowhere else: this does not make a bare string count as a reference
    anywhere in the tree. That census is the tempting generalisation and it is
    the wrong one -- it would redefine "referenced" for every top-level symbol
    in the tree and buy its generality with false NEGATIVES: a genuinely dead
    symbol kept alive because its name turns up in some unrelated string. This
    metric exists to catch deadness; under-reporting is the failure it must
    not have, and over-reporting is only annoying. (``tvofi-claude-09``, #364.)

    A FIFTH dynamic constant needs no help from this function to be caught: it
    is not in the list, so it is reported dead and the ratchet fails at the
    count. The list can only ever absorb an entry a human writes down.
    """
    by_module = {p.relative_to(PACKAGE_DIR).as_posix(): t for p, t in trees}
    problems: list[str] = []
    exempt: set[tuple[str, str]] = set()

    for (module, name), (proof_module, literal, prefix, why) in sorted(
        (DYNAMIC_REFERENCES if entries is None else entries).items()
    ):
        rel = str((PACKAGE_DIR / module).relative_to(REPO_ROOT))
        where = f"DYNAMIC_REFERENCES[{module}:{name}]"
        if (rel, name) not in top_level_defs:
            problems.append(
                f"{where}: {name} is no longer a top-level symbol in {module};"
                " delete the entry")
            continue
        if (rel, name) in referenced:
            problems.append(
                f"{where}: {name} is statically referenced now, so the entry"
                " does nothing; delete it")
            continue
        proof_tree = by_module.get(proof_module)
        if proof_tree is None:
            problems.append(
                f"{where}: the proof module {proof_module} is gone; re-prove"
                f" {name} or delete it ({why})")
            continue
        has_literal = any(
            isinstance(n, ast.Constant) and n.value == literal
            for n in ast.walk(proof_tree)
        )
        has_lookup = any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id == "getattr"
            and len(n.args) >= 2
            and isinstance(n.args[1], ast.JoinedStr)
            and n.args[1].values
            and isinstance(n.args[1].values[0], ast.Constant)
            and n.args[1].values[0].value == prefix
            for n in ast.walk(proof_tree)
        )
        if not has_literal:
            problems.append(
                f"{where}: {proof_module} no longer contains the literal"
                f" {literal!r}, so nothing reaches {name}; it is dead now"
                f" ({why})")
            continue
        if not has_lookup:
            problems.append(
                f"{where}: {proof_module} no longer assembles names with"
                f" getattr(x, f\"{prefix}{{..}}\"), so nothing reaches {name};"
                f" it is dead now ({why})")
            continue
        exempt.add((rel, name))

    return exempt, problems


def cyclomatic_complexity(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """1 + decision points, nested defs included (they are part of the span)."""
    cc = 1
    for node in ast.walk(fn):
        if isinstance(
            node,
            (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler, ast.Assert),
        ):
            cc += 1
        elif isinstance(node, ast.BoolOp):
            cc += len(node.values) - 1
        elif isinstance(node, ast.comprehension):
            cc += 1 + len(node.ifs)
        elif isinstance(node, ast.match_case):
            cc += 1
    return cc


# ---------------------------------------------------------------------------
# the metrics


def _is_docstring(stmt: ast.AST) -> bool:
    return isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) \
        and isinstance(stmt.value.value, str)


def _module_aliases(tree: ast.Module) -> set[str]:
    """Names a module binds to whole modules (``import x``, ``from . import m``)."""
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out |= {(a.asname or a.name).split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module is None:
            out |= {a.asname or a.name for a in n.names}
    return out


def _local_names(fn: ast.AST) -> set[str]:
    names = set(fn_params(fn))
    a = fn.args  # type: ignore[attr-defined]
    names |= {x.arg for x in (a.vararg, a.kwarg) if x}
    names |= {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    return names


def normalized_window(stmts: list[ast.stmt], local: set[str], modalias: set[str]) -> str:
    """A statement window as a string two copies of one logic share.

    The AST, not the text, so a re-wrap or a comment moves nothing (#1738's
    fourth defect: 8 of the 14 rows the line windows found were parameter
    lists, and an AST-identical re-wrap read -2). A function's own names are
    renamed in order of first use, ``mod.X`` for an imported module reads as
    ``X`` (a ``const.X`` spelling is the same logic as ``X``), and a string
    constant is a placeholder.
    """
    mapping: dict[str, str] = {}

    class Normalize(ast.NodeTransformer):
        def visit_AnnAssign(self, n):
            if n.value is not None:
                assign = ast.Assign(targets=[n.target], value=n.value)
                ast.copy_location(assign, n)
                ast.fix_missing_locations(assign)
                return self.generic_visit(assign)
            return n

        def visit_Attribute(self, n):
            self.generic_visit(n)
            if isinstance(n.value, ast.Name) and n.value.id in modalias and n.value.id not in local:
                return ast.copy_location(ast.Name(id=n.attr, ctx=n.ctx), n)
            return n

        def visit_Name(self, n):
            if n.id in local:
                n.id = mapping.setdefault(n.id, f"v{len(mapping)}")
            return n

        def visit_Constant(self, n):
            if isinstance(n.value, str):
                n.value = "S"
            return n

    return "".join(
        ast.dump(Normalize().visit(ast.parse(ast.unparse(s)).body[0])) for s in stmts)


def _statement_nodes(stmt: ast.stmt) -> int:
    """AST nodes of ``stmt`` as ``normalized_window`` reads it: ``x: T = v`` weighs what ``x = v`` does."""
    return sum(1 for _ in ast.walk(stmt)) - sum(
        1 for n in ast.walk(stmt) if isinstance(n, ast.AnnAssign) for _ in ast.walk(n.annotation))


def function_windows(trees: list[tuple[Path, ast.Module]],
                     window: int = DUP_WINDOW_STATEMENTS,
                     min_nodes: int = DUP_MIN_NODES):
    """Yield ``(owner, digest, (first line, last line))`` per statement window.

    The one window rule both clone rows read: ``window`` consecutive
    statements of one block (a body, an ``else``, a handler) carrying at least
    ``min_nodes`` AST nodes, nested defs excluded, digested in
    ``normalized_window``'s form. ``owner`` is ``(rel, function, line)``.
    """
    for path, tree in trees:
        rel = str(path.relative_to(REPO_ROOT))
        modalias = _module_aliases(tree)
        for fn in all_functions(tree):
            local = _local_names(fn)
            owner = (rel, fn.name, fn.lineno)
            stack = [fn]
            while stack:
                node = stack.pop()
                for child in ast.iter_child_nodes(node):
                    if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef,
                                              ast.Lambda, ast.ClassDef)):
                        stack.append(child)
                blocks = [getattr(node, f) for f in ("body", "orelse", "finalbody")
                          if isinstance(getattr(node, f, None), list) and getattr(node, f)
                          and isinstance(getattr(node, f)[0], ast.stmt)]
                blocks += [h.body for h in getattr(node, "handlers", []) or []]
                for block in blocks:
                    block = [
                        s for s in block
                        if not _is_docstring(s) and not (isinstance(s, ast.AnnAssign) and s.value is None)
                    ]
                    for i in range(len(block) - window + 1):
                        stmts = block[i:i + window]
                        if any(isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                               for s in stmts):
                            continue
                        if sum(map(_statement_nodes, stmts)) < min_nodes:
                            continue
                        digest = hashlib.sha1(
                            normalized_window(stmts, local, modalias).encode()).hexdigest()
                        yield owner, digest, (stmts[0].lineno, stmts[-1].end_lineno)


def in_function_copies(trees: list[tuple[Path, ast.Module]],
                       window: int = DUP_WINDOW_STATEMENTS,
                       min_nodes: int = DUP_MIN_NODES,
                       ) -> list[tuple[str, str, int, list[tuple[int, int]]]]:
    """``(rel, function, line, places)`` per window one function writes twice.

    ``duplicate_clones`` joins FUNCTIONS, so a rule written at two places of
    one function is one member and moved no row (R11 D7-s1-02). This keys the
    window by PLACE: the spans one function holds it at, overlapping spans
    merged. A statement repeated three times in a row is one place, not two.
    Only a window no second function holds is read: one that a second holds
    is a clone class already, priced by ``duplication_copies``.
    """
    owners: dict[str, set[tuple[str, str, int]]] = defaultdict(set)
    spans: dict[tuple[tuple[str, str, int], str], list[tuple[int, int]]] = defaultdict(list)
    for owner, digest, span in function_windows(trees, window, min_nodes):
        owners[digest].add(owner)
        spans[(owner, digest)].append(span)
    out = []
    for (owner, digest), found in spans.items():
        places: list[tuple[int, int]] = []
        for span in sorted(found):
            if not places or span[0] > places[-1][1]:
                places.append(span)
        if len(places) > 1 and len(owners[digest]) == 1:
            out.append((*owner, places))
    return sorted(out)


def duplicate_clones(trees: list[tuple[Path, ast.Module]],
                     window: int = DUP_WINDOW_STATEMENTS,
                     min_nodes: int = DUP_MIN_NODES) -> list[list[tuple[str, str, int]]]:
    """Clone classes: functions sharing a normalized statement window, package-wide.

    A window is ``window`` consecutive statements of one block (a body, an
    ``else``, a handler) carrying at least ``min_nodes`` AST nodes, nested
    defs excluded. Two functions sharing any window are joined, IN ANY MODULE
    (#1738 arm a: a copy placed in another module used to move nothing, the
    same copy in its own module moved it). Each connected group of functions
    is one clone class; ``duplication_copies`` counts every member past the
    first, the copies that would go if the logic were shared -- a count of
    copies, not of pairs, so a third copy costs one more, not two.
    """
    windows: dict[str, set[tuple[str, str, int]]] = defaultdict(set)
    for owner, digest, _span in function_windows(trees, window, min_nodes):
        windows[digest].add(owner)
    parent: dict[tuple[str, str, int], tuple[str, str, int]] = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for owners in windows.values():
        first, *rest = sorted(owners)
        for other in rest:
            parent[find(other)] = find(first)
    groups: dict[tuple[str, str, int], list[tuple[str, str, int]]] = defaultdict(list)
    for member in parent:
        groups[find(member)].append(member)
    return sorted(sorted(g) for g in groups.values() if len(g) > 1)


def import_cycle_modules(trees: list[tuple[Path, ast.Module]]) -> list[list[str]]:
    """Every non-trivial strongly connected group of the package's import graph.

    Function-scope imports are edges: a deferred import is still a
    dependency, and a cycle made of one was the pre-study's missed case B6b.
    Imports under ``if TYPE_CHECKING:`` are not edges, since they never
    run (``type_checking_guards`` says when that name is typing's). It replaces ``local_imports``, which counted the deferral and could
    not see the cycle (#1738's eleventh defect: the package's first
    module-level cycle read 0 on every row).
    """
    mods = {p.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", "."): t for p, t in trees}
    graph: dict[str, set[str]] = defaultdict(set)
    for mod, tree in mods.items():
        il_mods, il_fns = _importlib_aliases(tree)
        for n in runtime_nodes(tree):
            graph[mod] |= _import_edge_modules(n, mod, mods, il_mods, il_fns)
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    out: list[list[str]] = []

    def connect(v: str) -> None:
        index[v] = low[v] = len(index)
        stack.append(v)
        on_stack.add(v)
        for w in sorted(graph[v]):
            if w not in mods or w == v:
                continue
            if w not in index:
                connect(w)
                low[v] = min(low[v], low[w])
            elif w in on_stack:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            group = []
            while True:
                w = stack.pop()
                on_stack.discard(w)
                group.append(w)
                if w == v:
                    break
            if len(group) > 1:
                out.append(sorted(group))

    for v in sorted(mods):
        if v not in index:
            connect(v)
    return sorted(out)


def table_maxima(monsters: list, cc_scores: list) -> tuple[int, int]:
    """``(max_method_loc, max_cc)`` off the two tables ``measure`` already sorts.

    A function of its arguments rather than three characters inline in the
    metrics dict, so the rule can be driven from ``tests/features.py`` without
    calling ``measure()``, which reads every module under
    ``custom_components/`` and nothing outside it.

    That bought the smaller of two savings, and they are worth keeping apart.
    ``tests/features.py``'s measured closure already lists most of the
    integration, so recording ``measure()``'s reads would have added only the
    HA platform modules missing from it -- which that script does not test and
    would have opened purely because ``measure()`` walks the directory.
    Spurious, and cheap.

    The expensive dependency was never ``measure()``'s: it does not open the
    budget table at all, only ``record_budgets`` and ``ratchet`` do. It came
    from a separate check that read ``tests/structure_budgets.json`` directly
    to confirm both new keys had been recorded, and that check is gone,
    replaced by AST checks that read this module's source instead. That one
    mattered because a closure entry on the budget table would put the fast
    lane in scope for EVERY future re-record -- precisely the traffic #350
    above now makes mandatory -- so it would have taxed, for ever, the one
    operation this file just started demanding. Credit where it is due:
    ``table_maxima`` removes the directory walk, the AST checks remove the
    budget-table read.

    ``default=0`` is the empty-table case and it is safe in the direction that
    matters (#374). ``monsters`` starts at ``MONSTER_LIMITS[1]`` and
    ``cc_scores`` at ``CC_LIMITS[1]``, so a tree with nothing over those
    thresholds reports 0 rather than its real 149-line worst method. A budget
    re-recorded to 0 then fails the moment any function crosses 150 again, so
    the truncation TIGHTENS the gate; it cannot hide a 149-line method behind a
    budget of 540.
    """
    return (
        max((loc for loc, *_ in monsters), default=0),
        max((cc for cc, *_ in cc_scores), default=0),
    )


# The coordinator reaches its own state by three spellings that all resolve to
# the same object -- ``self.X``; ``getattr(self, "_ctx", self).X``, #500's
# migration idiom, whose fallback IS ``self``; and ``self._ctx.X`` -- and any
# of them may be bound to a local first. An extraction has to make every one
# of them explicit, so the cut has to price every one of them (#510). A helper
# handed the coordinator spells ``self`` as its parameter (#1686), so the root
# is a set of names, ``{"self"}`` for a method.
STATE_CONTEXT_ATTR = "_ctx"
SELF_ROOT = frozenset({"self"})


def _is_context_getattr(node: ast.AST, roots: frozenset[str] = SELF_ROOT) -> bool:
    """``getattr(self, "_ctx", self)`` -- self-rooted by its own default."""
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "getattr"
        and not node.keywords
        and len(node.args) == 3
        and all(
            isinstance(arg, ast.Name) and arg.id in roots
            for arg in (node.args[0], node.args[2])
        )
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value == STATE_CONTEXT_ATTR
    )


def _is_context_hop(node: ast.AST, roots: frozenset[str] = SELF_ROOT) -> bool:
    """A ``self._ctx`` read: the state ``self`` reaches, one hop out."""
    return (
        isinstance(node, ast.Attribute)
        and node.attr == STATE_CONTEXT_ATTR
        and isinstance(node.value, ast.Name)
        and node.value.id in roots
        and isinstance(node.ctx, ast.Load)
    )


def is_state_root(node: ast.AST, aliases: frozenset[str],
                  roots: frozenset[str] = SELF_ROOT) -> bool:
    """Does ``node`` evaluate to the coordinator's own state?"""
    if isinstance(node, ast.Name):
        return node.id in roots or node.id in aliases
    return _is_context_getattr(node, roots) or _is_context_hop(node, roots)


def state_root_bindings(fn: ast.AST, roots: frozenset[str] = SELF_ROOT,
                        ) -> tuple[frozenset[str], frozenset[int]]:
    """The locals this method binds to its own state, and the hops to discount.

    A ``self._ctx`` that something is read THROUGH is a hop, not a reference.
    Charging the hop rather than what lies beyond it costs the same in total
    but books every read against ``_ctx``, whose owner is core, so a seam pays
    for reaching state it owns itself. A ``self._ctx`` nothing is read through
    -- handed to a helper, returned -- stays a reference, or passing the
    context out would erase its reads for free: the ``_helper(self, ...)``
    move W4-G4 already refused, for the same reason.
    """
    aliases: set[str] = set()
    hops: set[int] = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Attribute) and _is_context_hop(node.value, roots):
            hops.add(id(node.value))
        elif (isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr))
              and node.value is not None
              and is_state_root(node.value, frozenset(), roots)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            aliases.update(t.id for t in targets if isinstance(t, ast.Name))
            hops.add(id(node.value))
    return frozenset(aliases), frozenset(hops)


# What a value may hold (O19). A comparison, a negation or a formatted string
# is a fresh bool or str and holds no object; every other expression may hold
# what it is built from -- a display its elements, an operator its operands
# (``(a,) + (b,)``), a call its arguments and receiver (``tuple(...)``,
# ``x.copy()``), a subscript its container -- so whatever reaches a return
# through those escapes, and whatever may hold the coordinator is read as it.
# The list is of the forms that cannot carry, not of the forms that can: a
# spelling nobody enumerated carries by default.
_FRESH = (ast.Compare, ast.JoinedStr, ast.Constant)
_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
STATE_ESCAPE = "<state>"   # the coordinator itself, or its context
UNIT_REF = "<unit>"        # prefix: a reference to the unit named after it
# Python calls these on an instance unnamed -- ``self[k]``, ``for x in self``,
# ``self()``, ``f"{self}"``, a missing attribute -- so a whole-value use of the
# coordinator reaches each one the class defines. These run at class creation
# or construction, before any seam can hold the instance.
_NOT_IMPLICIT = frozenset({"__init__", "__new__", "__init_subclass__", "__set_name__",
                           "__class_getitem__"})
_ATTR_HOOKS = frozenset({"__getattr__", "__getattribute__"})


def _is_dunder(name: str) -> bool:
    return name.startswith("__") and name.endswith("__")


def _const_name(node: ast.AST) -> str | None:
    return (node.value if isinstance(node, ast.Constant) and isinstance(node.value, str)
            and node.value.isidentifier() else None)


def _path_root(node: ast.AST) -> str | None:
    """The member a constant path reads first: ``_a`` of ``"_a"`` and of ``"_a.b.c"``."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        parts = node.value.split(".")
        return parts[0] if all(part.isidentifier() for part in parts) else None
    return None


class _OneSpelling(ast.NodeTransformer):
    """Rewrite every constant spelling of a member access to ``x.name`` (O19).

    ``type(x)`` and ``x.__class__`` reach what ``x`` reaches, and
    ``type(x).m(a, ...)`` is the unbound ``Cls.m(a, ...)``; ``getattr``/``hasattr``/
    ``setattr``/``delattr`` with a literal name, ``vars(x)["a"]`` and
    ``x.__dict__["a"]`` (or ``.get("a")``) read, test, store or delete
    ``x.a``. The cut then prices one form: a spelling of the same access can
    no longer be cheaper than the access. A name that is not a constant is not
    rewritten (``computed`` in the census).
    """

    def __init__(self, class_name: str) -> None:
        self.class_name = class_name
        self.literals: dict[str, frozenset[str]] = {}

    @staticmethod
    def _literal_names(fn: ast.AST) -> dict[str, frozenset[str]]:
        """Each local only ever bound to a literal name -- ``name = "_a"``, or
        ``for name in ("_a", "_b")`` (destructured alike) -- and the names."""
        got: dict[str, set[str]] = defaultdict(set)
        other: set[str] = set()

        def bind(target: ast.AST, values: list[ast.AST]) -> None:
            if isinstance(target, ast.Name):
                names = {_const_name(v) for v in values}
                if None in names:
                    other.add(target.id)
                got[target.id] |= names - {None}
            elif isinstance(target, (ast.Tuple, ast.List)):
                for i, t in enumerate(target.elts):
                    bind(t, [v.elts[i] if isinstance(v, (ast.Tuple, ast.List))
                             and i < len(v.elts) else v for v in values])
            else:
                other.update(n.id for n in ast.walk(target) if isinstance(n, ast.Name))

        for node in ast.walk(fn):
            if isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
                bind(node.target, node.iter.elts if isinstance(node.iter, (ast.Tuple, ast.List, ast.Set))
                     else [node.iter])
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    bind(t, [node.value])
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
                bind(node.target, [node.value] if node.value is not None else [])
            elif isinstance(node, (ast.withitem,)) and node.optional_vars is not None:
                bind(node.optional_vars, [node.context_expr])
            elif isinstance(node, ast.arguments):
                other.update(a.arg for a in (*node.posonlyargs, *node.args, *node.kwonlyargs,
                                             node.vararg, node.kwarg) if a is not None)
        return {n: frozenset(v) for n, v in got.items() if v and n not in other}

    def visit_FunctionDef(self, node: ast.AST) -> ast.AST:
        if not self.literals:
            self.literals = self._literal_names(node)
            try:
                return self.generic_visit(node)
            finally:
                self.literals = {}
        return self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    @staticmethod
    def _instance_of(node: ast.AST) -> ast.AST | None:
        """``x`` for ``type(x)`` or ``x.__class__``."""
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "type" and len(node.args) == 1 and not node.keywords):
            return node.args[0]
        if isinstance(node, ast.Attribute) and node.attr == "__class__":
            return node.value
        return None

    @staticmethod
    def _dict_of(node: ast.AST) -> ast.AST | None:
        """``x`` for ``vars(x)`` or ``x.__dict__``."""
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "vars" and len(node.args) == 1):
            return node.args[0]
        if isinstance(node, ast.Attribute) and node.attr == "__dict__":
            return node.value
        return None

    def _go(self, new: ast.AST, old: ast.AST) -> ast.AST:
        return self.visit(ast.fix_missing_locations(ast.copy_location(new, old)))

    def visit_Call(self, node: ast.Call) -> ast.AST:
        f, args = node.func, node.args
        if isinstance(f, ast.Attribute) and self._instance_of(f.value) is not None:
            # ``type(x).m(a, ...)`` is ``Cls.m(a, ...)``: unbound, so ``a``
            # is ``m``'s first parameter, whatever ``x`` is.
            return self._go(ast.Call(ast.Attribute(ast.Name(self.class_name, ast.Load()),
                                                   f.attr, ast.Load()),
                                     args, node.keywords), node)
        if self._instance_of(node) is not None:
            return self._go(node.args[0], node)
        name = _const_name(args[1]) if len(args) >= 2 else None
        if (isinstance(f, ast.Name) and name is None and len(args) >= 2
                and isinstance(args[1], ast.Name) and args[1].id in self.literals
                and f.id in ("getattr", "hasattr", "setattr", "delattr") and not node.keywords):
            # A name only ever bound to literals: each of them, spelt out.
            return self._go(ast.Tuple([ast.Call(f, [args[0], ast.Constant(n), *args[2:]], [])
                                       for n in sorted(self.literals[args[1].id])],
                                      ast.Load()), node)
        if (isinstance(f, ast.Name) and name and not node.keywords
                and not (f.id == "getattr" and name == STATE_CONTEXT_ATTR and len(args) == 3)):
            obj = args[0]
            if f.id == "getattr":
                read = ast.Attribute(obj, name, ast.Load())
                return self._go(read if len(args) == 2 else ast.BoolOp(ast.Or(), [read, args[2]]),
                                node)
            if f.id == "hasattr" and len(args) == 2:
                return self._go(ast.Compare(ast.Attribute(obj, name, ast.Load()),
                                            [ast.IsNot()], [ast.Constant(None)]), node)
            if f.id == "setattr" and len(args) == 3:
                return self._go(ast.Tuple([ast.Attribute(obj, name, ast.Store()), args[2]],
                                          ast.Load()), node)
            if f.id == "delattr" and len(args) == 2:
                return self._go(ast.Attribute(obj, name, ast.Del()), node)
        # ``object.__setattr__(x, "a", v)``, ``object.__delattr__(x, "a")``,
        # ``object.__getattribute__(x, "a")``, and bound ``x.__setattr__`` /
        # ``x.__delattr__`` / ``x.__getattribute__`` (D7-k1-28, D7-k1-29).
        if isinstance(f, ast.Attribute) and f.attr in ("__setattr__", "__delattr__", "__getattribute__"):
            is_obj = isinstance(f.value, ast.Name) and f.value.id == "object"
            op = f.attr[2:-2]  # setattr / delattr / getattribute
            call_args = args if is_obj else [f.value, *args]
            if len(call_args) >= 2 and not node.keywords:
                mapped = "getattr" if op == "getattribute" else op
                return self._go(ast.Call(ast.Name(mapped, ast.Load()), call_args, []), node)
        # ``operator.attrgetter("a", ...)(x)`` / ``attrgetter("a", ...)(x)`` (D7-k1-29).
        if (isinstance(f, ast.Call) and len(args) == 1 and not node.keywords
                and ((isinstance(f.func, ast.Name) and f.func.id == "attrgetter")
                     or (isinstance(f.func, ast.Attribute) and f.func.attr == "attrgetter"))
                and f.args and not f.keywords):
            reads: list[ast.expr] = []
            all_const = True
            for spec in f.args:
                if not isinstance(spec, ast.Constant) or not isinstance(spec.value, str):
                    all_const = False
                    break
                parts = spec.value.split(".")
                if not parts or not all(p.isidentifier() for p in parts):
                    all_const = False
                    break
                cur: ast.expr = args[0]
                for part in parts:
                    cur = ast.Attribute(cur, part, ast.Load())
                reads.append(cur)
            if all_const and reads:
                return self._go(reads[0] if len(reads) == 1 else ast.Tuple(reads, ast.Load()), node)
        if (isinstance(f, ast.Attribute) and f.attr == "get" and args
                and (holder := self._dict_of(f.value)) is not None
                and (name := _const_name(args[0]))):
            read = ast.Attribute(holder, name, ast.Load())
            return self._go(read if len(args) == 1 else ast.BoolOp(ast.Or(), [read, args[1]]),
                            node)
        if (isinstance(f, ast.Attribute) and f.attr in ("update", "setdefault")
                and (holder := self._dict_of(f.value)) is not None):
            items: list[ast.expr] = []
            if f.attr == "setdefault" and args and (name := _const_name(args[0])):
                items.append(ast.Attribute(holder, name, ast.Store()))
                if len(args) >= 2:
                    items.append(args[1])
                return self._go(ast.Tuple(items, ast.Load()), node)
            if f.attr == "update":
                for kw in node.keywords:
                    if kw.arg and kw.arg.isidentifier():
                        items.append(ast.Attribute(holder, kw.arg, ast.Store()))
                    items.append(kw.value)
                for a in args:
                    if isinstance(a, ast.Dict):
                        for k, v in zip(a.keys, a.values):
                            if k is not None and (kn := _const_name(k)):
                                items.append(ast.Attribute(holder, kn, ast.Store()))
                            elif k is not None:
                                items.append(k)
                            items.append(v)
                    elif isinstance(a, (ast.List, ast.Tuple)):
                        for elt in a.elts:
                            if isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2 \
                                    and (kn := _const_name(elt.elts[0])):
                                items.append(ast.Attribute(holder, kn, ast.Store()))
                                items.append(elt.elts[1])
                            else:
                                items.append(elt)
                    else:
                        items.append(a)
                if items:
                    return self._go(ast.Tuple(items, ast.Load()), node)
        return self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
        holder, name = self._dict_of(node.value), _const_name(node.slice)
        if holder is not None and name:
            return self._go(ast.Attribute(holder, name, node.ctx), node)
        return self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
        if node.attr == "__class__" and isinstance(node.ctx, ast.Load):
            return self.visit(node.value)
        if (inner := self._instance_of(node.value)) is not None:
            return self._go(ast.Attribute(inner, node.attr, node.ctx), node)
        return self.generic_visit(node)


def _own_nodes(fn: ast.AST):
    """``fn``'s nodes, not those of a scope nested in it."""
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, _SCOPES):
            stack.extend(ast.iter_child_nodes(node))


def _holders(value: ast.AST) -> set[str]:
    """The names whose object ``value`` may be (part of): ``out``, ``out["k"]``,
    ``out.setdefault(...)``, ``out or {}``."""
    stack, got = [value], set()
    while stack:
        node = stack.pop()
        if isinstance(node, ast.Name):
            got.add(node.id)
        elif isinstance(node, (ast.Attribute, ast.Subscript, ast.Starred, ast.NamedExpr,
                               ast.Await)):
            stack.append(node.value)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            stack.append(node.func.value)
        elif isinstance(node, ast.BoolOp):
            stack.extend(node.values)
        elif isinstance(node, ast.IfExp):
            stack.extend((node.body, node.orelse))
    return got


def _defs_of(fn: ast.AST) -> list[ast.AST]:
    return fn.body if isinstance(fn, ast.Module) else [fn]


def _params(fn: ast.AST) -> list[str]:
    names = []
    for d in _defs_of(fn):
        a = d.args
        names += [p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)]
        names += [p.arg for p in (a.vararg, a.kwarg) if p is not None]
    return names


@lru_cache(maxsize=4096)
def _flow_static(fn: ast.AST, roots: frozenset[str]):
    """``fn``'s state-root aliases and hops, each binding: (value, names bound),
    and what its caller can see afterwards: parameters, names it declares
    ``global``/``nonlocal``, the links between names that may share an object,
    what it raises, and each call with the names its arguments may be."""
    params = set(_params(fn))
    plain, declared = set(params), set()
    for node in ast.walk(fn):
        targets = (node.targets if isinstance(node, ast.Assign) else
                   [node.target] if isinstance(node, (ast.AnnAssign, ast.AugAssign,
                                                      ast.NamedExpr, ast.For, ast.AsyncFor,
                                                      ast.comprehension)) else
                   [node.optional_vars] if isinstance(node, ast.withitem) else [])
        for t in targets:
            stack = [t]
            while stack:
                t = stack.pop()
                if isinstance(t, ast.Name):
                    plain.add(t.id)
                elif isinstance(t, (ast.Tuple, ast.List)):
                    stack.extend(t.elts)
                elif isinstance(t, ast.Starred):
                    stack.append(t.value)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node is not fn:
            plain.add(node.name)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            plain.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            declared.update(node.names)
    bindings, links, calls, mutations = [], [], [], []
    for node in ast.walk(fn):
        if isinstance(node, ast.Assign):
            bindings += [(t, node.value) for t in node.targets]
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)) and node.value:
            bindings.append((node.target, node.value))
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            bindings.append((node.target, node.iter))
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            bindings.append((node.optional_vars, node.context_expr))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node is not fn:
            bindings += [(ast.Name(node.name), n.value) for n in _own_nodes(node)
                         if isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom))]
        elif isinstance(node, ast.Call):
            # A call may store what it is handed in anything else it is
            # handed: ``out.append(self._x)``, ``setattr(out, "x", ...)``;
            # and a local or parameter called is handed its arguments: a
            # callback.
            handed = [node.func, *node.args, *(k.value for k in node.keywords)]
            callback = isinstance(node.func, ast.Name) and node.func.id in plain
            first = isinstance(node.func, ast.Name) and not callback
            for i, holder in enumerate(handed[first:], first):
                while isinstance(holder, (ast.Attribute, ast.Subscript, ast.Starred)):
                    holder = holder.value
                if isinstance(holder, ast.Name):
                    # What a local receiver is handed it may hold, the
                    # coordinator included (``box.append(self)``); a module
                    # (``dt_util.as_utc(self)``) or a co-argument holds it
                    # only as an opaque call's result.
                    raw = i == 0 and holder.id in plain
                    bindings += [(holder, v if raw else ast.Call(ast.Name("<opaque>"), [v], []))
                                 for v in handed[1:]]
            # What the caller sees changed: a method called on what it handed
            # (``out.append(v)``), or a callback it handed, called.
            if callback or isinstance(node.func, ast.Attribute):
                mutations += [(h, v) for h in _holders(node.func) for v in handed[1:]]
            calls.append((node, tuple(sorted(set().union(*map(_holders, handed[1:]))))))
        elif (isinstance(node, ast.Tuple) and node.elts
              and isinstance(node.elts[0], ast.Attribute)
              and isinstance(node.elts[0].ctx, ast.Store)):
            bindings.append((node.elts[0], node.elts[1]))   # ``setattr(out, "a", v)``
    for target, value in bindings:
        if isinstance(target, ast.Name):
            links.append((target.id, tuple(sorted(_holders(value)))))
            if target.id in declared:
                mutations.append((target.id, value))
        else:
            # ``out[k] = v``, ``out.a = v``, ``a, out.b = ...``: a store into
            # what a name holds.
            stack = [target]
            while stack:
                t = stack.pop()
                if isinstance(t, (ast.Tuple, ast.List)):
                    stack.extend(t.elts)
                elif isinstance(t, ast.Starred):
                    stack.append(t.value)
                elif isinstance(t, (ast.Attribute, ast.Subscript)):
                    mutations += [(h, value) for h in _holders(t.value)]
    raises = tuple(v for n in _own_nodes(fn) if isinstance(n, ast.Raise)
                   for v in (n.exc, n.cause) if v is not None)
    aliases, hops = state_root_bindings(fn, roots)
    return aliases, hops, tuple(
        (value, tuple(n.id for n in ast.walk(target) if isinstance(n, ast.Name)))
        for target, value in bindings), (
        frozenset(params), frozenset(declared), tuple(links), raises, tuple(calls),
        tuple(mutations))


class StateFlow:
    """What each expression of one unit may hold: state attributes, or the state.

    ``called(node, flow)`` is the escape set of the unit ``node`` calls or
    names (a method, a property read, a bound method handed on, a helper
    handed the coordinator), or None for any other node; ``handed_back`` is
    what such a call leaves in its arguments. ``descriptors`` maps a
    class-body name to the attributes and units reading it reaches. Locals
    hold what they are bound to, whatever binds them.
    """

    def __init__(self, fn: ast.AST, roots: frozenset[str], methods, called,
                 handed_back=None, descriptors=None, unit_escapes=None,
                 own_roots: frozenset[str] | None = None) -> None:
        self.fn, self.roots, self.methods, self.called = fn, roots, methods, called
        # The coordinator by signature; a parameter some call hands it is
        # still the caller's argument, so still a channel back to it.
        self.own_roots = roots if own_roots is None else own_roots
        self.descriptors = descriptors or {}
        self.unit_escapes = unit_escapes or (lambda unit: frozenset())
        self.aliases, self.hops, bindings, self._outward = _flow_static(fn, roots)
        calls = self._outward[4]
        self.env: dict[str, frozenset[str]] = {}
        self._handed: dict[str, frozenset[str]] = {}   # what calls left in each name
        self._memo: dict[int, frozenset[str]] = {}
        changed = True
        while changed:
            changed = False
            pending = [(self.carry(value), names) for value, names in bindings]
            if handed_back is not None:
                for node, names in calls:
                    if got := handed_back(node, self):
                        pending.append((got, names))
                        for name in names:
                            self._handed[name] = self._handed.get(name, frozenset()) | got
            for got, names in pending:
                for name in names:
                    if not got <= self.env.get(name, frozenset()):
                        self.env[name] = self.env.get(name, frozenset()) | got
                        self._memo.clear()
                        changed = True

    def is_root(self, node: ast.AST) -> bool:
        return STATE_ESCAPE in self.carry(node)

    def carry(self, node: ast.AST | None) -> frozenset[str]:
        if node is None:
            return frozenset()
        if id(node) not in self._memo:
            self._memo[id(node)] = frozenset(self._carry(node))
        return self._memo[id(node)]

    def _carry(self, node: ast.AST) -> set[str]:
        if isinstance(node, _FRESH) or (
                isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not)):
            return set()
        if is_state_root(node, self.aliases, self.roots):
            return {STATE_ESCAPE}
        got = self.called(node, self)
        if got is not None:
            args = ([*node.args, *(k.value for k in node.keywords)]
                    if isinstance(node, ast.Call) else [])
            return set(got).union(*map(self.carry, args)) - {STATE_ESCAPE} | (
                got & {STATE_ESCAPE})
        if isinstance(node, ast.Name):
            return set(self.env.get(node.id, ()))
        if isinstance(node, ast.Call):
            # What an opaque call returns may hold what it is handed, but is
            # not taken for the coordinator itself, ``f(self).x`` is f's, nor
            # for a unit it was handed, which was priced where it was named.
            return {c for c in set().union(*(self.carry(c.value if isinstance(c, ast.keyword) else c)
                                             for c in ast.iter_child_nodes(node)
                                             if isinstance(c, (ast.expr, ast.keyword))))
                    if c != STATE_ESCAPE and not c.startswith(UNIT_REF)}
        if isinstance(node, ast.Attribute):
            if self.is_root(node.value) and node.attr in self.descriptors:
                attrs, via = self.descriptors[node.attr]
                return set(attrs).union(*map(self.unit_escapes, via))
            if self.is_root(node.value) and node.attr not in self.methods:
                return {node.attr}
            return set(self.carry(node.value))
        if isinstance(node, ast.Subscript):
            return set(self.carry(node.value))
        if isinstance(node, ast.IfExp):
            return self.carry(node.body) | self.carry(node.orelse)
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            return set(self.carry(node.elt))
        if isinstance(node, ast.DictComp):
            return self.carry(node.key) | self.carry(node.value)
        if isinstance(node, ast.Lambda):
            return set(self.carry(node.body))
        return set().union(*(self.carry(c) for c in ast.iter_child_nodes(node)
                             if isinstance(c, ast.expr)))

    def returned(self) -> frozenset[str]:
        """What may escape through the return value; a ``yield`` returns too."""
        return frozenset().union(*(self.carry(n.value) for n in _own_nodes(self.fn)
                                   if isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom))))

    def raised(self) -> frozenset[str]:
        """What may escape through an exception this unit raises itself."""
        return frozenset().union(*map(self.carry, self._outward[3]))

    def left(self) -> frozenset[str]:
        """What may be left, after the call, in anything the caller can see: a
        parameter that is not the coordinator, or anything sharing an object
        with one (``o = out``, ``out["k"].append``, a callback called), and a
        name declared ``global`` or ``nonlocal``."""
        params, declared, links = self._outward[:3]
        seen = set(params - self.own_roots) | set(declared)
        grown = True
        while grown:
            grown = False
            for name, holders in links:
                group = {name, *holders} - self.own_roots - self.aliases
                if group & seen and not group <= seen:
                    seen |= group
                    grown = True
        return frozenset().union(*(self.carry(v) for h, v in self._outward[5] if h in seen),
                                 *(self._handed.get(n, frozenset()) for n in seen))


class SeamMapError(ValueError):
    """The seam map and the class it partitions disagree (#1539)."""

    unmapped: tuple[str, ...] = ()


def regex_seam(method_name: str) -> str:
    """The seam ``SEAM_REGEXES`` gives a name: the seed rule, not the metric."""
    for label, regex in SEAM_REGEXES:
        if regex.search(method_name):
            return label
    return "core"


def load_seam_map() -> dict[str, str]:
    if not SEAM_MAP_FILE.exists():
        raise SeamMapError(f"no {SEAM_MAP_FILE.name}: seed it with --seed-seam-map")
    return json.loads(SEAM_MAP_FILE.read_text())["seams"]


def seed_seam_map() -> int:
    """Rewrite SEAM_MAP_FILE from ``regex_seam`` over every coordinator unit.

    The introduction's null control and the re-seed after a coordinator merge:
    each method and each ``coordinator.<helper>`` (#1686) gets the seam its
    name gives. Every later change to the map is a hand edit, a seam decision
    a reviewer reads.
    """
    pkg = Package(module_trees())
    cls = pkg.classes[(COORDINATOR_MODULE, COORDINATOR_CLASS_NAME)]
    seams = {m.name: regex_seam(m.name) for m in cls.body
             if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
    seams.update({key: regex_seam(key.split(".", 1)[1])
                  for key in CoordinatorRoles(pkg).coordinator_helpers()})
    SEAM_MAP_FILE.write_text(json.dumps(
        {"_comment": "Each coordinator method's seam for tests/structure.py (#1539),"
                     " and each coordinator.py helper handed the coordinator, as"
                     " coordinator.<name> (#1686). Seeded by `python3 tests/structure.py"
                     " --seed-seam-map`; a unit missing here fails the ratchet.",
         "seams": dict(sorted(seams.items()))}, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {len(seams)} units to {SEAM_MAP_FILE.relative_to(REPO_ROOT)}")
    return 0


def seam_metrics(coord_class: ast.ClassDef, seams: dict[str, str] | None = None,
                 helpers: dict[str, tuple[ast.AST, frozenset[str]]] | None = None) -> dict:
    """The coordinator's seam partition: cut costs, call edges, per-seam rows.

    Split out of ``measure`` so the counting rules can be pinned on sources of
    our own (``self_check``) rather than only on whatever ``coordinator.py``
    happens to hold. #510 was a counting rule that was wrong across four
    merges with nothing in the suite able to fail on it. ``seams`` defaults to
    SEAM_MAP_FILE, and must name exactly the class's methods and ``helpers``.

    ``helpers`` are ``coordinator.py``'s module-level functions handed the
    coordinator (``CoordinatorRoles.coordinator_helpers``), each with the
    parameters that hold it. A helper is priced as the method it is in all
    but its ``def`` line (#1686): before, moving a method's body into
    ``_helper(self, ...)`` took every reference in it out of the cut, and
    inlining one back ADDED to rows -- the ranking the D7 round-9 finder
    measured upside down.
    """
    methods = {
        m.name: m
        for m in coord_class.body
        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    helpers = helpers or {}
    # Every def of a name is its unit: ``methods`` keeps the last, so a
    # ``@<name>.setter`` would hide the property's own body.
    defs: dict[str, list[ast.AST]] = defaultdict(list)
    for m in coord_class.body:
        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs[m.name].append(m)
    # Each unit is read in one spelling (``_OneSpelling``), on a copy: the
    # tree is shared with every other metric. A method's coordinator is its
    # first parameter, whatever it is called, and the class's own name is
    # the coordinator's class; a static method has none of its own.
    statics = frozenset(n for n, fns in defs.items() if any(map(_is_static, fns)))
    spell = _OneSpelling(coord_class.name)

    def spelt(fn: ast.AST) -> ast.AST:
        return ast.fix_missing_locations(spell.visit(copy.deepcopy(fn)))

    defs = {name: [spelt(f) for f in fns] for name, fns in defs.items()}
    klass = frozenset({coord_class.name})

    def own_root(fn: ast.AST) -> frozenset[str]:
        first = [*fn.args.posonlyargs, *fn.args.args][:1]
        return klass | (frozenset() if _is_static(fn) or not first else {first[0].arg})

    units: dict[str, tuple[ast.AST, frozenset[str]]] = {
        name: (fns[0] if len(fns) == 1 else ast.Module(body=fns, type_ignores=[]),
               own_root(fns[0]))
        for name, fns in defs.items()}
    units.update({key: (spelt(fn), roots | klass) for key, (fn, roots) in helpers.items()})
    helper_names = {key.split(".", 1)[1]: key for key in helpers}
    seams = load_seam_map() if seams is None else seams
    unmapped = sorted(set(units) - set(seams))
    stale = sorted(set(seams) - set(units))
    unknown = sorted(n for n, label in seams.items() if label not in (*SEAM_LABELS, "core"))
    if unmapped or stale or unknown:
        err = SeamMapError(
            f"seam map disagrees with {coord_class.name}: unmapped {unmapped},"
            f" stale {stale}, unknown seam {unknown}. Give each new or renamed"
            f" method, and each coordinator.py helper handed the coordinator, its"
            f" seam in {SEAM_MAP_FILE.name} (#1539, #1686)")
        err.unmapped = tuple(unmapped)
        raise err
    buckets = {name: seams[name] for name in units}
    readers = {name: next((f for f in fns if _is_property(f)), fns[0])
               for name, fns in defs.items()}
    # A class-body name bound to a descriptor -- ``x = _view("_a")``,
    # ``x = property(lambda s: s._a)``, ``x = property(_get)`` -- is read as
    # what it names: the first name of each path its calls are handed, each
    # attribute its lambdas read off their first parameter, each method it
    # names; a path that starts at another descriptor reads what that one does.
    descriptors: dict[str, tuple[frozenset[str], frozenset[str]]] = {}
    for stmt in coord_class.body:
        if not isinstance(stmt, (ast.Assign, ast.AnnAssign)) or stmt.value is None:
            continue
        value, attrs, via = spell.visit(copy.deepcopy(stmt.value)), set(), set()
        for n in ast.walk(value):
            if isinstance(n, ast.Call):
                attrs |= {c for c in map(_path_root, [*n.args, *(k.value for k in n.keywords)])
                          if c}
            elif isinstance(n, ast.Lambda) and (first := [*n.args.posonlyargs, *n.args.args][:1]):
                attrs |= {r.attr for r in ast.walk(n.body) if isinstance(r, ast.Attribute)
                          and isinstance(r.value, ast.Name) and r.value.id == first[0].arg}
            elif isinstance(n, ast.Name) and n.id in methods:
                via.add(n.id)
        via |= attrs & set(methods)
        if attrs or via:
            for t in (stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]):
                if isinstance(t, ast.Name):
                    descriptors[t.id] = (frozenset(attrs - set(methods)), frozenset(via))
    for _ in descriptors:
        chained = {name: (frozenset().union(*(descriptors[a][0] if a in descriptors and a != name else {a} for a in attrs)),
                          via.union(*(descriptors[a][1] for a in attrs if a in descriptors)))
                   for name, (attrs, via) in descriptors.items()}
        if chained == descriptors:
            break
        descriptors = chained
    implicit = frozenset(n for n in methods if _is_dunder(n) and n not in _NOT_IMPLICIT)
    attr_hooks = implicit & _ATTR_HOOKS

    def callee_of(node: ast.AST, flow: StateFlow) -> str | None:
        """The unit ``node`` calls, or hands on uncalled, or None."""
        if isinstance(node, ast.Call):
            if (isinstance(node.func, ast.Attribute) and node.func.attr in methods
                    and flow.is_root(node.func.value)):
                return node.func.attr
            if (isinstance(node.func, ast.Name) and node.func.id in helper_names
                    and any(flow.is_root(a) for a in [*node.args, *(k.value for k in node.keywords)])):
                return helper_names[node.func.id]
            return None
        if (isinstance(node, ast.Attribute) and node.attr in methods
                and isinstance(node.ctx, ast.Load) and flow.is_root(node.value)):
            return node.attr   # a property read, or a bound method handed on
        if (isinstance(node, ast.Name) and node.id in helper_names
                and isinstance(node.ctx, ast.Load)):
            return helper_names[node.id]   # a helper handed on uncalled
        return None

    def scan(flow: StateFlow):
        """``("attr", name, stored)`` per state reference, ``("call", unit)`` per
        unit called or handed on, once per occurrence."""
        funcs = {id(n.func) for n in ast.walk(flow.fn) if isinstance(n, ast.Call)}
        through = {id(n.value) for n in ast.walk(flow.fn) if isinstance(n, ast.Attribute)}
        for node in ast.walk(flow.fn):
            if isinstance(node, ast.Attribute) and flow.is_root(node.value):
                if node.attr in descriptors:
                    attrs, via = descriptors[node.attr]
                    stored = isinstance(node.ctx, ast.Store)
                    yield from (("attr", a, stored) for a in attrs)
                    yield from (("call", u, False) for u in via)
                    continue
                if (node.attr not in methods and id(node) not in flow.hops
                        and not _is_dunder(node.attr)):
                    yield "attr", node.attr, isinstance(node.ctx, ast.Store)
                    yield from (("call", u, False) for u in attr_hooks)
                    continue
            if id(node) in funcs and not isinstance(node, ast.Call):
                continue
            if (callee := callee_of(node, flow)) is not None:
                yield "call", callee, False
            elif (implicit and isinstance(node, ast.expr) and id(node) not in through
                  and not isinstance(node, ast.Attribute) and flow.is_root(node)
                  and not isinstance(getattr(node, "ctx", None), ast.Store)):
                yield from (("call", u, False) for u in implicit)

    # A call hands its caller whatever escapes the callee (O19), priced at
    # the caller as the reads it is: one edge in place of k reads paid
    # 2(k-1) with nothing encapsulated, and a callee handing back the
    # coordinator itself (``_ctx_of``) made every read through it free. A
    # callee hands state on through its return value or a ``yield``, an
    # exception it raises or lets pass, and anything it leaves in an
    # argument (``out[k] = ``, ``out.append``, a callback called) or a
    # ``global``. The edge itself stays unless the callee is transparent --
    # it reads only what it hands on, stores nothing and calls only
    # transparent callees -- so a callee that computes, reads more than it
    # hands on or hands nothing on is still the edge it was, and handing
    # state on from one costs those reads on top. A parameter handed the
    # coordinator at any call site is the coordinator in the callee.
    escapes = dict.fromkeys(units, frozenset())
    left = dict.fromkeys(units, frozenset())
    raised = dict.fromkeys(units, frozenset())
    handed = {name: frozenset() for name in units}

    def called(node: ast.AST, flow: StateFlow) -> frozenset[str] | None:
        callee = callee_of(node, flow)
        if callee is None:
            return None
        return escapes[callee] | (frozenset() if isinstance(node, ast.Call)
                                  else {UNIT_REF + callee})

    def handed_back(node: ast.AST, flow: StateFlow) -> frozenset[str]:
        callee = callee_of(node, flow)
        return left[callee] if callee is not None else frozenset().union(
            *(left[r[len(UNIT_REF):]] for r in flow.carry(node.func) if r.startswith(UNIT_REF)))

    def flows(which: dict) -> dict[str, StateFlow]:
        return {name: StateFlow(which.get(name, fn), roots | handed[name], methods, called,
                                handed_back, descriptors, lambda u: escapes[u], roots)
                for name, (fn, roots) in units.items()}

    def coordinators(flow: StateFlow):
        """``(unit, parameter)`` for each parameter a call here hands the coordinator."""
        for node in ast.walk(flow.fn):
            if not isinstance(node, ast.Call):
                continue
            callee = callee_of(node, flow)
            func = node.func
            if (callee is None and node.args and (
                    (isinstance(func, ast.Name) and func.id == "partial")
                    or (isinstance(func, ast.Attribute) and func.attr == "partial"))):
                # ``partial(self.m, self)``: the call it binds, its arguments.
                func = node.args[0]
                node = ast.Call(func, node.args[1:], node.keywords)
            targets = ({callee} if callee is not None else
                       {r[len(UNIT_REF):] for r in flow.carry(func) if r.startswith(UNIT_REF)})
            for unit in targets:
                params = _params(readers.get(unit, units[unit][0]))
                fn = readers.get(unit, units[unit][0])
                positional = [p.arg for p in (*fn.args.posonlyargs, *fn.args.args)]
                unbound = (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                           and func.value.id in klass)
                if unit in methods and unit not in statics and not unbound and (
                        callee is None or isinstance(func, ast.Attribute)):
                    positional = positional[1:]
                for i, a in enumerate(node.args):
                    if isinstance(a, ast.Starred):
                        if flow.is_root(a.value):
                            yield from ((unit, p) for p in params)
                        break
                    if flow.is_root(a):
                        name = (positional[i] if i < len(positional)
                                else fn.args.vararg.arg if fn.args.vararg else None)
                        if name:
                            yield unit, name
                for k in node.keywords:
                    if flow.is_root(k.value):
                        if k.arg is None or k.arg not in params:
                            yield from ((unit, p) for p in params
                                        if k.arg is None or fn.args.kwarg and p == fn.args.kwarg.arg)
                        else:
                            yield unit, k.arg

    changed = True
    while changed:
        changed = False
        for name, flow in flows(readers).items():
            events = list(scan(flow))
            calls = {e[1] for e in events if e[0] == "call"}
            got_raised = flow.raised().union(*(raised[c] for c in calls))
            got_left = flow.left()
            got = (flow.returned() | got_raised, got_left, got_raised)
            if got != (escapes[name], left[name], raised[name]):
                escapes[name], left[name], raised[name] = got
                changed = True
        for name, flow in flows({}).items():
            for unit, param in coordinators(flow):
                if param not in handed[unit]:
                    handed[unit] |= {param}
                    changed = True
    transparent, callees = set(), {}
    for name, flow in flows(readers).items():
        events = list(scan(flow))
        callees[name] = {e[1] for e in events if e[0] == "call"}
        reads = {e[1] for e in events if e[0] == "attr"}
        out = escapes[name] | left[name]
        if out and reads <= out and not any(e[2] for e in events):
            transparent.add(name)
    while stale := {n for n in transparent if not callees[n] <= transparent}:
        transparent -= stale

    # An extraction makes each crossing name explicit once, however often it
    # is read: priced per occurrence, a local alias of a repeated read paid
    # for itself with nothing moved (O19). So the cut is distinct pairs.
    attr_refs: dict[str, set[str]] = defaultdict(set)     # attr -> buckets that reference it
    attr_owners: dict[str, set[str]] = defaultdict(set)   # attr -> buckets that store it
    call_pairs: set[tuple[str, str]] = set()              # (caller bucket, callee unit)
    call_edges = Counter()                                # (caller bucket, callee bucket) -> occurrences
    unresolved = []                                       # (unit, line, name) a unit's name no event read
    names = {*methods, *helper_names}
    for name, flow in flows({}).items():
        bucket = buckets[name]
        for kind, target, stored in scan(flow):
            if kind == "attr":
                attr_refs[target].add(bucket)
                if stored:
                    attr_owners[target].add(bucket)
                continue
            for attr in escapes[target] | left[target]:
                if attr != STATE_ESCAPE and not attr.startswith(UNIT_REF):
                    attr_refs[attr].add(bucket)
            if target not in transparent:
                call_pairs.add((bucket, target))
            call_edges[(bucket, buckets[target])] += 1
        for node in ast.walk(flow.fn):
            named = (node.attr if isinstance(node, ast.Attribute) and not flow.is_root(node.value)
                     else node.id if isinstance(node, ast.Name) and node.id in helper_names
                     and callee_of(node, flow) is None and not any(
                         isinstance(c, ast.Call) and c.func is node and callee_of(c, flow)
                         for c in ast.walk(flow.fn))
                     else node.value if isinstance(node, ast.Constant) else None)
            if named in names and not (isinstance(node, ast.Constant)
                                       and named in descriptors):
                unresolved.append((name, getattr(node, "lineno", 0), named))
    # A read by a name only known at run time may be any attribute: priced
    # as a read of each one a unit stores, so it is never cheaper than the
    # reads it stands for (O19). A store by one is listed, not owned.
    for name, flow in flows({}).items():
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
               and n.func.id in ("getattr", "hasattr") and len(n.args) >= 2
               and not isinstance(n.args[1], ast.Constant) and flow.is_root(n.args[0])
               for n in ast.walk(flow.fn)):
            for attr in list(attr_owners):
                attr_refs[attr].add(buckets[name])
    computed = sorted({(name, getattr(n, "lineno", 0)) for name, flow in flows({}).items()
                       for n in ast.walk(flow.fn) if isinstance(n, ast.Call)
                       and isinstance(n.func, ast.Name)
                       and n.func.id in ("getattr", "setattr", "hasattr", "delattr")
                       and len(n.args) >= 2 and not isinstance(n.args[1], ast.Constant)
                       and flow.is_root(n.args[0])})

    total_edges = sum(call_edges.values())
    cross_edges = sum(c for (a, b), c in call_edges.items() if a != b)

    seam_rows = []
    cut_costs = {}
    for label in SEAM_LABELS:
        owned = {attr for attr, owners in attr_owners.items() if label in owners}
        cross_attr_refs = 0
        for attr, referrers in attr_refs.items():
            inside = int(label in referrers)
            outside = len(referrers - {label})
            cross_attr_refs += outside if attr in owned else inside
        cross_method_refs = sum(
            1
            for caller, callee in call_pairs
            if (caller == label) != (buckets[callee] == label)
        )
        seam_rows.append(
            (label, sum(1 for b in buckets.values() if b == label), len(owned),
             cross_attr_refs, cross_method_refs, cross_attr_refs + cross_method_refs)
        )
        cut_costs[f"cut_{label}"] = cross_attr_refs + cross_method_refs

    return {
        "method_count": len(methods),
        "helper_count": len(helpers),
        "cut_costs": cut_costs,
        "seam_cut_total": sum(cut_costs.values()),
        "seam_rows": seam_rows,
        "internal_call_edges": total_edges,
        "cross_edges": cross_edges,
        "cross_seam_fraction": (cross_edges / total_edges) if total_edges else 0.0,
        "returned_state": escapes,
        "left_state": left,
        "raised_state": raised,
        "handed_coordinator": {n: v for n, v in handed.items() if v},
        "transparent": frozenset(transparent),
        "unresolved_unit_names": sorted(unresolved),
        "computed_names": computed,
    }


# ---------------------------------------------------------------------------
# the package index, the coordinator by role, and the member census
#
# Three rows below need to know which value IS the coordinator outside its own
# class: the seam cut (a module-level ``_helper(self, ...)`` carries methods'
# state out of the class, #1686), the private reach (pump_arbiter.py, boost.py
# and the surfaces read coordinator privates no row priced, #1738 arm b) and
# the attribute census (writes from outside the class vanished from it). They
# find it by ROLE -- a value the coordinator was passed into, stored into or
# constructed as -- never by a parameter's name: renaming ``coord`` to
# ``owner`` hid 232 statements from the pre-study's name-keyed prototype.

COORDINATOR_ENTITY_BASES = ("CoordinatorEntity",)
COORDINATOR_MODULE = "coordinator"
MUTATOR_METHODS = frozenset({
    "append", "extend", "insert", "pop", "remove", "clear", "update",
    "setdefault", "add", "discard", "popitem", "sort", "reverse",
})
PRIVATE_WRITE_WEIGHT = 3


def fn_params(fn: ast.AST) -> list[str]:
    a = fn.args  # type: ignore[attr-defined]
    return [p.arg for p in a.posonlyargs + a.args + a.kwonlyargs]


#: The nodes that bind a name to a value ``CoordinatorRoles`` can follow.
BINDING_NODES = (ast.Assign, ast.AnnAssign, ast.NamedExpr, ast.For, ast.AsyncFor, ast.comprehension)

#: What a value holds of the coordinator: ``True`` is the coordinator itself,
#: ``("each", x)`` a collection of ``x``, ``("map", x)`` a mapping onto ``x``,
#: ``("row", (x, y))`` a tuple by position. ``None`` holds none.
Shape = bool | tuple | None


def shape_element(shape: Shape) -> Shape:
    """What iterating a value of ``shape`` gives; a mapping gives its keys."""
    if not isinstance(shape, tuple) or shape[0] == "map":
        return None
    return shape[1] if shape[0] == "each" else first_shape(shape[1])


def first_shape(shapes) -> Shape:
    """The coordinator if any of ``shapes`` is it, else the first that holds it."""
    held = [x for x in shapes if x is not None]
    return True if True in held else held[0] if held else None


def row_shape(parts: list[Shape]) -> Shape:
    return ("row", tuple(parts)) if first_shape(parts) is not None else None


def annotation_shape(ann: ast.AST | None) -> Shape:
    """What an annotation says a value holds of the coordinator: bare, dotted or a string.

    ``list[C]`` is a collection of coordinators and ``Callable[[C], None]``
    holds none: only a value that is one is read as one (D7-s1-02).
    """
    if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
        try:
            return annotation_shape(ast.parse(ann.value, mode="eval").body)
        except SyntaxError:
            return None
    last = ann.id if isinstance(ann, ast.Name) else ann.attr if isinstance(ann, ast.Attribute) else None
    if last is not None:
        return last == COORDINATOR_CLASS_NAME or None
    if isinstance(ann, ast.BinOp):
        return first_shape([annotation_shape(ann.left), annotation_shape(ann.right)])
    if not isinstance(ann, ast.Subscript):
        return None
    head = ast.unparse(ann.value).rsplit(".", 1)[-1]
    arms = [annotation_shape(a) for a in (ann.slice.elts if isinstance(ann.slice, ast.Tuple) else [ann.slice])]
    if head in ("Optional", "Union"):
        return first_shape(arms)
    if head in ("Annotated", "Final", "ClassVar"):
        return arms[0]
    if head in ("Awaitable", "Coroutine"):
        return arms[-1]
    if head in ("tuple", "Tuple") and not ast.unparse(ann.slice).rstrip(")").endswith("..."):
        return row_shape(arms)
    held = arms[-1] if head in MAPPING_HEADS else arms[0] if head in COLLECTION_HEADS else None
    return None if held is None else ("map" if head in MAPPING_HEADS else "each", held)


class Package:
    """The integration's modules, functions, classes and import bindings.

    ``units`` is every function the role engine and the member census look
    inside: each module-level function and each class-body function, keyed by
    ``id(node)`` with its module, class and node. A def nested in one is part
    of its unit, as its closure is.
    """

    def __init__(self, trees: list[tuple[Path, ast.Module]]):
        self._base_keys: dict[tuple[str, str], list[tuple[str, str]]] = {}
        self.mods: dict[str, tuple[str, ast.Module]] = {}
        for path, tree in trees:
            mod = path.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", ".")
            self.mods[mod] = (str(path.relative_to(REPO_ROOT)), tree)
        self.top: dict[tuple[str, str], ast.AST] = {}
        self.classes: dict[tuple[str, str], ast.ClassDef] = {}
        self.units: dict[int, tuple[str, str | None, ast.AST]] = {}
        for mod, (_rel, tree) in self.mods.items():
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self.top[(mod, node.name)] = node
                    self.units[id(node)] = (mod, None, node)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    self.classes.setdefault((mod, node.name), node)
                    if node in tree.body:
                        self.top[(mod, node.name)] = node
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            self.units[id(item)] = (mod, node.name, item)
        self.sym_bind, self.mod_bind = import_bindings(self.mods, self.top)

    def resolve(self, mod: str, name: str) -> tuple[str, str]:
        """``(defining module, name)`` of what ``name`` is bound to in ``mod``."""
        seen = set()
        while (mod, name) not in self.top and (mod, name) in self.sym_bind \
                and (mod, name) not in seen:
            seen.add((mod, name))
            mod, name = self.sym_bind[(mod, name)]
        return mod, name

    def base_keys(self, key: tuple[str, str]) -> list[tuple[str, str]]:
        """The in-package classes ``key`` derives from, nearest first. Remembered on this package, whose
        class table is complete once built: a census asks millions of times."""
        if key not in self._base_keys:
            self._base_keys[key] = self._walk_bases(key)
        return list(self._base_keys[key])

    def _walk_bases(self, key: tuple[str, str]) -> list[tuple[str, str]]:
        out, todo = [], [key]
        while todo:
            mod, name = todo.pop(0)
            cls = self.classes.get((mod, name))
            if cls is None:
                continue
            for base in cls.bases:
                while isinstance(base, ast.Subscript):
                    base = base.value
                if isinstance(base, ast.Name):
                    found = self.resolve(mod, base.id)
                elif isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name) \
                        and (mod, base.value.id) in self.mod_bind:
                    found = (self.mod_bind[(mod, base.value.id)], base.attr)
                else:
                    continue
                if found in self.classes and found not in out and found != key:
                    out.append(found)
                    todo.append(found)
        return out

    def family(self, key: tuple[str, str]) -> set[tuple[str, str]]:
        """``key``, its in-package bases and every in-package subclass."""
        out = {key, *self.base_keys(key)}
        out |= {k for k in self.classes if key in self.base_keys(k)}
        return out

    def external_bases(self, key: tuple[str, str]) -> set[str]:
        """Last names of the bases ``key`` or its in-package bases take from outside."""
        names = set()
        for mod, name in [key, *self.base_keys(key)]:
            for base in self.classes[(mod, name)].bases:
                while isinstance(base, ast.Subscript):
                    base = base.value
                last = base.id if isinstance(base, ast.Name) else \
                    base.attr if isinstance(base, ast.Attribute) else None
                if last and self.resolve(mod, last) not in self.classes:
                    names.add(last)
        return names

    def callee(self, mod: str, cls: str | None, self_name: str | None,
               call: ast.Call) -> tuple[ast.AST, int] | None:
        """The package function ``call`` runs and how many leading params it binds.

        A module-level function and a ``@staticmethod`` bind none; a class (its
        ``__init__``) and a ``self.m(...)`` method bind one. Anything the AST cannot place -- a
        call on an untyped value, ``super()`` -- is None.
        """
        f = call.func
        target = None
        if isinstance(f, ast.Name):
            target = self.resolve(mod, f.id)
        elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
            if (mod, f.value.id) in self.mod_bind:
                target = self.resolve(self.mod_bind[(mod, f.value.id)], f.attr)
            elif cls is not None and f.value.id == self_name:
                for owner in [(mod, cls), *self.base_keys((mod, cls))]:
                    for item in self.classes[owner].body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                                and item.name == f.attr:
                            return item, 0 if _is_static(item) else 1
                return None
        return self.entry(target) if target else None

    def entry(self, target: tuple[str, str]) -> tuple[ast.AST, int] | None:
        """The function a call of the top-level symbol ``target`` runs, as ``callee`` gives it."""
        node = self.top.get(target)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return node, 0
        if isinstance(node, ast.ClassDef):
            for owner in [target, *self.base_keys(target)]:
                for item in self.classes[owner].body:
                    if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                        return item, 1
        return None


def import_bindings(mods: dict[str, tuple[str, ast.Module]],
                    top: dict[tuple[str, str], ast.AST] | None = None,
                    ) -> tuple[dict[tuple[str, str], tuple[str, str]], dict[tuple[str, str], str]]:
    """``(symbol bindings, module bindings)`` every relative or absolute package import makes.

    ``from .m import *`` binds each public top-level name of ``m`` (#1738's
    tenth defect: the screen called 42 live constants dead under a star
    import, because nothing bound them). Absolute ``custom_components.heatpump_optimizer``
    imports resolve identically (D7-k1-4).
    """
    sym_bind: dict[tuple[str, str], tuple[str, str]] = {}
    mod_bind: dict[tuple[str, str], str] = {}
    for mod, (_rel, tree) in mods.items():
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.asname and _is_package_dotted(alias.name):
                        sub = alias.name[len(PACKAGE_DOTTED) + 1:] or "__init__"
                        if sub in mods:
                            mod_bind[(mod, alias.asname)] = sub
                continue
            if not isinstance(node, ast.ImportFrom):
                continue
            src = _normalized_import_from(node, mod)
            if src is None:
                continue
            for alias in node.names:
                if alias.name == "*":
                    if src in mods:
                        for name in top_level_names(mods[src][1]):
                            if not name.startswith("_"):
                                sym_bind[(mod, name)] = (src, name)
            for bound, (src, name) in imported_symbols(node, mod, mods).items():
                if name is None:
                    mod_bind[(mod, bound)] = src
                else:
                    sym_bind[(mod, bound)] = (src, name)
    return sym_bind, mod_bind


def imported_symbols(node: ast.ImportFrom, mod: str, mods: Collection[str]
                     ) -> dict[str, tuple[str, str | None]]:
    """name -> ``(module, symbol)`` each package ``from`` import binds; symbol ``None`` for a module."""
    src = _normalized_import_from(node, mod)
    out: dict[str, tuple[str, str | None]] = {}
    for alias in node.names if src is not None else ():
        target = f"{src}.{alias.name}" if src else alias.name
        if alias.name != "*":
            out[alias.asname or alias.name] = \
                (target, None) if target in mods else (src or "__init__", alias.name)
    return out


def scope_imports(fn: ast.AST, mod: str, mods: Collection[str]) -> dict[str, tuple[tuple[str, str | None], ...]]:
    """name -> ``(module, symbol)`` of what the imports in ``fn``'s own body bind it to; symbol ``None`` for a module.

    A nested function, class or lambda is a scope of its own. Every import of
    a name counts, since the branch that ran is unknown.
    """
    out: dict[str, tuple[tuple[str, str | None], ...]] = {}
    stack: list[ast.AST] = list(fn.body)  # type: ignore[attr-defined]
    while stack:
        cur = stack.pop()
        if isinstance(cur, ast.ImportFrom):
            for bound, found in imported_symbols(cur, mod, mods).items():
                out[bound] = (*out.get(bound, ()), found)
        elif not isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            stack.extend(ast.iter_child_nodes(cur))
    return out


def _walk_unit(fn: ast.AST):
    """``ast.walk`` over one unit, not descending into a nested class."""
    todo = [fn]
    while todo:
        node = todo.pop()
        yield node
        if node is fn or not isinstance(node, ast.ClassDef):
            todo.extend(ast.iter_child_nodes(node))


def _is_classmethod(fn: ast.AST) -> bool:
    return any(isinstance(d, ast.Name) and d.id == "classmethod"
               for d in getattr(fn, "decorator_list", []))


def _is_property(fn: ast.AST) -> bool:
    return any((isinstance(d, ast.Name) and d.id in ("property", "cached_property"))
               or (isinstance(d, ast.Attribute) and d.attr == "cached_property")
               for d in getattr(fn, "decorator_list", []))


IDENTITY_CALLS = (("dataclasses", "replace"), ("copy", "copy"), ("copy", "deepcopy"))


class ReceiverTypes:
    """The in-package classes a receiver holds, where the source says so (D7-s3-01).

    A type is a frozenset of class keys; ``None`` is a value the AST cannot
    type, and an empty set one only ever ``None``. What types a value: an
    annotation naming in-package classes (``K``, ``"K"``, ``K | None``,
    ``Optional[K]``, ``Self``), a call of a class, a call of a function or
    method whose return annotation does, and an instance attribute EVERY store
    of which types -- a class-body field or annotation, ``self.a = v`` in the
    class family, ``x.a = v`` and ``setattr(x, "a", v)`` anywhere whose
    receiver types into the family. One untyped store, or a store on an
    untyped receiver, leaves the attribute untyped; a local is typed only when
    every binding of its name in the unit is, and an unannotated parameter
    only when every call reaching its function is placed and passes a typed
    argument (archscore's B3b: an extraction into unannotated parameters would
    otherwise hide a dead member behind them).

    Two choices are stated rather than measured. Annotations are trusted, as
    a type checker trusts them; and a store through a COMPUTED name
    (``setattr(x, name, v)``, ``x.__dict__[k] = v``) is outside the census --
    its sites print beside the name-kept list, so the boundary has a size. A
    ``Protocol`` types what its members return but reaches no implementer,
    which does not derive from it; and an untyped local's ``x.m(...)`` runs
    ``m`` when one class alone defines it, the census's own ``unique`` rule.
    """

    def __init__(self, pkg: Package):
        self.pkg = pkg
        self._attr: dict[tuple[tuple[str, str], str], frozenset | None] = {}
        self._local: dict[tuple[int, str], frozenset | None] = {}
        self._busy: set[tuple] = set()
        self._fam: dict[tuple[str, str], set[tuple[str, str]]] = {}
        # Each node's innermost unit, so a store is typed where it is written.
        self.owner: dict[int, int] = {}
        for fid, (_m, _c, fn) in sorted(pkg.units.items(), key=lambda kv: -span_loc(kv[1][2])):
            for n in ast.walk(fn):
                self.owner[id(n)] = fid
        # attr -> (unit, module, receiver, "val" | "ann" | "?", value or annotation)
        self.stores: dict[str, list[tuple[int | None, str, ast.AST, str, ast.AST | None]]] = \
            defaultdict(list)
        self.computed: list[tuple[str, int]] = []
        self.binds: dict[int, dict[str, list[tuple[str, ast.AST | None]]]] = {}
        for mod, (rel, tree) in pkg.mods.items():
            for n in ast.walk(tree):
                fid = self.owner.get(id(n))
                if isinstance(n, (ast.Assign, ast.AnnAssign)):
                    for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                        if isinstance(t, ast.Attribute):
                            if isinstance(n, ast.AnnAssign):
                                self.stores[t.attr].append((fid, mod, t.value, "ann", n.annotation))
                            else:
                                self.stores[t.attr].append((fid, mod, t.value, "val", n.value))
                        elif isinstance(t, (ast.Tuple, ast.List)):
                            # ``x.a, x.b = v, w`` stores ``v`` in ``a``, as ``bindings`` pairs names.
                            paired: dict[int, ast.AST] = {}
                            if isinstance(n.value, (ast.Tuple, ast.List)) \
                                    and len(n.value.elts) == len(t.elts) \
                                    and not any(isinstance(x, ast.Starred)
                                                for x in (*t.elts, *n.value.elts)):
                                paired = {id(x): v for x, v in zip(t.elts, n.value.elts)}
                            for x in ast.walk(t):
                                if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store):
                                    v = paired.get(id(x))
                                    self.stores[x.attr].append(
                                        (fid, mod, x.value, "?" if v is None else "val", v))
                        elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Attribute) \
                                and t.value.attr == "__dict__":
                            self.computed.append((rel, n.lineno))
                elif isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Attribute):
                    self.stores[n.target.attr].append((fid, mod, n.target.value, "?", None))
                elif isinstance(n, (ast.For, ast.AsyncFor, ast.With, ast.AsyncWith,
                                    ast.comprehension)):
                    targets = [n.target] if not isinstance(n, (ast.With, ast.AsyncWith)) else \
                        [i.optional_vars for i in n.items if i.optional_vars is not None]
                    for t in targets:
                        for x in ast.walk(t):
                            if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store):
                                self.stores[x.attr].append((fid, mod, x.value, "?", None))
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                        and n.func.id == "setattr" and len(n.args) >= 3:
                    if isinstance(n.args[1], ast.Constant) and isinstance(n.args[1].value, str):
                        self.stores[n.args[1].value].append((fid, mod, n.args[0], "val", n.args[2]))
                    else:
                        self.computed.append((rel, n.lineno))
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                        and n.func.attr == "update" and isinstance(n.func.value, ast.Attribute) \
                        and n.func.value.attr == "__dict__":
                    self.computed.append((rel, n.lineno))
        self.computed.sort()
        # Calls returning their first argument's class: dataclasses.replace, copy.
        self.same: set[tuple[str, ...]] = set()
        for mod, (_rel, tree) in pkg.mods.items():
            for n in tree.body:
                for alias in getattr(n, "names", ()) if isinstance(n, (ast.Import, ast.ImportFrom)) \
                        else ():
                    bound = alias.asname or alias.name
                    if isinstance(n, ast.ImportFrom) and n.level == 0 \
                            and (n.module, alias.name) in IDENTITY_CALLS:
                        self.same.add((mod, bound))
                    elif isinstance(n, ast.Import):
                        self.same.update((mod, bound, f) for m, f in IDENTITY_CALLS
                                         if m == alias.name)
        # The method names exactly one class defines and no class holds as a field.
        defs: dict[str, list[tuple[str, ast.AST, tuple[str, str]]]] = defaultdict(list)
        held = set(self.stores)
        for key, cls in pkg.classes.items():
            for item in cls.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    defs[item.name].append((key[0], item, key))
                elif isinstance(item, (ast.Assign, ast.AnnAssign)):
                    held.update(t.id for t in (item.targets if isinstance(item, ast.Assign)
                                               else [item.target]) if isinstance(t, ast.Name))
        self.sole = {name: d[0] for name, d in defs.items() if len(d) == 1 and name not in held}
        # Every call the AST places, by callee; a callee whose name is loaded
        # anywhere but as one of those calls escapes, and its parameters stay
        # as their annotations say.
        self.callers: dict[int, list[tuple[int, str, ast.Call, int]]] = defaultdict(list)
        loads: Counter = Counter()
        for fid, (mod, cls, fn) in pkg.units.items():
            params = fn_params(fn)
            sn = params[0] if cls is not None and params and not _is_static(fn) else None
            for n in _walk_unit(fn):
                if isinstance(n, ast.Call):
                    hit = pkg.callee(mod, cls, sn, n)
                    if hit is not None and id(hit[0]) in pkg.units:
                        self.callers[id(hit[0])].append((fid, mod, n, hit[1]))
        for mod, (_rel, tree) in pkg.mods.items():
            for n in ast.walk(tree):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                    loads[n.id] += 1
                elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
                    loads[n.attr] += 1
        self.closed = {callee for callee, sites in self.callers.items()
                       if loads[pkg.units[callee][2].name] == len(sites)}

    # -- classes and annotations ------------------------------------------

    def family(self, key: tuple[str, str]) -> set[tuple[str, str]]:
        if key not in self._fam:
            self._fam[key] = self.pkg.family(key)
        return self._fam[key]

    def class_of(self, mod: str, e: ast.AST) -> tuple[str, str] | None:
        """The in-package class ``e`` names in ``mod`` (``K`` or ``m.K``)."""
        key = None
        if isinstance(e, ast.Name):
            key = self.pkg.resolve(mod, e.id)
        elif isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) \
                and (mod, e.value.id) in self.pkg.mod_bind:
            key = self.pkg.resolve(self.pkg.mod_bind[(mod, e.value.id)], e.attr)
        return key if key in self.pkg.classes else None

    def ann(self, mod: str, node: ast.AST | None, cls: tuple[str, str] | None = None
            ) -> frozenset | None:
        if node is None:
            return None
        if isinstance(node, ast.Constant):
            if node.value is None:
                return frozenset()
            if isinstance(node.value, str):
                try:
                    return self.ann(mod, ast.parse(node.value, mode="eval").body, cls)
                except SyntaxError:
                    return None
            return None
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            return self._union([self.ann(mod, node.left, cls), self.ann(mod, node.right, cls)])
        if isinstance(node, ast.Subscript):
            head = node.value.attr if isinstance(node.value, ast.Attribute) else \
                node.value.id if isinstance(node.value, ast.Name) else None
            arms = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
            if head in ("Optional", "Union"):
                return self._union([self.ann(mod, a, cls) for a in arms])
            return None
        if isinstance(node, ast.Name) and node.id == "Self" and cls is not None:
            return frozenset({cls})
        key = self.class_of(mod, node)
        return None if key is None else frozenset({key})

    @staticmethod
    def _union(parts: list[frozenset | None]) -> frozenset | None:
        if any(p is None for p in parts):
            return None
        return frozenset().union(*parts)

    def protocol(self, key: tuple[str, str]) -> bool:
        """A ``Protocol`` types what its members return, but reaches no
        implementer: those do not derive from it."""
        return "Protocol" in self.pkg.external_bases(key)

    def descriptor(self, mod: str, value: ast.AST) -> str | None:
        """The name a class-body ``a = f("n")`` reads, where ``f -> property``.

        The coordinator's facades: a view (``_view("n")``) reads the
        instance's ``n``; a hub (``_hub("a")``, its own name) reads that field
        of the context it holds in ``STATE_CONTEXT_ATTR``.
        """
        if not isinstance(value, ast.Call) or not value.args \
                or not isinstance(value.args[0], ast.Constant) \
                or not isinstance(value.args[0].value, str):
            return None
        sigs = self.signatures(value, None, mod)
        if not sigs or not all(isinstance(fn.returns, ast.Name) and fn.returns.id == "property"
                               for _m, fn, _c in sigs):
            return None
        return value.args[0].value

    def method(self, key: tuple[str, str], name: str) -> tuple[tuple[str, str], ast.AST] | None:
        """``name`` as ``key`` defines or inherits it in the package."""
        for owner in [key, *self.pkg.base_keys(key)]:
            for item in self.pkg.classes[owner].body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == name:
                    return owner, item
        return None

    def returns(self, key: tuple[str, str], name: str, recv: tuple[str, str]) -> frozenset | None:
        hit = self.method(key, name)
        return None if hit is None else self.ann(hit[0][0], hit[1].returns, recv)

    # -- attributes, locals, expressions ----------------------------------

    def attr(self, key: tuple[str, str], name: str) -> frozenset | None:
        """What attribute ``name`` of a ``key`` instance holds."""
        memo = (key, name)
        if memo in self._attr:
            return self._attr[memo]
        if memo in self._busy:
            return None
        self._busy.add(memo)
        fam = self.family(key)
        parts: list[frozenset | None] = []
        for owner in sorted(fam):
            omod = owner[0]
            if name == "coordinator":
                # ``CoordinatorEntity[C]`` declares ``coordinator: C`` upstream.
                parts += [self.ann(omod, b.slice, owner) for b in self.pkg.classes[owner].bases
                          if isinstance(b, ast.Subscript)
                          and ast.unparse(b.value).rsplit(".", 1)[-1] == "CoordinatorEntity"]
            for item in self.pkg.classes[owner].body:
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name) \
                        and item.target.id == name:
                    parts.append(self.ann(omod, item.annotation, owner))
                elif isinstance(item, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == name for t in item.targets):
                    reads = self.descriptor(omod, item.value)
                    parts.append(self.expr(item.value, None, omod) if reads is None else
                                 self.attr(key, reads) if reads != name else
                                 self._on(self.attr(key, STATE_CONTEXT_ATTR),
                                          lambda k: self.attr(k, name)))
                elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                        and item.name == name:
                    parts.append(self.ann(omod, item.returns, owner) if _is_property(item) else None)
        for fid, mod, recv, kind, value in self.stores.get(name, ()):
            where = self.expr(recv, fid, mod)
            if where is None:
                parts.append(None)
            elif where & fam:
                parts.append(self.ann(mod, value) if kind == "ann" else
                             self.expr(value, fid, mod) if kind == "val" else None)
            if parts and parts[-1] is None:
                break
        out = self._union(parts) if parts else None
        self._busy.discard(memo)
        self._attr[memo] = out
        return out

    def bindings(self, fid: int) -> dict[str, list[tuple[str, ast.AST | None]]]:
        """name -> how unit ``fid`` binds it: self, cls, ``ann`` A, ``val`` V, or ``?``.

        A nested class is its own unit, so its body is not walked here.
        """
        if fid in self.binds:
            return self.binds[fid]
        mod, cls, fn = self.pkg.units[fid]
        out: dict[str, list[tuple[str, ast.AST | None]]] = defaultdict(list)
        handled: set[int] = set()
        for n in _walk_unit(fn):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                a = n.args
                params = a.posonlyargs + a.args + a.kwonlyargs
                for i, p in enumerate(params):
                    if n is fn and i == 0 and cls is not None and not _is_static(fn):
                        out[p.arg].append(("cls" if _is_classmethod(fn) else "self", None))
                    elif n is fn and p.annotation is None and fid in self.closed \
                            and not _is_static(fn) and not _is_classmethod(fn):
                        out[p.arg].append(("param", (i, p.arg)))
                    elif isinstance(n, ast.Lambda) or p.annotation is None:
                        out[p.arg].append(("?", None))
                    else:
                        out[p.arg].append(("ann", p.annotation))
                for p in (a.vararg, a.kwarg):
                    if p is not None:
                        out[p.arg].append(("?", None))
                if n is not fn and not isinstance(n, ast.Lambda):
                    out[n.name].append(("?", None))
            elif isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        out[t.id].append(("val", n.value))
                        handled.add(id(t))
                    elif isinstance(t, (ast.Tuple, ast.List)) \
                            and all(isinstance(x, ast.Name) for x in t.elts):
                        pairs = isinstance(n.value, (ast.Tuple, ast.List)) \
                            and len(n.value.elts) == len(t.elts)
                        if not pairs and not isinstance(n.value, ast.Call):
                            continue
                        for k, x in enumerate(t.elts):
                            out[x.id].append(("val", n.value.elts[k]) if pairs else
                                             ("unpack", (n.value, k, len(t.elts))))
                            handled.add(id(x))
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                out[n.target.id].append(("ann", n.annotation))
                handled.add(id(n.target))
            elif isinstance(n, ast.NamedExpr):
                out[n.target.id].append(("val", n.value))
                handled.add(id(n.target))
            elif isinstance(n, ast.ExceptHandler) and n.name:
                out[n.name].append(("?", None))
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for alias in n.names:
                    out[(alias.asname or alias.name).split(".")[0]].append(("import", None))
            elif isinstance(n, (ast.Global, ast.Nonlocal)):
                for name in n.names:
                    out[name].append(("?", None))
            elif isinstance(n, ast.ClassDef):
                out[n.name].append(("?", None))
            elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
                out[n.name].append(("?", None))
            elif isinstance(n, ast.MatchMapping) and n.rest:
                out[n.rest].append(("?", None))
        for n in _walk_unit(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)) \
                    and id(n) not in handled:
                out[n.id].append(("?", None))
        self.binds[fid] = out
        return out

    def local(self, fid: int, name: str) -> frozenset | None:
        memo = (fid, name)
        if memo in self._local:
            return self._local[memo]
        if memo in self._busy:
            return None
        binds = self.bindings(fid).get(name)
        if not binds:
            return None
        self._busy.add(memo)
        mod, cls, _fn = self.pkg.units[fid]
        parts = []
        for kind, node in binds:
            if kind == "self":
                parts.append(frozenset({(mod, cls)}))
            elif kind == "cls":
                parts.append(None)
            elif kind == "ann":
                parts.append(self.ann(mod, node, (mod, cls) if cls else None))
            elif kind == "val":
                parts.append(self.expr(node, fid, mod))
            elif kind == "unpack":
                parts.append(self.unpacked(*node, fid, mod))
            elif kind == "param":
                parts.append(self.argument(fid, *node))
            else:
                parts.append(None)
            if parts[-1] is None:
                break
        out = self._union(parts)
        self._busy.discard(memo)
        self._local[memo] = out
        return out

    def expr(self, e: ast.AST, fid: int | None, mod: str) -> frozenset | None:
        """The classes expression ``e`` evaluates to, in unit ``fid`` of ``mod``."""
        if isinstance(e, ast.Constant):
            return frozenset() if e.value is None else None
        if isinstance(e, ast.Name):
            if fid is not None and self.bindings(fid).get(e.id):
                return self.local(fid, e.id)
            key = self.class_of(mod, e)   # a class object: its members are the class's
            return frozenset({key}) if key is not None else None
        if isinstance(e, ast.Attribute):
            return self._on(self.expr(e.value, fid, mod), lambda k: self.attr(k, e.attr))
        if isinstance(e, (ast.Await, ast.NamedExpr)):
            return self.expr(e.value, fid, mod)
        if isinstance(e, ast.IfExp):
            return self._union([self.expr(e.body, fid, mod), self.expr(e.orelse, fid, mod)])
        if isinstance(e, ast.BoolOp) and isinstance(e.op, ast.Or):
            return self._union([self.expr(v, fid, mod) for v in e.values])
        if not isinstance(e, ast.Call):
            return None
        f = e.func
        if isinstance(f, ast.Name) and f.id == "getattr" and len(e.args) >= 2 \
                and isinstance(e.args[1], ast.Constant) and isinstance(e.args[1].value, str):
            name = e.args[1].value
            got = self._on(self.expr(e.args[0], fid, mod), lambda k: self.attr(k, name))
            return got if len(e.args) == 2 else self._union([got, self.expr(e.args[2], fid, mod)])
        if isinstance(f, ast.Name) and fid is not None and self.bindings(fid).get(f.id):
            fmod, fcls, _fn = self.pkg.units[fid]
            return frozenset({(fmod, fcls)}) \
                if self.bindings(fid)[f.id] == [("cls", None)] else None
        if e.args and ((isinstance(f, ast.Name) and (mod, f.id) in self.same)
                       or (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                           and (mod, f.value.id, f.attr) in self.same)):
            return self.expr(e.args[0], fid, mod)   # replace(x, ...), copy(x): x's class
        key = self.class_of(mod, f)
        if key is not None:
            return frozenset({key})
        sigs = self.signatures(e, fid, mod)
        return None if sigs is None else \
            self._union([self.ann(m, fn.returns, c) for m, fn, c in sigs])

    def signatures(self, e: ast.Call, fid: int | None, mod: str
                   ) -> list[tuple[str, ast.AST, tuple[str, str] | None]] | None:
        """``(module, def, Self class)`` of each package function call ``e`` may run.

        An untyped parameter or local's ``x.m(...)`` runs ``m`` when exactly
        one class defines it and no class stores a field of that name: the
        census's own ``unique`` rule, applied to the call's result. Never on a
        module or an attribute chain, where ``np.empty`` would read as a
        package method.
        """
        f = e.func
        if isinstance(f, ast.Name):
            if fid is not None and self.bindings(fid).get(f.id):
                return None
            target = self.pkg.resolve(mod, f.id)
            node = self.pkg.top.get(target)
            return [(target[0], node, None)] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                else None
        if not isinstance(f, ast.Attribute):
            return None
        local = isinstance(f.value, ast.Name) and fid is not None \
            and bool(self.bindings(fid).get(f.value.id))
        owner = None if local else self.class_of(mod, f.value)
        if owner is not None:
            hit = self.method(owner, f.attr)
            return None if hit is None else [(hit[0][0], hit[1], owner)]
        if not local and isinstance(f.value, ast.Name) and (mod, f.value.id) in self.pkg.mod_bind:
            target = self.pkg.resolve(self.pkg.mod_bind[(mod, f.value.id)], f.attr)
            node = self.pkg.top.get(target)
            return [(target[0], node, None)] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                else None
        base = self.expr(f.value, fid, mod)
        if not base:
            # A parameter or local of this unit, not a module or an attribute chain.
            binds = self.bindings(fid).get(f.value.id, ()) if local else ()
            return [self.sole[f.attr]] if f.attr in self.sole and binds \
                and all(kind != "import" for kind, _n in binds) else None
        out = []
        for k in sorted(base):
            hit = self.method(k, f.attr)
            if hit is None:
                return None
            out.append((hit[0][0], hit[1], k))
        return out

    def argument(self, fid: int, index: int, name: str) -> frozenset | None:
        """An unannotated parameter: what every call the AST places passes it.

        Only for a callee nothing reaches but those calls (``closed``), so no
        caller is unseen; a missing argument takes the default, and a starred
        one, or a call that passes nothing a default does not cover, is untyped.
        """
        fn = self.pkg.units[fid][2]
        a = fn.args  # type: ignore[attr-defined]
        positional = a.posonlyargs + a.args
        defaults = dict(zip([p.arg for p in positional][len(positional) - len(a.defaults):],
                            a.defaults))
        defaults.update({p.arg: d for p, d in zip(a.kwonlyargs, a.kw_defaults) if d is not None})
        parts: list[frozenset | None] = []
        for cfid, cmod, call, skip in self.callers.get(fid, ()):
            if any(isinstance(x, ast.Starred) for x in call.args) \
                    or any(k.arg is None for k in call.keywords):
                return None
            pos = index - skip
            given = call.args[pos] if 0 <= pos < len(call.args) and index < len(positional) else \
                next((k.value for k in call.keywords if k.arg == name), None)
            if given is not None:
                parts.append(self.expr(given, cfid, cmod))
            elif name in defaults:
                parts.append(self.expr(defaults[name], None, self.pkg.units[fid][0]))
            else:
                return None
            if parts[-1] is None:
                return None
        return self._union(parts) if parts else None

    def unpacked(self, call: ast.Call, index: int, arity: int, fid: int, mod: str
                 ) -> frozenset | None:
        """Element ``index`` of a call returning ``tuple[...]`` of ``arity`` elements."""
        sigs = self.signatures(call, fid, mod)
        if sigs is None:
            return None
        parts = []
        for m, fn, c in sigs:
            r = fn.returns
            if isinstance(r, ast.Constant) and isinstance(r.value, str):
                try:
                    r = ast.parse(r.value, mode="eval").body
                except SyntaxError:
                    return None
            head = r.value.id if isinstance(r, ast.Subscript) and isinstance(r.value, ast.Name) \
                else None
            elts = r.slice.elts if head in ("tuple", "Tuple") and isinstance(r.slice, ast.Tuple) \
                else []
            if len(elts) != arity or any(isinstance(x, ast.Constant) and x.value is Ellipsis
                                         for x in elts):
                return None
            parts.append(self.ann(m, elts[index], c))
        return self._union(parts)

    @staticmethod
    def _on(base: frozenset | None, step) -> frozenset | None:
        if not base:
            return None
        parts = [step(k) for k in sorted(base)]
        return ReceiverTypes._union(parts)


class CoordinatorRoles:
    """Which values in the package are the coordinator, found by role.

    Seeds: ``self`` in the coordinator's own methods (and in-package bases,
    D7-k1-27); a value an annotation or a ``cast`` says holds the coordinator
    (``annotation_shape``); ``self.coordinator`` (or ``ent.coordinator`` on a
    typed ``CoordinatorEntity`` subclass); ``entry.runtime_data``; and a call
    of the class itself. Then to a fixpoint: what a package function returns,
    by its annotation or else its ``return`` statements; what a loop, a
    comprehension or an unpacking takes out of a collection (D7-s1-02). The
    fixpoint also takes a parameter of any package function a coordinator value
    is passed into, and any ``self.X`` a class stores one into.

    A call reaches its function by name, through ``partial`` /
    ``async_add_executor_job`` (D7-k1-5), on a receiver ``ReceiverTypes``
    types, on a module bound by a dynamic import, or through a local bound to
    functions. Not through a parameter or a table that holds functions
    (``view(coord)``), nor into a store on an object that is not ``self``.
    """

    def __init__(self, pkg: Package, types: ReceiverTypes | None = None):
        self.pkg = pkg
        self._types = types
        self.params: dict[int, set[str]] = defaultdict(set)
        self.returns: dict[int, Shape] = {}
        self.slots: set[tuple[str, str, str]] = set()
        self.coord_methods: set[int] = set()
        self._env: dict[int, dict[str, Shape]] = {}
        self._spelt: dict[int, ast.AST] = {}
        #: Per unit, the nodes the engine reads: those that bind a name, and the calls.
        self._binding: dict[int, list[ast.AST]] = {}
        self._calls: dict[int, list[ast.Call]] = {}
        self._targets: dict[int, list[tuple[ast.AST, int, ast.Call]]] = {}
        self._il = {mod: _importlib_aliases(tree) for mod, (_rel, tree) in pkg.mods.items()}
        for (mod, name), cls in pkg.classes.items():
            if name == COORDINATOR_CLASS_NAME:
                for owner in [(mod, name), *pkg.base_keys((mod, name))]:
                    for item in pkg.classes[owner].body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            self.coord_methods.add(id(item))
                            if fn_params(item) and not _is_static(item):
                                self.params[id(item)].add(fn_params(item)[0])
            if set(COORDINATOR_ENTITY_BASES) & pkg.external_bases((mod, name)):
                self.slots.add((mod, name, "coordinator"))
        for fid, (_mod, _cls, fn) in pkg.units.items():
            nodes = list(ast.walk(fn))
            self._binding[fid] = [n for n in nodes if isinstance(n, BINDING_NODES)]
            self._calls[fid] = [n for n in nodes if isinstance(n, ast.Call)]
            a = fn.args  # type: ignore[attr-defined]
            self.params[fid].update(p.arg for p in a.posonlyargs + a.args + a.kwonlyargs
                                    if annotation_shape(p.annotation) is True)
        self._propagate()

    @property
    def types(self) -> ReceiverTypes:
        if self._types is None:
            self._types = ReceiverTypes(self.pkg)
        return self._types

    def self_name(self, fid: int) -> str | None:
        mod, cls, fn = self.pkg.units[fid]
        params = fn_params(fn)
        return params[0] if cls is not None and params and not _is_static(fn) else None

    def spelt(self, fid: int) -> ast.AST:
        """Unit ``fid`` with each constant spelling of a member access read as the access (``_OneSpelling``)."""
        if fid not in self._spelt:
            fn = copy.deepcopy(self.pkg.units[fid][2])
            self._spelt[fid] = ast.fix_missing_locations(_OneSpelling(COORDINATOR_CLASS_NAME).visit(fn))
        return self._spelt[fid]

    def _is_entity_expr(self, e: ast.AST, fid: int) -> bool:
        mod, _cls, _fn = self.pkg.units[fid]
        owners = self.types.expr(e, fid, mod)
        if not owners:
            return False
        return any(
            set(COORDINATOR_ENTITY_BASES) & self.pkg.external_bases(k)
            for k in owners if k in self.pkg.classes
        )

    def is_coord(self, e: ast.AST, roots: set[str], fid: int) -> bool:
        if isinstance(e, ast.Name):
            return e.id in roots
        return self.shape(e, fid) is True

    def shape(self, e: ast.AST, fid: int) -> Shape:
        """What expression ``e`` of unit ``fid`` holds of the coordinator."""
        if isinstance(e, ast.Name):
            return self.env(fid).get(e.id)
        if isinstance(e, ast.Attribute):
            return self._attribute_shape(e, fid) if isinstance(e.ctx, ast.Load) else None
        if isinstance(e, ast.Call):
            return self._call_shape(e, fid)
        if isinstance(e, (ast.Await, ast.NamedExpr)):
            return self.shape(e.value, fid)
        if isinstance(e, ast.IfExp):
            return first_shape([self.shape(e.body, fid), self.shape(e.orelse, fid)])
        if isinstance(e, ast.BoolOp):
            return first_shape([self.shape(v, fid) for v in e.values])
        if isinstance(e, ast.Tuple) and not any(isinstance(x, ast.Starred) for x in e.elts):
            return row_shape([self.shape(x, fid) for x in e.elts])
        kind = "map" if isinstance(e, (ast.Dict, ast.DictComp)) else "each"
        if isinstance(e, (ast.Tuple, ast.List, ast.Set)):
            held = first_shape(shape_element(self.shape(x.value, fid)) if isinstance(x, ast.Starred)
                               else self.shape(x, fid) for x in e.elts)
        elif isinstance(e, ast.Dict):
            held = first_shape(self.shape(v, fid) for v in e.values)
        elif isinstance(e, ast.DictComp):
            held = self.shape(e.value, fid)
        elif isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            held = self.shape(e.elt, fid)
        elif isinstance(e, ast.Subscript):
            return self._item_shape(self.shape(e.value, fid), e.slice)
        else:
            return None
        return None if held is None else (kind, held)

    @staticmethod
    def _item_shape(shape: Shape, index: ast.AST) -> Shape:
        """What ``x[index]`` holds, ``x`` holding ``shape``."""
        if not isinstance(shape, tuple):
            return None
        if shape[0] == "row" and not isinstance(index, ast.Slice):
            try:
                return shape[1][ast.literal_eval(index)]
            except (ValueError, TypeError, IndexError):
                return shape_element(shape)
        if isinstance(index, ast.Slice):
            return ("each", shape_element(shape))
        return shape[1]

    def _attribute_shape(self, e: ast.Attribute, fid: int) -> Shape:
        mod, cls, _fn = self.pkg.units[fid]
        if e.attr == "runtime_data":
            return True
        if e.attr == STATE_CONTEXT_ATTR:
            return self.shape(e.value, fid)
        if cls is not None and isinstance(e.value, ast.Name) and e.value.id == self.self_name(fid):
            # A mixin's ``self`` is an instance of the class that mixes it in.
            if any((m, c, e.attr) in self.slots for m, c in self.types.family((mod, cls))):
                return True
            hit = self.types.method((mod, cls), e.attr)
            return self.returns.get(id(hit[1])) if hit is not None and _is_property(hit[1]) else None
        return e.attr == "coordinator" and self._is_entity_expr(e.value, fid) or None

    def _call_shape(self, e: ast.Call, fid: int) -> Shape:
        f, args = e.func, e.args
        name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        if name == COORDINATOR_CLASS_NAME:
            return True
        if name == "cast" and len(args) >= 2:
            return first_shape([annotation_shape(args[0]), self.shape(args[1], fid)])
        if isinstance(f, ast.Name) and args:
            if name == "getattr" and len(args) >= 2 and isinstance(args[1], ast.Constant):
                return True if args[1].value == "runtime_data" else \
                    self.shape(args[0], fid) if args[1].value == STATE_CONTEXT_ATTR else None
            held = shape_element(self.shape(args[0], fid))
            if name == "next":
                return held
            if name in COLLECTING_CALLS:
                return None if held is None else ("each", held)
            if name in ("enumerate", "zip"):
                row = row_shape([None, held] if name == "enumerate" else
                                [shape_element(self.shape(a, fid)) for a in args])
                return None if row is None else ("each", row)
        if name in ("get", "pop", "values", "items", "setdefault") and isinstance(f, ast.Attribute):
            base = self.shape(f.value, fid)
            if isinstance(base, tuple) and base[0] != "row":
                return ("each", base[1]) if name == "values" else \
                    ("each", ("row", (None, base[1]))) if name == "items" else base[1]
        return first_shape(self.returns.get(id(target)) for target, _skip, _call in self.targets(e, fid))

    def env(self, fid: int) -> dict[str, Shape]:
        """name -> what it holds of the coordinator, for each name of unit ``fid`` that does."""
        if fid in self._env:
            return self._env[fid]
        env = self._env[fid] = dict.fromkeys(self.params.get(fid, ()), True)
        fn = self.pkg.units[fid][2]
        a = fn.args  # type: ignore[attr-defined]
        for p in a.posonlyargs + a.args + a.kwonlyargs:
            if p.arg not in env and (held := annotation_shape(p.annotation)) is not None:
                env[p.arg] = held
        while True:
            before = dict(env)
            for target, held in self._stores(fid):
                if isinstance(target, ast.Name) and env.get(target.id) is not True:
                    env[target.id] = held
            if env == before:
                return env

    def _stores(self, fid: int):
        """``(target, shape)`` of each name or attribute unit ``fid`` binds to something that holds the coordinator."""
        for node in self._binding[fid]:
            if isinstance(node, ast.Assign):
                held, targets = self.shape(node.value, fid), node.targets
            elif isinstance(node, ast.AnnAssign):
                held = annotation_shape(node.annotation) or \
                    (self.shape(node.value, fid) if node.value is not None else None)
                targets = [node.target]
            elif isinstance(node, ast.NamedExpr):
                held, targets = self.shape(node.value, fid), [node.target]
            else:
                held, targets = shape_element(self.shape(node.iter, fid)), [node.target]
            for target in targets:
                yield from self._unpack(target, held)

    def _unpack(self, target: ast.AST, held: Shape):
        """``(name or attribute, shape)`` pairs ``target`` binds out of a value holding ``held``."""
        if held is None:
            return
        if not isinstance(target, (ast.Tuple, ast.List)):
            yield target, held
            return
        starred = any(isinstance(t, ast.Starred) for t in target.elts)
        by_place = held[1] if held is not True and held[0] == "row" and not starred \
            and len(held[1]) == len(target.elts) else [shape_element(held)] * len(target.elts)
        for t, part in zip(target.elts, by_place):
            if isinstance(t, ast.Starred):
                t, part = t.value, None if part is None else ("each", part)
            yield from self._unpack(t, part)

    def roots(self, fid: int) -> set[str]:
        """The names that hold the coordinator anywhere in unit ``fid``."""
        return {name for name, held in self.env(fid).items() if held is True}

    def _unwrap_indirect_call(self, node: ast.Call) -> ast.Call | None:
        """Unwrap ``partial(fn, *args)`` and ``*.async_add_*executor_job(fn, *args)`` (D7-k1-5)."""
        f = node.func
        is_partial = (isinstance(f, ast.Name) and f.id == "partial") or (
            isinstance(f, ast.Attribute) and f.attr == "partial"
        )
        is_exec = isinstance(f, ast.Attribute) and f.attr in (
            "async_add_executor_job", "async_add_import_executor_job",
        )
        if (is_partial or is_exec) and node.args:
            return ast.Call(func=node.args[0], args=node.args[1:], keywords=node.keywords if is_partial else [])
        return None

    def targets(self, node: ast.Call, fid: int) -> list[tuple[ast.AST, int, ast.Call]]:
        """``(function, leading params bound, call)`` of each package function ``node`` may run."""
        if id(node) in self._targets:
            return self._targets[id(node)]
        call = self._unwrap_indirect_call(node) or node
        found = [(fn, skip, call) for fn, skip in self._functions(call.func, fid)]
        if id(node) in self.types.owner:   # a copied node dies, and its id is another's then
            self._targets[id(node)] = found
        return found

    def _functions(self, e: ast.AST, fid: int, depth: int = 0) -> list[tuple[ast.AST, int]]:
        """The package functions ``e`` evaluates to, each with the leading params a call of it binds."""
        pkg = self.pkg
        mod, cls, _fn = pkg.units[fid]
        if isinstance(e, ast.IfExp):
            return self._functions(e.body, fid, depth) + self._functions(e.orelse, fid, depth)
        if not isinstance(e, (ast.Name, ast.Attribute)):
            return []
        bare = ast.Call(func=e, args=[], keywords=[])
        hit = pkg.callee(mod, cls, self.self_name(fid), bare)
        if hit is not None:
            return [hit]
        if isinstance(e, ast.Name):
            binds = self.types.bindings(fid).get(e.id, ())
            return [found for kind, value in binds if kind == "val" and depth < 3
                    for found in self._functions(value, fid, depth + 1)]
        source = self._module(e.value, fid)
        if source is not None:
            hit = pkg.entry(pkg.resolve(source, e.attr))
            return [] if hit is None else [hit]
        on_class = self.types.class_of(mod, e.value) is not None and not (
            isinstance(e.value, ast.Name) and self.types.bindings(fid).get(e.value.id))
        return [(fn, 0 if _is_static(fn) or (on_class and not _is_classmethod(fn)) else 1)
                for _m, fn, owner in self.types.signatures(bare, fid, mod) or () if owner is not None]

    def _module(self, e: ast.AST, fid: int, depth: int = 0) -> str | None:
        """The package module a dynamic import binds ``e`` to, directly or through one local."""
        mod = self.pkg.units[fid][0]
        while isinstance(e, ast.Await):
            e = e.value
        if isinstance(e, ast.Name) and depth == 0:
            binds = self.types.bindings(fid).get(e.id, ())
            found = {self._module(v, fid, 1) if kind == "val" else None for kind, v in binds}
            return found.pop() if len(found) == 1 else None
        if not isinstance(e, ast.Call):
            return None
        edges = _import_edge_modules(e, mod, self.pkg.mods, *self._il[mod])
        return next(iter(edges)) if len(edges) == 1 else None

    def _returned(self, fid: int) -> Shape:
        """What unit ``fid`` hands back: its return annotation's word, else its own statements'."""
        fn = self.pkg.units[fid][2]
        declared = annotation_shape(fn.returns)  # type: ignore[attr-defined]
        if declared is not None:
            return declared
        given: list[Shape] = []
        stack: list[ast.AST] = list(fn.body)  # type: ignore[attr-defined]
        while stack:
            node = stack.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            if isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)) and node.value is not None:
                held = self.shape(node.value, fid)
                given.append(("each", held) if isinstance(node, ast.Yield) and held is not None else held)
            stack.extend(ast.iter_child_nodes(node))
        return first_shape(given)

    def _propagate(self) -> None:
        """The fixpoint, a unit read again only when something it reads has changed: a parameter of its
        own, what a function it calls returns, or -- for a method -- a slot or a property of a class."""
        pkg = self.pkg
        callers: dict[int, set[int]] = defaultdict(set)
        for fid, calls in self._calls.items():
            for node in calls:
                for target, _skip, _call in self.targets(node, fid):
                    callers[id(target)].add(fid)
        methods = {fid for fid, (_mod, cls, _fn) in pkg.units.items() if cls is not None}
        todo = dict.fromkeys(pkg.units)
        while todo:
            fid = next(iter(todo))
            del todo[fid]
            self._env.pop(fid, None)
            mod, cls, fn = pkg.units[fid]
            again: set[int] = set()
            handed = self._returned(fid)
            if handed is not None and self.returns.get(fid) not in (handed, True) \
                    and (handed is True or self.returns.get(fid) is None):
                self.returns[fid] = handed
                again |= callers[fid] | (methods if _is_property(fn) else set())
            for node in self._calls[fid]:
                for target, skip, call in self.targets(node, fid):
                    # ``K.m(x, ...)`` hands ``x`` as the method's own ``self``: an instance of ``K``.
                    own = None if id(target) not in pkg.units else self.self_name(id(target))
                    params = [None if p == own else p for p in fn_params(target)[skip:]]
                    known = self.params[id(target)]
                    for name, arg in [*zip(params, call.args), *((k.arg, k.value) for k in call.keywords)]:
                        if name and name in params and name not in known and self.shape(arg, fid) is True:
                            known.add(name)
                            again.add(id(target))
            sn = self.self_name(fid)
            for t, held in self._stores(fid) if cls is not None else ():
                if held is True and isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) \
                        and t.value.id == sn and (mod, cls, t.attr) not in self.slots:
                    self.slots.add((mod, cls, t.attr))
                    again |= methods
            todo.update(dict.fromkeys(again & pkg.units.keys()))

    def touches(self, fid: int) -> bool:
        """Whether unit ``fid`` can reach the coordinator at all: a name of it holds one, a call returns
        one, or it spells the entry's ``runtime_data``."""
        return bool(self.env(fid)) or any(
            (isinstance(n, ast.Attribute) and (n.attr in ("runtime_data", "coordinator") or self.shape(n, fid) is True))
            or (isinstance(n, ast.Constant) and n.value in ("runtime_data", "coordinator"))
            or (isinstance(n, ast.Call) and self.shape(n, fid) is not None)
            for n in ast.walk(self.pkg.units[fid][2]))

    def coordinator_helpers(self) -> dict[str, tuple[ast.AST, frozenset[str]]]:
        """``coordinator.py``'s module-level functions that are handed the coordinator.

        Each is a method in all but its ``def`` line (#1686): it reads and
        writes the coordinator's state through a parameter, so the seam cut
        charges it as one, under a ``coordinator.<name>`` entry in the seam map.
        """
        out = {}
        for fid, (mod, cls, fn) in sorted(self.pkg.units.items(), key=lambda kv: kv[1][2].lineno):
            if mod == COORDINATOR_MODULE and cls is None and self.params.get(fid):
                out[f"{COORDINATOR_MODULE}.{fn.name}"] = (fn, frozenset(self.params[fid]))
        return out

    def is_charged(self, fid: int) -> bool:
        """Inside the coordinator: one of its methods (or base methods), or one of its helpers."""
        mod, cls, _fn = self.pkg.units[fid]
        return fid in self.coord_methods or (
            mod == COORDINATOR_MODULE and cls is None and bool(self.params.get(fid))
        )

    def is_beside(self, fid: int) -> bool:
        """A method of another class of the coordinator's own module."""
        mod, cls, _fn = self.pkg.units[fid]
        return mod == COORDINATOR_MODULE and cls is not None and fid not in self.coord_methods


def _is_static(fn: ast.AST) -> bool:
    return any(isinstance(d, ast.Name) and d.id == "staticmethod"
               for d in getattr(fn, "decorator_list", []))


def private_member(name: str) -> bool:
    return name.startswith("_") and not name.startswith("__") and name != STATE_CONTEXT_ATTR


def private_reach_sites(roles: CoordinatorRoles) -> list[tuple[str, int, str, str, str]]:
    """``(file, line, member, read|write, function)`` of every private reach (#1738 b).

    A private reach is ``<coordinator>._x``, in any constant spelling
    ``_OneSpelling`` reads as that access (D7-s1-05), anywhere outside
    the coordinator's own methods and helpers. The classes beside it in its
    own module are ``module_reach_sites``' (D7-s1-02). ``_ctx`` is exempt only as a
    read hop; a store or delete of it is charged as a write (D7-k1-6). A write
    is a store or delete of the slot, or an in-place mutation of what it holds
    (``c._x[k] = v``, ``c._x.append(..)``).
    """
    return _reach_sites(roles, beside=False)


def module_reach_sites(roles: CoordinatorRoles) -> list[tuple[str, int, str, str, str]]:
    """``private_reach_sites`` for the classes beside the coordinator in its module.

    ``CoordinatorContext`` publishes onto the coordinator and
    ``CoordinatorDiagnostics`` reads it into a view (#1739): the sanctioned
    collaborators, whose reach neither a class span nor the seam cut prices.
    """
    return _reach_sites(roles, beside=True)


def _mutated_receivers(roles: CoordinatorRoles, fid: int) -> set[int]:
    """Ids, in unit ``fid`` as spelt, of each expression whose value the unit changes in place: the object of an
    attribute or item store, and the receiver of a container's mutator.

    ``x.update(..)`` on an instance of a package class that defines ``update`` is that class's own method, not a write
    of the slot it is read from (D7-s1-75).
    """
    pkg, mod = roles.pkg, roles.pkg.units[fid][0]
    mutated: set[int] = set()
    for n in ast.walk(roles.spelt(fid)):
        targets = n.targets if isinstance(n, (ast.Assign, ast.Delete)) else \
            [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign)) else []
        for t in targets:
            for x in (t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]):
                if isinstance(x, (ast.Attribute, ast.Subscript)):
                    mutated.add(id(x.value))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in MUTATOR_METHODS:
            owners = roles.types.expr(n.func.value, fid, mod)
            if not (owners and all(k in pkg.classes and roles.types.method(k, n.func.attr) for k in owners)):
                mutated.add(id(n.func.value))
    return mutated


def _path_reader(fn: ast.AST) -> tuple[str, str] | None:
    """``(object, path)``: the two parameters of a helper that returns ``attrgetter(path)(object)``."""
    params = fn_params(fn)
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and len(n.args) == 1 and isinstance(n.args[0], ast.Name) and n.args[0].id in params \
                and (path := _getter_arg(n.func)) is not None and isinstance(path, ast.Name) and path.id in params:
            return n.args[0].id, path.id
    return None


def _getter_arg(e: ast.AST) -> ast.AST | None:
    """The path of ``attrgetter(path)``, else None."""
    if isinstance(e, ast.Call) and len(e.args) == 1 and not e.keywords \
            and (getattr(e.func, "id", None) == "attrgetter" or getattr(e.func, "attr", None) == "attrgetter"):
        return e.args[0]
    return None


def _getter_tables(roles: CoordinatorRoles, mod: str, cls: str | None) -> dict[str, list[ast.Constant]]:
    """name -> the constant paths of the ``attrgetter``s a class or module body of ``mod`` lists under it."""
    tree = roles.pkg.mods[mod][1]
    bodies = [*tree.body, *(roles.pkg.classes[(mod, cls)].body if cls is not None and (mod, cls) in roles.pkg.classes else ())]
    return {name: found for st in bodies if isinstance(st, (ast.Assign, ast.AnnAssign)) and st.value is not None
            for t in (st.targets if isinstance(st, ast.Assign) else [st.target]) for name in _iter_target_names(t)
            if (found := [p for n in ast.walk(st.value) if isinstance(p := _getter_arg(n), ast.Constant)])}


def _path_reads(roles: CoordinatorRoles, fid: int, roots: set[str]) -> list[tuple[int, int, str, str]]:
    """``(line, column, member, function)`` of each coordinator member unit ``fid`` reads through a path (D7-s1-01).

    One kind is a constant path handed with the coordinator to a helper that walks it, charged to the helper, which
    does the read. The other is each getter of a table the unit loops over and calls with the coordinator."""
    mod, cls, fn = roles.pkg.units[fid]
    spelt, out = roles.spelt(fid), []
    tables, looped = _getter_tables(roles, mod, cls), {}
    for n in ast.walk(spelt):
        if isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)):
            named = {x.attr if isinstance(x, ast.Attribute) else x.id for x in ast.walk(n.iter)
                     if isinstance(x, (ast.Attribute, ast.Name))}
            looped |= {v: tables[t] for v in _iter_target_names(n.target) for t in named if t in tables}
    for n in ast.walk(spelt):
        if not isinstance(n, ast.Call):
            continue
        if isinstance(n.func, ast.Name) and n.func.id in looped and len(n.args) == 1 and roles.is_coord(n.args[0], roots, fid):
            out += [(p.lineno, p.col_offset, root, fn.name) for p in looped[n.func.id] if (root := _path_root(p))]
        for target, skip, call in roles.targets(n, fid):
            if (reader := _path_reader(target)) is None:
                continue
            given = {**dict(zip(fn_params(target)[skip:], call.args)), **{k.arg: k.value for k in call.keywords}}
            obj, path = (given.get(name) for name in reader)
            if obj is not None and path is not None and (root := _path_root(path)) and roles.is_coord(obj, roots, fid):
                out.append((path.lineno, path.col_offset, root, target.name))
    return out


def _reach_sites(roles: CoordinatorRoles, *, beside: bool) -> list[tuple[str, int, str, str, str]]:
    pkg = roles.pkg
    sites = set()
    for fid, (mod, _cls, fn) in pkg.units.items():
        if roles.is_charged(fid) or roles.is_beside(fid) is not beside or not roles.touches(fid):
            continue
        rel, roots, mutated = pkg.mods[mod][0], roles.roots(fid), _mutated_receivers(roles, fid)
        for n in ast.walk(roles.spelt(fid)):
            if not isinstance(n, ast.Attribute) or not roles.is_coord(n.value, roots, fid):
                continue
            is_write = isinstance(n.ctx, (ast.Store, ast.Del)) or id(n) in mutated
            if private_member(n.attr) or (n.attr == STATE_CONTEXT_ATTR and is_write):
                sites.add((rel, n.lineno, n.col_offset, n.attr, "write" if is_write else "read", fn.name))
        sites.update((rel, line, col, member, "read", by) for line, col, member, by in _path_reads(roles, fid, roots)
                     if private_member(member))
    return sorted((rel, line, member, kind, fn) for rel, line, _c, member, kind, fn in sites)


def reach_weight(sites: list[tuple[str, int, str, str, str]]) -> int:
    """The row a list of reach sites counts as: a write weighs ``PRIVATE_WRITE_WEIGHT`` reads."""
    return sum(PRIVATE_WRITE_WEIGHT if kind == "write" else 1 for *_x, kind, _f in sites)


def coordinator_writers(roles: CoordinatorRoles) -> dict[str, set[str]]:
    """attr -> every function, in or out of the class, that stores it on the coordinator or changes in place what
    it holds, by the rule the reach rows call a write (``_mutated_receivers``, D7-s1-75).

    Reads units rewritten by ``_OneSpelling`` so ``setattr``, ``object.__setattr__``,
    ``x.__dict__[k] = v``, ``vars(x)[k] = v``, ``.update(...)``, and
    ``.setdefault(...)`` all count identically (D7-k1-28).
    """
    pkg = roles.pkg
    writers: dict[str, set[str]] = defaultdict(set)
    for fid, (mod, cls, fn) in pkg.units.items():
        if not roles.touches(fid):
            continue
        roots, mutated = roles.roots(fid), _mutated_receivers(roles, fid)
        where = f"{mod}:{cls + '.' if cls else ''}{fn.name}"
        for n in ast.walk(roles.spelt(fid)):
            if isinstance(n, ast.Attribute) and (isinstance(n.ctx, ast.Store) or id(n) in mutated) \
                    and n.attr != STATE_CONTEXT_ATTR and roles.is_coord(n.value, roots, fid):
                writers[n.attr].add(where)
    return writers


def _is_record_class(cls: ast.ClassDef, key: tuple[str, str], pkg: Package) -> bool:
    """Whether ``cls`` (or an in-package base) is a dataclass/attrs/NamedTuple/TypedDict/Enum/Protocol."""
    for d in cls.decorator_list:
        f = d.func if isinstance(d, ast.Call) else d
        n = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if n in HA_RECORD_DECORATORS:
            return True
    if pkg.external_bases(key) & HA_RECORD_BASES:
        return True
    return False


def _is_ha_class_attr(pkg: Package, key: tuple[str, str], name: str) -> bool:
    """Whether class constant ``(mod, cls, name)`` is read by HA off its class family."""
    ext = _ha_family_bases(pkg, key)
    if name.startswith("_attr_"):
        return any(b.endswith(HA_ENTITY_BASE_SUFFIX) for b in ext)
    if name in HA_ENTITY_CLASS_ATTRS:
        return any(b.endswith(HA_ENTITY_BASE_SUFFIX) for b in ext)
    if name in HA_FLOW_CLASS_ATTRS or name.startswith(HA_CONVENTION_METHOD_PREFIXES):
        return bool(ext & HA_FLOW_BASES)
    return False


def _class_constant_defs(pkg: Package) -> dict[tuple[str, str, str], tuple[str, int]]:
    """``(mod, cls, name) -> (rel, lineno)`` for class-body assigns outside record classes (D7-k3-4)."""
    out: dict[tuple[str, str, str], tuple[str, int]] = {}
    for (mod, cname), cls in pkg.classes.items():
        if _is_record_class(cls, (mod, cname), pkg):
            continue
        rel = pkg.mods[mod][0]
        for item in cls.body:
            if isinstance(item, ast.Assign):
                targets = item.targets
            elif isinstance(item, ast.AnnAssign):
                targets = [item.target]
            else:
                continue
            for t in targets:
                for name in _iter_target_names(t):
                    if not (name.startswith("__") and name.endswith("__")):
                        out.setdefault((mod, cname, name), (rel, item.lineno))
    return out


def _is_flow_class(cls: ast.ClassDef) -> bool:
    return any(
        (isinstance(b, ast.Name) and b.id.endswith(("ConfigFlow", "OptionsFlow")))
        or (isinstance(b, ast.Attribute) and b.attr.endswith(("ConfigFlow", "OptionsFlow")))
        for b in cls.bases
    )


def _is_untyped_ext_receiver(recv: ast.AST, mod: str, inner: frozenset[str],
                             btyped: frozenset[str], ext_imports: set[str]) -> bool:
    """Whether ``recv`` is a builtin literal, non-package import, or builtin-typed local (D7-k1-7)."""
    if _is_builtin_literal(recv):
        return True
    if isinstance(recv, ast.Name) and recv.id not in inner and recv.id in ext_imports:
        return True
    if isinstance(recv, ast.Name) and recv.id in btyped:
        return True
    return False


def _member_and_field_maps(pkg: Package):
    """``(members, by_name, fields)`` shared by ``dead_members`` and ``live_census``."""
    members: dict[tuple[str, str, str], tuple[str, int]] = {}
    by_name: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    for (mod, cname), cls in pkg.classes.items():
        for item in cls.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                key = (mod, cname, item.name)
                members.setdefault(key, (pkg.mods[mod][0], item.lineno))
                by_name[item.name].add(key)
    fields: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for (mod, cname), cls in pkg.classes.items():
        for item in cls.body:
            targets = item.targets if isinstance(item, ast.Assign) else \
                [item.target] if isinstance(item, ast.AnnAssign) else []
            for t in targets:
                for name in _iter_target_names(t):
                    fields[name].add((mod, cname))
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                params = fn_params(item)
                if params and not _is_static(item):
                    for n in ast.walk(item):
                        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) \
                                and isinstance(n.value, ast.Name) and n.value.id == params[0]:
                            fields[n.attr].add((mod, cname))
    return members, by_name, fields


def dead_members(pkg: Package, types: ReceiverTypes | None = None,
                 *, scope_ha: bool = False,
                 ) -> tuple[list[tuple[str, str, str, int]], list[tuple[str, str, str]]]:
    """``(dead, name-kept)``: class-body functions no live code reaches (#1395, D7-s3-02).

    A member is a method or a property -- a property is a member like any
    other, and skipping it hid eight of the nine dead members round 9 found.
    A load reaches it only as an ATTRIBUTE: a bare name ``healthy`` read
    somewhere is a local, not ``InputHealth.healthy``. The receiver decides
    which class's member it is: ``self.n`` (or ``cls.n``) inside class C
    reaches ``n`` in C's in-package family -- C, its bases, its subclasses --
    and nothing else; ``x.n`` on a value the AST cannot type reaches every
    class's ``n``, and ``getattr(x, "n")`` likewise. Untyped loads off
    builtin literals, non-package imports, or builtin-typed locals are
    dropped, and a member whose name belongs to ``BUILTIN_ATTRS`` is never
    treated as uniquely reached (D7-k1-7).

    ``scope_ha=False`` preserves the single-module synthetic contract expected
    by ``tests/features.py`` (bare ``native_value`` on a plain class).
    ``measure()`` uses ``live_census()`` which enables HA-family scoping
    (D7-k1-1), reachability fixpoint (D7-k1-9), nested defs (D7-k1-12), and
    module ``__getattr__`` exclusion (D7-k3-4).
    """
    members, by_name, fields = _member_and_field_maps(pkg)

    def unique(key: tuple[str, str, str]) -> bool:
        return (
            key[2] not in BUILTIN_ATTRS
            and len(by_name[key[2]]) == 1
            and not fields[key[2]] - {(key[0], key[1])}
        )

    def ha_entity_member(key: tuple[str, str, str]) -> bool:
        return key[2] in HA_ENTITY_METHODS and any(
            base.endswith(HA_ENTITY_BASE_SUFFIX)
            for owner in pkg.family((key[0], key[1]))
            for base in pkg.external_bases(owner))

    def is_root_member(key: tuple[str, str, str]) -> bool:
        name = key[2]
        if name.startswith("__") and name.endswith("__"):
            return True
        if scope_ha:
            return is_ha_method_root(pkg, (key[0], key[1]), name)
        return name in HA_CONVENTION_NAMES or is_ha_convention_method(name) or ha_entity_member(key)

    edges: list[tuple[tuple[str, str, str] | None, set[tuple[str, str, str]], bool]] = []
    families: dict[tuple[str, str], set[tuple[str, str]]] = {}

    def reach(name: str, owners: frozenset) -> set[tuple[str, str, str]]:
        fam = set()
        for owner in owners:
            fam |= families.setdefault(owner, pkg.family(owner))
        return {k for k in by_name[name] if (k[0], k[1]) in fam}

    types = types or ReceiverTypes(pkg)
    for mod, (_rel, tree) in pkg.mods.items():
        ext_imports = _external_import_names(tree)

        def visit(node: ast.AST, cls: str | None, unit: tuple[str, str, str] | None,
                  self_name: str | None, fid: int | None,
                  inner: frozenset[str], btyped: frozenset[str]) -> None:
            if isinstance(node, ast.ClassDef):
                for deco in node.decorator_list + node.bases:
                    visit(deco, cls, unit, self_name, fid, inner, btyped)
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        params = fn_params(item)
                        sn = params[0] if params and not _is_static(item) else None
                        locals_, globs, bt = _scope_bindings(item)
                        ni = (inner - globs) | locals_
                        nb = (btyped - locals_ - globs) | bt
                        visit(item, node.name, (mod, node.name, item.name), sn, id(item), ni, nb)
                    else:
                        visit(item, node.name, unit, self_name, fid, inner, btyped)
                return
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for deco in node.decorator_list:
                    visit(deco, cls, unit, self_name, fid, inner, btyped)
                for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                    visit(d, cls, unit, self_name, fid, inner, btyped)
                for p in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs,
                          node.args.vararg, node.args.kwarg):
                    if p is not None and p.annotation is not None:
                        visit(p.annotation, cls, unit, self_name, fid, inner, btyped)
                if node.returns is not None:
                    visit(node.returns, cls, unit, self_name, fid, inner, btyped)
                locals_, globs, bt = _scope_bindings(node)
                ni = (inner - globs) | locals_
                nb = (btyped - locals_ - globs) | bt
                next_fid = id(node) if id(node) in pkg.units else fid
                for stmt in node.body:
                    visit(stmt, cls, unit, self_name, next_fid, ni, nb)
                return
            if isinstance(node, ast.Lambda):
                for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                    visit(d, cls, unit, self_name, fid, inner, btyped)
                locals_, globs, bt = _scope_bindings(node)
                visit(node.body, cls, unit, self_name, fid,
                      (inner - globs) | locals_, (btyped - locals_ - globs) | bt)
                return
            name = recv = None
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                name, recv = node.attr, node.value
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                    and node.func.id in ("getattr", "hasattr") and len(node.args) >= 2 \
                    and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                name, recv = node.args[1].value, node.args[0]
            if name is not None and name in by_name and recv is not None:
                if cls is not None and isinstance(recv, ast.Name) and recv.id == self_name:
                    edges.append((unit, reach(name, frozenset({(mod, cls)})), True))
                elif not _is_untyped_ext_receiver(recv, mod, inner, btyped, ext_imports):
                    owners = types.expr(recv, fid, mod)
                    if owners and not any(types.protocol(k) for k in owners):
                        edges.append((unit, reach(name, owners), True))
                    else:
                        edges.append((unit, set(by_name[name]), False))
            for ch in ast.iter_child_nodes(node):
                visit(ch, cls, unit, self_name, fid, inner, btyped)

        visit(tree, None, None, None, None, frozenset(), frozenset())

    live = {k for k in members if is_root_member(k)}
    typed_live: set[tuple[str, str, str]] = set()
    changed = True
    while changed:
        changed = False
        for src, reached, typed in edges:
            if src is not None and src not in live:
                continue
            for key in reached:
                if key not in live:
                    live.add(key)
                    changed = True
                if typed or unique(key):
                    typed_live.add(key)
    dead = sorted((members[k][0], k[1], k[2], members[k][1]) for k in members if k not in live)
    name_kept = sorted((members[k][0], k[1], k[2]) for k in live
                       if k not in typed_live and not is_root_member(k))
    return dead, name_kept


def dead_class_constants(trees: list[tuple[Path, ast.Module]], pkg: Package,
                         types: ReceiverTypes | None = None,
                         *, ha_loaded: frozenset[str] | None = None,
                         ) -> list[tuple[str, str, str, int]]:
    """Class-body constants outside record classes with no live load (D7-k3-4)."""
    _ds, _dm, _nk, dead_cc, _dn = live_census(
        trees, pkg, types or ReceiverTypes(pkg),
        ha_loaded=ha_loaded_modules(trees) if ha_loaded is None else ha_loaded,
    )
    return dead_cc


# Decorators that hand back the function and keep no other reference to it. Any
# other one may register it (``@reg.add``), which is a use.
MARKING_DECORATORS = frozenset({
    "asynccontextmanager", "cache", "callback", "contextmanager", "lru_cache",
    "singledispatch", "wraps",
})


def _may_register(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Whether a decorator of ``fn`` may keep it for a later call."""
    for deco in fn.decorator_list:
        f = deco.func if isinstance(deco, ast.Call) else deco
        if (f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")) not in MARKING_DECORATORS:
            return True
    return False


def modules_as_values(pkg: Package) -> set[str]:
    """The modules some expression may hold: loaded by a dynamic import, or named other than as ``module.x``.

    Only on one of these can ``value.x``, ``value`` unknown, mean the module's own ``x``. Any other module's
    top-level symbol is reached through its module or an import, never by a like-named method's use (D7-s3-11).
    """
    out: set[str] = set()
    for mod, (_rel, tree) in pkg.mods.items():
        il = _importlib_aliases(tree)
        bound = {n: m for (at, n), m in pkg.mod_bind.items() if at == mod} | {
            name: src for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
            for name, (src, symbol) in imported_symbols(node, mod, pkg.mods).items() if symbol is None}
        receivers = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                out |= _import_edge_modules(n, mod, pkg.mods, *il)
            elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in bound and id(n) not in receivers:
                out.add(bound[n.id])
    return out


def live_census(
    trees: list[tuple[Path, ast.Module]],
    pkg: Package,
    types: ReceiverTypes,
    *,
    ha_loaded: frozenset[str],
    dynamic_exempt: set[tuple[str, str]] | None = None,
) -> tuple[
    list[tuple[str, int, str]],
    list[tuple[str, str, str, int]],
    list[tuple[str, str, str]],
    list[tuple[str, str, str, int]],
    list[tuple[str, int, str]],
]:
    """Unified reachability fixpoint over top-level defs, nested defs, class
    members, and class constants (D7-k1-1, D7-k3-4, D7-k1-7, D7-k1-9, D7-k1-11,
    D7-k1-12).

    ``local`` maps each name an enclosing function or class body binds to the
    graph nodes a load of it reaches: every same-named nested def, since the
    branch that ran is unknown, and in a class body the constants and
    functions bound above the load. A method does not see its class's names.

    Limits: a nested def or class name reached only by a string
    (``locals()["n"]``) reads dead; a decorated module-level function or
    method is live only through a load.

    Returns ``(dead_symbols, dead_methods, name_kept, dead_class_consts, dead_nested)``.
    """
    dynamic_exempt = dynamic_exempt or set()
    mods = {p.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", "."): (p, t)
            for p, t in trees}
    members, by_name, fields = _member_and_field_maps(pkg)
    cconsts = _class_constant_defs(pkg)
    cc_by_name: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    for k in cconsts:
        cc_by_name[k[2]].add(k)

    def unique_member(key: tuple[str, str, str]) -> bool:
        return (
            key[2] not in BUILTIN_ATTRS
            and len(by_name[key[2]]) == 1
            and not fields[key[2]] - {(key[0], key[1])}
        )

    # Top-level defs universe (same exclusion rules as measure()).
    top_defs: dict[tuple[str, str], tuple[str, int]] = {}  # (mod, name) -> (rel, line)
    top_by_name: dict[str, set[tuple[str, str]]] = defaultdict(set)
    top_def_nodes: dict[int, tuple[str, str]] = {}
    for mod, (path, tree) in mods.items():
        rel = str(path.relative_to(REPO_ROOT))
        for name, lineno, node in _top_level_bindings(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
                if name.startswith("__") and name.endswith("__"):
                    continue
                top_defs.setdefault((mod, name), (rel, lineno))
                top_by_name[name].add((mod, name))
                top_def_nodes[id(node)] = (mod, name)
            elif isinstance(node, ast.ClassDef) and node.name == name:
                if (name.startswith("__") and name.endswith("__")) or _is_flow_class(node):
                    continue
                top_defs.setdefault((mod, name), (rel, lineno))
                top_by_name[name].add((mod, name))
                top_def_nodes[id(node)] = (mod, name)
            else:
                if name.startswith("__"):
                    continue
                top_defs.setdefault((mod, name), (rel, lineno))
                top_by_name[name].add((mod, name))

    def resolve_top(mod: str, name: str) -> tuple[str, str] | None:
        key = pkg.resolve(mod, name)
        return key if key in top_defs else None

    # Nested defs universe (D7-k1-12): defs nested inside another function.
    nested_defs: dict[int, tuple[str, int, str]] = {}  # nid -> (rel, line, name)
    families: dict[tuple[str, str], set[tuple[str, str]]] = {}

    def fam_of(owner: tuple[str, str]) -> set[tuple[str, str]]:
        return families.setdefault(owner, pkg.family(owner))

    def reach_members(name: str, owners: frozenset) -> set[tuple[str, str, str]]:
        fam = set()
        for owner in owners:
            fam |= fam_of(owner)
        return {k for k in by_name[name] if (k[0], k[1]) in fam}

    def reach_cconsts(name: str, owners: frozenset) -> set[tuple[str, str, str]]:
        fam = set()
        for owner in owners:
            fam |= fam_of(owner)
        return {k for k in cc_by_name[name] if (k[0], k[1]) in fam}

    as_value = modules_as_values(pkg)

    # Graph node keys:
    #   ("root", mod)
    #   ("top", mod, name)
    #   ("nested", nid)
    #   ("member", mod, cname, mname)
    #   ("cconst", mod, cname, aname)
    edges: list[tuple[tuple, tuple, bool]] = []
    roots: set[tuple] = set()
    root_members: set[tuple[str, str, str]] = set()

    for mod, (path, _tree) in mods.items():
        roots.add(("root", mod))
        rel = str(path.relative_to(REPO_ROOT))
        for (m, name), (_r, _l) in top_defs.items():
            if m != mod:
                continue
            if (name in HA_CONVENTION_NAMES and mod in ha_loaded) or (rel, name) in dynamic_exempt:
                roots.add(("top", mod, name))

    for (mod, cname, mname) in members:
        if mname.startswith("__") and mname.endswith("__"):
            root_members.add((mod, cname, mname))
            if (mod, cname) in top_defs:
                edges.append((("top", mod, cname), ("member", mod, cname, mname), True))
            else:
                roots.add(("member", mod, cname, mname))
        elif is_ha_method_root(pkg, (mod, cname), mname):
            root_members.add((mod, cname, mname))
            roots.add(("member", mod, cname, mname))
            if (mod, cname) in top_defs:
                roots.add(("top", mod, cname))

    for (mod, cname, aname) in cconsts:
        if _is_ha_class_attr(pkg, (mod, cname), aname):
            roots.add(("cconst", mod, cname, aname))

    def emit_ann_strings(node: ast.AST | None, mod: str, unit: tuple,
                         inner: frozenset[str], local: dict[str, tuple[tuple, ...]]) -> None:
        if node is None:
            return
        for sub in ast.walk(node):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                try:
                    parsed = ast.parse(sub.value, mode="eval").body
                except SyntaxError:
                    continue
                for nm in ast.walk(parsed):
                    if isinstance(nm, ast.Name) and nm.id not in inner:
                        if nm.id in local:
                            edges.extend((unit, dst, True) for dst in local[nm.id])
                        elif (r := resolve_top(mod, nm.id)) is not None:
                            edges.append((unit, ("top", r[0], r[1]), True))

    def closure_names(names: dict[str, tuple[tuple, ...]]) -> dict[str, tuple[tuple, ...]]:
        """``names`` as an inner scope sees them: a class body's own names stop at the class."""
        return {k: v for k, v in names.items() if v[0][0] in ("nested", "top", "module")}

    def body_names(fn: ast.FunctionDef | ast.AsyncFunctionDef, mod: str,
                   outer: dict[str, tuple[tuple, ...]],
                   locals_: set[str], globs: set[str]) -> dict[str, tuple[tuple, ...]]:
        """``local`` inside ``fn``: ``outer`` less what ``fn`` rebinds, plus its own nested defs
        and the package symbols and modules it imports."""
        out: dict[str, tuple[tuple, ...]] = {
            name: tuple(nodes) for name, found in scope_imports(fn, mod, mods).items()
            if (nodes := [("module", src) if symbol is None else ("top", *k) for src, symbol in found
                          if symbol is None or (k := resolve_top(src, symbol)) is not None])}
        stack: list[ast.AST] = list(fn.body)
        while stack:
            cur = stack.pop()
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[cur.name] = (*out.get(cur.name, ()), ("nested", id(cur)))
                continue
            if isinstance(cur, (ast.ClassDef, ast.Lambda)):
                continue
            stack.extend(ast.iter_child_nodes(cur))
        return {**{k: v for k, v in closure_names(outer).items() if k not in locals_ and k not in globs}, **out}

    for mod, (path, tree) in mods.items():
        rel = str(path.relative_to(REPO_ROOT))
        ext_imports = _external_import_names(tree)
        guards = type_checking_guards(tree)

        def emit_attr(recv: ast.AST, attr: str, unit: tuple, cls: str | None,
                      self_name: str | None, fid: int | None,
                      inner: frozenset[str], btyped: frozenset[str],
                      local: dict[str, tuple[tuple, ...]]) -> None:
            if isinstance(recv, ast.Name) and (here := [n[1] for n in local.get(recv.id, ()) if n[0] == "module"]):
                edges.extend((unit, ("top", *r), True) for m in here if (r := resolve_top(m, attr)) is not None)
                return
            if isinstance(recv, ast.Name) and recv.id not in inner and (mod, recv.id) in pkg.mod_bind:
                r = resolve_top(pkg.mod_bind[(mod, recv.id)], attr)
                if r is not None:
                    edges.append((unit, ("top", r[0], r[1]), True))
                return
            if cls is not None and isinstance(recv, ast.Name) and recv.id == self_name:
                for mk in reach_members(attr, frozenset({(mod, cls)})):
                    edges.append((unit, ("member", *mk), True))
                for ck in reach_cconsts(attr, frozenset({(mod, cls)})):
                    edges.append((unit, ("cconst", *ck), True))
                return
            if isinstance(recv, ast.Name) and recv.id not in inner:
                ckey = pkg.resolve(mod, recv.id)
                if ckey in pkg.classes:
                    for mk in reach_members(attr, frozenset({ckey})):
                        edges.append((unit, ("member", *mk), True))
                    for ck in reach_cconsts(attr, frozenset({ckey})):
                        edges.append((unit, ("cconst", *ck), True))
                    return
            if _is_untyped_ext_receiver(recv, mod, inner, btyped, ext_imports):
                return
            owners = types.expr(recv, fid, mod)
            for mk in by_name.get(attr, ()) if owners else ():
                # The receiver's type is the protocol, so this use is its declaration's (D7-s1-02).
                if types.protocol(mk[:2]) and any(mk[:2] in (k, *pkg.base_keys(k)) for k in owners):
                    edges.append((unit, ("member", *mk), True))
            if owners and not any(types.protocol(k) for k in owners):
                for mk in reach_members(attr, owners):
                    edges.append((unit, ("member", *mk), True))
                for ck in reach_cconsts(attr, owners):
                    edges.append((unit, ("cconst", *ck), True))
            else:
                for mk in by_name.get(attr, ()):
                    edges.append((unit, ("member", *mk), False))
                for ck in cc_by_name.get(attr, ()):
                    edges.append((unit, ("cconst", *ck), False))
                for tk in top_by_name.get(attr, ()):
                    if tk[0] in as_value:
                        edges.append((unit, ("top", *tk), False))

        def walk(node: ast.AST, unit: tuple, cls: str | None, self_name: str | None,
                 fid: int | None, inner: frozenset[str], btyped: frozenset[str],
                 local: dict[str, tuple[tuple, ...]], in_fn: bool) -> None:
            if isinstance(node, ast.ClassDef):
                c_unit = ("top", mod, node.name) if id(node) in top_def_nodes else unit
                if _is_flow_class(node):
                    c_unit = ("root", mod)
                # Decorators/bases evaluate in the enclosing unit (or root for flow classes).
                for deco in node.decorator_list + node.bases:
                    walk(deco, unit if not _is_flow_class(node) else ("root", mod),
                         cls, self_name, fid, inner, btyped, local, in_fn)
                    emit_ann_strings(deco, mod, unit if not _is_flow_class(node) else ("root", mod),
                                     inner, local)
                body = closure_names(local)
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        m_unit = ("member", mod, node.name, item.name)
                        params = fn_params(item)
                        sn = params[0] if params and not _is_static(item) else None
                        # ``@p.setter`` on ``p`` is no use of ``p``.
                        seen = {k: v for k, v in body.items() if k != item.name}
                        for deco in item.decorator_list:
                            walk(deco, c_unit, node.name, sn, fid, inner, btyped, seen, False)
                        for d in (*item.args.defaults, *(x for x in item.args.kw_defaults if x is not None)):
                            walk(d, c_unit, node.name, sn, fid, inner, btyped, body, False)
                        for p in (*item.args.posonlyargs, *item.args.args, *item.args.kwonlyargs,
                                  item.args.vararg, item.args.kwarg):
                            if p is not None and p.annotation is not None:
                                walk(p.annotation, c_unit, node.name, sn, fid, inner, btyped, body, False)
                                emit_ann_strings(p.annotation, mod, c_unit, inner, body)
                        if item.returns is not None:
                            walk(item.returns, c_unit, node.name, sn, fid, inner, btyped, body, False)
                            emit_ann_strings(item.returns, mod, c_unit, inner, body)
                        locals_, globs, bt = _scope_bindings(item)
                        ni = (inner - globs) | locals_
                        nb = (btyped - locals_ - globs) | bt
                        in_method = body_names(item, mod, local, locals_, globs)
                        for stmt in item.body:
                            walk(stmt, m_unit, node.name, sn, id(item), ni, nb, in_method, True)
                        body[item.name] = (m_unit,)
                    else:
                        walk(item, c_unit, node.name, None, fid, inner, btyped, body, False)
                        bound = item.targets if isinstance(item, ast.Assign) else \
                            [item.target] if isinstance(item, ast.AnnAssign) and item.value else []
                        for name in (x for t in bound for x in _iter_target_names(t)):
                            body[name] = (("cconst", mod, node.name, name),)
                return
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                is_top = id(node) in top_def_nodes
                is_mod_getattr = (not in_fn and cls is None and node.name == "__getattr__")
                if is_mod_getattr:
                    return  # D7-k3-4: module __getattr__ loads are not production roots
                if is_top:
                    f_unit: tuple = ("top", mod, node.name)
                elif in_fn:
                    f_unit = ("nested", id(node))
                    nested_defs[id(node)] = (rel, node.lineno, node.name)
                    if _may_register(node):
                        edges.append((unit, f_unit, True))
                elif node.name in HA_CONVENTION_NAMES and mod in ha_loaded:
                    f_unit = ("root", mod)
                elif node.name.startswith("__") and node.name.endswith("__"):
                    f_unit = ("root", mod)
                else:
                    f_unit = unit
                enc_unit = unit if not is_top else f_unit
                for deco in node.decorator_list:
                    walk(deco, enc_unit, cls, self_name, fid, inner, btyped, local, in_fn)
                for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                    walk(d, enc_unit, cls, self_name, fid, inner, btyped, local, in_fn)
                for p in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs,
                          node.args.vararg, node.args.kwarg):
                    if p is not None and p.annotation is not None:
                        walk(p.annotation, enc_unit, cls, self_name, fid, inner, btyped, local, in_fn)
                        emit_ann_strings(p.annotation, mod, enc_unit, inner, local)
                if node.returns is not None:
                    walk(node.returns, enc_unit, cls, self_name, fid, inner, btyped, local, in_fn)
                    emit_ann_strings(node.returns, mod, enc_unit, inner, local)
                locals_, globs, bt = _scope_bindings(node)
                ni = (inner - globs) | locals_
                nb = (btyped - locals_ - globs) | bt
                in_body = body_names(node, mod, local, locals_, globs)
                next_fid = id(node) if id(node) in pkg.units else fid
                for stmt in node.body:
                    walk(stmt, f_unit, cls, self_name, next_fid, ni, nb, in_body, True)
                return
            if isinstance(node, ast.Lambda):
                for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):
                    walk(d, unit, cls, self_name, fid, inner, btyped, local, in_fn)
                locals_, globs, bt = _scope_bindings(node)
                lambda_local = {k: v for k, v in closure_names(local).items() if k not in locals_}
                walk(node.body, unit, cls, self_name, fid,
                     (inner - globs) | locals_, (btyped - locals_ - globs) | bt, lambda_local, True)
                return
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                ci, cb = set(inner), set(btyped)
                for gen in node.generators:
                    walk(gen.iter, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), local, in_fn)
                    tgts = set(_iter_target_names(gen.target))
                    ci |= tgts
                    cb -= tgts
                    local = {k: v for k, v in local.items() if k not in tgts}
                    for cond in gen.ifs:
                        walk(cond, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), local, in_fn)
                for fn_ in ("elt", "key", "value"):
                    val = getattr(node, fn_, None)
                    if val is not None:
                        walk(val, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), local, in_fn)
                return
            if isinstance(node, ast.AnnAssign):
                emit_ann_strings(node.annotation, mod, unit, inner, local)
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                if node.id in local:
                    edges.extend((unit, dst, True) for dst in local[node.id])
                elif node.id not in inner:
                    r = resolve_top(mod, node.id)
                    if r is not None:
                        dst = ("top", r[0], r[1])
                        if dst != unit:
                            edges.append((unit, dst, True))
                return
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                emit_attr(node.value, node.attr, unit, cls, self_name, fid, inner, btyped, local)
                walk(node.value, unit, cls, self_name, fid, inner, btyped, local, in_fn)
                return
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                    and node.func.id in ("getattr", "hasattr") and len(node.args) >= 2 \
                    and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                emit_attr(node.args[0], node.args[1].value, unit, cls, self_name, fid, inner, btyped, local)
            # Only what runs is a live edge, as in import_cycle_modules.
            for ch in runtime_children(node, guards):
                walk(ch, unit, cls, self_name, fid, inner, btyped, local, in_fn)

        for stmt in tree.body:
            walk(stmt, ("root", mod), None, None, None, frozenset(), frozenset(), {}, False)

    live: set[tuple] = set(roots)
    typed_live: set[tuple[str, str, str]] = set()
    changed = True
    while changed:
        changed = False
        for src, dst, typed in edges:
            if src not in live:
                continue
            if dst not in live:
                live.add(dst)
                changed = True
            if dst[0] == "member":
                mk = dst[1:]
                if typed or unique_member(mk):
                    typed_live.add(mk)

    dead_symbols = [
        (rel, lineno, name)
        for (mod, name), (rel, lineno) in sorted(top_defs.items(), key=lambda kv: (kv[1][0], kv[1][1], kv[0][1]))
        if ("top", mod, name) not in live
    ]
    dead_nested = sorted(place for nid, place in nested_defs.items() if ("nested", nid) not in live)
    dead_symbols.sort()
    dead_methods = sorted(
        (members[k][0], k[1], k[2], members[k][1])
        for k in members if ("member", *k) not in live
    )
    name_kept = sorted(
        (members[k][0], k[1], k[2])
        for k in members
        if ("member", *k) in live and k not in typed_live and k not in root_members
    )
    dead_cc = sorted(
        (cconsts[k][0], k[1], k[2], cconsts[k][1])
        for k in cconsts if ("cconst", *k) not in live
    )
    return dead_symbols, dead_methods, name_kept, dead_cc, dead_nested


def _class_mro_loc(mod: str, cls: ast.ClassDef, pkg: Package) -> int:
    """Class span plus every distinct in-package base class's span (D7-k1-27)."""
    loc = span_loc(cls)
    key = (mod, cls.name)
    if pkg.classes.get(key) is cls:
        loc += sum(span_loc(pkg.classes[b]) for b in pkg.base_keys(key))
    return loc


def class_excess(trees: list[tuple[Path, ast.Module]],
                 helpers: dict[str, tuple[ast.AST, frozenset[str]]],
                 *, pkg: Package | None = None) -> tuple[int, int, int]:
    """``(class_excess_loc, inherited_excess_loc, helper lines)``: each class's span past the limit.

    ``max_class_loc`` prices the largest class and nothing else, so the
    runner-up could take thousands of lines unmeasured (D7-s1-01: 1201 lines
    into ``HeatPumpOptimizer`` moved no row). Summing each class's excess
    prices growth wherever it lands, and a class under the limit costs
    nothing. ``inherited_excess_loc`` is what the class's in-package bases, from
    any module, add past the limit (D7-k1-27): the two rows sum to the excess
    of each class's in-package MRO, so moving a method to a mixin lowers one
    and raises the other. A base shared by two classes counts for each. The
    coordinator's span counts its helpers (``coordinator_helpers``, #1686).
    """
    pkg = pkg or Package(trees)
    helper_loc = sum(span_loc(fn) for fn, _p in helpers.values())
    total = inherited = 0
    for path, tree in trees:
        mod = path.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", ".")
        for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
            helped = helper_loc if (mod, cls.name) == (COORDINATOR_MODULE, COORDINATOR_CLASS_NAME) else 0
            own = max(0, span_loc(cls) + helped - GOD_CLASS_LOC_LIMIT)
            total += own
            inherited += max(0, _class_mro_loc(mod, cls, pkg) + helped - GOD_CLASS_LOC_LIMIT) - own
    return total, inherited, helper_loc


# ---------------------------------------------------------------------------
# the metrics


def module_excess(trees: list[tuple[Path, ast.Module]]) -> int:
    """``module_excess_loc``: each module's span past MODULE_LOC_LIMIT, summed (D7-s1-04).

    The class rows price lines inside a class, and the function rows a
    function crossing 150 lines or CC 15. A module-level function under both
    was in no row: coordinator.py could grow beside its class while the class
    rows fell. A module's span runs from line 1 to the end of its last
    statement, so lines cost the same in a class, a helper or a function, and
    a module under the limit costs nothing. A sum, not a threshold count: a
    count stops pricing a module once it has crossed the line.
    """
    return sum(max(0, (tree.body[-1].end_lineno if tree.body else 0) - MODULE_LOC_LIMIT)
               for _path, tree in trees)


def _const_public_names_default() -> set[str]:
    const_path = PACKAGE_DIR / "const.py"
    if not const_path.exists():
        return set()
    return {n for n in top_level_names(ast.parse(const_path.read_text())) if not n.startswith("_")}


def const_names_read(tree: ast.Module, const_public_names: set[str] | None = None) -> set[str]:
    """The distinct ``.const`` names a module reads, by any import spelling (D7-s1-01, D7-k1-30).

    ``from .const import X``, ``from custom_components.heatpump_optimizer.const import X``,
    ``const.X`` off ``from . import const [as c]`` / ``import ...const as c``,
    and ``from .const import *`` (expanded to the public ``.const`` names the
    module loads) are the same dependency. So is every public name to a module
    that looks at the whole of it: ``vars(const)``, ``dir(const)``,
    ``const.__dict__`` and ``getattr(const, <computed>)`` (D7-s1-74).
    """
    names: set[str] = set()
    bindings: set[str] = set()
    has_star = False
    dotted_const = f"{PACKAGE_DOTTED}.const"
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if ((node.level == 1 and node.module == "const")
                    or (node.level == 0 and node.module in (dotted_const, "heatpump_optimizer.const"))):
                for a in node.names:
                    if a.name == "*":
                        has_star = True
                    else:
                        names.add(a.name)
            elif ((node.level == 1 and node.module is None)
                    or (node.level == 0 and node.module == PACKAGE_DOTTED)):
                bindings |= {a.asname or a.name for a in node.names if a.name == "const"}
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name == dotted_const and a.asname:
                    bindings.add(a.asname)
    if bindings:
        names |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)
                  and isinstance(n.value, ast.Name) and n.value.id in bindings}
    # Unaliased ``import custom_components.heatpump_optimizer.const`` -> ``...const.X``.
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute):
            if ast.unparse(node.value) == dotted_const:
                names.add(node.attr)
    pub = _const_public_names_default() if const_public_names is None else const_public_names

    def is_const(e: ast.AST) -> bool:
        return isinstance(e, ast.Name) and e.id in bindings or isinstance(e, ast.Attribute) and ast.unparse(e) == dotted_const

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.args and is_const(node.args[0]):
            if node.func.id in ("vars", "dir"):
                names |= pub
            elif node.func.id in ("getattr", "hasattr") and len(node.args) > 1:
                names |= {name} if (name := _const_name(node.args[1])) else pub
        elif isinstance(node, ast.Attribute) and node.attr == "__dict__" and is_const(node.value):
            names |= pub
    names.discard("__dict__")
    if has_star:
        loads, _attrs = _module_scope_loads(tree)
        names |= loads & pub
    return names


#: Members no package code reads that stay, each with its reason; ``unread_members`` refuses an entry that is read.
UNREAD_ON_PURPOSE: dict[tuple[str, str, str], str] = {
    ("fd_gradient", "_ThreadHandle", "library"): "holds the loaded library, whose functions the handle calls",
    **dict.fromkeys((("thermal_model", "ThermalModel", name) for name in (
        "_last_store_below_refused", "_step_buffer_refused", "_step_dhw_draw_kw", "_step_dhw_floor_injected",
        "_step_dhw_refused", "_step_store_below_refused", "_step_wood_refused")),
        "the step's own heat ledger: the energy-balance tests close the step on it"),
}


def unread_members(trees: list[tuple[Path, ast.Module]],
                   on_purpose: Collection[tuple[str, str, str]] = ()) -> list[tuple[str, int, str, str]]:
    """``(rel, line, class, member)`` of each member written or declared that no package code loads (D7-s1-03).

    A member is a field a dataclass or ``TypedDict`` declares, or an attribute a method stores on its own instance.
    Left out are a ``NamedTuple``'s fields, which an index or an unpacking reads, and Home Assistant's ``_attr_``
    ones. A load is an attribute load of the name on any receiver, or a string that is the name or a dotted path with
    it as a part. It goes by name only, so what is listed is unread whatever type a receiver has.
    An ``on_purpose`` entry that is not unread is listed in the member's place.
    """
    loaded: set[str] = set()
    found: dict[tuple[str, str, str], tuple[str, int]] = {}
    for path, tree in trees:
        rel, mod = str(path.relative_to(REPO_ROOT)), path.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", ".")
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
                loaded.add(n.attr)
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                loaded.update(n.value.split("."))
            elif isinstance(n, ast.MatchClass):
                loaded.update(n.kwd_attrs)
            elif isinstance(n, ast.ClassDef):
                record = any("dataclass" in ast.unparse(d) for d in n.decorator_list) \
                    or any(ast.unparse(b).endswith("TypedDict") for b in n.bases)
                for item in n.body:
                    if record and isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name) \
                            and "ClassVar" not in ast.unparse(item.annotation):
                        found.setdefault((mod, n.name, item.target.id), (rel, item.lineno))
                    elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not _is_static(item) \
                            and (params := fn_params(item)):
                        for x in ast.walk(item):
                            if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store) \
                                    and isinstance(x.value, ast.Name) and x.value.id == params[0]:
                                found.setdefault((mod, n.name, x.attr), (rel, x.lineno))
    unread = {k for k in found if k[2] not in loaded and not k[2].startswith("_attr_")}
    return sorted([(*found[k], k[1], k[2]) for k in unread - set(on_purpose)]
                  + [(f"stale entry of UNREAD_ON_PURPOSE: {k[0]}", 0, k[1], k[2]) for k in set(on_purpose) - unread])


def foreign_private_sites(trees: list[tuple[Path, ast.Module]]) -> list[tuple[str, int, str, str]]:
    """``(rel, line, member, owner)`` per use of another module's class's private method or property (D7-s1-04).

    The receiver is anything but ``self``, ``cls`` and ``super()``, and the owner is found by the member's name.
    A name that a class of the same module also defines, or that any code stores as an attribute, is left out: whose
    it is would be a guess. The coordinator's own members have their rows (``private_reach_sites``).
    """
    home: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for path, tree in trees:
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef) and n.name != COORDINATOR_CLASS_NAME:
                for f in n.body:
                    if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and private_member(f.name):
                        home[f.name].add((path.stem, n.name))
    stored = {n.attr for _p, tree in trees for n in ast.walk(tree)
              if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)}
    out = []
    for path, tree in trees:
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr in home and n.attr not in stored \
                    and path.stem not in {m for m, _c in home[n.attr]} \
                    and not (isinstance(n.value, ast.Name) and n.value.id in ("self", "cls")) \
                    and not (isinstance(n.value, ast.Call) and getattr(n.value.func, "id", None) == "super"):
                out.append((str(path.relative_to(REPO_ROOT)), n.lineno, n.attr, ", ".join(sorted(f"{m}.{c}" for m, c in home[n.attr]))))
    return sorted(out)


def measure() -> dict:
    """Recompute every metric from the working tree. Returns a dict with the
    flat metric values (the budget keys) under ``metrics`` and everything the
    evidence tables print under ``tables``."""
    trees = module_trees()
    pkg = Package(trees)
    ha_loaded = ha_loaded_modules(trees)
    const_pub = {
        n for p, t in trees if p.name == "const.py" and p.parent == PACKAGE_DIR
        for n in top_level_names(t) if not n.startswith("_")
    }

    god_classes = []       # (loc, file, span, name, methods)
    monsters = []          # (loc, file, span, name)
    cc_scores = []         # (cc, file, line, name)
    const_fanout = {}      # file -> distinct .const names read, by either spelling

    # -- classes, functions, imports, dead symbols -------------------------
    top_level_defs: dict[tuple[str, str], int] = {}

    for path, tree in trees:
        rel = str(path.relative_to(REPO_ROOT))
        mod = path.relative_to(PACKAGE_DIR).as_posix()[:-3].replace("/", ".")

        for name, lineno, node in _top_level_bindings(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
                if not (name.startswith("__") and name.endswith("__")):
                    top_level_defs.setdefault((rel, name), lineno)
            elif isinstance(node, ast.ClassDef) and node.name == name:
                if not (name.startswith("__") and name.endswith("__")) and not _is_flow_class(node):
                    top_level_defs.setdefault((rel, name), lineno)
            elif not name.startswith("__"):
                top_level_defs.setdefault((rel, name), lineno)

        for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
            loc = _class_mro_loc(mod, cls, pkg)
            if loc > GOD_CLASS_LOC_LIMIT:
                methods = sum(1 for m in cls.body
                              if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)))
                god_classes.append((loc, rel, f"{cls.lineno}-{cls.end_lineno}", cls.name, methods))

        for fn in all_functions(tree):
            loc = span_loc(fn)
            if loc > MONSTER_LIMITS[1]:
                monsters.append((loc, rel, f"{fn.lineno}-{fn.end_lineno}", fn.name))
            cc = cyclomatic_complexity(fn)
            if cc > CC_LIMITS[1]:
                cc_scores.append((cc, rel, fn.lineno, fn.name))

        fanout = len(const_names_read(tree, const_pub))
        if fanout:
            const_fanout[rel] = fanout

    # -- dynamic-reference allowlist & unified reachability census ---------
    bound = bound_references(trees)
    dynamic_exempt, dynamic_problems = dynamic_reference_audit(
        trees, top_level_defs, bound
    )
    types = ReceiverTypes(pkg)
    dead_symbols, dead_methods, name_kept, dead_class_consts, dead_nested = live_census(
        trees, pkg, types, ha_loaded=ha_loaded, dynamic_exempt=dynamic_exempt
    )

    # -- the coordinator, by role (#1686, #1738) ---------------------------
    roles = CoordinatorRoles(pkg, types=types)
    helpers = roles.coordinator_helpers()
    coord_class = pkg.classes[(COORDINATOR_MODULE, COORDINATOR_CLASS_NAME)]
    seam = seam_metrics(coord_class, helpers=helpers)
    reach = private_reach_sites(roles)
    module_reach = module_reach_sites(roles)
    writers = coordinator_writers(roles)

    clones = duplicate_clones(trees)
    in_fn_copies = in_function_copies(trees)
    unused_imports = unloaded_package_imports(trees)
    unread = unread_members(trees, UNREAD_ON_PURPOSE)
    foreign = foreign_private_sites(trees)
    cycles = import_cycle_modules(trees)
    excess, inherited, helper_loc = class_excess(trees, helpers, pkg=pkg)
    max_method_loc, max_cc = table_maxima(monsters, cc_scores)

    metrics = {
        "methods_over_200": sum(1 for loc, *_ in monsters if loc > MONSTER_LIMITS[0]),
        "methods_over_150": len(monsters),
        # The coordinator's span, while it is the largest class; any class's
        # when it is not, so an extraction that moves the bulk elsewhere is
        # still priced (coordinator_loc merged in, identical in 30 of 30 of the
        # pre-study's perturbations).
        "max_class_loc": max((g[0] for g in god_classes), default=0),
        # Every class's lines past the limit, the coordinator's helpers in
        # its span: growth anywhere is priced, a verbatim move is not a gain.
        "class_excess_loc": excess,
        # What each class's in-package bases add past the limit: a method
        # moved to a mixin leaves the row above and lands here (D7-k1-27).
        "inherited_excess_loc": inherited,
        # Every module's lines past MODULE_LOC_LIMIT: lines outside any
        # class are priced too (D7-s1-04).
        "module_excess_loc": module_excess(trees),
        # The worst offender, off tables that are already built and already
        # sorted (#374). The four threshold counts above stop pricing a
        # function once it has crossed the line, so without these two the
        # cheapest place in the tree to put new complexity is the function
        # that is already worst. sum_cc is refused, and the module docstring
        # says why: it would fail #224's own refactor.
        "max_method_loc": max_method_loc,
        "max_cc": max_cc,
        "duplication_copies": sum(len(g) - 1 for g in clones),
        "in_function_copies": sum(len(places) - 1 for *_owner, places in in_fn_copies),
        "unloaded_package_imports": len(unused_imports),
        "functions_cc_over_25": sum(1 for cc, *_ in cc_scores if cc > CC_LIMITS[0]),
        "functions_cc_over_15": len(cc_scores),
        "const_modules_over_50": sum(1 for n in const_fanout.values() if n > CONST_FANOUT_LIMIT),
        "import_cycle_modules": sum(len(c) for c in cycles),
        "dead_top_level_symbols": len(dead_symbols),
        # A function defined inside another and called by nothing (D7-k1-12).
        "dead_nested_functions": len(dead_nested),
        "dead_class_constants": len(dead_class_consts),
        "dead_methods": len(dead_methods),
        # The shape dead_methods cannot decide, counted so it cannot grow
        # unseen: printed only, it rose 124 -> 152 across v6.7.14..v7.0.0
        # with the ratchet green (R10-N-structure-blind).
        "name_kept_members": len(name_kept),
        # Written or declared, and read by nothing (D7-s1-03).
        "unread_members": len(unread),
        # Private methods of one module's class used by another module (D7-s1-04).
        "foreign_private_reach": len(foreign),
        "coordinator_attrs": len(writers),
        "coordinator_multiassigned_attrs": sum(1 for w in writers.values() if len(w) > 1),
        "coordinator_private_reach": reach_weight(reach),
        "coordinator_module_reach": reach_weight(module_reach),
        "seam_cut_total": seam["seam_cut_total"],
    }
    tables = {
        "god_classes": sorted(god_classes, reverse=True),
        "helper_loc": helper_loc,
        "monsters": sorted(monsters, reverse=True),
        "cc_scores": sorted(cc_scores, reverse=True),
        "const_fanout": dict(sorted(const_fanout.items(), key=lambda kv: -kv[1])),
        "import_cycles": cycles,
        "dead_symbols": dead_symbols,
        "dead_nested": dead_nested,
        "dead_class_constants": dead_class_consts,
        "dead_methods": dead_methods,
        "name_kept": name_kept,
        "unread_members": unread,
        "foreign_private": foreign,
        "computed_stores": types.computed,
        "dynamic_exempt": sorted(dynamic_exempt),
        "dynamic_problems": dynamic_problems,
        "clones": clones,
        "in_function_copies": in_fn_copies,
        "unused_imports": unused_imports,
        "seam_rows": seam["seam_rows"],
        "helpers": sorted(helpers),
        "private_reach": reach,
        "module_reach": module_reach,
        "outside_writers": sorted(
            (attr, sorted(w for w in ws if not w.startswith(f"{COORDINATOR_MODULE}:{COORDINATOR_CLASS_NAME}.")))
            for attr, ws in writers.items()
            if any(not w.startswith(f"{COORDINATOR_MODULE}:{COORDINATOR_CLASS_NAME}.") for w in ws)),
        "internal_call_edges": seam["internal_call_edges"],
        "cross_edges": seam["cross_edges"],
        "cross_seam_fraction": round(seam["cross_seam_fraction"], 4),
    }
    return {"metrics": metrics, "tables": tables}


# ---------------------------------------------------------------------------
# printing


def print_report(result: dict) -> None:
    tables = result["tables"]
    metrics = result["metrics"]

    print("########## classes over %d LOC (evidence; max_class_loc is the row) ##########"
          % GOD_CLASS_LOC_LIMIT)
    for loc, rel, span, name, methods in tables["god_classes"]:
        print(f"  {rel}:{span}  {loc} LOC  {methods} methods  {name}")
    print("  class_excess_loc = %d (every class's span past %d, summed; the"
          " coordinator's %d helper lines count in its span)"
          % (metrics["class_excess_loc"], GOD_CLASS_LOC_LIMIT, tables["helper_loc"]))
    print("  inherited_excess_loc = %d (what in-package bases add past it)"
          % metrics["inherited_excess_loc"])

    print()
    print("########## monster methods: top 10 of %d over %d LOC ##########"
          % (metrics["methods_over_150"], MONSTER_LIMITS[1]))
    for loc, rel, span, name in tables["monsters"][:10]:
        print(f"  {rel}:{span}  {loc} LOC  {name}")
    print("  max_method_loc = %d (the worst one, budgeted; a count over a"
          " threshold stops pricing growth)" % metrics["max_method_loc"])

    print()
    print("########## worst 5 cyclomatic (of %d over %d) ##########"
          % (metrics["functions_cc_over_15"], CC_LIMITS[1]))
    for cc, rel, line, name in tables["cc_scores"][:5]:
        print(f"  {rel}:{line}  cc={cc}  {name}")
    print("  max_cc = %d (the worst one, budgeted; sum_cc is refused -- see the"
          " module docstring)" % metrics["max_cc"])

    print()
    print("########## .const fan-out (distinct names read per module, either spelling) ##########")
    for rel, n in tables["const_fanout"].items():
        flag = "  > %d" % CONST_FANOUT_LIMIT if n > CONST_FANOUT_LIMIT else ""
        print(f"  {rel}: {n}{flag}")

    print()
    print("########## import cycles (function-scope imports in, TYPE_CHECKING out) ##########")
    for group in tables["import_cycles"]:
        print("  " + " <-> ".join(group))

    print()
    print("########## dead top-level symbols ##########")
    for rel, line, name in tables["dead_symbols"] + tables["dead_nested"]:
        print(f"  {rel}:{line}  {name}")

    print()
    print("########## dead class constants (outside record classes) ##########")
    for rel, cls, name, line in tables["dead_class_constants"]:
        print(f"  {rel}:{line}  {cls}.{name}")
    print("  dead_class_constants = %d" % metrics["dead_class_constants"])

    print()
    print("########## dead members (no live attribute load reaches them) ##########")
    for rel, cls, name, line in tables["dead_methods"]:
        print(f"  {rel}:{line}  {cls}.{name}")
    print("  dead_methods = %d (methods and properties; receiver-resolved,"
          " reachability from live code)" % metrics["dead_methods"])
    print("  name_kept_members = %d live member(s) kept only by an untyped x.name load"
          " of a name another class also defines" % len(tables["name_kept"]))
    for rel, cls, name in tables["name_kept"]:
        print(f"    {rel}  {cls}.{name}")
    print("  untyped by design: %d store(s) through a computed name (setattr(x, name, v),"
          " __dict__), which no attribute's type sees" % len(tables["computed_stores"]))
    for rel, line in tables["computed_stores"]:
        print(f"    {rel}:{line}")

    print()
    print("########## dynamic-reference allowlist (not counted above) ##########")
    for rel, name in tables["dynamic_exempt"]:
        module = (REPO_ROOT / rel).relative_to(PACKAGE_DIR).as_posix()
        proof_module, literal, prefix, why = DYNAMIC_REFERENCES[(module, name)]
        print(f"  ok   {rel}  {name}")
        print(f"         reached by {proof_module}: getattr(x,"
              f" f\"{prefix}{{..}}\") off the literal {literal!r}")
        print(f"         {why}")
    for message in tables["dynamic_problems"]:
        print(f"  FAIL {message}")

    print()
    print("########## duplication: clone classes (%d-statement AST windows, package-wide) ##########"
          % DUP_WINDOW_STATEMENTS)
    for group in tables["clones"]:
        print("  " + "  ==  ".join(f"{rel}:{line} {name}" for rel, name, line in group))

    print()
    print("########## duplication inside one function (the same window at two places) ##########")
    for rel, name, line, places in tables["in_function_copies"]:
        print(f"  {rel}:{line} {name}  " + "  ==  ".join(f"{a}-{b}" for a, b in places))

    print()
    print("########## package from-imports nothing reads ##########")
    for rel, line, bound in tables["unused_imports"]:
        print(f"  {rel}:{line}  {bound}")

    print()
    print("########## coordinator private reach (outside its methods and helpers) ##########")
    for row in ("private_reach", "module_reach"):
        for rel, line, member, kind, fn in tables[row]:
            print(f"  {rel}:{line}  {member}  {kind}  in {fn}")
        print("  coordinator_%s = %d (reads + %d x writes)"
              % (row, metrics[f"coordinator_{row}"], PRIVATE_WRITE_WEIGHT))

    print()
    print("########## coordinator attributes written outside its methods ##########")
    for attr, where in tables["outside_writers"]:
        print(f"  {attr}: {', '.join(where)}")

    print()
    print("########## coordinator seam table (helpers charged: %d) ##########"
          % len(tables["helpers"]))
    print("  internal call occurrences: %d, crossing a seam: %d (ratio %.4f, evidence only)"
          % (tables["internal_call_edges"], tables["cross_edges"], tables["cross_seam_fraction"]))
    print("  %-8s %8s %6s %6s %6s %6s" % ("seam", "units", "attrs", "xattr", "xmeth", "cut"))
    for label, units, owned, xattr, xmeth, cut in tables["seam_rows"]:
        print("  %-8s %8d %6d %6d %6d %6d" % (label, units, owned, xattr, xmeth, cut))
    print("  seam_cut_total = %d" % metrics["seam_cut_total"])

    print()
    print("########## RESULT lines ##########")
    for key in sorted(metrics):
        print(f"RESULT {key}={metrics[key]} count")
    thread_factor = 1.0
    if time.thread_time() > 0 and time.process_time() > 0:
        thread_factor = round(time.process_time() / max(time.thread_time(), 1e-9), 3)
    print(f"RESULT thread_factor={thread_factor} ratio")


# ---------------------------------------------------------------------------
# budget table: record and ratchet


def head_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def recorded_at_sha() -> str:
    """The commit whose tree these numbers describe, as a reader can check it.

    ``HEAD`` is the wrong answer and was the old one (#361). A re-record only
    ever happens on a branch, and a branch commit is rewritten by the next
    ``--amend``; under the squash merges `main` took until 2026-09-14 it was
    deleted outright (decisions/0010) -- so the field named a SHA that resolves
    to nothing, and the value in the committed table was right only when
    somebody noticed and fixed it by hand.

    The merge base against the upstream default branch is the commit the
    measurement actually describes: it exists on ``main``, and it survives the
    amend and any merge method. ``HEAD`` remains the fallback for a run with no
    upstream configured, where it is the only thing there is.
    """
    for ref in ("origin/main", "main"):
        base = subprocess.run(
            ["git", "merge-base", "HEAD", ref], cwd=REPO_ROOT,
            capture_output=True, text=True,
        )
        if base.returncode == 0 and base.stdout.strip():
            return base.stdout.strip()
    return head_sha()


def recorded_at_unreachable(recorded: str) -> str | None:
    """Why ``recorded`` is not a commit a reader can resolve, or None if it is.

    Reported as a FAILURE, not a note, wherever the comparison can be made at
    all: ``recorded_at_sha`` returns ``git merge-base HEAD <upstream>``, which
    is an ancestor of that upstream by construction, so a value that is *not*
    an ancestor can only have come from the pre-#361 code (a branch SHA, which
    is not on ``main`` when this check runs -- a squash deleted it outright,
    and a merge commit only puts it there afterwards; decisions/0010) or from
    a hand edit. There is no legitimate workflow that produces one, so
    refusing is safe.

    Returns None -- checks nothing -- when no upstream ref exists, which is the
    fresh-clone case ``recorded_at_sha``'s own HEAD fallback exists to serve.
    Failing there would break the case the fallback is for.
    """
    if not recorded or recorded == "unknown":
        return "recorded_at is missing"
    for ref in ("origin/main", "main"):
        if subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", ref], cwd=REPO_ROOT,
            capture_output=True, text=True,
        ).returncode != 0:
            continue
        ok = subprocess.run(
            ["git", "merge-base", "--is-ancestor", recorded, ref], cwd=REPO_ROOT,
            capture_output=True, text=True,
        ).returncode == 0
        if ok:
            return None
        return f"recorded_at {recorded[:12]} is not an ancestor of {ref}"
    return None  # no upstream to compare against; nothing to assert


def _git_out(*args: str) -> str | None:
    """``git <args>`` stdout in ``REPO_ROOT``, or None when git exits non-zero."""
    run = subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, text=True)
    return run.stdout if run.returncode == 0 else None


def resolve_commit(rev: str) -> tuple[str | None, str | None]:
    """Resolve ``rev`` to a 40-char commit SHA, or return ``(None, reason)``."""
    sha = _git_out("rev-parse", "--verify", "--quiet", "--end-of-options", f"{rev}^{{commit}}")
    if not sha:
        return None, f"revision {rev[:12]!r} could not be resolved"
    return sha.strip(), None


def measure_at_rev(rev: str) -> tuple[dict | None, str | None]:
    """Measure ``rev``'s package and seam map with this script's ``measure()``.

    Extracts only the two inputs ``measure()`` reads into a temporary
    directory and restores module globals afterwards. Returns
    ``(metrics, None)`` or ``(None, reason)`` -- never passes by skipping.

    A branch that widens the counting rules finds units in ``rev`` that its
    map never named. The branch's map names them, so each takes its seam from
    there; a unit neither map names still fails. Where both name a unit and
    disagree, ``rev``'s own map holds: it is ``rev`` that is measured.
    """
    global REPO_ROOT, PACKAGE_DIR, SEAM_MAP_FILE
    resolved, err = resolve_commit(rev)
    if err is not None or resolved is None:
        return None, err or f"revision {rev[:12]!r} could not be resolved"
    archive = subprocess.run(
        ["git", "archive", "--format=tar", resolved, "--",
         "custom_components/heatpump_optimizer", "tests/seam_map.json"],
        cwd=REPO_ROOT, capture_output=True,
    )
    if archive.returncode != 0:
        return None, f"git archive failed for {resolved[:12]}"
    saved = (REPO_ROOT, PACKAGE_DIR, SEAM_MAP_FILE)
    try:
        with tempfile.TemporaryDirectory(prefix="hpo-struct-rev-") as tmp:
            tmp_path = Path(tmp)
            with tarfile.open(fileobj=io.BytesIO(archive.stdout), mode="r:") as tf:
                tf.extractall(path=tmp_path, filter="data")
            pkg = tmp_path / "custom_components" / "heatpump_optimizer"
            REPO_ROOT = tmp_path
            PACKAGE_DIR = pkg
            SEAM_MAP_FILE = tmp_path / "tests" / "seam_map.json"
            try:
                result = measure()
            except SeamMapError as exc:
                now = json.loads(saved[2].read_text())["seams"] if saved[2].exists() else {}
                lent = {name: now[name] for name in exc.unmapped if name in now}
                if not lent:
                    raise
                SEAM_MAP_FILE.write_text(json.dumps({"seams": {**load_seam_map(), **lent}}))
                result = measure()
            return dict(result["metrics"]), None
    except (OSError, tarfile.TarError, SeamMapError, SyntaxError, UnicodeDecodeError, ValueError, KeyError) as exc:
        return None, f"could not measure {resolved[:12]}: {exc}"
    finally:
        _flow_static.cache_clear()
        REPO_ROOT, PACKAGE_DIR, SEAM_MAP_FILE = saved


def budget_table_at(rev: str) -> tuple[dict | None, str | None]:
    """``BUDGET_FILE`` as committed at ``rev``: ``(table, None)`` or ``(None, reason)``.

    ``(None, None)`` when ``rev`` resolves and simply does not carry the file.
    """
    rel = BUDGET_FILE.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    sha, err = resolve_commit(rev)
    if sha is None:
        return None, err
    listed = _git_out("ls-tree", sha, "--", rel)
    if listed is None:
        return None, f"could not inspect {rel} at {sha[:12]}"
    if not listed.strip():
        return None, None
    try:
        table = json.loads(_git_out("show", f"{sha}:{rel}") or "")
    except ValueError as exc:
        return None, f"{rel} at {sha[:12]} is invalid JSON: {exc}"
    if not isinstance(table, dict):
        return None, f"{rel} at {sha[:12]} is not a JSON object"
    return table, None


def landing_commit(key: str, upstream: str) -> tuple[str | None, str | None]:
    """The commit on ``upstream``'s first-parent line that brought row ``key`` in.

    ``(None, None)`` when that line does not carry the row at its tip.
    """
    rel = BUDGET_FILE.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    landed = None
    for sha in (_git_out("rev-list", "--first-parent", upstream, "--", rel) or "").split():
        table, err = budget_table_at(sha)
        if err is not None:
            return None, err
        if table is None or key not in table:
            break
        landed = sha
    return landed, None


class RowCaps(NamedTuple):
    """The caps ``unsettled_caps`` found in force instead of the table's numbers."""

    caps: dict[str, int]      # row -> the cap in force
    why: dict[str, str]       # row -> where that cap was measured
    local: set[str]           # rows main does not carry at the merge base
    errors: dict[str, str]    # row (or the table's file name) -> why it is unreadable


def main_line_commit(rev: str, tip: str) -> str:
    """The newest commit on ``tip``'s first-parent line that ``rev`` contains.

    ``rev`` itself when it is on that line, else where its side branch left it.
    """
    since = (_git_out("rev-list", "--first-parent", tip, f"^{rev}") or "").split()
    return f"{since[-1]}^1" if since else tip


def settled_rows(recorded: str, base: str) -> tuple[set[str] | None, str | None]:
    """The rows a table recorded at ``recorded`` settles on main's line up to ``base``.

    Main carried the row when ``--record`` ran, and has carried it ever since:
    a row dropped in between and brought back is a new landing. A ``recorded``
    off main's first-parent line stands for the commit where it left that line,
    since a table only a side branch held was never main's.
    """
    sha, err = resolve_commit(recorded)
    if sha is None:
        return None, err
    held = main_line_commit(sha, base)
    table, err = budget_table_at(held)
    if table is None:
        return None, err or "main had no budget table at the recorded_at commit"
    rows = set(table)
    rel = BUDGET_FILE.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    for sha in (_git_out("rev-list", "--first-parent", f"{held}..{base}", "--", rel) or "").split():
        table, err = budget_table_at(sha)
        if err is None:  # an unreadable table is no evidence that a row was dropped
            rows &= set(table or ())
    return rows, None


def recorded_at_moved(recorded: str, main: str) -> str | None:
    """Why ``recorded`` may not replace ``main``, ``recorded_at`` on main's line at the merge base.

    What a pull request writes there decides, once merged, which rows are
    settled for the next one, so it is ``main`` itself or a descendant of it.
    """
    sha, _ = resolve_commit(recorded)
    if sha is None or sha != recorded:
        return f"recorded_at {recorded!r} is not a full commit SHA"
    if resolve_commit(main)[0] and _git_out("merge-base", "--is-ancestor", main, sha) is None:
        return f"recorded_at {sha[:12]} is not main's {main[:12]} or a descendant of it"
    return None


def unsettled_caps(budgets: dict) -> RowCaps:
    """The cap in force for every row whose recorded number main never held.

    A recorded number is a cap only where main sat at it when it was recorded.
    A row that came in on a branch breaks that: main moves the measure under
    it until the pull request lands (P808, R11-RCA-MODEX). Such a row is judged
    by measured trees, never by its number or by the tree at ``recorded_at``,
    which other rows' re-records move:

      - PR-local (main has not landed it at the merge base): main's own measure
        there. The pull request may not raise it at all; growth the row must
        carry is a raise, made once the row is on main (P826).
      - landed, not re-recorded since: the lower of the landed tree and main
        just before it, so main holds the row where the landing left it.

    A row is settled, and its number is the cap, once ``--record`` has run on a
    base that carries it (``settled_rows``). The ``recorded_at`` values main has
    held since the row landed decide that, because the branch can write its own.
    They are read on main's first-parent line, which no side branch can write.
    The branch's is refused where it would loosen the next pull request: moved
    off main's line of descent, unsettling a row, or settling one above its
    landed cap that no ``--record`` wrote. Until the re-record is on main, the
    branch's number is in force only where it does not exceed the landed cap, or
    where it raises main's number, which ``budget_raise_gate`` prices. With
    every row settled this measures nothing.
    """
    found = RowCaps({}, {}, set(), {})
    if not BUDGET_FILE.resolve().is_relative_to(REPO_ROOT.resolve()):
        return found  # a throwaway table in a unit test
    upstream = next((ref for ref in ("origin/main", "main")
                     if _git_out("rev-parse", "--verify", "--quiet", ref)), None)
    if upstream is None:
        return found  # a git-less copy, or a clone with no upstream
    base = (_git_out("merge-base", "HEAD", upstream) or "").strip()
    if not base:
        found.errors[BUDGET_FILE.name] = f"git merge-base HEAD {upstream} failed"
        return found
    line = main_line_commit(base, upstream)  # the merge base may be a side commit
    base_table, err = budget_table_at(base)
    line_table, line_err = budget_table_at(line)
    if err or line_err:
        found.errors[BUDGET_FILE.name] = err or line_err or ""
        return found
    if line_table is None:
        return found  # main has no table yet: the absolute check stands
    base_table = base_table or {}
    rows = {k for k in budgets if k != "recorded_at"}
    absent = rows - set(base_table)
    recorded, main_recorded = budgets.get("recorded_at", ""), line_table.get("recorded_at", "")
    settled, err = settled_rows(recorded, line)
    # Main's own recorded_at being unreadable loosens nothing: its numbers stand.
    main_settled, _ = settled_rows(main_recorded, line)
    unsettled = absent | (rows - (set(line_table) if main_settled is None else main_settled))
    refused = [err or recorded_at_moved(recorded, main_recorded)]
    if settled is not None:
        refused += [f"recorded_at {recorded[:12]} would unsettle {key}"
                    for key in sorted(rows - unsettled - settled)]

    measured: dict[str, tuple[dict | None, str | None]] = {}

    def lowest(key: str, revs: list[str]) -> tuple[int | None, str | None]:
        values = []
        for rev in revs:
            if rev not in measured:
                measured[rev] = measure_at_rev(rev)
            metrics, why = measured[rev]
            if metrics is None or key not in metrics:
                return None, why or f"{rev[:12]} does not measure it"
            values.append(metrics[key])
        return min(values), None

    def once_settled(key: str, landed: str) -> bool:
        """Whether any table main held since ``landed`` settled ``key``: a rollback
        that reached main (#1140 landed one) reopens nothing."""
        held = (_git_out("rev-list", "--first-parent", f"{landed}..{line}", "--",
                         BUDGET_FILE.resolve().relative_to(REPO_ROOT.resolve()).as_posix()) or "").split()
        stamps = {(budget_table_at(sha)[0] or {}).get("recorded_at", "") for sha in held}
        return any(key in (settled_rows(stamp, line)[0] or ()) for stamp in stamps)

    for key in sorted(unsettled):
        rerecorded = key not in absent and key in (settled or ())
        landed, err = (None, None) if key in absent else landing_commit(key, upstream)
        revs, where = [base], f"PR-local row: main at merge base {base[:12]}"
        if landed and _git_out("merge-base", "--is-ancestor", landed, base) is not None:
            if once_settled(key, landed):
                continue
            revs, where = [landed, f"{landed}^1"], f"landed at {landed[:12]}, not re-recorded since"
        elif err is None:
            found.local.add(key)
        else:
            where = "its landing cannot be traced"
        cap, err = (None, err) if err is not None else lowest(key, revs)
        if cap is None and rerecorded:  # the re-record is the repair for a landing nobody can read
            where = f"landing unreadable: main at merge base {base[:12]}"
            cap, err = lowest(key, [base])
        if cap is None:
            found.errors[key] = f"{where}: {err}"
        elif not (rerecorded and (budgets[key] <= cap or budgets[key] > base_table[key])):
            found.caps[key] = cap
            found.why[key] = f" [{where}; the table says {budgets[key]}]"
            if rerecorded:
                refused.append(f"recorded_at {recorded[:12]} would settle {key} at"
                               f" {budgets[key]} without re-recording {key}")
    if any(refused):
        found.errors[BUDGET_FILE.name] = "; ".join(filter(None, refused))
    return found


# ---------------------------------------------------------------------------
# the recorded-number barrier, shared by every ratchet under tests/


def cap_problem(where: str, table: object, key: str, *, integer: bool = False,
                low: float = 0.0, low_open: bool = False,
                high: float | None = None) -> str | None:
    """Why ``table[key]`` cannot be a ratchet's recorded number, or None.

    The class this closes (#1583's review): Python's json reads ``NaN``,
    ``Infinity``, ``-Infinity`` and ``1e999`` as floats without complaint, and
    every comparison against NaN is False. Neither ``current > nan`` nor
    ``raw < nan`` ever fires, so a cap edited to NaN was an unlimited raise
    that this script printed as ``ok cut_views 110 <= nan``. Infinity passes
    by arithmetic. The other spellings fail differently per script and none of
    them says why: a string crashed one comparison and ``float()``-coerced in
    another (``"nan"`` into NaN), and a bool is 0 or 1 to Python.

    So every ratchet calls this on load and refuses before it compares. It
    refuses: an absent key, a bool, anything not an int or float, a
    non-finite number, a float where ``integer`` asks for a count, a value
    below ``low`` (or equal to it when ``low_open``), and one above ``high``.
    The message names the file, the key and the value, so the refusal is the
    fix's instructions.
    """
    if not isinstance(table, dict) or key not in table:
        return (f"{where}: {key} is absent -- a ratchet with no recorded "
                f"number compares against nothing")
    value = table[key]
    label = f"{where}: {key}={value!r:.40}"
    if isinstance(value, bool):
        return (f"{label} is a boolean, which Python compares as "
                f"{int(value)}; record the number")
    if not isinstance(value, (int, float)):
        return f"{label} is a {type(value).__name__}, not a number"
    # An int before isfinite: json reads a 400-digit integer as an exact int,
    # and math.isfinite (like every float() a ratchet then applies) raises
    # OverflowError on one no float can hold.
    if isinstance(value, int):
        if abs(value) > 2 ** 53:
            return (f"{label} is past the largest integer a float holds "
                    f"exactly, so no comparison with a measurement means "
                    f"anything")
    elif not math.isfinite(value):
        return (f"{label} is not finite: every comparison against NaN is "
                f"false and nothing exceeds Infinity, so this cap would be an "
                f"unlimited raise")
    if integer and not isinstance(value, int):
        return f"{label} is a float where a count is recorded"
    if value < low or (low_open and value == low):
        return f"{label} is {'at or ' if low_open else ''}below {low:g}"
    if high is not None and value > high:
        return f"{label} is above {high:g}"
    return None


def regression_rows(old: dict, new: dict) -> list[tuple[str, float, float]]:
    """Every metric a re-record would move in the WORSENING direction.

    The direction is uniformly ``new > old`` and needs no metric-specific
    knowledge: ``ratchet`` below compares every metric in the budgets table
    the same way -- above the budget fails, below it is headroom -- so every
    one of them is lower-is-better. A per-metric direction table would be one more
    hand-maintained list to rot, which is the class of defect #364 and #304
    both turned out to be, so there deliberately is not one.


    Keys absent from either side are not rows: a metric that appeared or
    disappeared is already a FAIL in ``ratchet`` ("measured but not in the
    budget table"), and it has no old and new to put side by side.
    """
    rows = []
    for key in sorted(set(old) & set(new)):
        if key == "recorded_at":
            continue
        if new[key] > old[key]:
            rows.append((key, old[key], new[key]))
    return rows


def improvement_rows(budgets: dict, metrics: dict) -> list[tuple[str, float, float]]:
    """Every metric the tree has moved BELOW its budget: the exact mirror of
    ``regression_rows``, ``new < old`` where that one is ``new > old``.

    These are the rows ``ratchet`` fails on (#350). It used to print
    ``the next PR may re-record to lock it in`` and pass, and that note has a
    measured 0-for-6 record: #338 opened five metrics of slack, the note
    printed on six consecutive commits including a full release stamp, and #340
    then added four more without clearing any. It is not a message people
    occasionally forget -- it is one nobody has ever acted on.

    What the unrecorded gap costs is the whole argument for failing. A budget
    sitting above the tree is not a loose gate, it is an ABSENT one: after #338
    removed ten dead symbols, five could have been reintroduced and #338's own
    gate -- the gate that PR added in order to remove them -- would have said
    nothing. Failing puts the re-record in the PR that EARNED it, which is the
    only PR that can say what moved and why.

    The tax is small and was measured before it was imposed: a failing gate
    would have fired on 2 of the last 18 commits on main, about 11%, and was
    silent across the first eleven. The tree improves rarely, which is exactly
    why the improvement is worth capturing when it happens.

    Same exclusion as ``regression_rows``, for the same reason:
    ``recorded_at`` is provenance rather than a metric. A key present on one
    side only is not a row either: it is already a FAIL in ``ratchet``
    ("measured but not in the budget table"), and it has no pair to compare.
    """
    rows = []
    for key in sorted(set(budgets) & set(metrics)):
        if key == "recorded_at":
            continue
        if metrics[key] < budgets[key]:
            rows.append((key, budgets[key], metrics[key]))
    return rows


def report_improvements(rows: list[tuple[str, float, float]], breached: bool) -> None:
    """Say what got better and how to write it down.

    The framing is a requirement of #350 and not decoration: *a gate that
    scolds a pull request for improving the tree will be worked around, and
    then it protects nothing*. So this block does not use the word breached, it
    names every metric that moved, and it prints the exact runnable command --
    a gate that demands a re-record without naming the command is
    unsatisfiable by anyone who has not read this file.

    ``breached`` suppresses the command, because ``--record`` REFUSES a table
    with a worsened row (#370). Offering it while a breach stands would send
    the author into a refusal, so the breach is named as the thing to settle
    first; the improvement is still listed, because it is still true.
    """
    print()
    print("########## %d metric(s) IMPROVED and not yet recorded ##########" % len(rows))
    print("  %-32s %12s %12s %10s" % ("metric", "budget", "measured", "delta"))
    for key, budget, current in rows:
        delta = current - budget
        shown = f"{delta:+.4f}" if isinstance(delta, float) else f"{delta:+}"
        print("  %-32s %12s %12s %10s  BETTER (lower is better)"
              % (key, budget, current, shown))
    print()
    print("  You made the tree better here, so write it down. The ratchet only")
    print("  guards numbers that are recorded: for everything in the gap between")
    print("  a budget and a better tree the gate is not loose, it is ABSENT, and")
    print("  the improvement can be given back without anything failing (#350).")
    print("  This belongs in the PR that earned it -- that is the only PR that can")
    print("  say what moved and why.")
    if breached:
        print()
        print("  A budget is also BREACHED above, so --record would refuse this table")
        print("  (#370). Settle the breach first: pay for the lines, or re-record the")
        print('  whole table with --allow-regression="<reason>" and put that reason in')
        print("  the commit message.")
        return
    print()
    print("  Run this, and commit the result with this change:")
    print()
    print("      python3 tests/structure.py --record")
    print()
    print("  Then say in the COMMIT message which rows moved and why -- the")
    print("  history of main keeps a commit message, never a PR body.")


def record_budgets(result: dict, allow_regression: str | None = None) -> int:
    """Write the budget table, refusing a re-record that loosens any metric.

    ``--record`` used to rewrite every key from the working tree without ever
    reading the table it replaced, so it could not tell locking in a gain from
    laundering a regression, and the resulting diff could not tell the row you
    meant to change from the row that came along with it (#370: that happened
    twice on 2026-09-03, both caught by a human noticing).

    That is latent while ``--record`` is rare and standing the moment #350
    makes an improving PR re-record in the PR that earned it: the gate then
    prints the exact command, the author runs it, and a metric that worsened
    in the same diff is written silently with the gate's own authority behind
    it. So the refusal is the default and the reason goes in the COMMIT, where
    ``main``'s history keeps it, rather than in a PR body that history does
    not carry (decisions/0010).
    """
    # Only the integration matters: a budget table describes its structure,
    # and this script itself being untracked is exactly the first-record
    # case, not a reason to warn.
    dirty = subprocess.run(
        ["git", "status", "--porcelain", "--", "custom_components"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    ).stdout.strip()
    if dirty:
        print("WARNING: the tree is dirty under custom_components/; the numbers")
        print("below describe the working tree, not commit %s." % head_sha()[:12])

    payload = dict(result["metrics"])
    previous: dict = {}
    if BUDGET_FILE.exists():
        previous = json.loads(BUDGET_FILE.read_text())

    # Against the caps in force: main's own movement is not this tree's
    # loosening. A cap that cannot be measured leaves the recorded number.
    rows = regression_rows({**previous, **unsettled_caps(previous).caps}, payload)
    if rows:
        print()
        print("########## re-record would LOOSEN %d budget(s) ##########" % len(rows))
        print("  %-32s %12s %12s %10s" % ("metric", "recorded", "measured", "delta"))
        for key, was, now in rows:
            print("  %-32s %12s %12s %10s  WORSE (lower is better)"
                  % (key, was, now, f"{now - was:+}"))
        if allow_regression is None or not allow_regression.strip():
            print()
            print("REFUSING to record. A re-record that moves a metric the wrong way")
            print("is a concession, not housekeeping, and it must not ride along in")
            print("the same command that locks in an improvement (#370).")
            print("If the loosening is deliberate, say why:")
            print()
            print('  python tests/structure.py --record \\')
            print('      --allow-regression="<why this budget must grow>"')
            print()
            print("and put that same reason in the COMMIT message, not the PR body:")
            print("main's history keeps a commit message, never a PR body.")
            return 1
        print()
        print("ALLOWED: %s" % allow_regression.strip())
        print("Repeat this reason in the commit message -- main's history")
        print("keeps a commit message and never a pull-request body.")

    payload["recorded_at"] = recorded_at_sha()
    BUDGET_FILE.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
    print()
    print("########## budget table written to %s ##########" % BUDGET_FILE)
    for key in sorted(payload):
        was = previous.get(key)
        if was is not None and was != payload[key]:
            print(f"  {key} = {payload[key]}   (was {was})")
        else:
            print(f"  {key} = {payload[key]}")
    return 0


def ratchet(result: dict) -> int:
    metrics = result["metrics"]
    if not BUDGET_FILE.exists():
        print("no budget table at %s; run: python tests/structure.py --record"
              % BUDGET_FILE)
        return 1
    budgets = json.loads(BUDGET_FILE.read_text())
    # Before any comparison: a cap that is not a finite count compares as
    # "ok" (NaN), crashes (a string), or means something nobody recorded.
    malformed = [p for p in (cap_problem(BUDGET_FILE.name, budgets, key, integer=True)
                             for key in sorted(budgets) if key != "recorded_at") if p]
    if malformed:
        for problem in malformed:
            print(f"FAIL {problem.split(': ', 1)[1]}")
        print(f"{len(malformed)} STRUCTURE BUDGET(S) MALFORMED -- every row is a")
        print("non-negative integer count; restore the recorded value, or re-record")
        print("with tests/structure.py --record.")
        return 1

    failures = 0
    print()
    print("########## ratchet vs %s (recorded_at %s) ##########"
          % (BUDGET_FILE.name, budgets.get("recorded_at", "?")[:12]))
    why = recorded_at_unreachable(budgets.get("recorded_at", ""))
    if why is not None:
        print(f"FAIL {why};")
        print("  the numbers cannot be traced to a tree anyone can check out.")
        print("  Re-record with tests/structure.py --record, which stamps the")
        print("  merge base -- a branch SHA is not on main yet (#361).")
        failures += 1
    budget_keys = {k: v for k, v in budgets.items() if k != "recorded_at"}
    unsettled = unsettled_caps(budgets)
    if BUDGET_FILE.name in unsettled.errors:
        print(f"FAIL {BUDGET_FILE.name}: {unsettled.errors[BUDGET_FILE.name]}")
        failures += 1
    # From here a row's cap is the one in force, not always the number recorded.
    budget_keys.update(unsettled.caps)
    improvements = improvement_rows(
        {k: v for k, v in budget_keys.items() if k not in unsettled.local}, metrics)
    improved = {key for key, _, _ in improvements}
    for key in sorted(set(budget_keys) | set(metrics)):
        if key not in budget_keys:
            print(f"FAIL {key}: measured but not in the budget table -- re-record")
            failures += 1
            continue
        if key not in metrics:
            print(f"FAIL {key}: in the budget table but never measured -- re-record")
            failures += 1
            continue
        budget, current = budget_keys[key], metrics[key]
        if key in unsettled.errors:
            print(f"FAIL {key}: the cap in force could not be measured ({unsettled.errors[key]})")
            failures += 1
            continue
        why = unsettled.why.get(key, "")
        if current > budget:
            print(f"FAIL {key} {current} > {budget} (+{current - budget}){why}")
            failures += 1
        elif key in improved:
            print(f"  gain {key} {current} (budget {budget},"
                  f" {current - budget:+d}; not yet recorded -- see below){why}")
        else:
            print(f"  ok   {key} {current} <= {budget}{why}")
    if improvements:
        # Not `bool(failures)`: what suppresses the command is precisely what
        # --record would refuse, which is a row over its budget. A key-set
        # mismatch also fails above and is also settled BY re-recording, so
        # offering the command there is right.
        report_improvements(
            improvements, breached=bool(regression_rows(budget_keys, metrics))
        )
    print()
    if failures:
        print(f"{failures} STRUCTURE BUDGET(S) BREACHED")
        print("Three responses, all of them deliberate: pay for the lines")
        print("elsewhere; re-record because the tree genuinely improved; or, for")
        print("a genuine new production FEATURE, RAISE the budget because the")
        print("capability is worth the structure it costs. Paying is the first")
        print("question; a raise is for when the honest answer is that you")
        print("cannot. A raise needs the repository OWNER'S EXPLICIT CONFIRMATION")
        print("before the branch is pushed -- stop and ask, do not push and")
        print("explain.")
        print("A budget may only be re-recorded deliberately, on a clean tree,")
        print("with the reason in the COMMIT -- never to make a failure go away.")
        print("--record refuses any row that moves the wrong way unless you pass")
        print('--allow-regression="<reason>", and that reason belongs in the commit')
        print("message: main's history keeps it and never a pull-request body.")
        return 1
    if improvements:
        # Deliberately not counted with the breaches above and deliberately not
        # worded like one. This run failed because the tree got BETTER, and the
        # only thing missing is the record of it (#350). Exit 2, not 1: a
        # violation and an unrecorded gain are not the same report (#808).
        print("%d STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED" % len(improvements))
        print("Nothing here is a violation. Run the command above, commit the")
        print("table with this change, and say in the commit which rows moved.")
        return 2
    print("STRUCTURE RATCHET PASSED")
    return 0


SELF_CHECK_SOURCE = '''
from .grid_fee import max_abs_component as gf_max, min_component
import package.submodule as sub

TABLE = {"row": "WANTED"}


def recurse(n):
    return recurse(n - 1)


def read(config, const):
    return config.get(getattr(const, f"CONF_{TABLE['row']}"))
'''


# ``_depth`` is stored by core and so crosses the fetch seam; ``_cache`` is
# stored by the fetch method and so is that seam's own. One read of one of
# them goes in the hole, written every way the coordinator spells a read of
# its own state -- the point being that the spelling must not set the price.
SEAM_SELF_CHECK_SOURCE = '''
class Coordinator:
    def __init__(self):
        self._ctx = None
        self._depth = 0

    def _fetch_prices(self):
        self._cache = 1
%s
'''
SEAM_SELF_CHECK_SPELLINGS = (
    "        return self.%(attr)s",
    '        return getattr(self, "_ctx", self).%(attr)s',
    "        return self._ctx.%(attr)s",
    '        ctx = getattr(self, "_ctx", self)\n        return ctx.%(attr)s',
    "        ctx = self._ctx\n        return ctx.%(attr)s",
    "        ctx: Any = self._ctx\n        return ctx.%(attr)s",
)
SEAM_SELF_CHECK_FOREIGN = (
    "        ctx = elsewhere()\n        return ctx._depth",
    '        other = elsewhere()\n        return getattr(other, "_ctx", other)._depth',
    # an opaque call's co-argument, or a module it is called on, is not
    # what it is handed: neither becomes the coordinator
    "        other = elsewhere()\n        record(other, self)\n        return other._depth",
    "        clock.as_utc(self)\n        return clock._depth",
)
# The alias and the getter the round-10 fix review planted (O19): each holds
# the same reads as the direct spelling, and must price the same.
SEAM_SELF_CHECK_REPEATS = (
    "        return self._depth + self._depth",
    "        depth = self._depth\n        return depth + depth",
)
# ``__init__`` and ``_state`` are the learning seam's, so it owns both
# attributes; the fetch body reads them directly or through ``_state``.
SEAM_SELF_CHECK_GETTER_SOURCE = '''
class Coordinator:
    def __init__(self):
        self._depth = 0
        self._limit = 0

    def _state(self):
%s

    def _fetch_prices(self):
%s
'''
SEAM_SELF_CHECK_GETTER_HELPERS = ('''
def _state(owner):
    return owner._depth, owner._limit
''', '''
def _state(owner):
    ctx: Any = getattr(owner, "_ctx", owner)
    return ctx
''')
# Each hands its caller both reads (O19): the round-10 plant, and the
# spellings of it its fix review found still paying (review/2711).
SEAM_SELF_CHECK_GETTERS = (
    "        return self._depth, self._limit",
    "        \"\"\"Both.\"\"\"\n        return (self._depth, self._limit)",
    "        ctx = self._ctx\n        return [ctx._depth, ctx._limit]",
    '        return {"depth": self._depth, "limit": self._limit}',
    "        pass\n        return self._depth, self._limit",
    "        return tuple((self._depth, self._limit))",
    "        return (self._depth, self._limit)[:]",
    "        return dict(b=self._depth, c=self._limit)",
    "        return self._depth, self._limit, None",
    "        return (self._depth,) + (self._limit,)",
    "        out = []\n        out.append(self._depth)\n        out.append(self._limit)\n        return out",
    "        both = lambda: (self._depth, self._limit)\n        return both",
    "        yield self._depth\n        yield self._limit",
)
# Each hands back the coordinator itself; the caller reads both through it.
SEAM_SELF_CHECK_ROOT_GETTERS = (
    "        return self",
    "        return (self,)",
    '        ctx: Any = getattr(self, "_ctx", self)\n        return ctx',
)
SEAM_SELF_CHECK_DIRECT = "        return self._depth, self._limit"
SEAM_SELF_CHECK_THROUGH = "        return self._state()"
SEAM_SELF_CHECK_THROUGH_ROOT = "        me = self._state()\n        return me._depth, me._limit"
# Each reads both and hands back none of it -- a fresh bool or str, or
# nothing -- so the call is the one edge it always was.
SEAM_SELF_CHECK_FRESH = (
    "        return self._depth > self._limit",
    '        return f"{self._depth}/{self._limit}"',
    "        return not (self._depth or self._limit)",
    "        if self._depth or self._limit:\n            return None",
)
# Each hands back ``_depth`` and does more: reads ``_limit`` without handing
# it back, or stores it. The edge stays, and ``_depth`` is read on top.
SEAM_SELF_CHECK_MORE = (
    "        return self._depth if self._limit else None",
    "        self._limit = 1\n        return self._depth",
)
# Every other way a learning-seam unit can hand ``_fetch_prices`` both reads
# (review/2711 round 2, and the enumeration of its round 3): each family is
# (what the class adds, what ``_fetch_prices`` runs), and each must price as
# the two direct reads. Channel: how the state leaves the callee. Reach: how
# the callee is reached. A family whose rule is deleted reads cheaper.
_D = "self._depth, self._limit"
SEAM_SELF_CHECK_CHANNELS = {
    "an argument the callee stores into, mutates or calls": (
        (f"    def _state(self, out):\n        out['d'], out['l'] = {_D}\n",
         "        st = {}\n        self._state(st)\n        return st"),
        (f"    def _state(self, out):\n        out.extend(({_D}))\n",
         "        st = []\n        self._state(st)\n        return st"),
        (f"    def _state(self, out):\n        setattr(out, 'd', self._depth)\n"
         "        setattr(out, 'l', self._limit)\n",
         "        st = Box()\n        self._state(st)\n        return st"),
        (f"    def _state(self, out):\n        o = out\n        o.append(({_D}))\n",
         "        st = []\n        self._state(st)\n        return st"),
        (f"    def _state(self, cb):\n        cb({_D})\n",
         "        box = []\n        self._state(lambda *a: box.extend(a))\n        return box"),
        (f"    def _state(self, out):\n        out.append(({_D}))\n\n"
         "    def _relay(self, out):\n        self._state(out)\n",
         "        st = []\n        self._relay(st)\n        return st"),
        (f"    def _state(self):\n        global SEEN\n        SEEN = ({_D})\n",
         "        self._state()\n        return SEEN"),
    ),
    "the coordinator itself, left in an argument or a local": (
        ("", "        box = []\n        box.append(self)\n        return box[0]._depth, box[0]._limit"),
        ("    def _state(self, out):\n        out.append(self)\n",
         "        box = []\n        self._state(box)\n        me = box[0]\n"
         "        return me._depth, me._limit"),
    ),
    "an exception the callee raises, or lets pass": (
        (f"    def _state(self):\n        raise LookupError({_D})\n",
         "        try:\n            self._state()\n        except LookupError as e:\n"
         "            return e.args"),
        (f"    def _state(self):\n        raise LookupError({_D})\n\n"
         "    def _relay(self):\n        self._state()\n",
         "        try:\n            self._relay()\n        except LookupError as e:\n"
         "            return e.args"),
        (f"    def _state(self):\n        raise LookupError({_D})\n\n"
         "    def _relay(self):\n        try:\n            self._state()\n"
         "        except LookupError as e:\n            return e",
         "        return self._relay().args"),
    ),
    "the callee reached through its class, a literal or computed name, or a dict": (
        (f"    def _state(self):\n        return {_D}\n", "        return type(self)._state(self)"),
        (f"    def _state(self):\n        return {_D}\n", "        return self.__class__._state(self)"),
        (f"    def _state(self):\n        return {_D}\n", "        return Coordinator._state(self)"),
        ("    def _state(self, me):\n        return me._depth, me._limit\n",
         "        return type(self)._state(None, self)"),
        ("    def _state(self, me):\n        return me._depth, me._limit\n",
         "        return Coordinator._state(None, self)"),
        (f"    def _state(self):\n        return {_D}\n", "        return getattr(self, '_state')()"),
        ("    def _state(self):\n        return getattr(self, '_depth'), vars(self)['_limit']\n",
         "        return self._state()"),
        ("    def _state(self):\n        return self.__dict__.get('_depth'), type(self)._limit\n",
         "        return self._state()"),
        ("", "        n = '_'\n        return getattr(self, n + 'depth'), getattr(self, n + 'limit')"),
        ("", "        return tuple(getattr(self, n) for n in ('_depth', '_limit'))"),
    ),
    "the callee handed on uncalled: an alias, a partial, a callback": (
        (f"    def _state(self):\n        return {_D}\n", "        g = self._state\n        return g()"),
        (f"    def _state(self):\n        return {_D}\n",
         "        return functools.partial(self._state)()"),
        (f"    def _state(self):\n        return {_D}\n",
         "        return (lambda f: f())(self._state)"),
        (f"    def _state(self):\n        return {_D}\n", "        return self._state.__call__()"),
    ),
    "the coordinator in a parameter not spelt self": (
        ("    def _state(me):\n        return me._depth, me._limit\n", "        return self._state()"),
        ("    def _state(self, me):\n        return me._depth, me._limit\n",
         "        return self._state(self)"),
        ("    @staticmethod\n    def _state(me):\n        return me._depth, me._limit\n",
         "        return self._state(self)"),
        ("    def _state(self, me):\n        return me._depth, me._limit\n",
         "        g = self._state\n        return g(self)"),
        ("    def _state(self, me):\n        return me._depth, me._limit\n",
         "        return functools.partial(self._state, self)()"),
    ),
    "a dunder Python calls unnamed": (
        (f"    def __getitem__(self, k):\n        return ({_D})[k]\n",
         "        return self[0], self[1]"),
        (f"    def __iter__(self):\n        return iter(({_D}))\n", "        d, l = self\n        return d, l"),
        (f"    def __getattr__(self, name):\n        return {_D}\n", "        return self._pair"),
    ),
    "a class-body descriptor": (
        (f"    _pair = property(lambda s: (s._depth, s._limit))\n", "        return self._pair"),
        ("    _pair = _pair_view('_depth', '_limit')\n", "        return self._pair"),
        (f"    def _get(self):\n        return {_D}\n    _pair = property(_get)\n",
         "        return self._pair"),
    ),
}


def seam_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin what ``cut_<seam>`` prices as a reference, spelling by spelling.

    ``getattr(self, "_ctx", self).X`` falls back to ``self``, so it reaches
    what ``self.X`` reaches and an extraction still has to make it explicit.
    Matching only ``ast.Attribute`` on ``ast.Name("self")`` scored it zero, so
    #500's 131 rewrites were recorded as a 138-point drop across five seams
    with no reference removed, and four merges of halt-or-extract decisions
    were taken against those denominators before anything noticed.

    The second assertion is the one the direct ``self._ctx.X`` spelling needs.
    Pricing the hop instead of what lies beyond it costs the same in total
    while attributing every read to ``_ctx``, which core owns -- so a seam is
    charged for reaching state it owns itself.
    """

    seams = {"__init__": "core", "_fetch_prices": "fetch"}

    def cut(body: str, rename: str = "_fetch_prices", seam_map=seams) -> int:
        tree = ast.parse((SEAM_SELF_CHECK_SOURCE % body).replace("_fetch_prices", rename))
        cls = next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
        return seam_metrics(cls, seam_map)["cut_costs"]["cut_fetch"]

    def refused(seam_map: dict[str, str]) -> bool:
        try:
            cut("        return 0", seam_map=seam_map)
        except SeamMapError:
            return True
        return False

    def total(getter: str, body: str, helper: int | None = None, prop: bool = False,
              setter: bool = False) -> int:
        source = SEAM_SELF_CHECK_GETTER_SOURCE
        if helper is not None:
            body = body.replace("self._state()", "_state(self)")
        if prop:
            source = source.replace("    def _state", "    @property\n    def _state")
            body = body.replace("self._state()", "self._state")
        if setter:
            source = source.replace("    def _fetch_prices", "    @_state.setter\n"
                                    "    def _state(self, value):\n        self._depth = value\n\n"
                                    "    def _fetch_prices")
        tree = ast.parse(source % (getter or "        pass", body))
        cls = next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
        seam_map = {"__init__": "learning", "_state": "learning", "_fetch_prices": "fetch"}
        helpers = None
        if helper is not None:
            cls.body = [m for m in cls.body if getattr(m, "name", "") != "_state"]
            fn = ast.parse(SEAM_SELF_CHECK_GETTER_HELPERS[helper]).body[0]
            helpers = {"coordinator._state": (fn, frozenset({"owner"}))}
            seam_map = {"__init__": "learning", "coordinator._state": "learning",
                        "_fetch_prices": "fetch"}
        return seam_metrics(cls, seam_map, helpers)["seam_cut_total"]

    def hidden(setter: str) -> int:
        tree = ast.parse("class Coordinator:\n    def __init__(self):\n        self._depth = 0\n"
                         "    @property\n    def _state(self):\n        return self._depth > 1\n"
                         + setter)
        return seam_metrics(tree.body[0], {"__init__": "core", "_state": "learning"}
                            )["cut_costs"]["cut_learning"]

    def planted(extra: str, body: str) -> int:
        tree = ast.parse("class Coordinator:\n    def __init__(self):\n        self._depth = 0\n"
                         "        self._limit = 0\n\n" + extra
                         + "\n    def _fetch_prices(self):\n" + body + "\n")
        cls = tree.body[0]
        seam_map = {m.name: "learning" for m in cls.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        return seam_metrics(cls, {**seam_map, "_fetch_prices": "fetch"})["seam_cut_total"]

    spare = "    def _spare(self):\n        self._other = 0\n"   # a third attribute, stored
    direct = total(SEAM_SELF_CHECK_FRESH[0], SEAM_SELF_CHECK_DIRECT)
    edge = total(SEAM_SELF_CHECK_FRESH[0], SEAM_SELF_CHECK_THROUGH)
    more = total(SEAM_SELF_CHECK_FRESH[0], "        self._state()\n        return self._depth")
    base = cut("        return 0")
    crossing = [cut(t % {"attr": "_depth"}) for t in SEAM_SELF_CHECK_SPELLINGS]
    owned = [cut(t % {"attr": "_cache"}) for t in SEAM_SELF_CHECK_SPELLINGS]
    foreign = [cut(b) for b in SEAM_SELF_CHECK_FOREIGN]
    return (
        ("a read that crosses the seam costs one, however it is spelt",
         all(c == base + 1 for c in crossing)),
        ("a read of what the seam owns costs nothing, however it is spelt",
         all(c == base for c in owned)),
        ("the state root is the binding, not the name it is bound to",
         all(c == base for c in foreign)),
        ("a second read of an attribute, or a local alias of it, costs nothing more (O19)",
         all(cut(t) == crossing[0] for t in SEAM_SELF_CHECK_REPEATS)),
        ("a call is priced by what escapes through its return: a getter of k reads"
         " costs the k reads, however it is spelt (O19)",
         all(total(g, SEAM_SELF_CHECK_THROUGH) == direct for g in SEAM_SELF_CHECK_GETTERS)
         and total("", SEAM_SELF_CHECK_THROUGH, helper=0) == direct
         and total(SEAM_SELF_CHECK_GETTERS[0], SEAM_SELF_CHECK_THROUGH, prop=True) == direct
         and total(SEAM_SELF_CHECK_GETTERS[0], SEAM_SELF_CHECK_THROUGH, prop=True,
                   setter=True) == direct),
        ("a callee handing back the coordinator itself is read through: what the"
         " caller reads through it is its reads",
         all(total(g, SEAM_SELF_CHECK_THROUGH_ROOT) == direct
             for g in SEAM_SELF_CHECK_ROOT_GETTERS)
         and total("", SEAM_SELF_CHECK_THROUGH_ROOT, helper=1) == direct),
        ("a callee handing back nothing of the state is the one edge it was",
         edge != direct
         and all(total(g, SEAM_SELF_CHECK_THROUGH) == edge for g in SEAM_SELF_CHECK_FRESH)),
        ("a callee that does more than hand back what it reads keeps its edge,"
         " and what escapes is read on top",
         more == edge + total(SEAM_SELF_CHECK_FRESH[0], "        return self._depth") > edge
         and all(total(g, SEAM_SELF_CHECK_THROUGH) == more for g in SEAM_SELF_CHECK_MORE)),
        ("a property's setter hides none of its getter's reads",
         hidden("") == hidden("    @_state.setter\n    def _state(self, value):\n        pass\n") > 0),
        *((f"a callee handing both reads on through {family} costs at least the two reads (O19)",
           all(planted(extra, body) >= planted("", f"        return {_D}")
               for extra, body in cases))
          for family, cases in SEAM_SELF_CHECK_CHANNELS.items()),
        ("a name only ever bound to literals reads exactly those attributes, no more",
         planted(spare, "        return tuple(getattr(self, n) for n in ('_depth', '_limit'))")
         == planted(spare, f"        return {_D}")
         < planted(spare, "        n = '_'\n        return getattr(self, n + 'depth'), getattr(self, n + 'limit')")),
        ("a callee handing nothing on through a parameter or a reference is still the edge",
         planted("    def _state(self, out):\n        return self._depth > self._limit\n",
                 "        return self._state([])")
         == planted("    def _state(self):\n        return self._depth > self._limit\n",
                    "        g = self._state\n        return g()")
         == planted("    def _state(self):\n        return self._depth > self._limit\n",
                    "        return self._state()")
         != planted("", f"        return {_D}")),
        ("a property is a callee: read from another seam, it is priced as a call",
         total(SEAM_SELF_CHECK_FRESH[0], SEAM_SELF_CHECK_THROUGH, prop=True)
         == edge
         == total(SEAM_SELF_CHECK_FRESH[0], SEAM_SELF_CHECK_THROUGH, prop=True,
                  setter=True)),
        ("a method's seam is its map entry, not its name (#1539)",
         cut("        return self._depth", "_zz", {"__init__": "core", "_zz": "fetch"})
         == crossing[0]),
        ("a method the map does not name is refused",
         refused({"__init__": "core"})),
        ("a map entry naming no method, or no seam, is refused",
         refused({**seams, "_gone": "core"}) and refused({**seams, "__init__": "nowhere"})),
    )


AUDIT_SELF_CHECK_CONST = 'CONF_PROVEN: Final = "proven"\n'
AUDIT_SELF_CHECK_PROOF = (
    'TABLE = {"row": "PROVEN"}\n'
    'def read(config, const):\n'
    '    return config.get(getattr(const, f"CONF_{TABLE[\'row\']}"))\n'
)
AUDIT_SELF_CHECK_ENTRY = {
    ("const.py", "CONF_PROVEN"): ("thermal_model.py", "PROVEN", "CONF_", "self-check"),
}


def audit_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin every way a ``DYNAMIC_REFERENCES`` entry is allowed to rot (#364).

    An allowlist is only as honest as the re-check behind it, and a check has
    nothing else to catch it when it goes: drop the "is the bare string still
    there" clause and the four constants stay exempt for ever, silently, which
    is the failure mode the list must not have. So the audit is driven here
    against a two-module tree of our own, once per rot mode, and each
    assertion is one of the clauses.
    """
    const_rel = str((PACKAGE_DIR / "const.py").relative_to(REPO_ROOT))

    def audit(const_src: str | None, proof_src: str, referenced: set[tuple[str, str]]):
        trees = [(PACKAGE_DIR / "thermal_model.py", ast.parse(proof_src))]
        defs: dict[tuple[str, str], int] = {}
        if const_src is not None:
            trees.insert(0, (PACKAGE_DIR / "const.py", ast.parse(const_src)))
            defs[(const_rel, "CONF_PROVEN")] = 1
        return dynamic_reference_audit(
            trees, defs, referenced, entries=AUDIT_SELF_CHECK_ENTRY
        )

    healthy = audit(AUDIT_SELF_CHECK_CONST, AUDIT_SELF_CHECK_PROOF, set())
    no_literal = audit(AUDIT_SELF_CHECK_CONST, AUDIT_SELF_CHECK_PROOF.replace(
        '"PROVEN"', '"SOMETHING_ELSE"'), set())
    no_lookup = audit(AUDIT_SELF_CHECK_CONST, AUDIT_SELF_CHECK_PROOF.replace(
        'getattr(const, f"CONF_{TABLE[\'row\']}")', "const.CONF_OTHER"), set())
    no_symbol = audit(None, AUDIT_SELF_CHECK_PROOF, set())
    now_static = audit(AUDIT_SELF_CHECK_CONST, AUDIT_SELF_CHECK_PROOF,
                       {(const_rel, "CONF_PROVEN")})

    return (
        ("a proven dynamic reference exempts its symbol, with no complaint",
         healthy == ({(const_rel, "CONF_PROVEN")}, [])),
        ("the bare string going away is caught, and the symbol counts again",
         not no_literal[0] and len(no_literal[1]) == 1),
        ("the getattr lookup going away is caught",
         not no_lookup[0] and len(no_lookup[1]) == 1),
        ("an entry whose symbol no longer exists is caught",
         not no_symbol[0] and len(no_symbol[1]) == 1),
        ("an entry the tree no longer needs is caught",
         not now_static[0] and len(now_static[1]) == 1),
    )


BOUND_SELF_CHECK_SOURCES = {
    "a.py": "from . import b\nfrom .c import shared as alias\n_LOGGER = 1\n"
            "def f(thing):\n    return alias() + b.g() + thing.untyped + self.own\n"
            "def recurse(n):\n    return recurse(n - 1)\n",
    "b.py": "_LOGGER = 2\ndef g():\n    return _LOGGER\ndef h(): pass\n"
            "def untyped(): pass\ndef own(): pass\n",
    "c.py": "def shared(): pass\n_LOGGER = 3\ndef g(): pass\n",
}


def bound_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin ``bound_references``' four arms on a three-module tree (#1538)."""
    bound = bound_references(
        [(PACKAGE_DIR / m, ast.parse(src)) for m, src in BOUND_SELF_CHECK_SOURCES.items()])
    refs = {(Path(rel).name, name) for rel, name in bound}
    c_logger = (str((PACKAGE_DIR / "c.py").relative_to(REPO_ROOT)), "_LOGGER")
    return (
        ("an aliased import resolves to the symbol it binds", ("c.py", "shared") in refs),
        ("a same-named symbol read elsewhere is not a reference",
         ("b.py", "_LOGGER") in refs and not {("a.py", "_LOGGER"), ("c.py", "_LOGGER")} & refs),
        ("the screen reports a symbol whose name another module reads",
         is_dead_symbol(c_logger, bound, set())),
        ("m.N reaches N in m and nothing else",
         ("b.py", "g") in refs and not {("b.py", "h"), ("c.py", "g")} & refs),
        ("x.N on an untyped value reaches every top-level N", ("b.py", "untyped") in refs),
        ("self.N is not a module reference", ("b.py", "own") not in refs),
        ("a function calling itself is not bound-referenced", ("a.py", "recurse") not in refs),
    )


ROLE_SELF_CHECK_SOURCES = {
    "coordinator.py":
        "class HeatPumpOptimizerCoordinator:\n"
        "    def __init__(self):\n"
        "        self._depth = 0\n"
        "    def tick(self):\n"
        "        return _helper(self) + self.used\n"
        "    @property\n"
        "    def used(self):\n"
        "        return 1\n"
        "    @property\n"
        "    def unread(self):\n"
        "        return 2\n"
        "    def recur(self):\n"
        "        return self.recur()\n"
        "    def shared(self):\n"
        "        return 3\n"
        "def _helper(owner):\n"
        "    return owner._depth\n",
    "pump.py":
        "from .coordinator import HeatPumpOptimizerCoordinator\n"
        "from .other import *\n"
        "def poke(coord: HeatPumpOptimizerCoordinator, thing):\n"
        "    unread = coord.tick() + thing.shared() + STARRED\n"
        "    coord._depth += 1\n"
        "    return relay(coord) + unread\n"
        "def relay(c):\n"
        "    return inner(c)\n"
        "def inner(renamed):\n"
        "    renamed._log.append(1)\n"
        "    return renamed._depth\n",
    "other.py":
        "STARRED = 1\n"
        "class Other:\n"
        "    def shared(self):\n"
        "        return 4\n",
}

# One window written twice in one function is an in-function copy; the same
# window in a second function is a clone class, and three consecutive copies
# of one statement are a run, so neither of those is.
IN_FUNCTION_SELF_CHECK_SOURCES = {
    "twice": (
        "def twice(xs, k):\n"
        "    t = sum(v * k for v in xs if v > 0)\n"
        "    r = max(t, len(xs) * k - 1)\n"
        "    print(r)\n"
        "    t = sum(v * k for v in xs if v > 0)\n"
        "    r = max(t, len(xs) * k - 1)\n"
        "    return r\n"),
    "two_functions": (
        "def one(xs, k):\n"
        "    t = sum(v * k for v in xs if v > 0)\n"
        "    r = max(t, len(xs) * k - 1)\n"
        "    print(r)\n"
        "    t = sum(v * k for v in xs if v > 0)\n"
        "    r = max(t, len(xs) * k - 1)\n"
        "    return r\n"
        "def other(xs, k):\n"
        "    t = sum(v * k for v in xs if v > 0)\n"
        "    r = max(t, len(xs) * k - 1)\n"
        "    return r\n"),
    "run": (
        "def run(xs, k):\n"
        "    t = max(sum(v * k for v in xs if v > 0), len(xs) * k - 1)\n"
        "    t = max(sum(v * k for v in xs if v > 0), len(xs) * k - 1)\n"
        "    t = max(sum(v * k for v in xs if v > 0), len(xs) * k - 1)\n"
        "    return t\n"),
}

#: ``reader.py`` binds five names: one loaded, one only named in a string, one
#: re-imported from it by ``user.py``, and two read nowhere (one through ``as``).
UNUSED_IMPORT_SELF_CHECK_SOURCES = {
    "const.py": "READ = 1\nNAMED = 2\nPASSED = 3\nUNREAD = 4\nORIGINAL = 5\n",
    "reader.py": ("from .const import READ, NAMED, PASSED, UNREAD\n"
                  "from .const import ORIGINAL as renamed\n"
                  "from .const import *\n"
                  "__all__ = ['NAMED']\n"
                  "def f():\n    return READ\n"),
    "user.py": "from .reader import PASSED\nprint(PASSED)\n",
}

# One window, three spellings of it: a second copy in another module is a
# copy, and a third costs one more, not two more.
DUP_SELF_CHECK_BODY = (
    "def {name}({a}, {b}):\n"
    "    {t} = sum(v * {b} for v in {a} if v > 0)\n"
    "    return max({t}, len({a}) * {b} - 1)\n"
)

# A cycle through a function-scope import, and the same edge under
# TYPE_CHECKING, which never runs.
CYCLE_SELF_CHECK_SOURCES = {
    "a.py": "def f():\n    from . import b\n    return b\n",
    "b.py": "from . import a\n",
}
CYCLE_SELF_CHECK_GUARDED = "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from . import a\n"

# A member whose only load is an untyped x.n, where another class holds a
# FIELD n (a self.n store, or a class-body annotation), not a method n: the
# shape D7-s3-01's DefrostDerate.samples hid behind AccuracyTracker.samples.
FIELD_SELF_CHECK_SOURCE = (
    "class Tracker:\n"
    "    def __init__(self):\n"
    "        self.samples = []\n"
    "class Record:\n"
    "    count: int = 0\n"
    "class Derate:\n"
    "    @property\n"
    "    def samples(self):\n"
    "        return 1\n"
    "    @property\n"
    "    def count(self):\n"
    "        return 2\n"
    "def read(thing):\n"
    "    return thing.samples + thing.count\n"
)


# D7-s3-01's six, in miniature: a member whose every load is on a receiver
# the source types to ANOTHER class -- by constructor, return annotation,
# tuple unpacking, class object or the arguments of every call -- is dead, not
# name-kept; a Protocol receiver, an attribute some untyped receiver stores and
# the parameter of a function that escapes as a value stay untyped (the last
# is archscore's B3b: an extraction into unannotated parameters must not hide
# a dead member).
TYPED_SELF_CHECK_SOURCE = (
    "from typing import Protocol\n"
    "import numpy as np\n"
    "class Shape:\n"
    "    def size(self):\n        return 1\n"
    "class Other:\n"
    "    def size(self):\n        return 2\n"
    "class Maker:\n"
    "    def zeros(self) -> Shape:\n        return Shape()\n"
    "class Gauge:\n"
    "    def level(self):\n        return 1\n"
    "class Tank:\n"
    "    level: float = 0.0\n"
    "class Cusum:\n"
    "    def reset(self):\n        return 0\n"
    "class Comfort:\n"
    "    def reset(self):\n        return 1\n"
    "    @classmethod\n"
    "    def restore(cls, d) -> 'Comfort':\n        return cls()\n"
    "class Reading:\n"
    "    value: float | None = None\n"
    "class Reader:\n"
    "    def read(self, key) -> Reading:\n        return Reading()\n"
    "    def pair(self) -> tuple[Reading, int]:\n        return Reading(), 1\n"
    "    def value(self, key):\n        return 2\n"
    "    def flag(self):\n        return 3\n"
    "class Held(Protocol):\n"
    "    def flag(self): ...\n"
    "class Owner:\n"
    "    def __init__(self, name):\n"
    "        self._comfort = Comfort()\n"
    "        self._watch = Comfort.restore({})\n"
    "        setattr(self, name, None)\n"
    "    def tick(self, reader: Reader, held: Held):\n"
    "        got = reader.read('k')\n"
    "        first, _n = reader.pair()\n"
    "        return (self._comfort.reset() + self._watch.reset() + got.value\n"
    "                + first.value + held.flag() + self._part(Tank()))\n"
    "    def _part(self, piece):\n"
    "        return piece.level\n"
    "def run():\n"
    "    return Owner('n').tick(Reader(), None) + np.zeros(3).size\n"
)
TYPED_SELF_CHECK_POISON = ("def poke(thing, other):\n    thing._comfort = other\n"
                           "def leak(thing):\n    return thing._part\n")


def _filler(name: str, methods: int, tail: str = "") -> str:
    """A class of ``methods`` two-line methods, then ``tail`` in its body."""
    return f"class {name}:\n" + "".join(
        f"    def m{i}(self):\n        return {i}\n" for i in range(methods)) + tail


# A 12-line method, inline in the coordinator or cut verbatim into a helper.
MOVED_BODY = "".join(f"    x{i} = {i}\n" for i in range(10)) + "    return x0\n"


def class_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin class_excess_loc (D7-s1-01; #2285's review): growth, a move, a merge."""
    coord = COORDINATOR_CLASS_NAME

    def excess(**modules: str) -> int:
        trees = [(PACKAGE_DIR / f"{m}.py", ast.parse(src)) for m, src in modules.items()]
        return class_excess(trees, CoordinatorRoles(Package(trees)).coordinator_helpers())[0]

    method = "    def moved(self):\n" + "".join("    " + ln + "\n" for ln in MOVED_BODY.splitlines())
    inline = _filler(coord, 160, "    def tick(self):\n        return self.moved()\n" + method)
    copied = inline + method.replace("def moved(", "def moved_copy(")
    helped = _filler(coord, 160, "    def tick(self):\n        return _moved(self)\n") \
        + "def _moved(self):\n" + MOVED_BODY
    big, second, grown = _filler(coord, 300), _filler("Second", 200), _filler("Second", 225)
    return (
        ("a class below the largest is priced when it grows",
         excess(coordinator=big, other=grown) - excess(coordinator=big, other=second) == 50),
        ("a method moved verbatim into a coordinator.py helper moves no class row",
         excess(coordinator=helped) == excess(coordinator=inline) > 0),
        ("a merged copy is priced: its lines leave the row",
         excess(coordinator=copied) - excess(coordinator=inline) == span_loc(
             ast.parse(method.strip()).body[0])),
        ("a class under the limit costs nothing", excess(other=_filler("Small", 140)) == 0),
    )


def const_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin const_modules_over_50's key (D7-s1-01): the distinct names read, by either spelling."""
    names = [f"CONF_K{i}" for i in range(CONST_FANOUT_LIMIT + 1)]
    imported = "from .const import " + ", ".join(names) + "\nX = [" + ", ".join(names) + "]\n"
    bound = "from . import const\nX = [" + ", ".join(f"const.{n}" for n in names) + "]\n"
    aliased = "from . import const as c\nX = [" + ", ".join(f"c.{n}" for n in names) + "]\n"
    both = "from .const import CONF_K0\n" + bound
    unbound = "X = [" + ", ".join(f"other.{n}" for n in names) + "]\n"

    def read(src: str) -> int:
        return len(const_names_read(ast.parse(src)))

    return (
        ("a from-import re-spelled as a binding read moves no const row",
         read(bound) == read(imported) == CONST_FANOUT_LIMIT + 1),
        ("a read through an aliased binding of const counts", read(aliased) == read(bound)),
        ("a name read by both spellings counts once", read(both) == read(bound)),
        ("an attribute read off a name that is not a const binding is no const read",
         read(unbound) == 0),
    )


def module_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin module_excess_loc (D7-s1-04): a module's growth is priced wherever in it the lines land."""
    under = "".join(f"x{i} = {i}\n" for i in range(MODULE_LOC_LIMIT))
    fn = "def grown():\n" + MOVED_BODY
    method = "class Grown:\n" + "".join("    " + ln + "\n" for ln in fn.splitlines())
    added = span_loc(ast.parse(fn).body[0])

    def excess(src: str) -> int:
        return module_excess([(PACKAGE_DIR / "m.py", ast.parse(src))])

    return (
        ("a module at the module limit costs nothing", excess(under) == 0),
        ("a module-level function past the module limit is priced by its lines",
         excess(under + fn) == added),
        ("the same lines in a class past the module limit cost the same",
         excess(under + method) == excess(under + fn) + 1),
    )


# ``HA_ENTITY_METHODS``' two halves, side by side: the same member name on the
# class HA instantiates and on one it does not. A key of the name alone reads
# both the same -- the entry would then silence a same-named member of a class
# HA never looks at, which is the blinding `fixer.md` step 14 refuses -- so the
# census must keep the second one and report it dead.
ENTITY_SELF_CHECK_SOURCE = (
    "class PowerSensor(SensorEntity):\n"
    "    def available(self):\n        return True\n"
    "class Gauge:\n"
    "    def available(self):\n        return True\n"
)


def entity_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin the key of the HA-read entity exemption (D7-s3-01; step 14)."""
    pkg = Package([(PACKAGE_DIR / "entitycheck.py",
                    ast.parse(ENTITY_SELF_CHECK_SOURCE))])
    dead, _kept = dead_members(pkg)
    dead_pairs = {(cls, name) for _rel, cls, name, _line in dead}
    return (
        ("an HA-read member of an entity class is a root, not dead",
         ("PowerSensor", "available") not in dead_pairs),
        ("the same name on a class HA never instantiates is measured dead",
         ("Gauge", "available") in dead_pairs),
        ("no entity-read name is exempt as a bare name",
         not is_ha_convention_method("available")
         and not is_ha_convention_method("native_target_temperature")),
    )


def typed_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin ReceiverTypes on D7-s3-01's shapes."""
    def census(source: str) -> tuple[set, set, list]:
        pkg = Package([(PACKAGE_DIR / "typed.py", ast.parse(source))])
        types = ReceiverTypes(pkg)
        dead, kept = dead_members(pkg, types)
        return ({(c, n) for _r, c, n, _l in dead}, {(c, n) for _r, c, n in kept}, types.computed)

    dead, kept, computed = census(TYPED_SELF_CHECK_SOURCE)
    poisoned, _k, _c = census(TYPED_SELF_CHECK_SOURCE + TYPED_SELF_CHECK_POISON)
    return (
        ("a load on a constructor-typed attribute reaches that class only",
         ("Cusum", "reset") in dead and ("Comfort", "reset") not in dead | kept),
        ("a return annotation and a tuple unpacking type a local",
         ("Reader", "value") in dead),
        ("a Protocol receiver reaches no implementer, so stays untyped",
         ("Reader", "flag") in kept and ("Reader", "flag") not in dead),
        ("an attribute an untyped receiver stores is untyped",
         ("Cusum", "reset") not in poisoned),
        ("a parameter only placed calls pass takes their arguments' class",
         ("Gauge", "level") in dead),
        ("a function whose name escapes a call keeps its parameters untyped",
         ("Gauge", "level") not in poisoned),
        ("a store through a computed name is listed, not typed", len(computed) == 1),
        ("a module's call is never a package method of the same name",
         ("Other", "size") not in dead and ("Other", "size") in kept),
    )


def role_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin the member census, the role engine and the #1738 rows on our own trees."""
    trees = [(PACKAGE_DIR / m, ast.parse(src)) for m, src in ROLE_SELF_CHECK_SOURCES.items()]
    pkg = Package(trees)
    dead, name_kept = dead_members(pkg)
    dead_names = {(cls, name) for _rel, cls, name, _line in dead}
    coord = COORDINATOR_CLASS_NAME
    roles = CoordinatorRoles(pkg)
    helpers = roles.coordinator_helpers()
    reach = private_reach_sites(roles)
    sites = {(fn, member, kind) for _rel, _line, member, kind, fn in reach}
    writers = coordinator_writers(roles)
    bound = bound_references(trees)

    def seam_cut(source: str) -> int:
        local = Package([(PACKAGE_DIR / "coordinator.py", ast.parse(source))])
        local_helpers = CoordinatorRoles(local).coordinator_helpers()
        cls = local.classes[(COORDINATOR_MODULE, coord)]
        seams = {"__init__": "core", "tick": "fetch",
                 **{key: "fetch" for key in local_helpers}}
        return seam_metrics(cls, seams, local_helpers)["seam_cut_total"]

    inline = ("class HeatPumpOptimizerCoordinator:\n"
              "    def __init__(self):\n        self._depth = 0\n"
              "    def tick(self):\n        return self._depth\n")
    helped = ("class HeatPumpOptimizerCoordinator:\n"
              "    def __init__(self):\n        self._depth = 0\n"
              "    def tick(self):\n        return _helper(self)\n"
              "def _helper(owner):\n    return owner._depth\n")

    def copies(*names: str) -> int:
        srcs = [DUP_SELF_CHECK_BODY.format(name=f"f{i}", a=a, b=b, t=t)
                for i, (a, b, t) in enumerate(names)]
        return sum(len(g) - 1 for g in duplicate_clones(
            [(PACKAGE_DIR / f"m{i}.py", ast.parse(s)) for i, s in enumerate(srcs)]))

    def in_function(source: str) -> list[int]:
        return [len(places) for *_owner, places in in_function_copies(
            [(PACKAGE_DIR / "twice.py", ast.parse(source))])]

    unused = {(rel.rsplit("/", 1)[-1], bound) for rel, _line, bound in unloaded_package_imports([
        (PACKAGE_DIR / m, ast.parse(src)) for m, src in UNUSED_IMPORT_SELF_CHECK_SOURCES.items()])}

    field_dead, field_kept = dead_members(
        Package([(PACKAGE_DIR / "fields.py", ast.parse(FIELD_SELF_CHECK_SOURCE))]))

    def cycles(b_source: str) -> list[list[str]]:
        return import_cycle_modules([
            (PACKAGE_DIR / "a.py", ast.parse(CYCLE_SELF_CHECK_SOURCES["a.py"])),
            (PACKAGE_DIR / "b.py", ast.parse(b_source))])

    return (
        ("a property nothing reads is a dead member", (coord, "unread") in dead_names),
        ("a bare name is a local, and keeps no member alive", (coord, "unread") in dead_names),
        ("a member reached only from its own body is dead", (coord, "recur") in dead_names),
        ("a property read through self from a live member is live",
         (coord, "used") not in dead_names and (coord, "tick") not in dead_names),
        ("an untyped x.n keeps every class's n alive, and says so",
         not {(coord, "shared"), ("Other", "shared")} & dead_names
         and {name for _rel, _cls, name in name_kept} == {"shared"}),
        ("an untyped x.n of a name another class holds as a field is name-kept",
         not field_dead
         and {(cls, name) for _rel, cls, name in field_kept}
         == {("Derate", "samples"), ("Derate", "count")}),
        ("a coordinator.py function handed the coordinator is a helper",
         set(helpers) == {"coordinator._helper"}
         and helpers["coordinator._helper"][1] == {"owner"}),
        ("a helper is priced as the method it was cut from (#1686)",
         seam_cut(helped) == seam_cut(inline) > 0),
        ("a private read and write outside the class are reach, by role",
         {("poke", "_depth", "write"), ("inner", "_depth", "read")} <= sites),
        ("an in-place mutation is a write, through a renamed parameter",
         ("inner", "_log", "write") in sites),
        ("the helper's own reads are the coordinator's, not reach",
         not any(fn == "_helper" for fn, _m, _k in sites)),
        ("an attribute stored from another module is in the census",
         "pump:poke" in writers.get("_depth", set())
         and "coordinator:HeatPumpOptimizerCoordinator.__init__" in writers["_depth"]),
        ("a star import binds the public names it brings",
         (str((PACKAGE_DIR / "other.py").relative_to(REPO_ROOT)), "STARRED") in bound),
        ("a copy in another module is one copy, renamed or not",
         copies(("xs", "k", "t"), ("values", "scale", "total")) == 1),
        ("a third copy costs one more", copies(("a", "b", "c"), ("d", "e", "f"), ("g", "h", "i")) == 2),
        ("a window written twice in one function is an in-function copy",
         in_function(IN_FUNCTION_SELF_CHECK_SOURCES["twice"]) == [2]),
        ("a window one function writes twice and another once is a clone class, not an in-function copy",
         in_function(IN_FUNCTION_SELF_CHECK_SOURCES["two_functions"]) == []
         and copies(("xs", "k", "t"), ("xs", "k", "t")) == 1),
        ("a statement repeated in a row is one place, not two",
         in_function(IN_FUNCTION_SELF_CHECK_SOURCES["run"]) == []),
        ("a package from-import nothing loads is unused",
         unused == {("reader.py", "UNREAD"), ("reader.py", "renamed")}),
        ("a function-scope import closes a cycle", cycles(CYCLE_SELF_CHECK_SOURCES["b.py"]) == [["a", "b"]]),
        ("a TYPE_CHECKING import is not an edge", cycles(CYCLE_SELF_CHECK_GUARDED) == []),
    )


def r12_counter_self_check() -> tuple[tuple[str, bool], ...]:
    """Pin the Round-12 counter fixes (N-structure-blind) across every spelling."""
    checks: list[tuple[str, bool]] = []

    def run_ok(msg: str, fn) -> None:
        try:
            checks.append((msg, bool(fn())))
        except Exception:
            checks.append((msg, False))

    def census(**mods: str) -> tuple[set[str], ...]:
        """The names in each of ``live_census``'s five lists: what ``measure()`` prints."""
        trees = [(PACKAGE_DIR / f"{m}.py", ast.parse(s)) for m, s in mods.items()]
        pkg = Package(trees)
        return tuple({row[2] for row in rows} for rows in live_census(
            trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset({"sensor"})))

    # The budget rows come from ``live_census``, which holds its own copy of the
    # rules the checks below drive through ``is_dead_symbol``,
    # ``bound_references`` and ``dead_members``; these drive the measured path.
    def check_census_ha_modules() -> bool:
        setup = "def async_setup_entry(): pass\n"
        return census(helper=setup, sensor="X = 1\n")[0] == {"async_setup_entry", "X"} \
            and census(sensor=setup)[0] == set()

    def check_census_scopes() -> bool:
        dead = census(sensor=(
            "def by_param(): pass\n"
            "def by_local(): pass\n"
            "def by_target(): pass\n"
            "def loaded(): pass\n"
            "def async_setup_entry(by_param, xs):\n"
            "    by_local = 1\n"
            "    return by_param, by_local, loaded(), [by_target for by_target in xs]\n"))[0]
        return dead == {"by_param", "by_local", "by_target"}

    def check_census_receivers() -> bool:
        _syms, dead, kept, _cc, _nested = census(sensor=(
            "import numpy as np\n"
            "class T:\n"
            "    def clip(self): pass\n"
            "    def strip(self): pass\n"
            "    def title(self): pass\n"
            "    def get(self): pass\n"
            "    def fetch(self): pass\n"
            "def async_setup_entry(x, s: str):\n"
            "    T()\n"
            "    return np.clip(1), 'a'.strip(), s.title(), x.get(), x.fetch()\n"))
        return dead == {"clip", "strip", "title"} and kept == {"get"}

    run_ok("D7-k1-1: live_census roots a convention name only in an HA-loaded module", check_census_ha_modules)
    run_ok("D7-k1-2: live_census reads no module symbol through a parameter, local or target", check_census_scopes)
    run_ok("D7-k1-7: live_census drops external, literal and builtin-typed receivers; builtin names stay name-kept",
           check_census_receivers)

    # -- D7-k1-1: module-keyed HA_CONVENTION_NAMES & family-keyed HA methods
    def check_ha_scoped_symbols() -> bool:
        rel_const = str((PACKAGE_DIR / "const.py").relative_to(REPO_ROOT))
        rel_helper = str((PACKAGE_DIR / "helper.py").relative_to(REPO_ROOT))
        rel_sensor = str((PACKAGE_DIR / "sensor.py").relative_to(REPO_ROOT))
        loaded = frozenset({"__init__", "config_flow", "diagnostics", "repairs", "sensor"})
        return (
            is_dead_symbol((rel_const, "PLATFORMS"), set(), set(), ha_loaded=loaded)
            and is_dead_symbol((rel_helper, "async_setup_entry"), set(), set(), ha_loaded=loaded)
            and not is_dead_symbol((rel_sensor, "async_setup_entry"), set(), set(), ha_loaded=loaded)
        )

    def check_ha_scoped_members() -> bool:
        src = (
            "class Plain:\n"
            "    def is_on(self): return True\n"
            "class MySensor(BinarySensorEntity):\n"
            "    def is_on(self): return True\n"
        )
        pkg = Package([(PACKAGE_DIR / "ha_scope.py", ast.parse(src))])
        dead, _ = dead_members(pkg, scope_ha=True)
        pairs = {(c, n) for _r, c, n, _l in dead}
        return ("Plain", "is_on") in pairs and ("MySensor", "is_on") not in pairs

    def check_ha_loaded_modules() -> bool:
        init_lit = "PLATFORM_LIST = [Platform.SENSOR, Platform.SWITCH]\n"
        init_ref = "from .const import PLATFORMS\nPLATFORM_LIST = [Platform(p) for p in PLATFORMS]\n"
        const_src = 'PLATFORMS = ["sensor", "datetime"]\n'
        m_lit = ha_loaded_modules([
            (PACKAGE_DIR / "__init__.py", ast.parse(init_lit)),
            (PACKAGE_DIR / "const.py", ast.parse(const_src)),
        ])
        m_ref = ha_loaded_modules([
            (PACKAGE_DIR / "__init__.py", ast.parse(init_ref)),
            (PACKAGE_DIR / "const.py", ast.parse(const_src)),
        ])
        return "sensor" in m_lit and "datetime" not in m_lit and {"sensor", "datetime"} <= m_ref

    run_ok("D7-k1-1: HA_CONVENTION_NAMES is keyed on HA-loaded modules", check_ha_scoped_symbols)
    run_ok("D7-k1-1: HA_CONVENTION_METHODS is keyed on HA class families", check_ha_scoped_members)
    run_ok("D7-k1-1: ha_loaded_modules resolves both Platform.* and const.PLATFORMS", check_ha_loaded_modules)

    # -- D7-k3-4: dead_class_constants & module __getattr__
    def check_dead_class_constants() -> bool:
        src = (
            "from dataclasses import dataclass\n"
            "@dataclass\n"
            "class Rec:\n"
            "    field: int = 1\n"
            "class Plain:\n"
            "    _DEAD_CONST = 1\n"
            "    _LIVE_CONST = 2\n"
            "    _attr_fake = 3\n"
            "class Clim(ClimateEntity):\n"
            "    _enable_turn_on_off_backwards_compat = False\n"
            "    _attr_name = 'x'\n"
            "def use(): return Plain._LIVE_CONST\n"
            "X = use()\n"
        )
        trees = [(PACKAGE_DIR / "cc.py", ast.parse(src))]
        pkg = Package(trees)
        dead = dead_class_constants(trees, pkg)
        pairs = {(c, n) for _r, c, n, _l in dead}
        return (
            ("Plain", "_DEAD_CONST") in pairs
            and ("Plain", "_attr_fake") in pairs
            and ("Plain", "_LIVE_CONST") not in pairs
            and ("Rec", "field") not in pairs
            and ("Clim", "_enable_turn_on_off_backwards_compat") not in pairs
            and ("Clim", "_attr_name") not in pairs
        )

    def check_getattr_not_root() -> bool:
        src = (
            "_LAZY = {'a': 'b'}\n"
            "def _helper(): return 1\n"
            "def _live_helper(): return 2\n"
            "X = _live_helper()\n"
            "def __getattr__(name):\n"
            "    return _helper() if name in _LAZY else None\n"
        )
        trees = [(PACKAGE_DIR / "__init__.py", ast.parse(src))]
        pkg = Package(trees)
        dead_syms, _dead_meth, _kept, _dead_cc, _dead_nest = live_census(
            trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset({"__init__"}))
        names = {n for _r, _l, n in dead_syms}
        return "_LAZY" in names and "_helper" in names and "_live_helper" not in names

    run_ok("D7-k3-4: dead_class_constants flags plain/fake-_attr_ constants and skips records/HA", check_dead_class_constants)
    run_ok("D7-k3-4: module __getattr__ loads do not keep symbols live", check_getattr_not_root)

    # -- D7-k1-9: reachability fixpoint over top-level defs and class members
    def check_reachability_fixpoint() -> bool:
        src = (
            "def _a(n=0): return _b(n - 1) if n > 0 else 0\n"
            "def _b(n=0): return _a(n - 1) if n > 0 else 0\n"
            "class _Win:\n"
            "    def span(self): return 1\n"
            "class _SelfRef:\n"
            "    def __init__(self, x): self.x = x\n"
            "    def __or__(self, o: '_SelfRef') -> '_SelfRef': return _SelfRef(self.x)\n"
            "def _use_win(w): return w.span() if isinstance(w, _Win) else 0\n"
            "def _live_a(): return _live_b()\n"
            "def _live_b(): return 1\n"
            "def async_setup_entry(): return _live_a()\n"
        )
        trees = [(PACKAGE_DIR / "sensor.py", ast.parse(src))]
        pkg = Package(trees)
        dead_syms, dead_meth, _kept, _dead_cc, _dead_nest = live_census(
            trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset({"sensor"}))
        dnames = {n for _r, _l, n in dead_syms}
        dmeth = {(c, n) for _r, c, n, _l in dead_meth}
        return (
            {"_a", "_b", "_Win", "_SelfRef", "_use_win"} <= dnames
            and ("_Win", "span") in dmeth
            and not {"_live_a", "_live_b"} & dnames
        )

    run_ok("D7-k1-9: mutually-referencing dead symbols and dead chains read dead", check_reachability_fixpoint)

    # -- D7-k1-2: lexical scope resolution in bound_references and unloaded_package_imports
    def check_scope_aware() -> bool:
        src_t = "threshold = 1\n"
        src_a = (
            "from .tariff import threshold\n"
            "def headroom(): return 1\n"
            "def used(): return 2\n"
            "def clip(headroom, threshold):\n"
            "    return headroom + threshold + used()\n"
            "def comp(xs):\n"
            "    return [threshold for threshold in xs]\n"
        )
        trees = [(PACKAGE_DIR / "tariff.py", ast.parse(src_t)), (PACKAGE_DIR / "sc.py", ast.parse(src_a))]
        refs = {(Path(r).name, n) for r, n in bound_references(trees)}
        unused = {(Path(r).name, n) for r, _l, n in unloaded_package_imports(trees)}
        return (
            ("sc.py", "headroom") not in refs
            and ("sc.py", "used") in refs
            and ("sc.py", "threshold") in unused
        )

    run_ok("D7-k1-2: params and comprehension targets do not keep module bindings live", check_scope_aware)

    # -- D7-k1-7: non-package imports, literals, and builtin attr names
    def check_external_and_builtin_untyped() -> bool:
        src_t = "def clip(x): return x\n"
        src_a = (
            "import numpy as np\n"
            "class Tally:\n"
            "    def get(self): return 1\n"
            "    def strip(self): return 2\n"
            "    def real_call(self): return 3\n"
            "def use(x, s: str):\n"
            "    return np.clip(1) + len('a'.strip()) + len(s.strip()) + x.get() + Tally().real_call()\n"
        )
        trees = [(PACKAGE_DIR / "ext.py", ast.parse(src_t)), (PACKAGE_DIR / "user.py", ast.parse(src_a))]
        refs = {(Path(r).name, n) for r, n in bound_references(trees)}
        pkg = Package(trees)
        dead_m, kept = dead_members(pkg, ReceiverTypes(pkg))
        dead_p = {(c, n) for _r, c, n, _l in dead_m}
        kept_p = {(c, n) for _r, c, n in kept}
        return (
            ("ext.py", "clip") not in refs
            and ("Tally", "strip") in dead_p
            and ("Tally", "get") in kept_p
            and ("Tally", "real_call") not in dead_p | kept_p
        )

    run_ok("D7-k1-7: external imports/literals drop untyped edges; builtin names stay name-kept", check_external_and_builtin_untyped)

    # -- D7-k1-11: unpacked, starred, if/try, and walrus top-level bindings
    def check_top_level_forms() -> bool:
        src = (
            "from typing import TYPE_CHECKING\n"
            "if TYPE_CHECKING:\n    SKIP_ME = 0\n"
            "A, B = 1, 2\n"
            "[C, *D] = [3, 4, 5]\n"
            "if True:\n    E = 6\n"
            "try:\n    F = 7\nexcept Exception:\n    F = 8\n"
            "_ = (G := 9)\n"
        )
        names = top_level_names(ast.parse(src))
        return {"A", "B", "C", "D", "E", "F", "G"} <= names and "SKIP_ME" not in names

    run_ok("D7-k1-11: unpacked/starred/if/try/walrus top-level bindings are censused", check_top_level_forms)

    # -- D7-k1-12: nested defs inside functions
    def check_nested_defs() -> bool:
        src = (
            "class Obj:\n"
            "    def dead_m(self): return 1\n"
            "    def live_m(self): return 2\n"
            "def async_setup_entry(o: Obj):\n"
            "    def _uncalled(): return o.dead_m()\n"
            "    def _called(): return o.live_m()\n"
            "    return _called()\n"
        )
        trees = [(PACKAGE_DIR / "sensor.py", ast.parse(src))]
        pkg = Package(trees)
        dead_syms, dead_meth, _kept, _dead_cc, dead_nest = live_census(
            trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset({"sensor"}))
        dnames = {n for _r, _l, n in dead_nest}
        dmeth = {(c, n) for _r, c, n, _l in dead_meth}
        return (
            dead_syms == []
            and "_uncalled" in dnames
            and "_called" not in dnames
            and ("Obj", "dead_m") in dmeth
            and ("Obj", "live_m") not in dmeth
        )

    run_ok("D7-k1-12: uncalled nested defs are dead and keep no member live", check_nested_defs)

    def check_nested_live_uses() -> bool:
        head = "def async_setup_entry(x, reg):\n"
        n = "    def n(): return 1\n"
        live = {
            "a nested class's method": n + "    class K:\n        def __call__(self): return n()\n    return K()\n",
            "a nested class's body": n + "    class K:\n        v = n()\n    return K\n",
            "a method default": n + "    class K:\n        def __call__(self, v=n): return v\n    return K()\n",
            "a def in a nested class's method":
                n + "    class K:\n        def __call__(self):\n            def m(): return n()\n"
                    "            return m()\n    return K()\n",
            "either branch of an if":
                "    if x:\n        def n(): return 1\n    else:\n        def n(): return 2\n    return n()\n",
            "try and except":
                "    try:\n        def n(): return 1\n    except ValueError:\n        def n(): return 2\n    return n()\n",
            "a registering decorator": "    @reg.add\n" + n,
            "a registering decorator call": "    @reg.on('x')\n" + n,
            "one registering decorator of two": "    @callback\n    @reg.add\n" + n,
            "an async def": "    async def n(): return 1\n    return n()\n",
            "a lambda": n + "    return lambda: n()\n",
            "a lambda's default": n + "    return lambda v=n: v\n",
            "a comprehension's iterable": n + "    return [v for v in n()]\n",
            "a comprehension's condition": n + "    return [v for v in x if n()]\n",
            "a comprehension's element": n + "    return [n() for v in x]\n",
            "a nested class's base": n + "    class K(n()): pass\n    return K\n",
            "a nested class's decorator": n + "    @n\n    class K: pass\n    return K\n",
            "a nested def's decorator": n + "    @n\n    def m(): return 1\n    return m()\n",
            "a nested def's default": n + "    def m(v=n): return v\n    return m()\n",
            "a nested def's keyword default": n + "    def m(*, v=n): return v\n    return m()\n",
            "an attribute's receiver": n + "    return n().real\n",
            **{f"a nested def's annotation ({params})": n + f"    def m({params}): return 1\n    return m\n"
               for params in ("v: n", "v: n, /", "*, v: n", "*v: n", "**v: n")},
            "a nested def's return annotation": n + "    def m() -> n: return 1\n    return m()\n",
            "beside a method of its name":
                n + "    def m():\n        class K:\n            def n(self): return 2\n"
                    "        return K, n()\n    return m()\n",
        }
        dead = {
            "no load": n,
            "itself": "    def n(): return n()\n",
            "a method's own local": n + "    class K:\n        def __call__(self, n): return n\n    return K()\n",
            "a lambda's own parameter": n + "    return lambda n: n()\n",
            "a nested def's own global":
                n + "    def m():\n        global n\n        return n()\n    return m()\n",
            **{f"@{deco}": f"    @{deco}\n" + n for deco in (
                "asynccontextmanager", "cache", "callback", "contextmanager", "lru_cache", "singledispatch", "wraps")},
            "a marking decorator call": "    @functools.lru_cache(maxsize=1)\n" + n,
        }
        return all("n" not in census(sensor=head + body)[4] for body in live.values()) \
            and all("n" in census(sensor=head + body)[4] for body in dead.values())

    def check_class_body_loads() -> bool:
        _syms, dead_m, _kept, dead_cc, _nested = census(sensor=(
            "_OUTER = 1\n"
            "class K:\n"
            "    _OUTER = _OUTER\n"
            "    _A = 1\n"
            "    _B = _A + 1\n"
            "    _C = 3\n"
            "    def _get(self): return self._B\n"
            "    def _unread(self): return _C\n"
            "    @property\n"
            "    def p(self): return 1\n"
            "    @p.setter\n"
            "    def p(self, v): pass\n"
            "    q = property(_get)\n"
            "    _D = 4\n"
            "    _E = 5\n"
            "    r = lambda self: _D\n"
            "    class Inner:\n"
            "        def __call__(self): return _E\n"
            "def async_setup_entry(): return K().q, K().r\n"))
        return _syms == set() and dead_cc == {"_OUTER", "_C", "_D", "_E"} and dead_m == {"_unread", "p"}

    def check_class_body_shapes() -> bool:
        def dead_constants(body: str) -> set[str]:
            return census(sensor=f"def d(v): return lambda f: f\nclass K:\n    _T = int\n{body}"
                                 "def async_setup_entry(): return K()\n")[3]

        call = "    def __call__(self{}){}: return 1\n"
        live = {
            "an annotated constant's later line":
                "    _A: _T = 1\n    _B = _A + 1\n    def __call__(self): return self._B\n",
            "an unpacked constant's later line":
                "    _A, *_C = _T, 2\n    _B = _A, _C\n    def __call__(self): return self._B\n",
            "a method's decorator": "    @d(_T)\n" + call.format("", ""),
            "a method's default": call.format(", v=_T", ""),
            "a method's keyword default": call.format(", *, v=_T", ""),
            "a return annotation": call.format("", " -> _T"),
            "a string return annotation": call.format("", " -> '_T'"),
            "a constant's string annotation": "    _A: '_T' = 1\n    def __call__(self): return self._A\n",
            "a nested class's string base": "    class I(d['_T']): pass\n",
            "a conditional method's string annotation": "    if d:\n        def m(self, v: '_T'): return 1\n",
            "a conditional method's string return annotation": "    if d:\n        def m(self) -> '_T': return 1\n",
            **{f"{ann} on {params}": call.format(params.format(ann), "") for ann in ("_T", "'_T'") for params in (
                ", v: {}", ", v: {}, /", ", *, v: {}", ", *v: {}", ", **v: {}")},
        }
        return all(dead_constants(body) == set() for body in live.values()) \
            and dead_constants(call.format("", "")) == {"_T"} \
            and census(sensor="class K:\n    _A: int\n    v = _A\n"
                              "def async_setup_entry(): return K().v\n")[3] == {"_A"}

    run_ok("D7-k1-12: a nested def is live through a nested class, any branch's def, or a registering decorator",
           check_nested_live_uses)

    def check_local_module_in_closure() -> bool:
        body = "def async_setup_entry():\n    from . import {m}\n    def inner(): return law.fold()\n    return inner()\n"
        return [census(law="def fold(): return 1\n", other="X = 1\n", sensor=body.format(m=m))[0]
                for m in ("law", "other")] == [{"X"}, {"fold", "X"}]

    run_ok("D7-k1-12: a module a function imports is read by the defs nested in it", check_local_module_in_closure)
    run_ok("D7-k3-4: a class body's own loads keep its constants and members live", check_class_body_loads)
    run_ok("D7-k3-4: a class body's annotations, decorators and defaults read its constants", check_class_body_shapes)

    # -- D7-k1-4 & D14-k2-D5: absolute self-imports, importlib/_lazy, from . import non-module
    def check_import_edges() -> bool:
        a = "from .b import g\ndef f(): return g()\n"
        b_abs_from = "from custom_components.heatpump_optimizer.a import f\ndef g(): return 1\n"
        b_abs_root_mod = "from custom_components.heatpump_optimizer import a as _a\ndef g(): return 1\n"
        b_abs_imp = "import custom_components.heatpump_optimizer.a as _a\ndef g(): return 1\n"
        b_imp_mod = "import importlib\ndef g(): return importlib.import_module('.a', __package__).f()\n"
        b_lazy = "def g(): return _async_lazy(hass, 'a')\n"
        init_c = "from .c import ROW\nX = 1\n"
        c_root = "from . import X\nROW = 2\n"
        c_abs_root = "from custom_components.heatpump_optimizer import X\nROW = 2\n"
        b_neg = "from other_pkg.heatpump_optimizer.a import f\ndef g(): return 1\n"
        def cyc(**mods: str):
            return import_cycle_modules([(PACKAGE_DIR / f"{m}.py", ast.parse(s)) for m, s in mods.items()])
        un_abs = unloaded_package_imports([
            (PACKAGE_DIR / "a.py", ast.parse("X = 1\n")),
            (PACKAGE_DIR / "b.py", ast.parse("from custom_components.heatpump_optimizer.a import X\n")),
        ])
        return (
            cyc(a=a, b=b_abs_from) == [["a", "b"]]
            and cyc(a=a, b=b_abs_root_mod, __init__="from .d import Z\n", d="Z = 1\n") == [["a", "b"]]
            and cyc(a=a, b=b_abs_imp) == [["a", "b"]]
            and cyc(a=a, b=b_imp_mod) == [["a", "b"]]
            and cyc(a=a, b=b_lazy) == [["a", "b"]]
            and cyc(__init__=init_c, c=c_root) == [["__init__", "c"]]
            and cyc(__init__=init_c, c=c_abs_root) == [["__init__", "c"]]
            and cyc(a=a, b=b_neg) == []
            and len(un_abs) == 1 and un_abs[0][2] == "X"
        )

    run_ok("D7-k1-4/D14-k2-D5: import cycles and census see absolute, importlib/_lazy, and root-name imports", check_import_edges)

    # -- R12 D7-s1-01: a guard is typing's own flag, and a dynamic import is an edge however it is spelled
    def check_guards_and_dynamic_imports() -> bool:
        load = "import importlib\nimportlib.import_module({})\n"
        guarded = "{}\nif {}:\n    from .a import f\n{}"
        flag = "from typing import TYPE_CHECKING"

        def cyclic(b: str) -> bool:
            trees = [(PACKAGE_DIR / f"{m}.py", ast.parse(src)) for m, src in
                     (("a", "from .b import g\n"), ("b", b), ("k", "TYPE_CHECKING = True\n"))]
            return import_cycle_modules(trees) == [["a", "b"]]

        runs = (
            guarded.format(f"{flag}\nTYPE_CHECKING = True", "TYPE_CHECKING", ""),
            guarded.format("import typing\ntyping.TYPE_CHECKING = True", "typing.TYPE_CHECKING", ""),
            guarded.format("TYPE_CHECKING = True", "TYPE_CHECKING", ""),
            guarded.format("from .k import TYPE_CHECKING", "TYPE_CHECKING", ""),
            guarded.format("from . import k", "k.TYPE_CHECKING", ""),
            guarded.format(flag, "not TYPE_CHECKING", ""),
            guarded.format(flag, "TYPE_CHECKING or g", ""),
            f"{flag}\nif TYPE_CHECKING:\n    pass\nelse:\n    from .a import f\n",
            load.format("f'{__package__}.a'"),
            load.format("__package__ + '.a'"),
            load.format("name='.a', package=__package__"),
            f"__import__('{PACKAGE_DOTTED}.a')\n",
        )
        never = (
            guarded.format(flag, "TYPE_CHECKING", ""),
            guarded.format(f"{flag} as TC", "TC", ""),
            guarded.format("import typing as t", "t.TYPE_CHECKING", ""),
            guarded.format("from typing_extensions import TYPE_CHECKING", "TYPE_CHECKING", ""),
            f"{flag}\nif not TYPE_CHECKING:\n    pass\nelse:\n    from .a import f\n",
            load.format("f'{name}.a'"),
            load.format("f'{__package__!r}.a'"),
            load.format("__package__ * '.a'"),
            load.format("name"),
            "__import__('other.a')\n",
        )
        # A definition used only where a type checker looks is dead; in the branch that runs it is not.
        typed = "def x(): pass\ndef y(): pass\n" + flag + "\nif TYPE_CHECKING:\n    x()\nelse:\n    y()\n"
        return (all(map(cyclic, runs)) and not any(map(cyclic, never))
                and census(helper=typed)[0] == {"x"}
                and top_level_names(ast.parse(
                    f"{flag}\nif TYPE_CHECKING:\n    a = 1\nelse:\n    b = 2\nif a:\n    c = 3\n")) == {"b", "c"}
                and _external_import_names(ast.parse(
                    f"{flag}\nif TYPE_CHECKING:\n    import a\nelse:\n    import b\n")) == {"TYPE_CHECKING", "b"})

    run_ok("D7-s1-01: a rebound flag guards nothing, and a spelled-out dynamic import is an edge",
           check_guards_and_dynamic_imports)

    # -- the plan's carry: a load of a name a function imports reaches the package symbol
    def check_function_scope_imports() -> bool:
        floor = "def floor(): pass\n"
        entry = "def async_setup_entry(xs):\n"
        take = "    from .low import floor\n"
        live = (
            take + "    return floor()\n",
            "    from .low import floor as low\n    return low()\n",
            f"    from {PACKAGE_DOTTED}.low import floor\n    return floor()\n",
            take + "    def inner(): return floor()\n    return inner()\n",
            take + "    return lambda: floor()\n",
            take + "    return [floor() for x in xs]\n",
            "    if xs:\n        from .low import floor\n    else:\n        floor = None\n    return floor()\n",
        )
        dead = (
            take + "    return 1\n",
            take + "    def inner(floor): return floor\n    return inner(1)\n",
            take + "    return lambda floor: floor\n",
            take + "    return [floor for floor in xs]\n",
            "    def inner():\n        from .low import floor\n        return 1\n    floor = xs\n    return inner(), floor\n",
            "    from other.low import floor\n    return floor()\n",
        )

        def reached(body: str) -> tuple[bool, bool]:
            trees = [(PACKAGE_DIR / "low.py", ast.parse(floor)), (PACKAGE_DIR / "sensor.py", ast.parse(entry + body))]
            rel = str((PACKAGE_DIR / "low.py").relative_to(REPO_ROOT))
            return "floor" not in census(low=floor, sensor=entry + body)[0], (rel, "floor") in bound_references(trees)

        # Two functions importing one name from two modules keep both symbols.
        two = census(low=floor, high=floor, sensor=(
            entry + take + "    return floor(), other()\ndef other():\n    from .high import floor\n    return floor()\n"))
        either = census(low=floor, high=floor, sensor=(
            entry + "    if xs:\n        from .low import floor\n    else:\n        from .high import floor\n    return floor()\n"))
        return (all(reached(b) == (True, True) for b in live) and not any(any(reached(b)) for b in dead)
                and "floor" not in two[0] and "floor" not in either[0])

    run_ok("carry: an import inside a function reaches the symbol it names", check_function_scope_imports)

    # -- D7-k1-3: unloaded_package_imports string exemption roles
    def check_string_roles() -> bool:
        t = "threshold = 1\nkept_all = 2\nkept_attr = 3\nkept_patch = 4\nkept_ann = 5\n"
        u = (
            '"""The threshold is ignored here."""\n'
            "from .t import threshold, kept_all, kept_attr, kept_patch, kept_ann\n"
            "__all__ = ['kept_all']\n"
            "def f(m, x: 'kept_ann | None'):\n"
            "    log('no threshold')\n"
            "    patch('pkg.kept_patch')\n"
            "    return getattr(m, 'kept_attr')\n"
        )
        unused = {b for _r, _l, b in unloaded_package_imports([
            (PACKAGE_DIR / "t.py", ast.parse(t)), (PACKAGE_DIR / "u.py", ast.parse(u))])}
        return unused == {"threshold"}

    run_ok("D7-k1-3: docstrings and log strings do not exempt unused imports", check_string_roles)

    # -- D7-k1-5 & D7-k1-6: CoordinatorRoles binding forms & _ctx write reach
    def check_coord_roles_and_ctx() -> bool:
        coord_src = "class HeatPumpOptimizerCoordinator:\n    def __init__(self): self._prices = []\n"
        ent_src = "class MyEnt(CoordinatorEntity):\n    pass\n"
        use_src = (
            "from functools import partial\n"
            "from typing import cast\n"
            "from .coordinator import HeatPumpOptimizerCoordinator\n"
            "from .ent import MyEnt\n"
            "def _read_partial(c):\n    return c._prices\n"
            "def _read_exec(c):\n    return c._prices\n"
            "def _read_import_exec(c):\n    return c._prices\n"
            "def _read_unpassed(c):\n    return c._prices\n"
            "def via_partial(coordinator: HeatPumpOptimizerCoordinator):\n    return partial(_read_partial, coordinator)\n"
            "def via_exec(hass, coordinator: HeatPumpOptimizerCoordinator):\n    return hass.async_add_executor_job(_read_exec, coordinator)\n"
            "def via_import_exec(hass, coordinator: HeatPumpOptimizerCoordinator):\n"
            "    return hass.async_add_import_executor_job(_read_import_exec, coordinator)\n"
            "def via_ann(d):\n    c: HeatPumpOptimizerCoordinator = d['x']\n    return c._prices\n"
            "def via_cast(d):\n    c = cast('HeatPumpOptimizerCoordinator', d['x'])\n    return c._prices\n"
            "def via_tuple(entry):\n    c, _o = entry.runtime_data, entry.options\n    return c._prices\n"
            "def via_ent(e: MyEnt):\n    return e.coordinator._prices\n"
            "def write_ctx(c: HeatPumpOptimizerCoordinator):\n    c._ctx = None\n"
            "def set_ctx(c: HeatPumpOptimizerCoordinator):\n    setattr(c, '_ctx', None)\n"
            "def del_ctx(c: HeatPumpOptimizerCoordinator):\n    del c._ctx\n"
            "def read_hop(c: HeatPumpOptimizerCoordinator):\n    return c._ctx._prices\n"
        )
        pkg = Package([
            (PACKAGE_DIR / "coordinator.py", ast.parse(coord_src)),
            (PACKAGE_DIR / "ent.py", ast.parse(ent_src)),
            (PACKAGE_DIR / "use.py", ast.parse(use_src)),
        ])
        roles = CoordinatorRoles(pkg)
        sites = {(fn, mem, kind) for _r, _l, mem, kind, fn in private_reach_sites(roles)}
        return (
            ("_read_partial", "_prices", "read") in sites
            and ("_read_exec", "_prices", "read") in sites
            and ("_read_import_exec", "_prices", "read") in sites
            and ("_read_unpassed", "_prices", "read") not in sites
            and ("via_ann", "_prices", "read") in sites
            and ("via_cast", "_prices", "read") in sites
            and ("via_tuple", "_prices", "read") in sites
            and ("via_ent", "_prices", "read") in sites
            and ("write_ctx", "_ctx", "write") in sites
            and ("set_ctx", "_ctx", "write") in sites
            and ("del_ctx", "_ctx", "write") in sites
            and ("read_hop", "_prices", "read") in sites
            and ("read_hop", "_ctx", "read") not in sites
        )

    run_ok("D7-k1-5/D7-k1-6: CoordinatorRoles sees 6 bindings and private_reach_sites flags _ctx writes", check_coord_roles_and_ctx)

    # -- R12 D7-s1-02: a coordinator a helper returns, or one taken out of a collection
    def check_coordinators_handed_back() -> bool:
        coord = COORDINATOR_CLASS_NAME
        shared = (
            "from collections.abc import Callable\n"
            f"from .coordinator import {coord}\n"
            f"def declared(hass) -> list[tuple[str, {coord}]]: return hass.x\n"
            f"def one(hass) -> '{coord} | None': return hass.x\n"
            "def inferred(hass):\n    return [(e.entry_id, e.runtime_data) for e in hass.x]\n"
            "def through(hass): return inferred(hass)\n"
            "def yielded(hass):\n    for e in hass.x:\n        yield e.runtime_data\n"
            f"def by_id(hass) -> dict[str, {coord}]: return hass.x\n"
            "def plain(hass) -> list[tuple[str, int]]: return hass.x\n"
            "def reads(owner): return owner._prices\n"
            "def writes(owner): owner._prices = 1\n"
            "class Box:\n"
            "    def __init__(self, c): self.c, self.n = c, 1\n"
            "    def take(self, owner): return owner._prices\n"
            "    @classmethod\n    def made(cls, owner): return owner._prices\n"
            "    @staticmethod\n    def still(owner): return owner._prices\n"
            "    @property\n    def held(self): return self.c\n"
            "    def own(self): return self.held._prices\n"
            # Each of these is read before what it needs is known.
            "def far(hass): return mid(hass)._prices\n"
            "def both(hass): return mid(hass) or declared(hass)\n"
            "def mid(hass): return low(hass)\n"
            "def last(owner): return owner._prices\n"
            "def hop(owner): return last(owner)\n"
            "def low(hass): return hass.x.runtime_data\n"
            "class Late:\n"
            "    def late(self): return self.p1._prices\n"
            + "".join(f"    @property\n    def p{i}(self): return self.p{i + 1}\n" for i in range(1, 7)) +
            "    @property\n    def p7(self): return self.c\n"
            "    def __init__(self, owner): self.c = owner\n"
            "class Mixin:\n    def mixed(self): return self.coordinator._prices\n"
            "class Ent(Mixin, CoordinatorEntity): pass\n")

        def reached(body: str, *, params: str = "hass", fn: str = "f") -> set[str]:
            pkg = Package([
                (PACKAGE_DIR / "coordinator.py", ast.parse(
                    f"class {coord}:\n    def __init__(self): self._prices = []\n")),
                (PACKAGE_DIR / "use.py", ast.parse(shared + f"async def f({params}):\n    {body}\n"))])
            return {where for *_site, where in private_reach_sites(CoordinatorRoles(pkg)) if where == fn}

        own = (
            "for _i, c in declared(hass): c._prices",
            "for _i, c in inferred(hass): c._prices",
            "for _i, c in through(hass): c._prices",
            "for c in yielded(hass): c._prices",
            "for c in by_id(hass).values(): c._prices",
            "for _k, c in by_id(hass).items(): c._prices",
            "for _n, (_i, c) in enumerate(declared(hass)): c._prices",
            "for (_i, c), _x in zip(declared(hass), hass.x): c._prices",
            "for _i, c in sorted(declared(hass)): c._prices",
            "one(hass)._prices",
            "(await one(hass))._prices",
            "(one(hass) or hass)._prices",
            "by_id(hass)['x']._prices",
            "by_id(hass).get('x')._prices",
            "declared(hass)[0][1]._prices",
            "declared(hass)[1:][0][1]._prices",
            "next(yielded(hass))._prices",
            "[c._prices for _i, c in declared(hass)]",
            "{k: c for k, c in declared(hass)}['x']._prices",
            "(_i, c), *rest = declared(hass); c._prices",
            "_x, *rest = declared(hass); rest[0][1]._prices",
            "[*yielded(hass)][0]._prices",
            "{'x': one(hass)}['x']._prices",
        )
        not_own = (
            "for _i, c in plain(hass): c._prices",
            "for c, _i in declared(hass): c._prices",
            "for c in declared(hass): c._prices",
            "for c in by_id(hass): c._prices",
            "for c in {'x': one(hass)}: c._prices",
            "declared(hass)[0][0]._prices",
            "declared(hass)._prices",
        )
        handed = {
            "reads(one(hass))": "reads",
            "(reads if hass else writes)(one(hass))": "writes",
            "go = reads if hass else writes; go(one(hass))": "reads",
            "Box(1).take(one(hass))": "take",
            "Box.take(Box(1), one(hass))": "take",
            "Box.made(one(hass))": "made",
            "Box.still(one(hass))": "still",
            "Box(1).still(one(hass))": "still",
            "Box(one(hass))": "own",
            "(await _async_lazy(hass, 'use')).reads(one(hass))": "reads",
            "m = await _async_lazy(hass, 'use'); m.reads(one(hass))": "reads",
            "Late(one(hass))": "late",
            "hop(one(hass))": "last",
            "both(hass)._prices": "f",
        }
        annotated = (f"c: '{coord}'", f"c: {coord} | None", f"c: Optional[{coord}]", f"c: Annotated[{coord}, 1]",
                     f"c: Awaitable[{coord}]", f"c: Coroutine[Any, Any, {coord}]")
        others = (f"c: Callable[[{coord}], None]", f"c: list[{coord}]", f"c: type[{coord}]",
                  f"c: tuple[{coord}, ...]", "c: 'not an expression('", "c: int", "c")
        return (all(reached(b) for b in own) and not any(reached(b) for b in not_own)
                and all(reached(b, fn=fn) for b, fn in handed.items())
                and reached("pass", fn="mixed") and reached("pass", fn="far")
                and not reached("pass", fn="reads") and not reached("pass", fn="late") and not reached("Box.take(one(hass), 1)", fn="take")
                and not reached("Box(1).made(hass)", fn="made")
                and all(reached("c._prices", params=p) for p in annotated)
                and not any(reached("c._prices", params=p) for p in others)
                and bool(reached("c[1]._prices", params=f"c: tuple[{coord}, ...]"))
                and not reached("c[0]._prices", params=f"c: type[{coord}]"))

    run_ok("D7-s1-02: a coordinator returned by a helper or unpacked from a collection is the coordinator",
           check_coordinators_handed_back)

    # -- R12 D7-s1-05: a private reach however it is spelled, and with no name bound to the coordinator
    def check_reach_spellings() -> bool:
        def reach(line: str, second: str = f"c: {COORDINATOR_CLASS_NAME}") -> list[tuple[str, str]]:
            pkg = Package([
                (PACKAGE_DIR / "coordinator.py", ast.parse(f"class {COORDINATOR_CLASS_NAME}: pass\n")),
                (PACKAGE_DIR / "use.py", ast.parse(f"def f(entry, {second}, k):\n    {line}\n"))])
            roles = CoordinatorRoles(pkg)
            assert (set(coordinator_writers(roles)) == {"_a"}) == (
                "= 1" in line or "setattr" in line or ".clear(" in line)
            return [(member, kind) for _r, _l, member, kind, _f in private_reach_sites(roles)]

        reads = ("c._a", "getattr(c, '_a', None)", "hasattr(c, '_a')", "vars(c)['_a']", "c.__dict__['_a']",
                 "c.__dict__.get('_a')", "c.__getattribute__('_a')", "object.__getattribute__(c, '_a')",
                 "operator.attrgetter('_a')(c)", "[getattr(c, n) for n in ('_a',)]", "entry.runtime_data._a")
        writes = ("c._a = 1", "c.__dict__['_a'] = 1", "object.__setattr__(c, '_a', 1)", "entry.runtime_data._a = 1")
        return (all(reach(line) == [("_a", "read")] for line in reads)
                and all(reach(line) == [("_a", "write")] for line in writes)
                and reach("entry.runtime_data._a = 1", "c") == [("_a", "write")] and not reach("c._a", "c")
                and reach("vars(entry)['runtime_data']._a", "c") == [("_a", "read")]
                and reach("vars(c)['_a'].clear()") == [("_a", "write")]
                and not any(reach(line) for line in ("getattr(c, k)", "vars(k)['_a']", "c.a", "c.__dict__['a']")))

    run_ok("D7-s1-05: each constant spelling of a private reach counts once", check_reach_spellings)

    # The classes beside the coordinator in its own module reach it on a row of their own.
    def check_module_reach() -> bool:
        pkg = Package([(PACKAGE_DIR / "coordinator.py", ast.parse(
            f"class {COORDINATOR_CLASS_NAME}:\n"
            "    def __init__(self): self._a = View.of(self)\n"
            "    def push(self): Ctx.put(self._ctx, self)\n"
            "class View:\n    @classmethod\n    def of(cls, owner): return owner._a\n"
            "class Ctx:\n    def put(self, owner):\n        self._own = 1\n        owner._ctx = self\n"))])
        roles = CoordinatorRoles(pkg)
        sites = module_reach_sites(roles)
        return (not private_reach_sites(roles) and reach_weight(sites) == 1 + PRIVATE_WRITE_WEIGHT
                and {(fn, m) for _r, _l, m, _k, fn in sites} == {("of", "_a"), ("put", "_ctx")})

    run_ok("D7-s1-02: coordinator.py's other classes are priced on coordinator_module_reach", check_module_reach)

    # -- D7-k1-28 & D7-k1-29: _OneSpelling store/read spellings & coordinator_writers
    def check_reflective_spellings() -> bool:
        src = (
            "class HeatPumpOptimizerCoordinator:\n"
            "    def w1(self):\n"
            "        object.__setattr__(self, '_a', 1)\n"
            "        self.__dict__['_b'] = 1\n"
            "        vars(self)['_c'] = 1\n"
            "    def w2(self):\n"
            "        self.__dict__.update(_d=1)\n"
            "        vars(self).update({'_e': 1})\n"
            "        self.__dict__.setdefault('_f', 1)\n"
            "        vars(self).setdefault('_g', 1)\n"
        )
        pkg = Package([(PACKAGE_DIR / "coordinator.py", ast.parse(src))])
        writers = coordinator_writers(CoordinatorRoles(pkg))
        if not {"_a", "_b", "_c", "_d", "_e", "_f", "_g"} <= set(writers):
            return False
        s_base = "class C:\n    def __init__(self): self._x = 0\n    def _fetch_p(self): return 0\n"
        seams = {"__init__": "core", "_fetch_p": "fetch"}
        def cut_of(body: str) -> int:
            cls = ast.parse(s_base.replace("return 0", body)).body[0]
            return seam_metrics(cls, seams)["cut_costs"]["cut_fetch"]
        base = cut_of("return 0")
        return all(cut_of(b) == base + 1 for b in (
            "return self._x",
            "return object.__getattribute__(self, '_x')",
            "return self.__getattribute__('_x')",
            "return operator.attrgetter('_x')(self)",
            "return attrgetter('_x')(self)",
        ))

    run_ok("D7-k1-28/D7-k1-29: coordinator_writers and _OneSpelling fold reflective stores and reads", check_reflective_spellings)

    # -- D7-k1-27: in-package MRO in class_excess and CoordinatorRoles
    def check_mro_pricing() -> bool:
        mixin = "class ExtraMixin:\n" + "".join(
            f"    def _m{i}(self):\n        self._ea = {i}\n" for i in range(10))
        coord = f"from .extra import ExtraMixin\nclass {COORDINATOR_CLASS_NAME}(ExtraMixin):\n    pass\n"
        trees = [(PACKAGE_DIR / "extra.py", ast.parse(mixin)), (PACKAGE_DIR / "coordinator.py", ast.parse(coord))]
        pkg = Package(trees)
        roles = CoordinatorRoles(pkg)
        writers = coordinator_writers(roles)
        # Check class_excess counts base lines for a class whose own body is small
        big_base = "class BigBase:\n" + "".join(f"    x{i} = {i}\n" for i in range(320))
        sub = "from .base import BigBase\nclass Sub(BigBase):\n    y = 1\n"
        t2 = [(PACKAGE_DIR / "base.py", ast.parse(big_base)), (PACKAGE_DIR / "sub.py", ast.parse(sub))]
        # The base alone is own excess; the subclass adds the same lines plus
        # its own two as inherited, and an unrelated class adds none.
        lone = [t2[0], (PACKAGE_DIR / "sub.py", ast.parse("class Sub:\n    y = 1\n"))]
        return ("_ea" in writers and class_excess(lone, {}) == (21, 0, 0)
                and class_excess(t2, {}) == (21, 23, 0))

    run_ok("D7-k1-27: class_excess and CoordinatorRoles include in-package base classes", check_mro_pricing)

    # -- D7-k1-1: CoordinatorEntity[C] types self.coordinator, so a coordinator
    # member an entity loads is reached by type and not by its name alone
    def check_entity_coordinator_type() -> bool:
        def kept(bases: str) -> set[str]:
            trees = [(PACKAGE_DIR / "coordinator.py", ast.parse(
                "class C:\n    def info(self): return 1\nclass Other:\n    def info(self): return 2\n")),
                (PACKAGE_DIR / "sensor.py", ast.parse(
                    "from homeassistant.helpers.update_coordinator import CoordinatorEntity\n"
                    "from .coordinator import C\n"
                    f"class E({bases}):\n    def native_value(self): return self.coordinator.info()\n"
                    "async def async_setup_entry(): return E()\n"))]
            pkg = Package(trees)
            return {c for _r, c, _m in live_census(
                trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset({"sensor"}))[2]}
        return (kept('CoordinatorEntity["C"]') == set() and kept("CoordinatorEntity[C]") == set()
                and kept("CoordinatorEntity") == {"C", "Other"} and kept('SensorEntity, Generic["C"]') == {"C", "Other"})

    run_ok("D7-k1-1: CoordinatorEntity[C] types self.coordinator", check_entity_coordinator_type)

    # -- D7-k1-7: a paired tuple store types each attribute; an unpaired or starred one none
    def check_paired_store_type() -> bool:
        def held(store: str) -> frozenset | None:
            trees = [(PACKAGE_DIR / "a.py", ast.parse(
                "class L:\n    def split(self): return 1\n"
                "class R:\n    learner: L\n"
                f"def f(rec: R, raw):\n    {store}\n"))]
            return ReceiverTypes(Package(trees)).attr(("a", "R"), "learner")
        typed = frozenset({("a", "L")})
        return (held("rec.learner, rec.loaded = L(), True") == typed
                and held("rec.loaded, rec.learner = L(), True") is None
                and held("rec.learner, rec.loaded = raw") is None
                and held("rec.learner, *rec.rest = L(), True") is None)

    run_ok("D7-k1-7: a paired tuple store types each attribute", check_paired_store_type)

    # -- D7-k1-30: const_names_read absolute, import-as, star import
    def check_const_spellings() -> bool:
        pub = {"A", "B", "UNUSED"}
        return (
            const_names_read(ast.parse("from custom_components.heatpump_optimizer.const import A, B\n"), pub) == {"A", "B"}
            and const_names_read(ast.parse("import custom_components.heatpump_optimizer.const as c\nX = c.A\n"), pub) == {"A"}
            and const_names_read(ast.parse(
                "import custom_components.heatpump_optimizer.const\n"
                "X = custom_components.heatpump_optimizer.const.A\n"
                "Y = custom_components.heatpump_optimizer.other.B\n"), pub) == {"A"}
            and const_names_read(ast.parse("from custom_components.heatpump_optimizer import const as c\nX = c.B\n"), pub) == {"B"}
            and const_names_read(ast.parse("from .const import *\nX = A\n"), pub) == {"A"}
            and const_names_read(ast.parse("from other.custom_components.heatpump_optimizer.const import A\n"), pub) == set()
        )

    run_ok("D7-k1-30: const_names_read handles absolute, import-as, and star imports", check_const_spellings)

    # -- Round 13: each counter reads what it claims (R13-MEASURES-HONEST)
    def package(**mods: str) -> Package:
        return Package([(PACKAGE_DIR / f"{name}.py", ast.parse(src)) for name, src in mods.items()])

    def trees_of(**mods: str) -> list[tuple[Path, ast.Module]]:
        return [(PACKAGE_DIR / f"{name}.py", ast.parse(src)) for name, src in mods.items()]

    def check_const_whole() -> bool:
        pub = {"A", "B", "UNUSED"}
        read = {line: const_names_read(ast.parse(f"from . import const\nX = {line}\n"), pub) for line in (
            "vars(const)", "dir(const)", "const.__dict__", "getattr(const, n)", "getattr(const, 'A')", "vars(other)", "const.A")}
        return read == {**dict.fromkeys(("vars(const)", "dir(const)", "const.__dict__", "getattr(const, n)"), pub),
                        **dict.fromkeys(("getattr(const, 'A')", "const.A"), {"A"}), "vars(other)": set()}

    run_ok("D7-s1-74: a module that looks at the whole of const reads every name of it", check_const_whole)

    beside = ("class {c}:\n    def __init__(self): self._a = View.of(self)\n"
              "class View:\n    {table}\n    @staticmethod\n    def _read(c, path, k=None): return attrgetter(path)(c)\n"
              "    @classmethod\n    def of(cls, owner):\n        {line}\n")

    def check_path_reads() -> bool:
        def reach(line: str, table: str = "x = 1") -> list[tuple[str, str]]:
            roles = CoordinatorRoles(package(coordinator=beside.format(c=COORDINATOR_CLASS_NAME, line=line, table=table)))
            return [(m, fn) for _r, _l, m, _k, fn in module_reach_sites(roles)]
        table = "T = {'x': attrgetter('_a.b'), 'y': attrgetter('_c'), 'z': attrgetter('open._d')}"
        loop = "return [read(owner) for _n, read in cls.T.items()]"
        return (reach("return cls._read(owner, '_a.b.c')") == [("_a", "_read")]
                and reach("return View._read(path='_a', c=owner)") == [("_a", "_read")]
                and not reach("return cls._read(owner, 'a._b')") and not reach("return cls._read(cls, '_a')")
                and not reach("return cls._read(owner, cls.p)")
                and reach(loop, table) == [("_a", "of"), ("_c", "of")]
                and not reach(loop.replace("read(owner)", "read(cls)"), table))

    run_ok("D7-s1-01: a constant path handed with the coordinator, or a table of getters called on it, is a reach", check_path_reads)

    def check_static_callee() -> bool:
        src = (f"class {COORDINATOR_CLASS_NAME}:\n    def tick(self): Side().go(self, object())\n"
               "class Side:\n    @staticmethod\n    def _touch(c, other):\n        c._secret = 1\n        other._benign = 2\n"
               "    def go(self, c, other): self._touch(c, other)\n")
        sites = module_reach_sites(CoordinatorRoles(package(coordinator=src)))
        return [(m, k) for _r, _l, m, k, _f in sites] == [("_secret", "write")]

    run_ok("D7-s1-72: a static method called through self binds its first argument first", check_static_callee)

    def check_writers() -> bool:
        def writes(line: str) -> bool:
            pkg = package(coordinator=f"class {COORDINATOR_CLASS_NAME}:\n    def __init__(self):\n"
                          f"        self._a = []\n        self._g = Guard()\n    def tick(self):\n        {line}\n",
                          guard="x = 1\n") if "Guard" not in line else None
            pkg = pkg or package(coordinator=f"from .guard import Guard\nclass {COORDINATOR_CLASS_NAME}:\n"
                                 f"    def __init__(self):\n        self._a = []\n        self._g = Guard()\n"
                                 f"    def tick(self):\n        {line.replace('Guard:', '')}\n",
                                 guard="class Guard:\n    def update(self, x): pass\n")
            return any(w.endswith(".tick") for w in set().union(*coordinator_writers(CoordinatorRoles(pkg)).values()))
        return (all(map(writes, ("self._a = 1", "self._a.b = 1", "self._a[0] = 1", "self._a[0] += 1", "self._a.append(1)", "del self._a[0]")))
                and not any(map(writes, ("return self._a", "return self._a.b", "return self._a.index(1)", "Guard:self._g.update(1)"))))

    run_ok("D7-s1-75: a change in place is a write, a package class's own update() is not", check_writers)

    def check_dotted_views() -> bool:
        def cut(views: str, body: str) -> int:
            cls = ast.parse(f"class {COORDINATOR_CLASS_NAME}:\n{views}    def __init__(self):\n        self._p = 0\n"
                            f"    def tick(self):\n        return {body}\n").body[0]
            return seam_metrics(cls, {"__init__": "core", "tick": "fetch"}, {})["seam_cut_total"]
        direct = cut("", "self._p")
        # Two views of one member cost that member once; taken for members of their own they would cost one each.
        return direct > 0 and direct == cut("    seen = _view('_p.hub.at')\n", "self.seen, self._p") \
            == cut("    _v = _view('_p.hub.at')\n    seen = _view('_v')\n", "self.seen, self._p")

    run_ok("D7-s1-73: a dotted or chained view reads the member its path starts at", check_dotted_views)

    def check_protocol_kept() -> bool:
        trees = trees_of(use="from typing import Protocol\nclass View(Protocol):\n    def used(self): ...\n    def idle(self): ...\n"
                             "class Real:\n    def used(self): ...\n    def idle(self): ...\n"
                             "def f(v: View, x): return v.used, x.idle\nprint(f(Real(), Real()))\n")
        pkg = Package(trees)
        _ds, _dm, kept, _dc, _dn = live_census(trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset())
        return {(c, m) for _r, c, m in kept} == {("Real", "used"), ("Real", "idle"), ("View", "idle")}

    run_ok("D7-s1-02: a use through a protocol is its declaration's, by type", check_protocol_kept)

    def check_symbols_by_module() -> bool:
        def dead(use: str) -> set[str]:
            trees = trees_of(law="def fold(): return 1\n", use=f"class M:\n    def fold(self): return 2\n{use}\n")
            pkg = Package(trees)
            return {n for _r, _l, n in live_census(trees, pkg, ReceiverTypes(pkg), ha_loaded=frozenset())[0]}
        return ("fold" in dead("def g(x): return x.fold()\ng(M())")
                and not any("fold" in dead(use) for use in (
                    "from . import law\nlaw.fold()", "from .law import fold\nfold()", "def g():\n    from . import law\n    return law.fold()\ng()",
                    "from . import law\ndef g(x): return x.fold()\ng(law)", "def g(x): return x.fold()\ng(_lazy('law'))")))

    run_ok("D7-s3-11: a like-named method's use keeps no module-level function alive", check_symbols_by_module)

    def check_external_imports() -> bool:
        def unused(src: str) -> set[str]:
            return {b for _r, _l, b in unloaded_package_imports(trees_of(m=src))}
        return (unused("from __future__ import annotations\nimport os\nfrom typing import Any, Callable\nx: Any = 1\n") == {"os", "Callable"}
                and not unused("import os.path\nfrom typing import Any\n__all__ = ['Any']\nos.path\n")
                and unused("def f():\n    import json\n") == {"json"})

    run_ok("D7-s3-76: an import from outside the package that nothing reads is unused", check_external_imports)

    def check_unread_members() -> bool:
        src = ("@dataclass\nclass R:\n    read: int\n    lost: int\n    K: ClassVar[int] = 1\n"
               "class P(NamedTuple):\n    a: int\nclass C:\n    def go(self):\n        self.kept = self._attr_x = 1\n        self.gone = 2\n"
               "def f(r, c): return r.read, getattr(c, 'kept.x')\n")
        got = {(c, m) for _r, _l, c, m in unread_members(trees_of(m=src))}
        allowed = unread_members(trees_of(m=src), {("m", "C", "gone"), ("m", "R", "read")})
        return got == {("R", "lost"), ("C", "gone")} and [(r.startswith("stale"), c, m) for r, _l, c, m in allowed] == [
            (False, "R", "lost"), (True, "R", "read")]

    run_ok("D7-s1-03: a field or attribute nothing loads is a row, and a stale exemption too", check_unread_members)

    def check_foreign_private() -> bool:
        def sites(use: str) -> int:
            return len(foreign_private_sites(trees_of(
                home="class Home:\n    def _own(self): return self._own\n    def _both(self): ...\n    def _set(self): ...\n",
                use=f"class Near:\n    def _both(self): ...\n    def go(self, h):\n        h._set = 1\n        {use}\n")))
        return sites("h._own()") == sites("return h.x._own") == 1 and not any(
            map(sites, ("self._own()", "super()._own()", "h._both()", "h._set()", "h._other()")))

    run_ok("D7-s1-04: another module's class's private method is a foreign reach", check_foreign_private)

    # -- D7-k1-31: normalized_window folds AnnAssign to Assign & drops bare AnnAssign
    def check_ann_assign_clone() -> bool:
        plain = (
            "def f1(xs, k):\n"
            "    t = sum(v * k for v in xs if v > 0)\n"
            "    return max(t, len(xs) * k - 1)\n"
        )
        annot = (
            "def f2(xs, k):\n"
            "    t: float\n"
            "    t: float = sum(v * k for v in xs if v > 0)\n"
            "    return max(t, len(xs) * k - 1)\n"
        )
        clones = duplicate_clones([
            (PACKAGE_DIR / "p.py", ast.parse(plain)),
            (PACKAGE_DIR / "a.py", ast.parse(annot)),
        ])
        # A bare annotation between the two statements: kept, it splits the window.
        split = annot.replace("    return", "    r: float\n    return")
        parted = duplicate_clones([
            (PACKAGE_DIR / "p.py", ast.parse(plain)),
            (PACKAGE_DIR / "s.py", ast.parse(split)),
        ])
        # Two empty starts are too small to be a copy, whatever their annotations cost.
        small = [duplicate_clones([
            (PACKAGE_DIR / f"{f}.py", ast.parse(f"def {f}(xs):\n    a{ann} = {{}}\n    b{ann} = {{}}\n    {end}\n"))
            for f, end in (("g1", "return a, b, xs"), ("g2", "xs(b, a)"))
        ]) for ann in ("", ": dict[str, dict[int, dict[int, float]]]")]
        return (len(clones) == 1 and len(clones[0]) == 2 and len(parted) == 1 and len(parted[0]) == 2
                and small == [[], []])

    run_ok("D7-k1-31: duplicate_clones treats AnnAssign identically to Assign", check_ann_assign_clone)

    def check_regression_guards() -> bool:
        # 1. Sibling nested def closure (optimizer.py:solve_space / arm_through shape)
        sib = (
            "def async_setup_entry():\n"
            "    def helper(): return 1\n"
            "    def inner(): return helper()\n"
            "    return inner()\n"
        )
        # 2. Direct global statement in function body (coordinator.py:_PROCESS_ATEXIT shape)
        glob = (
            "_FLAG = False\n"
            "def f():\n"
            "    global _FLAG\n"
            "    if not _FLAG:\n"
            "        _FLAG = True\n"
            "def async_setup_entry(): return f()\n"
        )
        # 3. Function-local package import (coordinator.py:pv_forecast shape)
        loc_imp_a = "def read(): return 1\n"
        loc_imp_b = "def f():\n    from . import a\n    return a.read()\n"
        # 4. TypedDict subclass + HA entity/flow class attrs
        td = (
            "from typing import TypedDict\n"
            "class Base(TypedDict, total=False):\n"
            "    a: int\n"
            "class Sub(Base, total=False):\n"
            "    b: int\n"
            "class Ent(SensorEntity):\n"
            "    _unrecorded_attributes = frozenset({'x'})\n"
            "class Flow(ConfigFlow):\n"
            "    VERSION = 1\n"
            "    MINOR_VERSION = 2\n"
            "    async_step_page = None\n"
        )
        t_sib = [(PACKAGE_DIR / "sensor.py", ast.parse(sib))]
        d_sib, _, _, _, n_sib = live_census(t_sib, Package(t_sib), ReceiverTypes(Package(t_sib)), ha_loaded=frozenset({"sensor"}))
        t_glob = [(PACKAGE_DIR / "__init__.py", ast.parse(glob))]
        d_glob, _, _, _, _ = live_census(t_glob, Package(t_glob), ReceiverTypes(Package(t_glob)), ha_loaded=frozenset({"__init__"}))
        un_loc = unloaded_package_imports([
            (PACKAGE_DIR / "a.py", ast.parse(loc_imp_a)),
            (PACKAGE_DIR / "b.py", ast.parse(loc_imp_b)),
        ])
        t_td = [(PACKAGE_DIR / "td.py", ast.parse(td))]
        d_cc = dead_class_constants(t_td, Package(t_td))
        return not d_sib and not n_sib and not d_glob and not un_loc and not d_cc

    run_ok("R12 guards: sibling nested def, global flag, local import, TypedDict/HA class attrs", check_regression_guards)

    return tuple(checks)


def unsettled_row_self_check() -> tuple[tuple[str, bool], ...]:
    """Drive rows main never recorded through real repositories (P808, R11-RCA-MODEX).

    ``tests/entities.py`` runs this, not ``self_check()``: counting must not need
    a file beside the ones ``field_coverage.mjs``'s ``censusTree()`` copies.
    """
    import contextlib
    import shutil

    from throwaway_git import throwaway_git_environ, throwaway_git_init

    g = globals()
    names = ("REPO_ROOT", "PACKAGE_DIR", "SEAM_MAP_FILE", "BUDGET_FILE")
    saved = {name: g[name] for name in names}
    driver = saved["REPO_ROOT"] / "tools" / "merge" / "ledger_merge.py"
    key = "module_excess_loc"
    offer = "\n      python3 tests/structure.py --record\n"
    checks: list[tuple[str, bool]] = []

    # The rule under test calls git itself, so the whole block runs in the
    # throwaway environment: an inherited GIT_DIR would aim it at a real clone.
    with throwaway_git_environ(), tempfile.TemporaryDirectory(prefix="hpo-struct-rows-") as tmp:
        root = Path(tmp) / "seed"

        def git(*args: str) -> str:
            return subprocess.run(["git", *args], cwd=g["REPO_ROOT"], capture_output=True,
                                  text=True, check=True).stdout.strip()

        def use(where: Path) -> None:
            g["REPO_ROOT"] = where
            g["PACKAGE_DIR"] = where / "custom_components" / "heatpump_optimizer"
            g["SEAM_MAP_FILE"] = where / "tests" / "seam_map.json"
            g["BUDGET_FILE"] = where / "tests" / "structure_budgets.json"

        def commit() -> str:
            git("add", "-A")
            git("commit", "-q", "--allow-empty", "-m", "c")
            return git("rev-parse", "HEAD")

        def size(name: str, excess: int) -> None:
            """Module ``name`` sits ``excess`` lines past the limit."""
            (g["PACKAGE_DIR"] / name).write_text("#\n" * (MODULE_LOC_LIMIT + excess - 1) + "X = 1\n")

        def table(**edit) -> dict:
            now = {**json.loads(g["BUDGET_FILE"].read_text()), **edit}
            now = {k: v for k, v in now.items() if v is not None}
            g["BUDGET_FILE"].write_text(json.dumps(now, indent=1, sort_keys=True) + "\n")
            return now

        def judge(run=None) -> tuple[int, str]:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = (run or ratchet)(measure())
            return rc, out.getvalue()

        def main_is(sha: str) -> None:
            git("update-ref", "refs/remotes/origin/main", sha)

        def merge(sha: str, want: dict) -> None:
            """Merge ``sha`` by the real driver; a copy without it writes ``want``."""
            if driver.is_file():
                git("config", "merge.ledgermerge.driver",
                    f'"{sys.executable}" tools/merge/{driver.name} --merge %O %A %B %L %P')
            subprocess.run(["git", "merge", "-q", "--no-ff", "--no-commit", sha],
                           cwd=g["REPO_ROOT"], capture_output=True, text=True)
            if not driver.is_file():
                g["BUDGET_FILE"].write_text(json.dumps(want, indent=1, sort_keys=True) + "\n")
            commit()

        def fresh(name: str) -> None:
            where = Path(tmp) / name
            shutil.copytree(root, where, symlinks=True)
            use(where)

        try:
            use(root)
            g["PACKAGE_DIR"].mkdir(parents=True)
            (root / "tests").mkdir()
            throwaway_git_init(root, "-q", "-b", "trunk")
            if driver.is_file():  # it reads ancestry from the repository it sits in
                (root / "tools" / "merge").mkdir(parents=True)
                shutil.copy(driver, root / "tools" / "merge")
            (root / ".gitattributes").write_text("tests/structure_budgets.json merge=ledgermerge\n")
            (g["PACKAGE_DIR"] / "coordinator.py").write_text(
                f"class {COORDINATOR_CLASS_NAME}:\n    pass\n")
            g["SEAM_MAP_FILE"].write_text('{"seams": {}}')
            size("main_side.py", 100)
            size("pr_side.py", 50)
            g["BUDGET_FILE"].write_text("{}")
            first = commit()
            table(**{**measure()["metrics"], key: None}, recorded_at=first)
            r0 = commit()
            main_is(r0)
            # The branch: brings the row in, recorded at R0, and moves nothing.
            table(**{key: 150}, recorded_at=r0)
            row = commit()
            quiet = judge()
            checks.append(("a PR-local row nobody moved passes",
                           quiet[0] == 0 and f"ok   {key} 150 <= 150 [PR-local row" in quiet[1]))

            table(no_such_metric=1)
            checks.append(("a PR-local row nothing measures fails by name",
                           "FAIL no_such_metric: in the budget table but never measured" in judge()[1]))
            table(no_such_metric=None)

            def moved(name: str, first_move: int, then: int | None = None) -> None:
                """Main moves the measure, re-records its own table, and the branch merges it."""
                fresh(name)
                git("checkout", "-q", "--detach", r0)
                size("main_side.py", first_move)
                m1 = commit()
                table(recorded_at=m1)
                commit()
                if then is not None:
                    size("main_side.py", then)
                    commit()
                tip = git("rev-parse", "HEAD")
                main_is(tip)
                git("checkout", "-q", "--detach", row)
                want = {**table(), "recorded_at": m1}
                merge(tip, want)
                checks.append((f"{name}: the merge takes main's recorded_at and keeps the row's number",
                               table() == want and want[key] == 150))

            moved("hidden-growth", 60, 100)
            size("pr_side.py", 90)
            commit()
            rc, out = judge()
            checks.append(("hidden-growth: a PR's own growth is refused after main re-records",
                           rc == 1 and f"FAIL {key} 190 > 150 (+40) [PR-local row" in out))
            moved("main-fell", 60)
            size("pr_side.py", 90)
            commit()
            rc, out = judge()
            checks.append(("main-fell: own growth back up to the recorded number is refused",
                           rc == 1 and f"FAIL {key} 150 > 110 (+40)" in out))
            checks.append(("main-fell: --record refuses that growth too",
                           judge(record_budgets)[0] == 1 and table()[key] == 150))

            def land() -> str:
                """Main takes the branch by a merge commit, and origin/main moves to it."""
                branch, main = git("rev-parse", "HEAD"), git("rev-parse", "origin/main")
                git("checkout", "-q", "--detach", main)
                git("merge", "-q", "--no-ff", "-m", "land", branch)
                main_is(git("rev-parse", "HEAD"))
                return git("rev-parse", "HEAD")

            moved("false-red", 140)
            rc, out = judge()
            checks.append(("false-red: main's own growth does not redden a PR that moves nothing",
                           rc == 0 and f"ok   {key} 190 <= 190 [PR-local row" in out))
            landed = land()
            rc, out = judge()
            checks.append(("landing: main is green at the merge that lands the row",
                           rc == 0 and f"ok   {key} 190 <= 190 [landed at {landed[:12]}" in out))
            (g["REPO_ROOT"] / "README").write_text("unrelated\n")
            commit()
            checks.append(("landing: an unrelated PR on that main is green", judge()[0] == 0))
            other = next(k for k, v in sorted(table().items()) if k != key and v == 0)
            table(**{other: 1})
            rc, out = judge()
            checks.append(("landing: a gain beside the landed row is offered --record",
                           rc == 2 and offer in out))
            table(**{other: 0})
            size("pr_side.py", 51)
            commit()
            rc, out = judge()
            checks.append(("landing: the next PR's growth is refused",
                           rc == 1 and f"FAIL {key} 191 > 190 (+1) [landed at" in out))
            size("pr_side.py", 10)
            commit()
            checks.append(("landing: a gain down to the recorded number is still owed a record",
                           table()[key] == 150 and judge()[0] == 2))
            checks.append(("landing: --record settles the row though its number does not change",
                           judge(record_budgets)[0] == 0 and table()[key] == 150
                           and table()["recorded_at"] == landed))
            commit()
            rc, out = judge()
            checks.append(("landing: a settled row is absolute again",
                           rc == 0 and f"ok   {key} 150 <= 150\n" in out))

            # recorded_at is the branch's to write; no value of it loosens a cap main holds.
            main_is(git("rev-parse", "HEAD"))
            table(recorded_at=r0)  # a table without the row, so the landing's 190 would be the cap
            size("pr_side.py", 50)
            commit()
            rc, out = judge()
            checks.append(("rollback: a row main settled stays settled whatever recorded_at says",
                           rc == 1 and f"FAIL {key} 190 > 150 (+40)\n" in out))
            checks.append(("rollback: --record refuses that growth too", judge(record_budgets)[0] == 1))
            # The same edits over two pull requests: main takes the first only where
            # its check is green, and the second then grows on what main holds.
            table_fail = f"FAIL {g['BUDGET_FILE'].name}: "

            def two_steps(name: str, value: str, why: str, grown: str) -> None:
                """PR 1 moves only recorded_at to ``value``; PR 2 grows ``pr_side`` to 50 + 40."""
                git("checkout", "-qf", "--detach", "origin/main")
                table(recorded_at=value)
                step = commit()
                rc, out = judge()
                checks.append((f"{name}: a pull request that only moves recorded_at is refused",
                               rc == 1 and out.count("FAIL ") == 1 and table_fail in out and why in out))
                if rc != 1:
                    main_is(step)
                git("checkout", "-qf", "--detach", "origin/main")
                size("pr_side.py", 90)
                commit()
                rc, out = judge()
                checks.append((f"{name}: the next pull request's growth is refused at main's cap",
                               rc == 1 and f"FAIL {key} {grown}" in out))

            tip = git("rev-parse", "origin/main")
            two_steps("rollback in two steps", r0, "is not main's", "230 > 150 (+80)\n")
            git("checkout", "-qf", "--detach", tip)
            table(recorded_at=r0)
            main_is(commit())
            size("pr_side.py", 90)
            commit()
            checks.append(("rollback in two steps: forced onto main, it still loosens nothing",
                           f"FAIL {key} 230 > 150 (+80)\n" in judge()[1]))
            git("checkout", "-qf", "--detach", tip)
            main_is(tip)
            size("pr_side.py", 5)
            commit()
            rc, _ = judge(record_budgets)
            commit()
            checks.append(("rollback in two steps: an ordinary re-record passes",
                           rc == 0 and judge()[0] == 0 and table()[key] == 145
                           and table()["recorded_at"] == tip != landed))
            git("checkout", "-qf", "--detach", tip)
            table(recorded_at="origin/main")
            commit()
            rc, out = judge()
            checks.append(("a recorded_at that is a name, which moves, is refused",
                           rc == 1 and "is not a full commit SHA" in out))
            # A descendant whose own table dropped the row would reopen it as well.
            git("checkout", "-qf", "--detach", tip)
            table(**{key: None})
            dropped = commit()
            table(**{key: 150, other: 1})  # differs from main's, so git shows the drop off the first-parent line
            commit()
            land()
            checks.append(("a row dropped and restored inside one pull request stays settled",
                           f"ok   {key} 150 <= 150\n" in judge()[1]))
            table(recorded_at=dropped)
            commit()
            rc, out = judge()
            checks.append(("a side commit without a row main settled does not unsettle it",
                           rc != 1 and f"ok   {key} 150 <= 150\n" in out))
            moved("roll-forward in two steps", 60)
            two_steps("roll-forward in two steps", land(), f"without re-recording {key}", "150 > 110 (+40)")
            moved("roll-forward", 60)
            landed = land()
            table(recorded_at=landed)
            size("pr_side.py", 90)
            commit()
            rc, out = judge()
            checks.append(("roll-forward: recorded_at alone does not settle a landed row at its number",
                           rc == 1 and f"FAIL {key} 150 > 110 (+40) [landed at {landed[:12]}" in out))
            table(**{key: 151})
            size("pr_side.py", 91)
            commit()
            checks.append(("roll-forward: a raise of the number is a raise, for the raise gate",
                           f"ok   {key} 151 <= 151\n" in judge()[1]))
            table(**{key: 110})
            size("pr_side.py", 50)
            commit()
            checks.append(("roll-forward: a row re-recorded at its measure is absolute",
                           f"ok   {key} 110 <= 110\n" in judge()[1]))
            fresh("main unrecorded")
            git("checkout", "-q", "--detach", row)
            table(recorded_at="1" * 40)
            main_is(commit())
            table(recorded_at=r0)
            size("pr_side.py", 51)
            commit()
            checks.append(("main unrecorded: a table older than main's rows is no repair",
                           f"would unsettle {key}" in judge()[1]))
            size("pr_side.py", 50)
            checks.append(("main unrecorded: re-recording is the repair",
                           judge(record_budgets)[0] == 0 and commit() and judge()[0] == 0))
            table(recorded_at=r0)
            size("pr_side.py", 51)
            commit()
            checks.append(("main unrecorded: with main's recorded_at unreadable, main's numbers are the caps",
                           f"FAIL {key} 151 > 150 (+1)\n" in judge()[1]))

            # Main's table is touched, or broken and repaired, before anyone re-records.
            moved("touched", 140)
            landed = land()
            size("main_side.py", 145)
            commit()
            table(**{other: 1})
            main_is(commit())
            rc, out = judge()
            checks.append(("touched: the landing is where the row came in, not the last edit",
                           rc == 1 and f"FAIL {key} 195 > 190 (+5) [landed at {landed[:12]}" in out))
            fresh("broken")
            main_is(row)
            text = g["BUDGET_FILE"].read_text()
            g["BUDGET_FILE"].write_text("{")
            commit()
            g["BUDGET_FILE"].write_text(text)
            size("pr_side.py", 40)
            main_is(commit())
            rc, out = judge()
            checks.append(("broken: a landing that cannot be traced fails the row",
                           rc == 1 and f"FAIL {key}: " in out and "cannot be traced: " in out
                           and "is invalid JSON" in out))
            table(**{key: 140}, recorded_at=git("rev-parse", "origin/main"))
            commit()
            checks.append(("broken: re-recording on that main is the repair",
                           f"ok   {key} 140 <= 140\n" in judge()[1]))
            table(**{key: 150})
            size("pr_side.py", 50)
            commit()
            rc, out = judge()
            checks.append(("broken: the repair holds the row at main's own measure",
                           rc == 1 and f"FAIL {key} 150 > 140 (+10) [landing unreadable" in out))
            fresh("retired")
            size("pr_side.py", 45)
            table(**{key: None}, recorded_at=row)
            main_is(commit())
            table(**{key: 150})
            size("pr_side.py", 60)
            again = commit()
            checks.append(("retired: a row main dropped and a branch re-adds is PR-local",
                           f"FAIL {key} 160 > 145 (+15) [PR-local row" in judge()[1]))
            table(recorded_at=r0)
            main_is(commit())
            checks.append(("retired: the landing is where the row last came in",
                           f"FAIL {key} 160 > 145 (+15) [landed at {again[:12]}" in judge()[1]))

            # What settles a row is read from main's tables, past those that cannot be read.
            fresh("gap")
            table(recorded_at=row)
            text = g["BUDGET_FILE"].read_text()
            main_is(commit())
            g["BUDGET_FILE"].write_text("{")
            commit()
            g["BUDGET_FILE"].write_text(text)
            main_is(commit())
            checks.append(("gap: a table broken and repaired leaves a settled row settled",
                           f"ok   {key} 150 <= 150\n" in judge()[1]))
            g["BUDGET_FILE"].unlink()
            gone = commit()
            g["BUDGET_FILE"].write_text(text)
            main_is(commit())
            table(recorded_at=gone)
            commit()
            rc, out = judge()
            checks.append(("gap: a recorded_at commit without a table fails",
                           rc == 1 and "main had no budget table at the recorded_at commit" in out))
            git("checkout", "-qf", "--detach", r0)
            table(**{key: 150}, recorded_at=row)
            commit()
            checks.append(("gap: a recorded_at ahead of the merge base does not settle a PR-local row",
                           f"ok   {key} 150 <= 150 [PR-local row" in judge()[1]))
            # Main dropped the row and never moved recorded_at, whose table still has it.
            fresh("re-added")
            table(recorded_at=row)
            main_is(commit())
            table(**{key: None})
            main_is(commit())
            table(**{key: 170})
            again = commit()
            main_is(again)
            checks.append(("re-added: a table from before the row was dropped does not settle it",
                           f"ok   {key} 150 <= 150 [landed at {again[:12]}" in judge()[1]))

            # A side-branch commit that carried a new row reaches main; main's table never had the row.
            for name, value, merged in (("planted", "", True), ("planted unmerged", "", False),
                                        ("planted control", r0, True)):
                fresh(name)
                git("checkout", "-qf", "--detach", r0)
                table(**{key: 150})
                side = commit()
                table(**{key: None})
                (g["REPO_ROOT"] / "README").write_text("side\n")
                commit()
                if merged:
                    land()
                table(**{key: 190}, recorded_at=value or side)
                commit()
                rc, out = judge()
                checks.append((f"{name}: the new row is capped by main's measure",
                               rc == (0 if merged else 1) and f"ok   {key} 150 <= 150 [PR-local row" in out))
                landed = land()
                size("pr_side.py", 90)
                commit()
                rc, out = judge()
                checks.append((f"{name}: the next pull request's growth is refused",
                               rc == 1 and f"FAIL {key} 190 > 150 (+40) [landed at {landed[:12]}" in out))

            # Cut from such a commit: the merge base is a side commit, whose table and line are not main's.
            for name, value in (("cut from planted", r0), ("cut from planted, main unrecorded", "1" * 40)):
                fresh(name)
                git("checkout", "-qf", "--detach", r0)
                table(recorded_at=value)
                main_is(commit())
                table(**{key: 190})
                side = commit()
                table(recorded_at=side)
                cut = commit()
                table(**{key: None}, recorded_at=value)
                commit()
                land()
                git("checkout", "-qf", "--detach", cut)
                table(recorded_at=side)
                size("pr_side.py", 90)
                commit()
                rc, out = judge()
                checks.append((f"{name}: its growth is refused at the merge base's measure",
                               rc == 1 and f"FAIL {key} 190 > 150 (+40) [PR-local row" in out))
            # The same with the row landed unsettled: only the side commit's recorded_at settles it.
            moved("cut from roll-forward", 60)
            table(recorded_at=land())
            cut = commit()
            git("checkout", "-q", "origin/main", "--", ".")
            commit()
            land()
            git("checkout", "-qf", "--detach", cut)
            size("pr_side.py", 90)
            commit()
            checks.append(("cut from roll-forward: the merge base's recorded_at is not main's",
                           f"FAIL {key} 150 > 110 (+40) [landed at" in judge()[1]))
            # The side commit has no table at all, or one nobody can read.
            for name, text, why in (("cut from no table", None, f"FAIL {key} 190 > 150 (+40) [PR-local row"),
                                    ("cut from broken table", "{", "is invalid JSON")):
                fresh(name)
                git("checkout", "-qf", "--detach", r0)
                kept = g["BUDGET_FILE"].read_text()
                g["BUDGET_FILE"].unlink()
                if text:
                    g["BUDGET_FILE"].write_text(text)
                cut = commit()
                g["BUDGET_FILE"].write_text(kept)
                commit()
                land()
                git("checkout", "-qf", "--detach", cut)
                g["BUDGET_FILE"].write_text(kept)
                table(**{key: 190})
                size("pr_side.py", 90)
                commit()
                rc, out = judge()
                checks.append((f"{name}: the row is not absolute at its number", rc == 1 and why in out))
            fresh("cut past broken main")
            git("checkout", "-qf", "--detach", r0)
            kept = g["BUDGET_FILE"].read_text()
            g["BUDGET_FILE"].write_text("{")
            main_is(commit())
            g["BUDGET_FILE"].write_text(kept)
            table(**{key: 190})
            cut = commit()
            g["BUDGET_FILE"].write_text("{")
            commit()
            land()
            git("checkout", "-qf", "--detach", cut)
            checks.append(("cut past broken main: main's unreadable table fails, not the side commit's",
                           "is invalid JSON" in judge()[1]))
            # Main settled the row, then took a rollback and a branch that dropped and restored it.
            fresh("cut from restored")
            table(recorded_at=row)
            main_is(commit())
            table(recorded_at=r0)
            main_is(commit())
            table(**{key: None})
            commit()
            table(**{key: 150})
            cut = commit()
            (g["REPO_ROOT"] / "README").write_text("cut\n")
            commit()
            land()
            git("checkout", "-qf", "--detach", cut)
            checks.append(("cut from restored: what main settled once stays settled",
                           f"ok   {key} 150 <= 150\n" in judge()[1]))
            # Main drops a settled row after the branch is cut.
            fresh("dropped later")
            table(recorded_at=row)
            cut = commit()
            main_is(cut)
            table(**{key: None})
            main_is(commit())
            git("checkout", "-qf", "--detach", cut)
            checks.append(("dropped later: a branch is judged by main's line up to its merge base",
                           f"ok   {key} 150 <= 150\n" in judge()[1]))
            table(recorded_at=git("rev-parse", "origin/main"))
            checks.append(("dropped later: a recorded_at past the merge base reads main at the merge base",
                           "would unsettle" not in judge()[1]))
            # Cut from a landed branch that dropped a row main had settled.
            fresh("cut from dropped")
            table(recorded_at=row)
            main_is(commit())
            table(**{key: None})
            cut = commit()
            land()
            git("checkout", "-qf", "--detach", cut)
            table(**{key: 190})
            size("pr_side.py", 90)
            commit()
            checks.append(("cut from dropped: a row the merge base lacks is PR-local",
                           f"FAIL {key} 190 > 150 (+40) [PR-local row" in judge()[1]))

            # Stacked on a landed branch: that branch's own table settles nothing.
            fresh("cut from landed")
            git("checkout", "-qf", "--detach", r0)
            table(**{key: 150})
            cut = commit()
            land()
            git("checkout", "-qf", "--detach", cut)
            table(**{key: 190}, recorded_at=cut)
            size("pr_side.py", 90)
            commit()
            rc, out = judge()
            checks.append(("cut from landed: re-recording at its tip does not carry growth",
                           rc == 1 and f"FAIL {key} 190 > 150 (+40) [PR-local row" in out))
            # The landed branch merged main's re-record, off its own first-parent line.
            fresh("cut from merged main")
            table(recorded_at=row)
            tip = commit()
            main_is(tip)
            want = json.loads(g["BUDGET_FILE"].read_text())
            git("checkout", "-qf", "--detach", r0)
            (g["REPO_ROOT"] / "README").write_text("cut\n")
            commit()
            merge(tip, want)
            cut = git("rev-parse", "HEAD")
            land()
            git("checkout", "-qf", "--detach", cut)
            size("pr_side.py", 50)
            commit()
            rc, out = judge()
            checks.append(("cut from merged main: main's re-record settles the row for the branch",
                           rc == 0 and f"ok   {key} 150 <= 150\n" in out))

            # The landed branch merged a main that had dropped and restored the row.
            fresh("cut from merged restore")
            table(recorded_at=row)
            cut = commit()
            table(**{key: None})
            commit()
            want = table(**{key: 150})
            tip = commit()
            main_is(tip)
            git("checkout", "-qf", "--detach", cut)
            (g["REPO_ROOT"] / "README").write_text("cut\n")
            commit()
            merge(tip, want)
            cut = git("rev-parse", "HEAD")
            land()
            git("checkout", "-qf", "--detach", cut)
            size("pr_side.py", 50)
            commit()
            rc, out = judge()
            checks.append(("cut from merged restore: a restored row is not settled for the branch",
                           rc == 0 and f"ok   {key} 150 <= 150 [landed at" in out))

            # The four swap scenarios from #4849 review (ev/swap_sim.py):
            # A: S1 adds the row and shrinks to 140; S2 cut from S1 grows back to 150.
            fresh("swap A")
            git("checkout", "-qf", "--detach", r0)
            table(**{key: 150})
            size("pr_side.py", 40)
            s1 = commit()
            land()
            git("checkout", "-qf", "--detach", s1)
            size("pr_side.py", 50)
            commit()
            rc, out = judge()
            checks.append(("swap A: PR-local row measured at merge base catches stacked regrowth 140->150",
                           rc == 1 and f"FAIL {key} 150 > 140 (+10) [PR-local row" in out))

            # D1: unreadable landing, repair arm; main grows 10 after cut, branch grows 10.
            fresh("swap D1")
            git("checkout", "-qf", "--detach", row)
            main_is(row)
            saved_tbl = g["BUDGET_FILE"].read_text()
            g["BUDGET_FILE"].write_text("{")
            commit()
            g["BUDGET_FILE"].write_text(saved_tbl)
            size("pr_side.py", 40)
            m = commit()
            main_is(m)
            size("main_side.py", 110)
            main_is(commit())
            git("checkout", "-qf", "--detach", m)
            table(recorded_at=m)
            size("pr_side.py", 50)
            commit()
            rc, out = judge()
            checks.append(("swap D1: repair arm measured at merge base catches own growth past later main growth",
                           rc == 1 and f"FAIL {key} 150 > 140 (+10) [landing unreadable" in out))

            # D2: unreadable landing, repair arm; S1 shrank to 130 and landed, S2 grows to 140.
            fresh("swap D2")
            git("checkout", "-qf", "--detach", row)
            main_is(row)
            saved_tbl = g["BUDGET_FILE"].read_text()
            g["BUDGET_FILE"].write_text("{")
            commit()
            g["BUDGET_FILE"].write_text(saved_tbl)
            size("pr_side.py", 40)
            m = commit()
            main_is(m)
            size("pr_side.py", 30)
            s1 = commit()
            land()
            git("checkout", "-qf", "--detach", s1)
            table(**{key: 140}, recorded_at=m)
            size("pr_side.py", 40)
            commit()
            rc, out = judge()
            checks.append(("swap D2: repair arm measured at merge base catches stacked regrowth 130->140",
                           rc == 1 and f"FAIL {key} 140 > 130 (+10) [landing unreadable" in out))

            # E: S1 lifts landed row number 150->190 without growing; S2 settles at l1 and grows 40.
            fresh("swap E")
            git("checkout", "-qf", "--detach", r0)
            table(**{key: 150})
            commit()
            l1 = land()
            table(**{key: 190})
            s1 = commit()
            land()
            git("checkout", "-qf", "--detach", s1)
            table(recorded_at=l1)
            size("pr_side.py", 90)
            commit()
            rc, out = judge()
            checks.append(("swap E: raise check reads merge-base table, not main's lifted number",
                           rc == 1 and f"FAIL {key} 190 > 150 (+40) [landed at" in out))

            # A gain main made, and one the pull request made, both land green.
            moved("gains", 60)
            size("pr_side.py", 30)
            commit()
            rc, out = judge()
            checks.append(("gains: a PR-local gain owes nothing", rc == 0 and "IMPROVED" not in out))
            branch = git("rev-parse", "HEAD")
            git("checkout", "-q", "--detach", "origin/main")
            size("main_side.py", 70)
            main_is(commit())
            git("checkout", "-q", "--detach", branch)
            land()
            rc, out = judge()
            checks.append(("gains: the landing is green, past a main that moved again",
                           rc == 0 and f"ok   {key} 100 <= 100 [landed at" in out))
            # Forced past its red check, growth stays red on main.
            moved("forced", 60)
            size("pr_side.py", 90)
            commit()
            land()
            checks.append(("forced: growth the PR check refused is red on main as well",
                           judge()[0] == 1))
            # Stacked: the merge base is the landed branch's tip, not a main commit.
            moved("stacked", 140)
            tip = git("rev-parse", "HEAD")
            git("checkout", "-q", "--detach", "origin/main")
            size("main_side.py", 170)
            main_is(commit())
            git("checkout", "-q", "--detach", tip)
            land()
            git("checkout", "-q", "--detach", tip)
            rc, out = judge()
            checks.append(("stacked: a branch cut from the landed branch is judged at its base",
                           rc == 0 and f"ok   {key} 190 <= 190 [PR-local row" in out))

            # A revision is measured with its own seam map, not the live tree's.
            fresh("seams")
            left, right = SEAM_LABELS[:2]
            (g["PACKAGE_DIR"] / "coordinator.py").write_text(
                f"class {COORDINATOR_CLASS_NAME}:\n"
                "    def a(self):\n        self._x = 1\n        self.b()\n"
                "    def b(self):\n        return self._x\n")
            g["SEAM_MAP_FILE"].write_text(json.dumps({"seams": {"a": left, "b": right}}))
            split, cut = commit(), measure()["metrics"]
            g["SEAM_MAP_FILE"].write_text(json.dumps({"seams": {"a": left, "b": left}}))
            checks.append(("a revision is measured with its own seam map",
                           measure()["metrics"] != cut and measure_at_rev(split) == (cut, None)))

            # Beside other rows, and where a tree cannot be read.
            fresh("beside")
            other = next(k for k, v in sorted(table().items()) if k != key and v == 0)
            size("pr_side.py", 60)
            table(**{other: 1})
            commit()
            rc, out = judge()
            checks.append(("a PR-local breach withholds the --record offer from a gain beside it",
                           rc == 1 and f"gain {other}" in out
                           and offer not in out))
            fresh("absolute")
            down = next(k for k, v in sorted(table().items()) if k != key and v and k != "recorded_at")
            table(**{other: 1, down: table()[down] - 1})
            commit()
            rc, out = judge()
            checks.append(("an absolute breach withholds the --record offer too",
                           rc == 1 and f"FAIL {down}" in out and f"gain {other}" in out
                           and offer not in out))
            table(**{down: table()[down] + 1})
            commit()
            rc, out = judge()
            checks.append(("a gain beside a passing PR-local row still exits 2 with the offer",
                           rc == 2 and offer in out))

            fresh("refs")
            git("update-ref", "refs/heads/main", row)
            size("pr_side.py", 60)
            commit()
            checks.append(("origin/main is the base, not a local main that differs",
                           f"FAIL {key} 160 > 150 (+10) [PR-local row" in judge()[1]))
            git("update-ref", "-d", "refs/remotes/origin/main")
            checks.append(("a local main is the base when origin/main is absent",
                           f"FAIL {key} 160 > 150 (+10) [landed at" in judge()[1]))
            git("update-ref", "-d", "refs/heads/main")
            checks.append(("with no upstream every row is absolute",
                           f"FAIL {key} 160 > 150 (+10)\n" in judge()[1]))

            fresh("unreadable")
            table(recorded_at="1" * 40)
            rc, out = judge()
            checks.append(("an unresolvable recorded_at fails, and the PR-local row is still judged",
                           rc == 1 and "FAIL structure_budgets.json: revision '111111111111'" in out
                           and f"ok   {key} 150 <= 150 [PR-local row" in out))
            git("checkout", "-qf", "--detach", first)
            (g["PACKAGE_DIR"] / "coordinator.py").write_text("def broken(:\n")
            g["BUDGET_FILE"].write_text((root / "tests" / "structure_budgets.json").read_text())
            table(**{key: None})
            main_is(commit())
            (g["PACKAGE_DIR"] / "coordinator.py").write_text(
                f"class {COORDINATOR_CLASS_NAME}:\n    pass\n")
            table(**{key: 150})
            commit()
            rc, out = judge()
            checks.append(("a PR-local row whose base cannot be measured fails",
                           rc == 1 and f"FAIL {key}: " in out and "could not measure" in out))
            for units, name, want in (
                ("tick", "a unit main never mapped takes its seam from the branch's map", f"ok   {key} 150 <= 150 [PR-local row"),
                ("tick tock", "a unit neither map names still leaves the base unmeasured", "unmapped ['tock']"),
            ):
                fresh(name)
                git("checkout", "-qf", "--detach", first)
                body = "".join(f"    def {unit}(self):\n        pass\n" for unit in units.split())
                (g["PACKAGE_DIR"] / "coordinator.py").write_text(f"class {COORDINATOR_CLASS_NAME}:\n{body}")
                g["BUDGET_FILE"].write_text((root / "tests" / "structure_budgets.json").read_text())
                table(**{key: None})
                main_is(commit())
                (g["PACKAGE_DIR"] / "coordinator.py").write_text(
                    f"class {COORDINATOR_CLASS_NAME}:\n    def tick(self):\n        pass\n")
                g["SEAM_MAP_FILE"].write_text('{"seams": {"tick": "core"}}')
                table(**{key: 150})
                commit()
                checks.append((name, want in judge()[1]))
            fresh("disagree")
            (g["PACKAGE_DIR"] / "coordinator.py").write_text(
                f"class {COORDINATOR_CLASS_NAME}:\n    def tick(self):\n        self.tock()\n"
                "    def tock(self):\n        self.count = 1\n    def late(self):\n        pass\n")
            g["SEAM_MAP_FILE"].write_text('{"seams": {"tick": "dhw", "tock": "dhw"}}')
            older = commit()
            g["SEAM_MAP_FILE"].write_text('{"seams": {"tick": "dhw", "tock": "fetch", "late": "core"}}')
            then, now = (measure_at_rev(older)[0] or {}).get("seam_cut_total"), measure()["metrics"]["seam_cut_total"]
            checks.append(("where the two maps disagree the older package is measured by its own",
                           then == 0 and now > 0))
            for text, name in (("{", "invalid JSON"), ("[]", "not a JSON object")):
                fresh(name)
                git("checkout", "-q", "--detach", first)
                g["BUDGET_FILE"].write_text(text)
                main_is(commit())
                g["BUDGET_FILE"].write_text((root / "tests" / "structure_budgets.json").read_text())
                table(recorded_at=first)
                commit()
                rc, out = judge()
                checks.append((f"a base table that is {name} fails",
                               rc == 1 and f"FAIL structure_budgets.json: tests/structure_budgets.json at "
                               in out and name in out))
            fresh("no base table")
            git("rm", "-q", "tests/structure_budgets.json")
            git("commit", "-q", "-m", "c")
            main_is(git("rev-parse", "HEAD"))
            g["BUDGET_FILE"].write_text((root / "tests" / "structure_budgets.json").read_text())
            commit()
            rc, out = judge()
            checks.append(("with no table on main every row is absolute",
                           rc == 0 and f"ok   {key} 150 <= 150\n" in out))
            fresh("unrelated history")
            git("checkout", "-q", "--orphan", "island")
            island = commit()
            git("checkout", "-q", "--detach", row)
            main_is(island)
            checks.append(("an unrelated origin/main fails rather than skips",
                           "FAIL structure_budgets.json: git merge-base HEAD origin/main failed" in judge()[1]))
            checks.append(("measuring a revision puts the live tree's paths back",
                           g["REPO_ROOT"] == Path(tmp) / "unrelated history"))
            real, g["_git_out"] = _git_out, lambda *a: None if a[0] == "ls-tree" else real(*a)
            try:
                unlisted = budget_table_at("HEAD")
            finally:
                g["_git_out"] = real
            checks.append(("a table git cannot list is an error, not an absent table",
                           unlisted[0] is None and "could not inspect" in (unlisted[1] or "")))
            g["BUDGET_FILE"] = Path(tmp) / "elsewhere.json"
            checks.append(("a table outside the repository has no unsettled rows",
                           unsettled_caps({key: 1, "recorded_at": row}) == RowCaps({}, {}, set(), {})))
            for bad in ("", "unknown", "-bad", "deadbeef"):
                checks.append((f"resolve_commit refuses {bad!r}", resolve_commit(bad)[0] is None))
            git("rm", "-q", "-r", "custom_components")
            git("commit", "-q", "-m", "c")
            checks.append(("a revision without the package is not measured",
                           "git archive failed" in (measure_at_rev(git("rev-parse", "HEAD"))[1] or "")))
        except subprocess.CalledProcessError as exc:
            checks.append((f"the row scenarios ran: {exc.cmd[1:]} {exc.stderr}", False))
        finally:
            for name in names:
                g[name] = saved[name]
    return tuple(checks)


def self_check() -> int:
    """Pin the counting rules on sources of our own (#364, #510).

    The tree's own aliased imports are what the alias rule was written for, but
    the tree moves: delete the last aliased import from the integration and
    that rule would be exercised by nothing, free to regress silently until the
    next symbol it hides. These assertions are the rules themselves,
    independent of what ``custom_components/`` happens to contain today.

    The last one is the boundary this fix is careful about: a name a
    ``getattr`` assembles at runtime is NOT a static reference and must not
    become one here. Reaching those four constants is
    ``DYNAMIC_REFERENCES``'s job, at four written-down addresses, so that no
    other symbol's liveness is redefined on their account.
    """
    refs = module_references(ast.parse(SELF_CHECK_SOURCE))
    rules = (
        ("an aliased import records the ORIGINAL name", "max_abs_component" in refs),
        ("an aliased import also records the alias", "gf_max" in refs),
        ("an unaliased import still records its name", "min_component" in refs),
        ("a dotted aliased import records both halves",
         "submodule" in refs and "sub" in refs),
        ("a function calling itself is recursion, not a reference",
         "recurse" not in refs),
        ('a getattr(x, f"CONF_{..}") name is NOT a static reference',
         "CONF_WANTED" not in refs),
        *bound_self_check(),
        *audit_self_check(),
        *seam_self_check(),
        *role_self_check(),
        *typed_self_check(),
        *class_self_check(),
        *const_self_check(),
        *module_self_check(),
        *entity_self_check(),
        *r12_counter_self_check(),
    )
    failures = [message for message, ok in rules if not ok]
    print("########## counting-rule self-check ##########")
    for message in failures:
        print(f"FAIL  {message}")
    if failures:
        print(f"{len(failures)} COUNTING RULE(S) BROKEN -- "
              "the structure rows cannot be trusted")
        return 1
    print(f"  ok   {len(rules)} counting rules hold")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--record",
        action="store_true",
        help="write the measured table to tests/structure_budgets.json",
    )
    parser.add_argument(
        "--allow-regression",
        metavar="REASON",
        default=None,
        help="record even though a metric moves the wrong way, for this stated "
             "reason -- which belongs in the commit message too (#370). Raising "
             "a budget for a new production feature needs the repository "
             "owner's explicit confirmation before the branch is pushed",
    )
    parser.add_argument(
        "--seed-seam-map",
        action="store_true",
        help="rewrite tests/seam_map.json from SEAM_REGEXES over every "
             "coordinator method (#1539), then measure",
    )
    args = parser.parse_args()

    if args.seed_seam_map:
        seed_seam_map()
    if self_check():
        return 1

    try:
        result = measure()
    except SeamMapError as err:
        print(f"SEAM MAP REFUSED: {err}")
        return 1
    print_report(result)
    problems = result["tables"]["dynamic_problems"]
    if problems:
        print()
        print(f"{len(problems)} DYNAMIC-REFERENCE ALLOWLIST ENTR(IES) NO LONGER HOLD")
        print("Each line above says what changed. An entry whose proof is gone")
        print("means the symbol is dead now -- delete the symbol and the entry,")
        print("never the check. (#364)")
        return 1
    if args.record:
        return record_budgets(result, allow_regression=args.allow_regression)
    if args.allow_regression is not None:
        print("--allow-regression only means anything with --record")
        return 1
    return ratchet(result)


if __name__ == "__main__":
    sys.exit(main())
