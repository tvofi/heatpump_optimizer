#!/usr/bin/env python3
"""Replay every registered install on this tree and on a previous release.

``dev/audit/config/bundles.json`` holds two lists. ``bundles`` are the installs
that sent a diagnostics bundle; the bundle stays out of the tree, so one is
replayed only when given (``--bundle LABEL=PATH``). ``described`` are setups
known from their description: configuration only, an opaque label, and ``true``
where an entity is mapped. Each becomes a synthetic house whose entity ids and
states this file makes up, and its configuration passes the options flow's own
validators before the real coordinator sees it (``tests/replay.py``'s
``run_fixture``, the one replay path).

Every house is replayed on a plain day and on each special day (``DAYS``), at
each re-planning interval (``INTERVALS``), on both trees, on this machine. The
figures are those of the newest plan: the sensors stay as made up, no plant
follows the plan. The baseline is the release's own
``custom_components`` under today's ``tests/`` and ``tools/``.

A row is refused, and printed NOT RUN with the reason, when its settings did
not reach the solve: a stored key the replay never read, or a key the solved
configuration holds with another value. One proof does it for a made-up house
and a recorded bundle; a bundle's entry may also hold keys the program names
and this configuration leaves unread (a slot of a feature that is off), and its
row lists them. A bundle refused this way makes the run exit 1. Two houses whose figures are identical
on the same day are printed SUSPECT.

    python3 tools/replay/install_replay.py                      # against the newest release
    python3 tools/replay/install_replay.py --baseline v11.2.0
    python3 tools/replay/install_replay.py --null               # this tree against itself
    python3 tools/replay/install_replay.py --self-test
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REGISTER = ROOT / "dev" / "audit" / "config" / "bundles.json"
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

MARK = "<<<replay-json>>>"
TZ_NAME = "Europe/Stockholm"
START = datetime(2026, 1, 15, 11, 0, tzinfo=ZoneInfo(TZ_NAME))
#: The product's own re-planning intervals, minutes: its default and the form's longest.
INTERVALS = (30, 120)
STEP_MIN = INTERVALS[0]
CYCLES = 3
SETTINGS = "settings not read: "
FIGURES = ("price", "dhw_missed_kh", "rooms_under_kh", "rooms_over_kh", "starts")

#: The special days, each the settings it adds to a house. ``away`` is the
#: owner's command (a recorded control), not a stored key.
DAYS: dict[str, dict] = {
    "plain": {},
    "away": {},
    "quiet_hours": {"quiet_silent_windows": "00:00-23:59"},
    "pump_held_off": {"quiet_off_windows": "12:00-15:00"},
    "grid_fee": {"grid_fee_mode": "rules", "grid_fee_rules": "06:00-22:00 = 0.6"},
    "power_tariff": {"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 80.0},
    "own_solar": {"pv_enabled": True, "pv_peak_kw": 9.0, "pv_forecast_entities": True},
}

#: What every synthetic house maps before its own description is laid over it.
BASE_CONFIG = {
    "price_source": "entity",
    "price_entity": True,
    "weather_entity": True,
    "indoor_temp_entity": True,
    "outdoor_temp_entity": True,
    "dhw_temp_entity": True,
    "heat_pump_power_entity": True,
}

#: The synthetic entity behind a mapped slot: (domain, state, attributes).
_TEMP = {"unit_of_measurement": "°C", "device_class": "temperature", "state_class": "measurement"}
_FLAG = ("binary_sensor", "off", {})
ENTITIES: dict[str, tuple[str, str, dict]] = {
    "price_entity": ("sensor", "1.0", {}),
    "weather_entity": ("weather", "sunny", {}),
    "indoor_temp_entity": ("sensor", "21.0", _TEMP),
    "outdoor_temp_entity": ("sensor", "-6.0", _TEMP),
    "dhw_temp_entity": ("sensor", "53.0", _TEMP),
    "buffer_tank_temp_entity": ("sensor", "34.0", _TEMP),
    "wood_tank_top_entity": ("sensor", "42.0", _TEMP),
    "wood_tank_bottom_entity": ("sensor", "30.0", _TEMP),
    "room_source_a_surface_entity": ("sensor", "28.0", _TEMP),
    "room_temperature_entities": ("sensor", "21.0", _TEMP),
    "heat_pump_power_entity": ("sensor", "1.6", {"unit_of_measurement": "kW", "device_class": "power",
                                                 "state_class": "measurement"}),
    "heat_pump_mode_entity": ("select", "Heating + hot water",
                              {"options": ["Heating + hot water", "Heating", "Hot water"]}),
    "heat_pump_switch_entity": ("switch", "on", {}),
    "heat_pump_duty_entity": ("sensor", "heating", {}),
    "space_setpoint_entity": ("number", "33.0", {"min": 20.0, "max": 55.0, "step": 0.5,
                                                 "unit_of_measurement": "°C"}),
    "heat_pump_backup_heater_entity": _FLAG,
    "heat_pump_dhw_booster_entity": _FLAG,
    "pv_forecast_entities": ("sensor", "48.0", {"unit_of_measurement": "kWh", "device_class": "energy"}),
}
LIST_KEYS = ("room_temperature_entities", "pv_forecast_entities")


def load_register(path: Path = REGISTER) -> dict:
    return json.loads(path.read_text())


def materialize(description: dict) -> tuple[dict, list[str]]:
    """The stored configuration of a description, and the entity ids it mapped."""
    from profiles import house

    cfg: dict = house(two_zone=False, dhw=True)
    ids: list[str] = []
    for key, value in {**BASE_CONFIG, **description}.items():
        if value is True and key in ENTITIES:
            entity_id = f"{ENTITIES[key][0]}.synthetic_{key.removesuffix('_entity').removesuffix('_entities')}"
            ids.append(entity_id)
            value = [entity_id] if key in LIST_KEYS else entity_id
        cfg[key] = value
    return cfg, ids


def _prices(day: datetime) -> list[dict]:
    rows = []
    for h in range(24):
        value = round(0.4 + 0.9 * math.exp(-((h - 8) ** 2) / 4.0)
                      + 1.1 * math.exp(-((h - 18) ** 2) / 5.0) + 0.15 * math.exp(-((h - 13) ** 2) / 3.0), 4)
        start = day + timedelta(hours=h)
        rows.append({"start": start.isoformat(), "end": (start + timedelta(hours=1)).isoformat(),
                     "value": value})
    return rows


def settings(description: dict, day: str, interval: int = STEP_MIN) -> dict:
    """A house's description with the day's settings and the re-planning interval."""
    return {"optimization_interval": interval, **description, **DAYS[day]}


def _sunshine(day: datetime) -> list[dict]:
    """A forecast sensor's rows: 4 kW from 09:00 to 15:00."""
    return [{"start": (day + timedelta(hours=h)).isoformat(), "end": (day + timedelta(hours=h + 1)).isoformat(),
             "value": 4.0} for h in range(9, 15)]


def synthesize(description: dict, day: str, interval: int = STEP_MIN) -> dict:
    """The fixture of one house on one day, from a settled state: room at its
    target, the tanks warm, so no figure is the start's own recovery."""
    cfg, ids = materialize(settings(description, day, interval))
    at = START - timedelta(hours=1)
    stamp = at.isoformat()
    midnight = START.replace(hour=0)
    states: dict[str, list] = {}
    for entity_id in ids:
        key = next(k for k, v in cfg.items() if v == entity_id or v == [entity_id])
        _domain, state, attrs = ENTITIES[key]
        if key == "price_entity":
            attrs = {"unit_of_measurement": "SEK/kWh", "currency": "SEK",
                     "raw_today": _prices(midnight), "raw_tomorrow": _prices(midnight + timedelta(days=1))}
        if key == "weather_entity":
            attrs = {"temperature": -6.0, "wind_speed": 11.0, "temperature_unit": "°C",
                     "wind_speed_unit": "km/h"}
        if key == "pv_forecast_entities":
            attrs = {**attrs, "forecast_unit": "kW", "forecast_kind": "period",
                     "forecast": _sunshine(midnight) + _sunshine(midnight + timedelta(days=1))}
        states[entity_id] = [[stamp, state, attrs, (START + timedelta(days=1)).isoformat()]]
    doc = {
        "time_zone": TZ_NAME,
        "entry": {"data": cfg, "options": {}},
        "window": {"start": START.isoformat(),
                   "end": (START + timedelta(minutes=interval * CYCLES)).isoformat()},
        "inputs": ids,
        "states": states,
        "price_series_entity": cfg.get("price_entity"),
        "measure": True,
    }
    if day == "away":
        doc["controls"] = {"away": [[START.isoformat(), True, (START + timedelta(days=3)).isoformat()]]}
    return doc


def validator_errors(cfg: dict) -> dict:
    """What the options flow's own validators say of a stored configuration."""
    from generality_matrix import run_config_validators

    return asyncio.run(run_config_validators(cfg))


# --- the measurement, run inside tests/replay.py:run_fixture ------------------


def _parse_clock(text: str) -> int:
    hour, minute = text.strip().split(":")
    return int(hour) * 60 + int(minute)


def _in_windows(minute: int, spec: str) -> bool:
    for part in str(spec or "").split(","):
        if "-" not in part:
            continue
        lo, hi = (_parse_clock(x) for x in part.strip().split(" ")[-1].split("-"))
        if (lo <= minute < hi) if lo <= hi else (minute >= lo or minute < hi):
            return True
    return False


def plan_figures(data: dict, dhw_windows: str) -> dict | None:
    """One cycle's plan as the five figures, over its whole horizon; None without a plan."""
    from homeassistant.util import dt as dt_util

    horizon = data.get("horizon")
    if not horizon or horizon["schedule_steps"] < 2:
        return None
    times, count = horizon["t"], horizon["schedule_steps"]
    stamps = [datetime.fromisoformat(str(t)) for t in times[:count]]
    step_h = (stamps[1] - stamps[0]).total_seconds() / 3600.0
    low, high = data.get("min_temperature"), data.get("max_temperature")
    dhw_low = data.get("dhw_min_temperature")
    price = starts = 0.0
    under = over = missed = 0.0
    running = False
    for i, stamp in enumerate(stamps):
        power = float(horizon["space_power"][i] or 0.0) + float(horizon["dhw_power"][i] or 0.0)
        price += float(horizon["price"][i] or 0.0) * power * step_h
        on = power > 0.05
        starts += on and not running
        running = on
        rooms = [horizon[k][i] for k in ("room", "upper", "lower") if horizon.get(k) and horizon[k][i] is not None]
        if rooms and low is not None:
            under += max(0.0, float(low) - min(rooms)) * step_h
        if rooms and high is not None:
            over += max(0.0, max(rooms) - float(high)) * step_h
        tank = (horizon.get("dhw_temp") or [None] * count)[i]
        local = dt_util.as_local(stamp)
        if tank is not None and dhw_low is not None and _in_windows(local.hour * 60 + local.minute, dhw_windows):
            missed += max(0.0, float(dhw_low) - float(tank)) * step_h
    return {"price": round(price, 3), "dhw_missed_kh": round(missed, 3), "rooms_under_kh": round(under, 3),
            "rooms_over_kh": round(over, 3), "starts": int(starts), "steps": count}


class Probe:
    """Which keys the replay read, and what the coordinator's configuration held."""

    def __init__(self, cm) -> None:
        self.read: set[str] = set()
        self.solved: list = []
        entry_config = cm.EntryConfig
        probe = self
        real_getattribute = entry_config.__getattribute__
        real_getitem = entry_config.__getitem__
        real_from = entry_config.from_mapping.__func__
        fields = set(entry_config.__dataclass_fields__) - {"raw"}

        def getattribute(obj, name):
            if name in fields:
                probe.read.add(name)
            return real_getattribute(obj, name)

        real_iter = entry_config.__iter__
        copying: list = []  # the keys a running ``dict(config)`` has yet to fetch

        def iterate(obj):
            copying[:] = list(real_iter(obj))
            return iter(list(copying))

        def getitem(obj, key):
            if copying and copying[0] == key:
                copying.pop(0)  # a whole-mapping copy reads nothing in particular
            else:
                probe.read.add(key)
            return real_getitem(obj, key)

        def from_mapping(cls, data):
            made = real_from(cls, data)
            probe.solved.append(made)
            return made

        entry_config.__getattribute__ = getattribute
        entry_config.__getitem__ = getitem
        entry_config.__iter__ = iterate
        entry_config.from_mapping = classmethod(from_mapping)


def _same(stored: object, solved: object) -> bool:
    if solved is None and stored in ("", []):
        return True  # an emptied slot
    if isinstance(stored, (list, tuple)):
        return isinstance(solved, (list, tuple)) and list(stored) == list(solved)
    if isinstance(stored, (int, float)) and not isinstance(stored, bool):
        return isinstance(solved, (int, float)) and math.isclose(float(stored), float(solved))
    return stored == solved


# --- one row, in its own interpreter, in one tree -----------------------------


def run_one(fixture: Path, stores: Path | None) -> dict:
    """``run_fixture`` on one fixture, in this interpreter's tree."""
    import replay as replay_mod

    if stores:
        import debug_replay

        debug_replay.enable_store_loads()
        debug_replay.seed_stores(json.loads(stores.read_text()))
    return replay_mod.run_fixture(fixture, None, None)


def run_row(tree: Path, doc: dict, work: Path, stores: dict | None = None) -> dict:
    """One fixture replayed in ``tree``; ``{"not_run": reason}`` when it did not."""
    import replay as replay_mod

    work.mkdir(parents=True, exist_ok=True)
    path = work / "fixture.json"
    path.write_text(json.dumps(doc))
    cmd = [sys.executable, str(tree / "tools" / "replay" / "install_replay.py"), "--one", str(path)]
    if stores:
        held = work / "stores.json"
        held.write_text(json.dumps(stores))
        cmd += ["--stores", str(held)]
    env = replay_mod.child_env(doc.get("time_zone") or "UTC")
    env["PYTHONPATH"] = str(tree / "tests" / "hastub")
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=tree)
    line = next((ln for ln in proc.stdout.splitlines() if ln.startswith(MARK)), None)
    if line is None:
        last = (proc.stderr.strip().splitlines() or [f"rc={proc.returncode}"])[-1]
        return {"not_run": f"the replay raised: {last[:200]}"}
    out = json.loads(line[len(MARK):])
    if out["counts"].get("cycle"):
        return {"not_run": f"a cycle raised: {out['results']['cycle'][0][:200]}"}
    if not out.get("plan"):
        return {"not_run": "no cycle published a plan"}
    return out


def described_row(tree: Path, label: str, description: dict, day: str, work: Path,
                  interval: int = STEP_MIN) -> dict:
    cfg, _ids = materialize(settings(description, day, interval))
    refused = validator_errors(cfg)
    if refused:
        return {"not_run": f"the options flow refuses the configuration: {refused}"}
    out = run_row(tree, synthesize(description, day, interval), work / label / day / str(interval) / tree.name)
    if "not_run" in out:
        return out
    return proven(out, cfg, sorted(settings(description, day, interval)))


def declared_keys() -> frozenset[str]:
    """Every stored key this tree's program names. ``name`` is Home Assistant's own."""
    from heatpump_optimizer import const, entry_config

    return frozenset({v for k, v in vars(const).items() if k.startswith("CONF_") and isinstance(v, str)}
                     | (set(entry_config.EntryConfig.__dataclass_fields__) - {"raw"}) | {"name"})


def proven(out: dict, cfg: dict, keys: list[str], may_be_unread: frozenset[str] = frozenset()) -> dict:
    """The row, or its refusal when a stored key did not reach the solve."""
    if not keys:
        return {"not_run": SETTINGS + "the entry holds none"}
    problems = settings_proof_from(out, cfg, keys, may_be_unread)
    if problems:
        return {"not_run": SETTINGS + "; ".join(problems)}
    return {**out, "unread": sorted(set(keys) - set(out["read"]))}


def bundle_row(tree: Path, doc: dict, work: Path, stores: dict | None) -> dict:
    """A recorded bundle's replay half, under the same proof as a made-up house."""
    out = run_row(tree, doc, work, stores)
    if "not_run" in out:
        return out
    cfg = {**(doc["entry"].get("data") or {}), **(doc["entry"].get("options") or {})}
    return proven(out, cfg, sorted(cfg), declared_keys())


def settings_proof_from(out: dict, cfg: dict, keys: list[str],
                        may_be_unread: frozenset[str] = frozenset()) -> list[str]:
    """Why the named stored keys did not reach the solve, from a child's report of what
    it read and what it held; empty when they all did."""
    problems = []
    for key in keys:
        if key not in out["read"]:
            if key not in may_be_unread:
                problems.append(f"{key} was never read")
        elif not _same(cfg.get(key), out["held"].get(key)):
            problems.append(f"{key} is stored {cfg.get(key)!r} but solved {out['held'].get(key)!r}")
    return problems


def export_tree(ref: str | None, dest: Path) -> Path:
    """``ref``'s package under today's tests and tools; ``None`` copies this tree's."""
    dest.mkdir(parents=True)
    for name in ("tests", "tools", "dev/audit/config"):
        shutil.copytree(ROOT / name, dest / name, ignore=shutil.ignore_patterns("__pycache__", "node_modules"))
    if ref is None:
        shutil.copytree(ROOT / "custom_components", dest / "custom_components",
                        ignore=shutil.ignore_patterns("__pycache__"))
    else:
        archive = subprocess.run(["git", "archive", ref, "custom_components"], cwd=ROOT,
                                 capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(dest)], input=archive, check=True)
    shutil.copy(ROOT / "hacs.json", dest / "hacs.json")
    return dest


def newest_release() -> str:
    tags = subprocess.run(["git", "tag", "--sort=-v:refname", "--list", "v*"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.split()
    if not tags:
        raise SystemExit("no release tag here: fetch tags, or pass --baseline")
    return tags[0]


def suspects(rows: dict[tuple[str, str], dict]) -> list[str]:
    """Houses whose figures are identical on one day."""
    seen: dict[tuple, list[str]] = {}
    for (label, day), out in rows.items():
        if "not_run" not in out:
            seen.setdefault((day, *(out["plan"][f] for f in FIGURES)), []).append(label)
    return [f"SUSPECT {key[0]}: identical figures for {', '.join(labels)}"
            for key, labels in sorted(seen.items()) if len(labels) > 1]


def no_effect(rows: dict[tuple[str, str], dict]) -> list[str]:
    """Special days that moved none of a house's figures: the setting was read,
    and this day still shows nothing about it."""
    still: dict[str, list[str]] = {}
    for (label, key), out in rows.items():
        day, _, every = key.partition("@")
        plain = rows.get((label, f"plain@{every}"))
        if day != "plain" and plain and "not_run" not in out and "not_run" not in plain:
            if all(out["plan"][f] == plain["plan"][f] for f in FIGURES):
                still.setdefault(key, []).append(label)
    return [f"NO EFFECT {key}: same figures as the plain day for {', '.join(labels)}"
            for key, labels in sorted(still.items())]


def row_text(label: str, day: str, current: dict, previous: dict) -> str:
    if "not_run" in current:
        return f"{label:12} {day:18} NOT RUN: {current['not_run']}"
    if "not_run" in previous:
        figures = " ".join(f"{f}={current['plan'][f]}" for f in FIGURES)
        return f"{label:12} {day:18} {figures} | baseline NOT RUN: {previous['not_run']}"
    cells = []
    for f in FIGURES:
        now, before = current["plan"][f], previous["plan"][f]
        cells.append(f"{f}={now}" if now == before else f"{f}={before}->{now}")
    moved = any(current["plan"][f] != previous["plan"][f] for f in FIGURES)
    return f"{label:12} {day:18} {' '.join(cells)} | {'MOVED' if moved else 'same'}"


def unread_note(out: dict) -> str:
    """The keys a bundle's row holds that its configuration left unread."""
    return f" | unread: {', '.join(out['unread'])}" if out.get("unread") else ""


def replay_all(register: dict, current: Path, baseline: Path, days: list[str], work: Path,
               jobs: int, bundles: dict[str, Path], installs: list[str] | None = None,
               intervals: tuple[int, ...] = INTERVALS) -> int:
    described = {d["install"]: d["config"] for d in register.get("described", [])}
    wanted = [(label, day, every) for label in described for day in days for every in intervals
              if not installs or label in installs]

    def both(item):
        label, day, every = item
        return item, tuple(described_row(tree, label, described[label], day, work, every)
                           for tree in (current, baseline))

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        done = list(pool.map(both, wanted))
    now = {(label, f"{day}@{every}"): pair[0] for (label, day, every), pair in done}
    for (label, day, every), (new, old) in done:
        print(row_text(label, f"{day}@{every}", new, old), flush=True)
    refused = 0
    for entry in register.get("bundles", []):
        label = entry["install"]
        if installs and label not in installs:
            continue
        if label not in bundles:
            print(f"{label:12} {'recorded':18} NOT RUN: its bundle is not in the tree; "
                  f"pass --bundle {label}=PATH")
            continue
        import debug_ingest

        bundle = debug_ingest.load_bundle(bundles[label])
        if not bundle.get("replay"):
            print(f"{label:12} {'recorded':18} NOT RUN: the bundle holds no replay half")
            continue
        doc = {**bundle["replay"], "measure": True}
        pair = [bundle_row(tree, doc, work / label / "recorded" / tree.name, bundle.get("stores"))
                for tree in (current, baseline)]
        refused += any(out.get("not_run", "").startswith(SETTINGS) for out in pair)
        print(row_text(label, "recorded", *pair) + unread_note(pair[0]))
    for line in no_effect(now) + suspects(now):
        print(line)
    return 1 if refused else 0


def self_test() -> int:
    """Each refusal fires on a planted fault, and a tree against itself moves nothing."""
    from harness import Results

    R = Results("install replay self-test")
    work = Path(tempfile.mkdtemp(prefix="install-replay-"))
    try:
        other = export_tree(None, work / "copy")
        register = load_register()
        labels = [d["install"] for d in register["described"]]
        R.check("the register's described labels are unique and opaque",
                len(labels) == len(set(labels)) and all(x.startswith("issue-") for x in labels), str(labels))
        ids = [v for d in register["described"] for v in d["config"].values()
               if isinstance(v, str) and "." in v and v.split(".")[0].isalpha()]
        R.check("the register names no entity id", not ids, str(ids))

        base = {"pv_enabled": True, "pv_peak_kw": 6.0}
        good = described_row(ROOT, "planted", base, "grid_fee", work)
        R.check("a read house runs", "not_run" not in good, good.get("not_run", ""))
        wrapped = described_row(ROOT, "wrapped", {"options": base}, "plain", work)
        R.check("a wrongly stored (wrapped) house is refused",
                "options was never read" in wrapped.get("not_run", ""), str(wrapped.get("not_run")))
        misspelt = described_row(ROOT, "misspelt", {"pv_peek_kw": 6.0}, "plain", work)
        R.check("a misspelt key is refused", "pv_peek_kw was never read" in misspelt.get("not_run", ""),
                str(misspelt.get("not_run")))
        other_value = settings_proof_from({"read": ["pv_peak_kw"], "held": {"pv_peak_kw": 5.0}},
                                          {"pv_peak_kw": 6.0}, ["pv_peak_kw"])
        R.check("a solved value other than the stored one is refused", len(other_value) == 1, str(other_value))
        same_house = {("a", "plain"): good, ("b", "plain"): good}
        R.check("two identical houses are suspect", len(suspects(same_house)) == 1)
        different = {**good, "plan": {**good["plan"], "price": good["plan"]["price"] + 1.0}}
        R.check("two differing houses are not", not suspects({("a", "plain"): good, ("b", "plain"): different}))
        plain = {("a", "plain@30"): good, ("a", "own_solar@30"): good}
        R.check("a day that moves nothing is named", len(no_effect(plain)) == 1)
        sunny = described_row(ROOT, "planted", base, "own_solar", work)
        dull = described_row(ROOT, "planted", base, "plain", work)
        line = row_text("planted", "own_solar", sunny, dull)
        R.check("own solar moves a figure", line.endswith("| MOVED"), line)
        again = described_row(other, "planted", base, "grid_fee", work)
        line = row_text("planted", "grid_fee", good, again)
        R.check("null: a tree against itself moves nothing", line.endswith("| same"), line)
        planted = export_tree(None, work / "warmer-tree")
        const_py = planted / "custom_components" / "heatpump_optimizer" / "const.py"
        text = const_py.read_text()
        for key in ("DAY", "NIGHT"):
            text = re.sub(rf"(?m)^(DEFAULT_COMFORT_TEMP_{key}\b[^=]*= *)[0-9.]+", r"\g<1>22.5", text)
        const_py.write_text(text)
        warmer = described_row(planted, "planted", base, "grid_fee", work)
        line = row_text("planted", "grid_fee", warmer, good)
        R.check("a change to the package is seen across trees", line.endswith("| MOVED"), line)
        def recorded(name: str, entry: dict) -> tuple[int, str]:
            """``replay_all`` on one planted bundle: its exit code and its row."""
            path = work / f"{name}.json"
            path.write_text(json.dumps({"schema": "hpo-debug/3", "replay": {
                **synthesize(base, "plain"), "entry": {"data": entry, "options": {}}}}))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = replay_all({"bundles": [{"install": name}]}, ROOT, other, [], work / name, 1,
                                  {name: path})
            return code, out.getvalue().strip()

        stored = synthesize(base, "plain")["entry"]["data"]
        code, line = recorded("straight", {**stored, "grid_fee_fixed": 0.1})
        R.check("a read bundle runs, its unread key named in the row",
                code == 0 and "| same | unread:" in line and "grid_fee_fixed" in line, f"{code} {line}")
        code, line = recorded("wrapped", {"options": stored})
        R.check("a wrongly stored (wrapped) bundle is refused by name and the run exits non-zero",
                code != 0 and "wrapped" in line and "options was never read" in line, f"{code} {line}")
        code, line = recorded("misspelt", {**stored, "pv_peek_kw": 6.0})
        R.check("a misspelt key in a bundle is refused",
                code != 0 and "pv_peek_kw was never read" in line, f"{code} {line}")
        moved = row_text("planted", "grid_fee", different, good)
        R.check("a moved figure is named", moved.endswith("| MOVED") and "price=" in moved, moved)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return R.close("install replay checks")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--baseline", help="release tag or commit (default: the newest release)")
    ap.add_argument("--null", action="store_true", help="compare this tree with a copy of itself")
    ap.add_argument("--install", action="append", help="only these labels")
    ap.add_argument("--day", action="append", choices=tuple(DAYS), help="only these days")
    ap.add_argument("--interval", action="append", type=int, help="re-planning minutes (default: 30 and 120)")
    ap.add_argument("--bundle", action="append", default=[], metavar="LABEL=PATH")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--one", type=Path, help=argparse.SUPPRESS)
    ap.add_argument("--stores", type=Path, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.one:
        print(MARK + json.dumps(run_one(args.one, args.stores)))
        return 0
    if args.self_test:
        return self_test()
    ref = None if args.null else args.baseline or newest_release()
    work = Path(tempfile.mkdtemp(prefix="install-replay-"))
    try:
        baseline = export_tree(ref, work / "baseline")
        print(f"baseline: {ref or 'this tree (null)'}")
        return replay_all(load_register(), ROOT, baseline, args.day or list(DAYS), work, args.jobs,
                          dict((a.split("=", 1)[0], Path(a.split("=", 1)[1])) for a in args.bundle), args.install,
                          tuple(args.interval or INTERVALS))
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
