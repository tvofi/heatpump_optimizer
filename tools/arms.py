#!/usr/bin/env python3
"""arms.py <arm> <destination tree> | arms.py --list: apply one ablation to a copy of the tree, in place."""
import py_compile
import subprocess
import sys
from pathlib import Path

PKG = "custom_components/heatpump_optimizer"
ARMS = {}
_root = None
_touched = set()


def arm(name, ids, text):
    def keep(fn):
        ARMS[name] = (ids, text, fn)
        return fn
    return keep


def _read(rel):
    return (_root / PKG / rel).read_text(encoding="utf-8")


def sub(rel, old, new=""):
    """Replace ``old``, which must occur exactly once."""
    src = _read(rel)
    assert src.count(old) == 1, f"{rel}: {src.count(old)} matches of {old!r}"
    (_root / PKG / rel).write_text(src.replace(old, new), encoding="utf-8")
    _touched.add(rel)


def cut(rel, start, end, new=""):
    """Replace the block from ``start`` up to (not including) ``end``; both markers unique."""
    src = _read(rel)
    for mark in (start, end):
        assert src.count(mark) == 1, f"{rel}: {src.count(mark)} matches of {mark!r}"
    a, b = src.index(start), src.index(end)
    assert a < b
    sub(rel, src[a:b], new)


@arm("fall", "F-049,F-053", "an inferred charge lasts while the tank is under top_c; no CHARGE_FALL_K")
def fall():
    cut("dhw_start.py", "#: A tank this far below its highest reading", "def charge_lasts(")
    sub("dhw_start.py", "to the set-point ``top_c`` or a fall of :data:`CHARGE_FALL_K`.\"\"\"", "to the set-point ``top_c``.\"\"\"")
    sub("dhw_start.py", "return max(peak_c, tank_c) if peak_c is not None and peak_c - CHARGE_FALL_K < tank_c < top_c else None",
        "return tank_c if peak_c is not None and tank_c < top_c else None")


@arm("infer", "F-050,F-051,F-052,F-053", "no carried inferred charge: unread charge is tank < below_c")
def infer():
    cut("dhw_start.py", "#: A tank this far below its highest reading", "def without_run(")
    sub("duty_switch.py", "    :func:`_class_charge`, then ``dhw_start.charge_lasts`` on the tank.", "    :func:`_class_charge`, then the tank under its start temperature.")
    sub("duty_switch.py", "                below_c: float | None, top_c: float) -> float | None:", "                below_c: float | None) -> float | None:")
    sub("duty_switch.py", "    rec.charge_peak_c = dhw_start.charge_lasts(rec.charge_peak_c, read, tank, below_c, top_c)\n"
        "    rec.charge = rec.charge_peak_c is not None if read is None else read\n",
        "    rec.charge = (tank is not None and below_c is not None and tank < below_c) if read is None else read\n")
    sub("duty_switch.py", "(:func:`note_charge`; ``None`` outside Control) and the tank's highest reading in it.", "(:func:`note_charge`; ``None`` outside Control).")
    sub("duty_switch.py", "    charge_peak_c: float | None = None\n")
    sub("duty_switch.py", "rec.dhw_run = rec.charge = rec.charge_peak_c = None", "rec.dhw_run = rec.charge = None")
    sub("pump_arbiter.py", "supply_on(inp) is False, below, _dhw_target(inp))", "supply_on(inp) is False, below)")


@arm("klass", "F-067,F-068,F-069,F-070,F-071", "no compressor-class charge inference (_class_charge)")
def klass():
    cut("duty_switch.py", "def _class_charge(", "def drop_run(")
    sub("duty_switch.py", "    read = _class_charge(rec, entities[\"mode\"], off) if read is None else read\n")
    sub("duty_switch.py", "    :func:`_class_charge`, then ``dhw_start.charge_lasts``", "    ``dhw_start.charge_lasts``")
    sub("duty_switch.py", "combi: bool, off: bool,\n", "combi: bool,\n")
    sub("duty_switch.py", "from .inputs import read_dhw_running, reads_back, source_polls", "from .inputs import read_dhw_running, source_polls")
    sub("pump_arbiter.py", "supply_on(inp) is False, below, _dhw_target(inp))", "below, _dhw_target(inp))")


def _no_charge_kept():
    cut("duty_switch.py", "def _charge_kept(", "def solve_fields(")


@arm("kept", "F-081,F-082,F-083,F-084,F-087", "solve charge flag not overridden by the arbiter's reading (_charge_kept)")
def kept():
    _no_charge_kept()
    sub("duty_switch.py", "    if observed is None and rec.charge is not None:\n"
        "        state = replace(state, dhw_charge_under_way=_charge_kept(rec, signals, held_open, newest))\n")
    sub("duty_switch.py", " Under Control the flag is :func:`_charge_kept`'s.\n", "\n")
    sub("duty_switch.py", "    #: Whether the tank or its start temperature went unread on the last pass (:func:`note_charge`).\n"
        "    tank_unread: bool = False\n")
    sub("duty_switch.py", "    rec.tank_unread = tank is None or below_c is None\n")


_LATCH_BODY = ("    if rec.dhw_run is None or rec.dhw_run[0] != step:\n"
               "        was, was_open = rec.dhw_run or (step, False)\n"
               "        was_open = was_open and 0.0 <= utc_elapsed_seconds(step, was) <= PLAN_STEP_MINUTES * 60.0\n"
               "        rec.dhw_run = step, dhw_start.charge_open(was_open, tank_c, below_c, rec.charge is True)\n")


@arm("latch", "F-074,F-075,F-076,F-077,F-078", "run_open judges every pass afresh: no per-step latch, no gap rule")
def latch():
    sub("duty_switch.py", _LATCH_BODY,
        "    rec.dhw_run = step, dhw_start.charge_open(rec.dhw_run is not None and rec.dhw_run[1], tank_c, below_c, rec.charge is True)\n")
    cut("duty_switch.py", "    Judged at each step's first read, latched", "    if not dhw_kw > 0.0:\n        rec.dhw_run = None",
        "    Judged on every pass, on :func:`note_charge`'s reading.\n    \"\"\"\n")
    sub("duty_switch.py", "from .plan_step import PLAN_STEP_MINUTES\n")


@arm("gap", "F-078", "an open run carries across a gap of any length")
def gap():
    sub("duty_switch.py", "        was, was_open = rec.dhw_run or (step, False)\n"
        "        was_open = was_open and 0.0 <= utc_elapsed_seconds(step, was) <= PLAN_STEP_MINUTES * 60.0\n",
        "        was_open = rec.dhw_run is not None and rec.dhw_run[1]\n")
    sub("duty_switch.py", " An\n    open run carries to the next step only: after a gap with no pass the run is judged afresh.", " An\n    open run carries to the next step judged.")
    sub("duty_switch.py", "from .plan_step import PLAN_STEP_MINUTES\n")


@arm("effective", "F-157", "the hot-water-run feature off: _effective returns inp, and its helpers go")
def effective():
    cut("pump_arbiter.py", "def _effective(", "def served_kw(",
        'def _effective(rec: Any, inp: ArbiterInputs) -> ArbiterInputs:\n'
        '    """``inp``, after this pass\'s charge reading is noted on ``rec``."""\n'
        '    duty_switch.note_charge(rec, _reader(inp.hass, inp.config), _entities(inp.config), getattr(inp.params, "combi_tank_active", False),\n'
        '                            supply_on(inp) is False, _dhw_start_below_c(inp), _dhw_target(inp))\n'
        '    return inp\n\n\n')
    cut("pump_arbiter.py", "def served_kw(", "def _share(",
        'def served_kw(coord: Any, split: tuple[float, float]) -> float:\n'
        '    """``split``\'s draw, kW."""\n'
        '    return split[0] + split[1]\n\n\n')
    sub("pump_arbiter.py", "    booked, inp = inp, _effective(rec, boost.held_for(coord), inp, now) if mode == DUTY_CONTROL else inp\n",
        "    inp = _effective(rec, inp) if mode == DUTY_CONTROL else inp\n")
    sub("pump_arbiter.py", "    closed = _observe(held, booked, _step_duty(coord, booked, now), now, faulted, dropped=inp is not booked)\n",
        "    closed = _observe(held, inp, duty, now, faulted)\n")
    sub("pump_arbiter.py", "        inp = _effective(duty_switch.record_for(coord), boost.held_for(coord), inp, now)\n",
        "        inp = _effective(duty_switch.record_for(coord), inp)\n")
    sub("pump_arbiter.py", "             faulted: bool = False, dropped: bool = False) -> dict[str, Any] | None:", "             faulted: bool = False) -> dict[str, Any] | None:")
    sub("pump_arbiter.py", " A lapsed lease is the\n    baseline, but a step of a ``dropped`` run (:func:`_effective`) stays the booked one: it reads ``not-startable``.\"\"\"",
        " A lapsed lease is the\n    baseline.\"\"\"")
    sub("pump_arbiter.py", "planned = None if not dropped and duty in", "planned = None if duty in")
    cut("duty_switch.py", "def run_open(", "def solve_fields(")
    sub("duty_switch.py", "    #: The planned hot-water step judged last, and whether its run is open (:func:`run_open`); memory only.\n"
        "    dhw_run: tuple[datetime, bool] | None = None\n")
    sub("duty_switch.py", "    #: Whether the tank or its start temperature went unread on the last pass (:func:`note_charge`).\n"
        "    tank_unread: bool = False\n")
    sub("duty_switch.py", "    rec.tank_unread = tank is None or below_c is None\n    return tank\n")
    sub("duty_switch.py", "                below_c: float | None, top_c: float) -> float | None:", "                below_c: float | None, top_c: float) -> None:")
    sub("duty_switch.py", "from readings only, never the plan; the tank as read, °C.", "from readings only, never the plan.")
    sub("duty_switch.py", "rec.dhw_run = rec.charge = rec.charge_peak_c = None", "rec.charge = rec.charge_peak_c = None")
    sub("duty_switch.py", "    held_open = rec.dhw_run is not None and rec.dhw_run[1]\n"
        "    if rec.dhw_run is not None and not held_open:\n"
        "        action = {**action, \"dhw_power\": 0.0}  # a run the arbiter does not serve draws nothing\n")
    sub("duty_switch.py", "dhw_charge_under_way=_charge_kept(rec, signals, held_open, newest))", "dhw_charge_under_way=rec.charge)")
    sub("duty_switch.py", "Under Control the flag is :func:`_charge_kept`'s.", "Under Control the flag is :func:`note_charge`'s.")
    sub("duty_switch.py", "from .plan_step import PLAN_STEP_MINUTES\n")
    cut("dhw_start.py", "def charge_open(", "#: A tank this far below its highest reading")
    cut("dhw_start.py", "def without_run(", "def drop_unstartable(")
    sub("pump_arbiter.py", "arbiter_record, boost, dhw_start, draw_range", "arbiter_record, boost, draw_range")
    sub("pump_arbiter.py", "import copy\n")


@arm("meanq", "F-041", "mean_kw takes the last closed mean whatever reading it closed on")
def meanq():
    sub("cycle_draw.py", "    closing_kw, mean = draw_of(coord).closed\n    return mean if closing_kw == reading_kw else reading_kw\n",
        "    mean = draw_of(coord).closed[1]\n    return reading_kw if mean is None else mean\n")
    sub("cycle_draw.py", "a reading no cycle closed on is its own.", "before one, the reading.")


@arm("heard", "F-035,F-036", "the cycle's mean stands whether or not the closing reading was heard")
def heard():
    sub("cycle_draw.py", "        heard = kw is not None and kw == self._kw\n")
    sub("cycle_draw.py", "self._mean_kw if heard and self._metered_s > 0.0 else kw", "self._mean_kw if self._metered_s > 0.0 else kw")
    sub("cycle_draw.py", "A cycle\nwhose closing read fails has no mean. The closing reading stands for the cycle\n"
        "where nothing was metered before it, and where it is not the reading in force:\n"
        "a change went unheard, so when the draw moved is not known.",
        "The closing\nreading stands for the cycle where nothing was metered before it.")


@arm("cycledraw", "F-024..F-046", "no cycle mean: mean_kw returns the reading; CycleDraw and its wiring go")
def cycledraw():
    (_root / PKG / "cycle_draw.py").write_text(
        '"""The pump\'s draw over one coordinator cycle: the closing reading stands for it."""\n'
        'from __future__ import annotations\n\nfrom typing import Any\n\n\n'
        'def mean_kw(coord: Any, reading_kw: float | None) -> float | None:\n'
        '    """The draw of the cycle that closed on ``reading_kw``: that reading."""\n'
        '    return reading_kw\n', encoding="utf-8")
    _touched.add("cycle_draw.py")
    sub("coordinator.py", "        cycle_draw.attach(self, hass, config)\n")
    sub("coordinator.py", "        cycle_draw.detach(self)\n")
    sub("coordinator.py", "        cycle_draw.draw_of(self).close(dt_util.now(), self._measured_power)\n")


@arm("unwatched", "F-144,F-145", "no end of holds for a person's off made while unwatched (_disarm_unwatched)")
def unwatched():
    cut("off_restore.py", "async def _disarm_unwatched(", "async def _restore_key(")
    sub("off_restore.py", "    await _disarm_unwatched(hass, entry, config)\n    for key in (", "    for key in (")
    sub("off_restore.py", "    if reason == \"remove\":  # no listener since the unload, or in this process at all\n"
        "        await _disarm_unwatched(hass, entry, config)\n")


@arm("stoptwice", "F-151,F-152,F-123", "no shared stop deadline: each let-go waits its own STOP_WAIT_S")
def stoptwice():
    sub("off_restore.py", "    #: The loop time by which :func:`async_let_go`'s tries have ended, set by the first.\n"
        "    let_go_by: float | None = None\n")
    sub("off_restore.py", "held.closing, held.let_go_by = False, None", "held.closing = False")
    sub("off_restore.py", "    now = asyncio.get_running_loop().time()\n"
        "    if held.let_go_by is None:\n"
        "        held.let_go_by = now + STOP_WAIT_S\n"
        "    elif now >= held.let_go_by:\n"
        "        return  # the first try used the whole wait, and said so\n")
    sub("off_restore.py", "asyncio.timeout_at(held.let_go_by):", "asyncio.timeout(STOP_WAIT_S):")
    sub("off_restore.py", "The tries of one stop share :data:`STOP_WAIT_S`; a\n    restore that has not landed by then",
        "Each try waits :data:`STOP_WAIT_S`; a\n    restore that has not landed by then")


@arm("person", "F-139,F-132,F-133", "a change to off never ends a watched hold; only coming on does")
def person():
    sub("off_restore.py", "        if now:  # from off only: just after the off write a slow device still reads on\n"
        "            over = before is False\n"
        "        else:  # a call the switch had already answered while on is not the one that turned it off\n"
        "            over = before is True and _named(new) and new.context != getattr(old, \"context\", None)\n"
        "        if over:\n",
        "        if now and before is False:  # from off only: just after the off write a slow device still reads on\n")
    sub("off_restore.py", "\"\"\"End ``key``'s hold when its switch comes on, whoever turned it on, or is turned off by a person.\n",
        "\"\"\"End ``key``'s hold when its switch comes on, whoever turned it on.\n")
    cut("off_restore.py", "    Both are read from the change itself", "    was = switch_reads(hass, entity_id)\n",
        "    ``was`` is the last reading that said on or off, so a dropout between two readings\n    hides no change.\n    \"\"\"\n")


@arm("stopback", "F-148", "no switch-back on stop: let_go returns after closing")
def stopback():
    sub("off_restore.py", "    if reason == \"remove\":  # no listener since the unload, or in this process at all\n"
        "        await _disarm_unwatched(hass, entry, config)\n",
        "    if reason == \"stop\":\n        return\n"
        "    await _disarm_unwatched(hass, entry, config)  # no listener since the unload, or in this process at all\n")


@arm("pairs", "D1-398,D1-410", "no collinear_pairs output")
def pairs():
    sub("zone_learning.py", "#: Two groups whose calling moves together this closely are named in the report.\n_PAIR_R = 0.7\n\n\n")
    sub("zone_learning.py", "    r, names = room_history.correlations(calls), list(calls)\n"
        "    close = [(-float(r[i, j]), names[i], names[j]) for i, j in zip(*np.triu_indices(len(names), 1)) if r[i, j] >= _PAIR_R]\n",
        "    r = room_history.correlations(calls)\n")
    sub("zone_learning.py", "for g in groups},\n            \"collinear_pairs\": [{\"a\": a, \"b\": b, \"r\": round(-minus, 3)} for minus, a, b in sorted(close)[:32]]}",
        "for g in groups}}")


@arm("inorder", "D1-321", "builtin sum() for _in_order")
def inorder():
    cut("zone_groups.py", "def _in_order(", "def zone_anchor_pair(")
    src = _read("zone_groups.py")
    for old in ("total - _in_order(loss", "first + _in_order((1.0", "lin = _in_order(b", "const = _in_order(-(", "first_then + _in_order(loss"):
        sub("zone_groups.py", old, old.replace("_in_order", "sum"))
    sub("zone_groups.py", "from functools import lru_cache, reduce\n", "from functools import lru_cache\n")
    sub("zone_groups.py", "from operator import add\n")
    sub("zone_groups.py", "Collection, Iterable, Mapping", "Collection, Mapping")


@arm("nanmean", "D1-397", "_mean_of is np.nanmean with RuntimeWarning ignored")
def nanmean():
    sub("zone_learning.py", "    there = ~np.isnan(columns)\n    n = there.sum(axis=0)\n"
        "    mean: np.ndarray = np.divide(np.where(there, columns, 0.0).sum(axis=0), n, out=np.full(n.shape, np.nan), where=n > 0)\n"
        "    return mean\n",
        "    with warnings.catch_warnings():\n        warnings.simplefilter(\"ignore\", RuntimeWarning)\n"
        "        mean: np.ndarray = np.nanmean(columns, axis=0)\n    return mean\n")
    sub("zone_learning.py", "import copy\n", "import copy\nimport warnings\n")


@arm("weights", "D1-371,D1-372,D1-373,D1-374", "replay heat split as configured: replay_params goes")
def weights():
    cut("zone_learning.py", "def replay_params(", "def replay_model(")
    cut("zone_learning.py", "def replay_model(", "def carried(",
        'def replay_model(owner: Any, live: ThermalModel, interval: Any) -> ThermalModel:\n'
        '    """``live``\'s copy for a replay of ``owner``\'s ``interval``."""\n'
        '    return copy.deepcopy(live)\n\n\n')
    sub("zone_learning.py", "from datetime import UTC, datetime, timedelta", "from datetime import datetime")
    sub("zone_learning.py", "from . import mixing_valve, room_history", "from . import room_history")
    sub("zone_learning.py", "A replay on fixed heat shares books the heat of a closed group to an open one.\n"
        "So with zone groups each group's share is weighed by the part of the interval\n"
        "its rooms called (``replay_params``), in every replay. Where any group's calling\n"
        "is unknown the shares stay as configured, and only the level learns.\n",
        "Every replay splits the heat as configured.\n")


@arm("planned", "D1-049,D1-056", "_space_interval has no commanded-draw fallback")
def planned():
    sub("coordinator.py", "_space_interval(coord, opening, opened_at, planned=True)", "_space_interval(coord, opening, opened_at)")
    sub("coordinator.py", "opened_at: datetime | None, planned: bool = False) -> FabricInterval | None:", "opened_at: datetime | None) -> FabricInterval | None:")
    sub("coordinator.py", "mean metered draw, or, ``planned``, on the commanded one where no reading is usable.", "mean metered draw.")
    sub("coordinator.py", "``None`` without either, and past", "``None`` without it, and past")
    sub("coordinator.py", "    kw = split.space * split.served if kw is None and planned else kw\n")


@arm("heldback", "D1-391..D1-396", "held_back holds only for no_sensor and unread itself")
def heldback():
    cut("zone_learning.py", "    groups = params.zone_groups\n    unknown = next(", "def _mean_of(",
        '    return {g.group_id: f"{\'unread\' if g.sensor_entity else \'no_sensor\'}:{g.group_id}"\n'
        '            for i, g in enumerate(params.zone_groups[1:], 1) if not (g.sensor_entity and read[i])}\n\n\n')
    cut("zone_learning.py", "    ``calls`` and ``read`` are ``GroupWatch.over``'s", "    return {g.group_id: f\"{'unread'",
        "    ``read`` is ``GroupWatch.over``'s.\n    \"\"\"\n")


@arm("silentown", "D1-003", "keep_own has no silent exception")
def silentown():
    sub("arbiter_record.py", "            reading = False if reading is None and slot == \"silent\" else reading\n")
    sub("arbiter_record.py", "An unread silent switch is kept as not silent, an unread register not at all.", "An unread one is not kept.")


@arm("silentshim", "D1-011", "no upgrade branch for a silent write by an earlier release")
def silentshim():
    sub("arbiter_record.py", "    if \"silent\" in held.written:  # an earlier release wrote it and kept no own value: returned not silent\n"
        "        held.night_before.setdefault(\"silent\", False)\n")


@arm("circshim", "D1-165", "no unread_value for entries an earlier release armed with no baseline")
def circshim():
    sub("off_restore.py", "restorer.write_unread\n                    or restorer.unread_value is not None):", "restorer.write_unread):")
    sub("off_restore.py", "    unread_value: float | None = None\n")
    sub("off_restore.py", "captured as the baseline. ``unread_value``, when given, is what an entry\n"
        "    an earlier release armed with no baseline restores; that entry is kept\n"
        "    too, never replaced by a reading. None restores nothing there.", "captured as the baseline.")
    sub("off_restore.py", "(restorer.neutral, baseline, restorer.unread_value) if v", "(restorer.neutral, baseline) if v")
    sub("circulation.py", "restored=_pump_restored, unread_value=1.0,\n", "restored=_pump_restored,\n")


@arm("bothprice", "D1-036", "a price page shows only its own source's field")
def bothprice():
    sub("config_flow.py", "        if self._reconfigured.get(other):\n            fields[vol.Optional(other)] = _prefill_row(other).widget\n")
    sub("config_flow.py", "\n\n        On Reconfigure an entry still holding the ``other`` source's value\n"
        "        shows it too: left alone it is kept, cleared it is removed. A refused\n        page", "\n\n        A refused\n        page")


@arm("woodyes", "D1-246", "a wood-tank yes writes the default volume only when newly said")
def woodyes():
    sub("quick_setup.py", "    recorded = current.get(CONF_WOOD_TANK_VOLUME) is not None or any(answers.get(key) for key in WOOD_PROBES)\n"
        "    if tank and not (said and recorded):\n", "    if tank and not said:\n")
    sub("quick_setup.py", "; a \"yes\" left with no probe and no volume records the volume.", ".")


@arm("answered", "D1-249", "a probe missing from any post is cleared (no answered guard)")
def answered():
    sub("quick_setup.py", "    answered = any(field in submitted for field in FIELD_QUESTIONS)\n")
    sub("quick_setup.py", "if answered and not submitted.get(key)}", "if not submitted.get(key)}")
    sub("quick_setup.py", "A field a\n    bare post leaves out is unchanged, but a probe missing from a post that\n"
        "    answers a question is one the user cleared.", "A probe\n    missing from a post is one the user cleared.")


@arm("dhwunasked", "D1-252", "reanswer always writes the derived hot-water switch")
def dhwunasked():
    sub("quick_setup.py", "    if CONF_DHW_ENABLED not in changed:\n        del derived[CONF_DHW_ENABLED]\n")


@arm("moldmoved", "D1-317,D1-319", "mold cap is the asked target for both callers; moved_from_c goes")
def moldmoved():
    sub("whatif.py", "    moved_from_c: float | None\n")
    sub("whatif.py", "        \"\"\"Where the ask caps its mold floor, °C: at the configured target like the live plan, at the\n"
        "        target it asks for, or as far from the configured one as a degree tile moved its solve's.\"\"\"\n",
        "        \"\"\"Where the ask caps its mold floor, °C: at the configured target like the live plan, or at the\n"
        "        target it asks for.\"\"\"\n")
    sub("whatif.py", "return float(asked) if self.moved_from_c is None else self.configured_c + float(asked) - self.moved_from_c", "return float(asked)")
    sub("whatif.py", "    mold: tuple[float | None, float | None, float | None],\n", "    mold: tuple[float | None, float | None],\n")
    sub("whatif.py", "``mold``: humidity, room, ``moved_from_c``.", "``mold``: humidity, room.")
    sub("whatif.py", "space_blocked, dhw_blocked, config.target_temperature, mold[2],", "space_blocked, dhw_blocked, config.target_temperature,")
    sub("coordinator.py", "snap = _capture_whatif(self, horizon, base)", "snap = _capture_whatif(self, horizon)")
    sub("coordinator.py", "horizon: Any, base: solve_record.SolveRecord | None = None) -> whatif.WhatIfSnapshot:", "horizon: Any) -> whatif.WhatIfSnapshot:")
    sub("coordinator.py", "ctx._current_state.room_temperature, None if base is None else base.config.target_temp),", "ctx._current_state.room_temperature),")


@arm("instep", "D1-228,D1-229", "in_step and recut_late share one predicate (behaviour unchanged)")
def instep():
    sub("pump_arbiter.py", "def recut_late(held: ArbiterState,",
        'def _cut_late(held: ArbiterState, inputs: Callable[[], ArbiterInputs], now: datetime) -> bool:\n'
        '    """Whether a newer step than the action\'s runs and may be cut."""\n'
        '    return held.step_cut is not None and held.step_cut != plan_step_start(now) and step_gate(inputs(), now)\n\n\n'
        'def recut_late(held: ArbiterState,')
    sub("pump_arbiter.py", "    if held.step_cut is not None and held.step_cut != plan_step_start(now) and step_gate(inputs(), now):\n        recut()\n",
        "    if _cut_late(held, inputs, now):\n        recut()\n")
    sub("pump_arbiter.py", "    return not inp.entry_released and (\n"
        "        held.step_cut is None or held.step_cut == plan_step_start(now) or not step_gate(inp, now))\n",
        "    return not inp.entry_released and not _cut_late(held, lambda: inp, now)\n")


@arm("fuseretry", "F-092,F-113", "a failed fuse check is stamped now, as a success is")
def fuseretry():
    sub("fuse_advisor.py", "RETRY = timedelta(days=6)\n")
    sub("fuse_advisor.py", "from datetime import datetime, timedelta", "from datetime import datetime")
    sub("fuse_advisor.py", "        if \"error\" in answer or", "        self.at = ask.now\n        if \"error\" in answer or")
    sub("fuse_advisor.py", "            # A failed what-if retries tomorrow and keeps the last verdict (#1753).\n            self.at = ask.now - RETRY\n",
        "            # A failed what-if keeps the last verdict (#1753).\n")
    sub("fuse_advisor.py", "            return\n        self.at = ask.now\n", "            return\n")


@arm("card_root", "FC-047", "attachScenarioToggle without its !root guard")
def card_root():
    sub("www/heatpump-optimizer-card.js", "function attachScenarioToggle(host, root) {\n  if (!root) return;\n",
        "function attachScenarioToggle(host, root) {\n")


@arm("planted", "none", "control: one needless branch in dhw_start.charge_open")
def planted():
    old = "    return was_open or under_way or tank_c is None or start_below_c is None or tank_c < start_below_c\n"
    sub("dhw_start.py", old, "    if tank_c is not None and tank_c == 41.37:\n"
        "        return was_open or under_way or start_below_c is None or tank_c < start_below_c\n" + old)


def main(argv):
    global _root
    if argv == ["--list"]:
        for name, (ids, text, _fn) in ARMS.items():
            print(f"{name}\t{ids}\t{text}")
        return 0
    if len(argv) != 2 or argv[0] not in ARMS:
        print(__doc__, file=sys.stderr)
        return 2
    _root = Path(argv[1]).resolve()
    ARMS[argv[0]][2]()
    for rel in sorted(_touched):
        path = _root / PKG / rel
        if rel.endswith(".py"):
            py_compile.compile(str(path), doraise=True)
        else:
            subprocess.run(["node", "--check", str(path)], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
