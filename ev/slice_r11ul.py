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

import itertools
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

from layout import canon as _layout_canon, locate as _layout_locate, repo_path as _layout_repo_path
from throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_environ, throwaway_git_init

# Dynamic import of a moved instrument. The string is the path while the file
# is still there, otherwise the path the move map records, so a module import
# follows the same file the `node <locate>` invocations already run.
_PL_IMPORT = "import('./" + _layout_locate(".claude/workflows/policy_lint.mjs") + "')"
_COUNTS_IMPORT = "import('./" + _layout_locate(".claude/workflows/counts.mjs") + "')"
from harness import (
    SHIPPED_LANGS,
    TRANSLATED_LANGS,
    EagerHass,
    FakeCoordinator,
    FakeEntry,
    FakeHass,
    FakeState,
    Results,
    ha_setup_component,
    ha_setup_entry,
    ha_unload_entry,
)

# #1495: the Mold Floor Breach sensor reads its floor from the coordinator's
# own _mold_floor_series. A FakeCoordinator stands for an install at the
# default (mold guard off), where that series is None; the arms that need a
# floor use a real coordinator after one input-read cycle. Set here rather
# than in harness.py for the reason the next comment gives.
FakeCoordinator._mold_floor_series = lambda self, outdoor, target_cap=None: None

# #924: the fixed first refresh fetches through the base class, and a token
# config has no HTTP under the stub. The entity feed is a real production
# source that works offline. Local rather than shared through harness.py:
# harness.py is a capture source, and a diff touching it makes every
# inherited claim list this branch's to rewrite -- the corner card_drift
# reports and the claims bot refuses to repair (#743/#747).
# The light first refresh CONSUMES ``_skip_solve_once`` at setup -- arm it
# after setup if a test wants it.
_OFFLINE_PRICES = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
}


def _seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(
        entity_id,
        FakeState(
            str(base),
            attributes={
                "raw_today": [
                    {
                        "start": (now + timedelta(hours=h)).isoformat(),
                        "value": round(base + 0.1 * (h % 4), 3),
                    }
                    for h in range(hours)
                ]
            },
        ),
    )


from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass

import heatpump_optimizer as integration
from homeassistant import const as ha_const
from heatpump_optimizer import (
    binary_sensor,
    button,
    config_flow,
    const,
    mixing_valve,
    sensor,
    topology,
)
from golden import (  # noqa: E402
    _nested_schema,
    _presented_fields,
    empty_section_payload,
    nest_flat,
)

R = Results("Entities and platforms")

ROOT = Path("custom_components/heatpump_optimizer")
ENTRY = FakeEntry()

# v5.0.0: display names live in the translation files, not in ``_attr_name``.
# The tests keep addressing entities by their English display name — resolved
# through strings.json exactly the way Home Assistant's frontend would — so a
# missing translation entry fails loudly here rather than rendering as a raw
# key in the UI.
_ENTITY_STRINGS = json.loads((ROOT / "strings.json").read_text())["entity"]


def display_name(platform: str, entity) -> str:
    key = getattr(entity, "_attr_translation_key", None)
    return _ENTITY_STRINGS.get(platform, {}).get(key, {}).get(
        "name", f"<untranslated {platform}:{key}>"
    )



# R11-HOTFIX-10416-FAILED-UNLOAD: an on_unload callback returning a truthy non-coroutine fails the entry's unload (FAILED_UNLOAD on v10.4.16).
from heatpump_optimizer import scenario_offer as _r11ul_so
from homeassistant.config_entries import ConfigEntryState as _r11ul_State


async def _r11ul_cycle(hass):
    """One setup then unload of an entry with scenario savings on."""
    out = {}
    entry = FakeEntry(data={
        **_OFFLINE_PRICES, const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_SCENARIO_SAVINGS_ENABLED: True}, entry_id="r11ul_entry")
    await ha_setup_entry(integration, hass, entry)
    out["loaded"] = entry.state == _r11ul_State.LOADED
    out["registered"] = entry.entry_id in hass.data.get(_r11ul_so._RUNTIME_KEY, {})
    try:
        out["ok"] = await ha_unload_entry(integration, hass, entry)
        out["err"] = ""
    except Exception as err:  # FAILED_UNLOAD: the callbacks raised
        out["ok"] = False
        out["err"] = f"{type(err).__name__}: {err}"
    out["state"] = entry.state
    out["dropped"] = entry.entry_id not in hass.data.get(_r11ul_so._RUNTIME_KEY, {})
    return out


_r11ul_hass = FakeHass()
_seed_prices(_r11ul_hass)
for _r11ul_label in ("first load", "reload"):
    _r11ul_res = asyncio.run(_r11ul_cycle(_r11ul_hass))
    R.check(
        f"R11-HOTFIX-10416: scenario-savings entry {_r11ul_label}: setup registers the "
        "backfill runtime (precondition)",
        _r11ul_res["loaded"] and _r11ul_res["registered"],
        str(_r11ul_res),
    )
    R.check(
        f"R11-HOTFIX-10416: scenario-savings entry {_r11ul_label}: unload returns True, "
        "ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime",
        _r11ul_res["ok"] is True and _r11ul_res["state"] == _r11ul_State.NOT_LOADED
        and _r11ul_res["dropped"] and not _r11ul_res["err"],
        str(_r11ul_res),
    )


class _r11ul_Integration:
    async def async_unload_entry(self, hass, entry):
        return True


async def _r11ul_fidelity(second):
    """Register an appender then ``second`` on a bare entry; unload it."""
    entry, seen, awaited = FakeEntry(), [], []

    async def _coro():
        awaited.append(1)

    entry.async_on_unload(lambda: seen.append(1))
    entry.async_on_unload({"none": lambda: None, "tuple": lambda: (None, None),
                           "coro": lambda: _coro()}[second])
    try:
        await ha_unload_entry(_r11ul_Integration(), FakeHass(), entry)
        err = None
    except Exception as exc:
        err = exc
    return err, seen, awaited, entry.state


_r11ul_err, _r11ul_seen, _, _r11ul_st = asyncio.run(_r11ul_fidelity("tuple"))
R.check(
    "R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises "
    "TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD",
    isinstance(_r11ul_err, TypeError) and _r11ul_seen == []
    and _r11ul_st == _r11ul_State.FAILED_UNLOAD,
    f"{_r11ul_err!r} {_r11ul_seen} {_r11ul_st}",
)
_r11ul_err, _r11ul_seen, _, _r11ul_st = asyncio.run(_r11ul_fidelity("none"))
R.check(
    "R11-HOTFIX-10416 harness fidelity control: a None return unloads, every callback runs",
    _r11ul_err is None and len(_r11ul_seen) == 1 and _r11ul_st == _r11ul_State.NOT_LOADED,
    f"{_r11ul_err!r} {_r11ul_seen} {_r11ul_st}",
)
_r11ul_err, _r11ul_seen, _r11ul_aw, _r11ul_st = asyncio.run(_r11ul_fidelity("coro"))
R.check(
    "R11-HOTFIX-10416 harness fidelity control: a coroutine return is awaited and unloads",
    _r11ul_err is None and _r11ul_aw == [1] and _r11ul_st == _r11ul_State.NOT_LOADED,
    f"{_r11ul_err!r} {_r11ul_aw} {_r11ul_st}",
)

# The class barrier: every on_unload registration in the package hands HA a
# callback that returns None, or an unsubscribe factory's result.
_R11UL_HA_UNSUB = {"async_listen_once", "add_update_listener", "async_add_listener",
                   "async_track_time_interval", "async_track_state_change_event"}
_R11UL_MIN_SITES = 10  # measured: 12 sites on this tree


def _r11ul_defs(tree, name):
    return [n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name]


def _r11ul_own_returns(fn):
    stack, found = list(fn.body), []
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        if isinstance(n, ast.Return):
            found.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return found


def _r11ul_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _r11ul_is_site(n):
    return isinstance(n, ast.Call) and bool(n.args) and (
        (isinstance(n.func, ast.Attribute) and n.func.attr == "async_on_unload")
        or (isinstance(n.func, ast.Name) and n.func.id == "on_unload"))


def _r11ul_def_problem(tree, name):
    defs = _r11ul_defs(tree, name)
    if not defs:
        return f"no same-module def named {name}"
    for fn in defs:
        if isinstance(fn, ast.AsyncFunctionDef):
            return f"{name} is async"
        if not (isinstance(fn.returns, ast.Constant) and fn.returns.value is None):
            return f"{name} is not annotated -> None"
        if any(r.value is not None and not (isinstance(r.value, ast.Constant)
                                            and r.value.value is None)
               for r in _r11ul_own_returns(fn)):
            return f"{name} returns a value"
    return None


def _r11ul_violations(module_name, source):
    tree, bad = ast.parse(source), []
    for call in filter(_r11ul_is_site, ast.walk(tree)):
        arg, why = call.args[0], None
        if isinstance(arg, (ast.Name, ast.Attribute)):
            why = _r11ul_def_problem(tree, _r11ul_name(arg))
        elif isinstance(arg, ast.Lambda):
            callee = _r11ul_name(arg.body.func) if isinstance(arg.body, ast.Call) else None
            why = ("lambda body is not a call to a same-module function" if callee is None
                   else _r11ul_def_problem(tree, callee))
        elif isinstance(arg, ast.Call):
            callee = _r11ul_name(arg.func)
            defs = _r11ul_defs(tree, callee) if callee else []
            if defs:
                ann = {ast.unparse(d.returns) if d.returns else None for d in defs}
                if not ann <= {"Callable[[], None]", "CALLBACK_TYPE"}:
                    why = f"{callee} returns {sorted(map(str, ann))}"
            elif callee not in _R11UL_HA_UNSUB:
                why = f"unknown unsubscribe factory {callee}"
        else:
            why = f"unclassified argument {type(arg).__name__}"
        if why:
            bad.append(f"{module_name}:{call.lineno} {why}")
    return bad


_r11ul_pkg = Path(integration.__file__).parent
_r11ul_sites, _r11ul_bad, _r11ul_pre_a, _r11ul_pre_b = 0, [], [], []
for _r11ul_p in sorted(_r11ul_pkg.glob("*.py")):
    _r11ul_src = _r11ul_p.read_text(encoding="utf-8")
    _r11ul_tree = ast.parse(_r11ul_src)
    _r11ul_bad += _r11ul_violations(_r11ul_p.name, _r11ul_src)
    _r11ul_parents = {c: n for n in ast.walk(_r11ul_tree) for c in ast.iter_child_nodes(n)}
    for _r11ul_n in ast.walk(_r11ul_tree):
        _r11ul_sites += _r11ul_is_site(_r11ul_n)
        _q = _r11ul_parents.get(_r11ul_n)
        if isinstance(_r11ul_n, ast.Constant) and _r11ul_n.value == "async_on_unload":
            _g = _r11ul_parents.get(_q)
            if not (isinstance(_q, ast.Call) and _r11ul_name(_q.func) == "getattr"
                    and _q.args[1:2] == [_r11ul_n] and isinstance(_g, ast.Assign)
                    and [getattr(t, "id", None) for t in _g.targets] == ["on_unload"]):
                _r11ul_pre_a.append(f"{_r11ul_p.name}:{_r11ul_n.lineno}")
        elif isinstance(_r11ul_n, ast.Attribute) and _r11ul_n.attr == "async_on_unload":
            if isinstance(_q, ast.Call) and _q.func is _r11ul_n:
                continue
            if not (isinstance(_q, ast.Call) and _r11ul_name(_q.func) == "arm" and (
                    _r11ul_n in _q.args or any(k.value is _r11ul_n for k in _q.keywords))):
                _r11ul_pre_b.append(f"{_r11ul_p.name}:{_r11ul_n.lineno}")
_r11ul_arm = [a for a in ast.walk(ast.parse((_r11ul_pkg / "early_cutoff.py").read_text(
    encoding="utf-8"))) if isinstance(a, ast.AsyncFunctionDef) and a.name == "arm"]
R.check(
    "R11-HOTFIX-10416 census precondition: every 'async_on_unload' string is a "
    "getattr(entry, ..) assigned to on_unload",
    not _r11ul_pre_a, str(_r11ul_pre_a),
)
R.check(
    "R11-HOTFIX-10416 census precondition: every bare .async_on_unload reference is an "
    "argument of early_cutoff's arm, which takes on_unload",
    not _r11ul_pre_b and bool(_r11ul_arm)
    and "on_unload" in {a.arg for a in _r11ul_arm[0].args.args},
    f"{_r11ul_pre_b} arm_found={bool(_r11ul_arm)}",
)
R.check(
    f"R11-HOTFIX-10416 census precondition: at least {_R11UL_MIN_SITES} registration sites found",
    _r11ul_sites >= _R11UL_MIN_SITES, f"{_r11ul_sites} sites",
)
R.check(
    "R11-HOTFIX-10416 class barrier: every on_unload registration returns None "
    "(or is an unsubscribe factory's result)",
    not _r11ul_bad, "; ".join(_r11ul_bad),
)
R.check(
    "R11-HOTFIX-10416 census positive control: the classifier flags a tuple-returning lambda",
    len(_r11ul_violations(
        "synthetic", "def f(entry, a, b):\n    entry.async_on_unload(lambda: (a.pop(1), b.pop(2)))\n"))
    == 1,
)
R.check(
    "R11-HOTFIX-10416 census negative control: the classifier passes a None-returning callback",
    _r11ul_violations(
        "synthetic", "def f(entry):\n    def _d() -> None:\n        return\n    entry.async_on_unload(_d)\n")
    == [],
)


# Part 4: the registered callback itself, driven directly (kills line-deletion mutants).
async def _r11ul_direct(enabled):
    from types import SimpleNamespace

    hass, entry = FakeHass(), FakeEntry(entry_id="r11ul_direct")
    _r11ul_so.register_backfill_runtime(
        hass, entry, SimpleNamespace(scenario_savings_enabled=enabled),
        object(), object(), lambda c: None, lambda: None)
    key = (id(hass), "r11ul_direct")
    _r11ul_so._BACKFILL_TASKS[key] = object()
    pre = ("r11ul_direct" in hass.data.get(_r11ul_so._RUNTIME_KEY, {}),
           key in _r11ul_so._BACKFILL_TASKS, len(entry._on_unload))
    await ha_unload_entry(_r11ul_Integration(), hass, entry)
    post = ("r11ul_direct" in hass.data.get(_r11ul_so._RUNTIME_KEY, {}),
            key in _r11ul_so._BACKFILL_TASKS)
    _r11ul_so._BACKFILL_TASKS.pop(key, None)
    return pre, post, entry.state


_r11ul_pre, _r11ul_post, _r11ul_st = asyncio.run(_r11ul_direct(True))
R.check(
    "R11-HOTFIX-10416 direct: registering puts the entry in the runtime bucket and "
    "queues one on_unload callback (precondition)",
    _r11ul_pre == (True, True, 1), str(_r11ul_pre),
)
R.check(
    "R11-HOTFIX-10416 direct: the unload ends NOT_LOADED",
    _r11ul_st == _r11ul_State.NOT_LOADED, str(_r11ul_st),
)
R.check(
    "R11-HOTFIX-10416 direct: the unload drops the entry from the runtime bucket",
    _r11ul_post[0] is False, str(_r11ul_post),
)
R.check(
    "R11-HOTFIX-10416 direct: the unload drops the entry's backfill task key",
    _r11ul_post[1] is False, str(_r11ul_post),
)
_r11ul_pre, _r11ul_post, _r11ul_st = asyncio.run(_r11ul_direct(False))
R.check(
    "R11-HOTFIX-10416 direct control: with scenario savings off nothing is registered",
    _r11ul_pre == (False, True, 0), str(_r11ul_pre),
)

sys.exit(R.close("SLICE CHECKS"))
