"""Trial, throwaway: the facts that still stand in two places, each with its comparison and one planted move per side.

    python3 one_fact_checks.py <a checkout of the repository>

Shaped as the card comparison in tests/features_surface.py: a reader per place, one judge, and a plant that the
judge must find. The text rows are in the shape of ``flow_number_pins()`` in tests/doc_claims.py and are judged by
that file's own ``flow_number_findings``, so they can be added to its table as they stand.
"""
from __future__ import annotations

import ast
import copy
import json
import re
import sys
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
PKG = TREE / "custom_components/heatpump_optimizer"
for place in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, str(TREE / place))

import yaml  # noqa: E402
from harness import Results  # noqa: E402
import doc_claims  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    boost, const, freq_control, manual_plan, plan_step, pump_arbiter, rooms, services, setting_ranges)

R = Results("Trial: one fact, one owner")
STRINGS = json.loads((PKG / "strings.json").read_text(encoding="utf-8"))
FORMS = yaml.safe_load((PKG / "services.yaml").read_text(encoding="utf-8"))

# -- 1. a field that types the number a DEFAULT_ constant holds --------------
#: The fields whose constant does not carry the field's own name.
NAMED = {"time_step_minutes": ("PLAN_STEP_MINUTES", plan_step), "peak_window_minutes": ("DEFAULT_PEAK_TARIFF_WINDOW", const),
         "peak_count": ("DEFAULT_PEAK_TARIFF_COUNT", const)}
#: Not one fact: 0.0 asks the model to derive the rate from the tank's size, 6.0 is what the form proposes.
DERIVED = {("ThermalParameters", "buffer_cooling_rate")}


def typed_defaults(source: str) -> list[tuple[str, str, float, str, float]]:
    """``(class, field, typed, constant, its value)`` for each field of a class that types what a constant holds."""
    out = []
    for cls in (n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.ClassDef)):
        for row in cls.body:
            if not (isinstance(row, ast.AnnAssign) and isinstance(row.target, ast.Name) and isinstance(row.value, ast.Constant)):
                continue
            field, typed = row.target.id, row.value.value
            name, home = NAMED.get(field, (f"DEFAULT_{field.upper()}", const))
            held = getattr(home, name, None)
            if type(typed) in (int, float) and type(held) in (int, float) and (cls.name, field) not in DERIVED:
                out.append((cls.name, field, typed, name, held))
    return out


def apart(rows: list) -> list:
    return [row for row in rows if row[2] != row[4]]


SOURCES = {name: (PKG / name).read_text(encoding="utf-8") for name in ("optimizer.py", "thermal_model.py", "away.py")}
TYPED = {name: typed_defaults(text) for name, text in SOURCES.items()}
SOLVER = [row for row in TYPED["optimizer.py"] if row[0] == "OptimizationConfig"]
R.check("compare: every default a solver or model field types is its constant's value",
        len(SOLVER) >= 9 and not any(apart(rows) for rows in TYPED.values()), f"{TYPED}")
R.check("null: a typed default moved by hand is found",
        len(apart(typed_defaults(SOURCES["optimizer.py"].replace("day_end_hour: int = 22", "day_end_hour: int = 23", 1)))) == 1)
_held = const.DEFAULT_COMFORT_WEIGHT
const.DEFAULT_COMFORT_WEIGHT = _held + 1
R.check("null: the constant moved without the field is found", [r[1] for r in apart(typed_defaults(SOURCES["optimizer.py"]))] == ["comfort_weight"])
const.DEFAULT_COMFORT_WEIGHT = _held
R.check("RED FIRST: no field of OptimizationConfig types a number a constant holds", SOLVER == [],
        f"{len(SOLVER)}: " + ", ".join(f"{f}={t:g} ({n})" for _c, f, t, n, _h in SOLVER))

# -- 2. the modes and the channels, as the action's form, its texts and the program name them --


def offered(service: str, field: str) -> set:
    rows = FORMS[service]["fields"][field]["selector"]["select"]["options"]
    return {row["value"] if isinstance(row, dict) else row for row in rows}


MODES, CHANNELS = set(const.OPERATION_MODES), {*boost.CHANNELS, boost.CHANNEL_ALL}
NAMES = {
    "set_mode's form": (offered("set_mode", "mode"), MODES),
    "the mode names shown": (set(STRINGS["selector"]["operation_mode"]["options"]), MODES),
    "the modes set_mode's text explains": (
        set(re.findall(r"(?:^|\s)- (\w+):", STRINGS["services"]["set_mode"]["fields"]["mode"]["description"])), MODES),
    "set_boost's form": (offered("set_boost", "channel"), CHANNELS),
    "the channel names shown": (set(STRINGS["selector"]["boost_channel"]["options"]), CHANNELS),
    "boost's channels": (set(boost.CHANNELS), {manual_plan.CHANNEL_DHW, manual_plan.CHANNEL_SPACE}),
}


def strays(names: dict) -> list[str]:
    return [f"{place}: {sorted(map(str, got ^ owned))}" for place, (got, owned) in names.items() if got != owned]


R.check("compare: every list of modes and channels is the program's own", not strays(NAMES), "; ".join(strays(NAMES)))
for _place in NAMES:
    _got, _owned = NAMES[_place]
    R.check(f"null: {_place}, one name more on either side is found",
            len(strays({_place: (_got | {"eco"}, _owned)})) == 1 and len(strays({_place: (_got, _owned | {"eco"})})) == 1)
_typed = [n.targets[0].id for n in ast.walk(ast.parse((PKG / "boost.py").read_text(encoding="utf-8")))
          if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Constant)
          and n.targets[0].id in ("CHANNEL_DHW", "CHANNEL_SPACE")]
R.check("RED FIRST: boost.py reads the two channels from manual_plan.py", _typed == [], f"typed again: {_typed}")

# -- 3. an action's form against the length the program takes ----------------
SPANS = {f"set_boost.{field}": (FORMS["set_boost"]["fields"][field]["selector"]["number"], (boost.BOOST_MIN, boost.BOOST_MAX))
         for field in ("duration", "extend")}


def span_differs(spans: dict) -> list[str]:
    return [f"{k}: {form['min']}-{form['max']} against {[int(t.total_seconds() // 60) for t in ends]}"
            for k, (form, ends) in spans.items() if [form["min"] * 60, form["max"] * 60] != [t.total_seconds() for t in ends]]


R.check("compare: a boost's and an extension's form offers the lengths the program takes", not span_differs(SPANS), "; ".join(span_differs(SPANS)))
R.check("null: a form of 600 minutes is found", len(span_differs({"d": ({"min": 15, "max": 600}, (boost.BOOST_MIN, boost.BOOST_MAX))})) == 1)
_top = setting_ranges.money_top(const.CONF_WOOD_PRICE_SEK_M3) * services.MAX_MONEY_SCALE
_wood = FORMS["simulate_plan"]["fields"]["wood_price_sek_m3"]["selector"]["number"]


def ends_apart(form: dict, top: float) -> bool:
    return form["max"] != top


R.check("compare: the wood price form ends where the action does", not ends_apart(_wood, _top), f"{_wood['max']} against {_top}")
R.check("null: the form's end moved, and the action's moved, are found",
        ends_apart({**_wood, "max": 10000}, _top) and ends_apart(_wood, _top * 2))

# -- 4. the numbers a text states, in the shape of flow_number_pins() ---------
_BAND = "options.step.comfort.sections.band.data_description.min_temperature"
_SETUP = "config.step.temperature.data_description.min_temperature"
_SOLAR = "options.step.learning_features.sections.model.data_description.solar_aperture_learning_enabled"
_PUMP = "options.step.entities_pump.data_description.no_cooling_circuit"
_LIFT = "options.step.entities.sections.space_setpoint.data_description.space_setpoint_power_feedback"
ROWS = [
    ("config.error.too_many_rooms", r"At most (\d+) room", rooms.ROOMS_MAX),
    ("options.error.too_many_rooms", r"At most (\d+) room", rooms.ROOMS_MAX),
    ("options.step.rooms.data_description.room_temperature_entities", r"Up to (\d+) climate", rooms.ROOMS_MAX),
    (_SOLAR, r"between (\d+(?:\.\d+)?) and \d", const.SOLAR_APERTURE_MIN),
    (_SOLAR, r"between \d+(?:\.\d+)? and (\d+(?:\.\d+)?) times", const.SOLAR_APERTURE_MAX),
    (_PUMP, r"at most once every (\d+) minutes", pump_arbiter.RETRY_MINUTES),
    ("issues.pump_mode_cooling_kept_cool.description", r"or every (\d+) minutes", pump_arbiter.RETRY_MINUTES),
    ("issues.pump_mode_cooling_kept_cooldhw.description", r"or every (\d+) minutes", pump_arbiter.RETRY_MINUTES),
    (_LIFT, r"start lift for (\d+) minutes", pump_arbiter.FEEDBACK_START_HOLD.total_seconds() / 60),
]
judge = doc_claims.flow_number_findings
R.check(f"compare: each of {len(ROWS)} numbers a text states is its constant's", not judge(STRINGS, ROWS), "; ".join(map(str, judge(STRINGS, ROWS))))


def planted(key: str, pattern: str) -> dict:
    texts = copy.deepcopy(STRINGS)
    *way, leaf = key.split(".")
    node = texts
    for part in way:
        node = node[part]
    found = re.search(pattern, node[leaf])
    node[leaf] = node[leaf][:found.start(1)] + "77" + node[leaf][found.end(1):]
    return texts


_deaf = [key for key, pattern, value in ROWS
         if not judge(planted(key, pattern), [(key, pattern, value)]) or not judge(STRINGS, [(key, pattern, value + 1)])]
R.check("null: each text moved, and each constant moved, is found", not _deaf, f"{_deaf}")


def leaf(texts: dict, key: str) -> str:
    for part in key.split("."):
        texts = texts[part]
    return texts


def twins_apart(texts: dict) -> bool:
    return leaf(texts, _BAND) != leaf(texts, _SETUP)


_moved = copy.deepcopy(STRINGS)
_moved["config"]["step"]["temperature"]["data_description"]["min_temperature"] = leaf(STRINGS, _SETUP).replace("1.5 K", "2 K")
R.check("compare: the two pages explain the coldest accepted temperature with the same words", not twins_apart(STRINGS),
        leaf(STRINGS, _BAND)[:200])
R.check("null: one of the two texts moved is found", twins_apart(_moved))


def interval_apart(text: str, seconds: float) -> bool:
    """Whether the minutes the compressor text spells out are not the write interval."""
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "ten": 10, "fifteen": 15}
    said = re.search(r"one per (\w+) minutes", text)
    return said is None or words.get(said.group(1)) != seconds / 60


_freq = leaf(STRINGS, "options.step.entities_metering.sections.compressor.data_description.freq_control_mode")
R.check("compare: the compressor text's minutes are the write interval",
        not interval_apart(_freq, freq_control.FREQ_WRITE_MIN_INTERVAL_S), _freq[:160])
R.check("null: the text moved, and the interval moved, are found",
        interval_apart(_freq.replace("five", "ten"), 300.0) and interval_apart(_freq, 600.0))

# -- 5. the same numbers in the documentation --------------------------------
SOLAR = (const.SOLAR_APERTURE_MIN, const.SOLAR_APERTURE_MAX)
DOCS = [
    ("docs/configuration.md", r"Room thermometers \| none \| up to (\d+)", (rooms.ROOMS_MAX,), 2),
    ("docs/configuration.md", r"clamped between ([\d.]+)× and ([\d.]+)× the configured value", SOLAR, 1),
    ("docs/how-it-works.md", r"Clamped to \[([\d.]+), ([\d.]+)\]; scales window area", SOLAR, 1),
]
PAGES = {row[0]: (TREE / row[0]).read_text(encoding="utf-8") for row in DOCS}


def docs_apart(pages: dict) -> list[str]:
    out = []
    for page, pattern, owned, times in DOCS:
        said = [tuple(map(float, row if isinstance(row, tuple) else (row,))) for row in re.findall(pattern, pages[page])]
        if len(said) < times or any(row != tuple(map(float, owned)) for row in said):
            out.append(f"{page}: {said} against {owned}")
    return out


R.check("compare: the documentation states the room limit and the solar range the program holds", not docs_apart(PAGES),
        "; ".join(docs_apart(PAGES)))
R.check("null: each page's number moved is found", all(
    docs_apart({**PAGES, page: re.sub(pattern, lambda m: m.group(0).replace(m.group(1), "77", 1), PAGES[page])})
    for page, pattern, _owned, _times in DOCS))

# -- 6. the peak tariff's defaults, typed again where the sensor gaps are ranked --


def fallbacks(source: str) -> dict:
    """The number each ``peak_...=... or <number>`` argument falls back to."""
    out = {}
    for call in (n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call)):
        for word in call.keywords:
            if word.arg in ("peak_price", "peak_window", "peak_count"):
                for part in ast.walk(word.value):
                    if isinstance(part, ast.BoolOp) and isinstance(part.values[-1], ast.Constant):
                        out[word.arg] = part.values[-1].value
    return out


TARIFF = {"peak_price": const.DEFAULT_PEAK_TARIFF_PRICE, "peak_window": const.DEFAULT_PEAK_TARIFF_WINDOW,
          "peak_count": const.DEFAULT_PEAK_TARIFF_COUNT}
_sensor = (PKG / "sensor.py").read_text(encoding="utf-8")
R.check("compare: the sensor-gap ranking falls back to the tariff's own defaults", not fallbacks(_sensor) != TARIFF, f"{fallbacks(_sensor)}")
R.check("null: a fallback moved is found",
        fallbacks(_sensor.replace('peak.get("peaks_averaged") or 3', 'peak.get("peaks_averaged") or 4')) != TARIFF)
