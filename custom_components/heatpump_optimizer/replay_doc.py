"""The ``hpo-replay/1`` document: its allowlist, its sanitiser and ``violations``.

One copy, read by both writers of the document (#2271): ``tools/replay/export.py``,
which builds it from the recorder's SQLite file on the install's own box, and the
debug bundle's replay half (``debugger.py``), which builds it at download time
from Home Assistant's recorder history API. A rule changed here changes both,
and ``tests/replay.py`` checks each against the same ``violations``.

The export loads this file BY PATH, outside the package, under the interpreter
inside the Home Assistant container as it is: so it imports the standard
library and nothing else -- no ``homeassistant``, no sibling module.

WHAT IT KEEPS is an allowlist, because the file goes into a public
repository; ``tools/replay/export.py``'s docstring states it, with what it
cannot remove.

EVERY ENTITY ID IS MASKED (``mask_ids``), because an id can embed the home's name
or street address -- the Tibber price sensor's is derived from the home's
address. ``document`` renames each id through one mapping: an id the entry
holds under a key becomes ``<domain>.<role>``, the key less its ``_entity``
suffix (``price_entity`` -> ``sensor.price``; the n-th of an ``_entities`` list
``<domain>.<role>_n<n>``; the Tibber price series ``sensor.price``), and every
other id a stable keyed hash, ``<domain>.e_<10 hex>``. ``refusals`` refuses a
document still holding an id the mapping did not produce, and any text that
looks like a street address (a word, then a house number); its messages name
the class, never the id or the token.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import re
from collections.abc import Callable, Iterable, Mapping
from datetime import datetime, timezone
from typing import Any, cast

#: A JSON object as the document holds it.
Json = dict[str, Any]

FORMAT = "hpo-replay/1"

ENTITY_ID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")
#: A key naming a credential. Matched on the whole key, case-insensitively,
#: so ``tibber_token``, ``access_token``, ``api_key`` and ``password`` all hit.
SECRET_KEY = re.compile(
    r"(token|password|passwd|secret|api_?key|credential|auth|webhook|cookie|"
    r"entity_picture|pin$|pin_|passcode|access_code|psk|private_key|email|"
    r"serial|mac_?address|^mac$)",
    re.I,
)
#: Keys whose number is a coordinate, in any capitalisation.
COORDINATE_KEYS = frozenset({"latitude", "longitude", "lat", "lon", "lng"})
MAX_COORDINATE_DECIMALS = 2
#: A string that carries a credential whatever key it sits under.
SECRET_TEXT = (
    re.compile(r"eyJ[\w-]{8,}\.[\w-]{8,}\."),  # a JWT
    re.compile(r"[?&](token|access_token|api_?key)=", re.I),
    re.compile(r"\bbearer\s+\S{12,}", re.I),
)

# THE ALLOWLIST. The export goes into a public repository, so what leaves the
# install is what the replay reads and nothing else; a denylist of secret
# names let eleven constructed leaks through (review of #1508). Three parts:
#
# * entry keys: the integration's own ``CONF_*`` names, parsed from the
#   installed ``const.py`` -- so the list cannot drift from the release;
# * attribute keys: the ones the integration reads off an input's state
#   (unit, device class, options, the weather and price series, the away
#   calendar's span) plus the few published ones the replay compares;
# * every string value, at any depth, must be an entity id, a number, an ISO
#   time, or a short word-like label (letters first; no ``@ : , ?``; no run
#   of four digits). Anything else -- an address, a URL, an e-mail, a MAC, a
#   serial, a "lat,lon" pair -- is redacted to null.
ATTRIBUTE_KEYS = frozenset({
    "unit_of_measurement", "device_class", "state_class", "options",
    "temperature", "temperature_unit", "wind_speed", "wind_speed_unit",
    "precipitation", "precipitation_unit",
    "raw_today", "raw_tomorrow", "today", "tomorrow", "currency",
    "min", "max", "step", "min_temp", "max_temp", "target_temp_step", "assumed_state",
    "start_time", "end_time",
    "hvac_action", "current_temperature", "heat_pump_on", "power_kw",
    "forecast", "forecast_unit", "forecast_kind",
})
#: What an entity states of itself and Home Assistant's recorder never stores: a select's
#: options, and the range and the step of a set-point, by the domain that states them.
_NUMBER_DECLARES = ("min", "max", "step")
_TARGET_DECLARES = ("min_temp", "max_temp", "target_temp_step")
DECLARED: dict[str, tuple[str, ...]] = {
    "select": ("options",), "number": _NUMBER_DECLARES, "input_number": _NUMBER_DECLARES,
    "climate": _TARGET_DECLARES, "water_heater": _TARGET_DECLARES}
KEY = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)?$")  # a key, or an entity id
#: A host followed by a path, with or without a scheme ("nas.example.se/cam").
HOST_PATH = re.compile(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+/")
#: Twelve hex digits in a row: a MAC written without separators.
HEX12 = re.compile(r"[0-9A-Fa-f]{12}")
SNAKE = re.compile(r"^[a-z_]{1,32}$")
CURRENCY = re.compile(r"^[A-Z]{3}$")
_DROP = object()
SERIES_TIME_KEYS = frozenset({"start", "end", "starts_at"})
SERIES_VALUE_KEYS = frozenset({"value", "price", "total"})

_PV_FORECAST_DEFS: tuple[tuple[tuple[str, ...], dict[str, str | None]], ...] = (
    (("forecast",), {"shape": "rows", "start": "start", "end": "end", "value": "value",
                     "unit": None, "kind": None}),
    (("detailedForecast", "detailedHourly"), {"shape": "rows", "start": "period_start", "end": "period_end",
                                             "value": "pv_estimate", "unit": "kW", "kind": "period"}),
    (("watts",), {"shape": "map", "unit": "W", "kind": "sample"}),
)
#: Accepted PV production forecast spellings in precedence order (design §3, §5).
PV_FORECAST_SPELLING: tuple[tuple[str, dict[str, str | None]], ...] = tuple(
    (name, spec) for names, spec in _PV_FORECAST_DEFS for name in names
)


def _pv_time(raw: object) -> datetime | None:
    if isinstance(raw, datetime):
        dt = raw
    elif isinstance(raw, str) and raw.strip():
        try:
            dt = datetime.fromisoformat(raw.strip())
        except (ValueError, OverflowError):
            return None
    else:
        return None
    try:
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except OverflowError:
        return None


def _pv_value(raw: object) -> float | None:
    if not isinstance(raw, (str, int, float)) or not numeric(raw):
        return None
    val = float(raw)
    return val if val >= 0.0 else None


def _pv_raw_entries(
    raw: object, spec: dict[str, str | None]
) -> list[tuple[object, object, object]] | None:
    if spec["shape"] == "map":
        if not isinstance(raw, Mapping):
            return None
        return [(k, None, v) for k, v in raw.items()]
    if not isinstance(raw, list):
        return None
    sk, ek, vk = spec["start"] or "start", spec["end"] or "end", spec["value"] or "value"
    return [
        (item.get(sk), item.get(ek) if ek in item else item.get("end"), item.get(vk))
        for item in raw
        if isinstance(item, Mapping)
    ]


def _pv_rows_from_spelling(
    raw: object, spec: dict[str, str | None]
) -> list[tuple[datetime, datetime | None, float]] | None:
    entries = _pv_raw_entries(raw, spec)
    if entries is None:
        return None
    by_start: dict[datetime, tuple[datetime, datetime | None, float]] = {}
    for raw_start, raw_end, raw_val in entries:
        s = _pv_time(raw_start)
        val = _pv_value(raw_val)
        if s is None or val is None:
            continue
        e = _pv_time(raw_end) if raw_end is not None else None
        if raw_end is not None and (e is None or e <= s):
            continue
        by_start[s] = (s, e, val)
    return [by_start[k] for k in sorted(by_start)]


def _pv_attr_meta(
    attrs: Mapping[str, Any], attr_name: str, spec: dict[str, str | None]
) -> tuple[str | None, str | None, str | None]:
    if attr_name != "forecast":
        return spec["unit"], spec["kind"], None
    raw_u = attrs.get("forecast_unit") or attrs.get("unit") or attrs.get("unit_of_measurement")
    unit = raw_u.strip() if isinstance(raw_u, str) and raw_u.strip() else None
    if unit is None:
        return None, None, "no_unit"
    raw_k = attrs.get("forecast_kind")
    if raw_k is None:
        return unit, "period", None
    if isinstance(raw_k, str) and raw_k.strip() in ("period", "sample"):
        return unit, raw_k.strip(), None
    return None, None, "invalid_series"


def parse_pv_forecast_attributes(
    attrs: Mapping[str, Any] | None,
) -> tuple[tuple[tuple[datetime, datetime | None, float], ...] | None, str | None, str | None, str | None]:
    """Parse one entity's attributes into canonical ``(rows, unit, kind, error)``."""
    if not isinstance(attrs, Mapping):
        return None, None, None, "no_forecast_attribute"
    seen_attr = False
    first_err: str | None = None
    for attr_name, spec in PV_FORECAST_SPELLING:
        if attr_name not in attrs:
            continue
        seen_attr = True
        unit, kind, meta_err = _pv_attr_meta(attrs, attr_name, spec)
        if meta_err is not None:
            first_err = first_err or meta_err
            continue
        rows = _pv_rows_from_spelling(attrs.get(attr_name), spec)
        if not rows or (kind == "period" and len(rows) == 1 and rows[0][1] is None):
            first_err = first_err or "invalid_series"
            continue
        return tuple(rows), unit, kind, None
    return None, None, None, (first_err or "invalid_series") if seen_attr else "no_forecast_attribute"


# THE SETTINGS WRITTEN IN A GRAMMAR: hot-water windows, quiet hours, fee rules, months,
# the COP map. Their text breaks every rule for free text (spaces, colons, commas), so
# it is never passed on as text. Each is read into numbers and named days or months, and
# written again from those alone; what does not read is dropped like any free text, and
# ``withheld`` names it (D15-s1-73). The readers are this file's own, as it imports no
# sibling: ``tests/debug_collect.py`` holds each to the product's own parser.
_DAY_SETS = {"daily": range(7), "everyday": range(7), "all": range(7),
             "weekdays": range(5), "weekend": range(5, 7), "weekends": range(5, 7)}
_WEEK = (("mon", "mån", "man"), ("tue", "tis"), ("wed", "ons"), ("thu", "tor"), ("fri", "fre"),
         ("sat", "lör", "lor"), ("sun", "sön", "son"))
_FEE_DAYS = {name: index for index, names in enumerate(_WEEK) for name in names}
#: A hot-water selector names a day by its first two letters.
_DAY_NAMES = tuple(names[0][:2] for names in _WEEK)
_FEE_MONTHS = {name: index for index, names in enumerate((
    ("jan",), ("feb",), ("mar",), ("apr",), ("may", "maj"), ("jun",), ("jul",), ("aug",),
    ("sep",), ("oct", "okt"), ("nov",), ("dec",))) for name in names}
_CLOCK = re.compile(r"^\s*(\d{1,2})(?::(\d{1,2}))?\s*$")
_SELECTOR = re.compile(r"^[a-z]{2}(\s*[-,]\s*[a-z]{2})*$")
_SELECTED = re.compile(r"^([A-Za-z][A-Za-z,\s-]*?)\s+(?=\d)")


def _clock(text: str) -> str:
    """``HH`` or ``HH:MM`` as ``HH:MM``; ``ValueError`` for anything else."""
    found = _CLOCK.match(text)
    if found is None:
        raise ValueError
    hour, minute = int(found[1]), int(found[2] or 0)
    if minute > 59 or hour * 60 + minute > 24 * 60:
        raise ValueError
    return f"{hour:02d}:{minute:02d}"


def _selector_days(text: str) -> list[int]:
    """A hot-water day selector as weekday numbers; empty for no selector, ``ValueError``
    for a range between anything but two days."""
    word = text.strip().lower()
    if word in _DAY_SETS:
        return list(_DAY_SETS[word])
    if not _SELECTOR.match(word):
        return []
    parts = re.sub(r"\s+", "", word).split("-")
    try:
        ends = [[_DAY_NAMES.index(day) for day in part.split(",")] for part in parts]
    except ValueError:
        return []
    if len(ends) == 1:
        return sorted(set(ends[0]))
    (first,), (last,) = ends
    return sorted((first + step) % 7 for step in range((last - first) % 7 + 1))


def _span(text: str) -> str:
    """One ``start-end`` range of two different clock times, or the whole day's 00:00-00:00."""
    first, sep, last = text.partition("-")
    start, end = _clock(first), _clock(last if sep else "")
    if start == end != "00:00":
        raise ValueError
    return f"{start}-{end}"


def _windows(text: str) -> str:
    """Times of day, each after the days it applies to where the text named some."""
    out: list[str] = []
    waiting: list[str] = []  # a day list's comma splits it: "Sa,Su 08:00-09:30"
    for chunk in re.split(r"[,;\n]", re.sub("[\u2013\u2014]", "-", text)):
        if not (chunk := chunk.strip()):
            continue
        if not re.search(r"\d", chunk):
            waiting.append(chunk)
            continue
        found = _SELECTED.match(chunk)
        named = _selector_days(",".join([*waiting, found[1]])) if found else []
        if not named and (found or waiting):
            raise ValueError
        waiting = []
        prefix = "" if len(named) in (0, 7) else ",".join(_DAY_NAMES[day].capitalize() for day in named) + " "
        out.append(prefix + _span(chunk[found.end():] if found else chunk))
    if waiting:
        raise ValueError
    return ", ".join(out)


def _named_range(text: str, names: Mapping[str, int]) -> str:
    """``Nov-Mar`` or ``Jul`` in the names' first spellings."""
    spelled = {index: name for name, index in reversed(list(names.items()))}
    ends = [names.get(end.strip()) for end in text.strip().lower().split("-", 1)]
    if None in ends:
        raise ValueError
    return "-".join(spelled[end].capitalize() for end in ends if end is not None)


def _months(text: str) -> str:
    return ", ".join(_named_range(chunk, _FEE_MONTHS)
                     for chunk in re.split("[;,]", text) if chunk.strip())


def _finite_text(text: str) -> str:
    number = float(text.strip().replace(",", ".").replace("\u2212", "-"))
    if not math.isfinite(number):
        raise ValueError
    return repr(number)


def _fee_rule(text: str) -> str:
    """``[months] [days] [hours] = rate``, each part at most once."""
    body, sep, rate = text.rpartition("=")
    parts: dict[str, str] = {}
    for token in body.split():
        if ":" in token or token.replace("-", "").isdigit():
            kind, said = "hours", _windows(token).replace(", ", ",")
        elif token.partition("-")[0].lower() in _FEE_MONTHS:
            kind, said = "months", _named_range(token, _FEE_MONTHS)
        else:
            kind, said = "days", _named_range(token, _FEE_DAYS)
        if kind in parts:
            raise ValueError
        parts[kind] = said
    if not sep:
        raise ValueError
    return " ".join([parts[kind] for kind in ("months", "days", "hours") if kind in parts]
                    + ["=", _finite_text(rate)])


def _fee_rules(text: str) -> str:
    """Fee rules, one after each ``;``. A comma between two digits is a decimal comma."""
    return "; ".join(_fee_rule(rule) for chunk in re.split(r"[\r\n;]", text)
                     for rule in re.split(r"(?<!\d),|,(?!\d)", chunk) if rule.strip())


def _cop_map(text: str) -> str:
    """The COP map's rows of numbers; a comment line is free text and is left out."""
    rows = [[_finite_text(cell) for cell in re.split(r"[;\t ]+", line.strip()) if cell]
            for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]
    if not all(rows):
        raise ValueError
    return "\n".join(" ".join(row) for row in rows)


def _dated(pattern: str) -> Callable[[str], str]:
    """The reader of a word that may hold a year, which the rule against house numbers would
    refuse: a text of ``pattern``'s groups, or a word judged as any other is."""
    def read(text: str) -> str:
        if found := re.fullmatch(pattern, text):
            return "_".join(found.groups())
        if not text_ok(text):
            raise ValueError
        return text

    return read


def _tariff(text: str) -> str:
    """A grid tariff by its kind and the year of its price list; the fees and peaks it set
    stand in settings of their own, which a replay prices from."""
    if text == "none":
        return text
    if not (found := re.fullmatch(r"(?:[a-z]+_)*(effekt_20\d\d)", text)):
        raise ValueError
    return found[1]


#: Each setting written in a grammar -> the reader that writes it again.
STRUCTURED: dict[str, Callable[[str], str]] = {
    **dict.fromkeys(("dhw_windows", "holiday_dhw_windows", "silent_mode_windows", "quiet_silent_windows",
                     "quiet_off_windows", "peak_tariff_hours",
                     *(f"dhw_windows_{day}" for day in ("mon", "tue", "wed", "thu", "fri", "sat", "sun"))),
                    _windows),
    "peak_tariff_months": _months, "grid_fee_rules": _fee_rules, "heat_pump_cop_map": _cop_map,
    # ``pre_1960``, ``1960_1980`` or ``post_2005``.
    "building_era": _dated(r"(pre|post|(?:19|20)\d\d)_((?:19|20)\d\d)"),
    "dso_product": _tariff,
}


def structured(key: object, value: object) -> str | None:
    """``value`` written again from what it says, for a setting ``STRUCTURED`` names;
    ``None`` for any other key, and for a text its reader refuses."""
    reader = STRUCTURED.get(str(key))
    if reader is None or not isinstance(value, str) or not value.strip():
        return None
    try:
        return reader(value) or None
    except ValueError:
        return None


LABEL = re.compile(r"^[A-Za-z\u00b0][A-Za-z0-9 _+\-./()\u00b0%\u00b2\u00b3]{0,39}$")
ISO_TIME = re.compile(r"^\d{4}-\d\d-\d\d([T ][\d:.]+([+-]\d\d:\d\d|Z)?)?$")
#: A street address: a word of three letters or more, a space, underscore or
#: hyphen, then a house number of up to four digits and an optional letter
#: ("Storgatan 12", "exempelgatan_12b"). An entry string holding whitespace is
#: free text (a name), dropped whatever it says.
ADDRESS = re.compile(r"(?<![^\W\d_])[^\W\d_]{3,}[ _-]\d{1,4}(?:[ _]?[^\W\d_])?(?![^\W_])")
#: An entity id ``mask_ids`` hashed: no role names it.
HASHED_ID = re.compile(r"^[a-z_]+\.e_[0-9a-f]{10}$")

# THE TIBBER PRICE SENSOR. With the Tibber source the integration fetches
# prices itself, so the replay needs a recorded sensor whose state is the
# price. Home Assistant core's Tibber integration publishes one per home with
# an active subscription (homeassistant/components/tibber/sensor.py,
# ``TibberSensorElPrice``, at core commit a108a5c3d7f6f9d27b5b4e8f3e3818084dfc3726):
# its unique id is the bare Tibber home id and its translation key
# "electricity_price"; every other Tibber sensor's unique id is
# ``<home id>_<key>``, ``<home id>_rt_<key>`` or ``<device id>_<key>``, so an
# underscore rules it out. A registry too old to store translation keys holds
# None there, which the unique-id rule alone then decides.
TIBBER_PLATFORM = "tibber"
TIBBER_PRICE_KEY = "electricity_price"
#: ``const.PRICE_SOURCE_ENTITY``; every other source is Tibber's, as
#: ``price_model.entity_priced`` decides it.
PRICE_SOURCE_ENTITY = "entity"


#: The shortest dropped value a leak check searches the rest of a payload for:
#: a shorter one matches ordinary words and numbers by chance.
LEAK_MIN_CHARS = 6
#: Words Home Assistant writes as a state, which a device also writes under a
#: credential-named attribute it cannot fill (``serial_number: unavailable``):
#: no credential, and searching for one refuses every day an input went away.
STATE_WORDS = frozenset({"unknown", "unavailable", "none", "null", "true", "false"})


class Refused(ValueError):
    """A document that may not be written, and why."""


def conf_keys(const: Mapping[str, object]) -> frozenset[str]:
    """The entry allowlist: the string each ``CONF_*`` name of a loaded ``const``
    module's namespace is bound to. The integration passes its own; the export
    loads the installed ``const.py`` and passes that (#2271: the line pattern it
    used before missed the two values wrapped onto a second line). A ``CONF_*`` tuple
    holds several keys: the seven days' hot-water windows are one name."""
    return frozenset(key for name, value in const.items() if name.startswith("CONF_")
                     for key in (value if isinstance(value, tuple) else (value,)) if isinstance(key, str))


def tibber_price_candidates(registry: list[Json]) -> list[str]:
    """The enabled Tibber price sensors in the entity registry, sorted."""
    return sorted(
        e["entity_id"] for e in registry
        if e.get("platform") == TIBBER_PLATFORM
        and str(e.get("entity_id", "")).startswith("sensor.")
        and not e.get("disabled_by")
        and "_" not in str(e.get("unique_id") or "_")
        and e.get("translation_key") in (None, TIBBER_PRICE_KEY)
    )


def choose_price_entity(
    config: Json, registry: list[Json], recorded: Callable[[str], bool]
) -> str:
    """The Tibber price sensor to build the replay's price series from.

    A candidate must also have a numeric state in force during the window
    (``recorded(entity_id)``). The entry's own ``price_entity``, when it names
    one of them, decides between homes; otherwise exactly one must remain,
    and anything else is refused by count. The refusal names no id, as every
    refusal here: the debug bundle carries its text, and a Tibber price
    sensor's id is derived from the home's address. The export names them on
    its own terminal.
    """
    candidates = tibber_price_candidates(registry)
    live = [c for c in candidates if recorded(c)]
    chosen = config.get("price_entity")
    if isinstance(chosen, str) and chosen in live:
        return chosen
    if len(live) == 1:
        return live[0]
    raise Refused(
        f"the Tibber price source needs a recorded price sensor; found "
        f"{len(live)} usable of {len(candidates)} Tibber price sensor(s) in the "
        f"registry. Pass --price-entity SENSOR"
    )


def numeric(state: object) -> bool:
    """Whether a recorded state is a finite number or its spelling.

    ``const.finite_float``'s domain (round-11 D7-s3-04: this copy admitted
    ``True``, ``"nan"`` and ``"inf"``), written out because this file imports
    no sibling; ``tests/debug_collect.py`` drives both with the same probes.
    """
    if isinstance(state, bool) or not isinstance(state, (str, int, float)):
        return False
    try:
        return math.isfinite(float(state))
    except (ValueError, OverflowError):
        return False
def json_decimal_places(value: object) -> int | None:
    """Decimal places in the JSON spelling -- ``tests/nightly_ha.py``'s rule."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        dumped = json.dumps(value)
    elif isinstance(value, str):
        try:
            float(value)
        except ValueError:
            return None
        dumped = value if "." in value else json.dumps(float(value))
    else:
        return None
    if "." not in dumped:
        return 0
    return len(dumped.split(".", 1)[1])


def text_ok(value: str) -> bool:
    """Whether a string may leave the install."""
    if value == "" or ENTITY_ID.match(value) or ISO_TIME.match(value):
        return True
    if any(p.search(value) for p in SECRET_TEXT):
        return False
    if HOST_PATH.search(value) or HEX12.search(value):
        return False
    try:
        float(value)
        return "," not in value
    except ValueError:
        pass
    return (bool(LABEL.match(value)) and not re.search(r"\d{4}", value)
            and not ADDRESS.search(value))


def _is_coordinate(key: str) -> bool:
    return str(key).lower() in COORDINATE_KEYS


def _coordinate(value: int | float | str, dropped: list[str]) -> float | None:
    """A coordinate cut to ``MAX_COORDINATE_DECIMALS``; ``None`` for what is no number."""
    if not numeric(value):
        if isinstance(value, str):
            dropped.append(value)
        return None
    return round(float(value), MAX_COORDINATE_DECIMALS)


def clean_value(node: object, dropped: list[str]) -> object:
    """``node`` with every unsafe string nulled, every unsafe key gone."""
    if isinstance(node, dict):
        out: Json = {}
        for key, value in node.items():
            if value is not None and structured(key, value) == value:
                out[key] = value
                continue
            if SECRET_KEY.search(str(key)) or not KEY.match(str(key)):
                _collect_strings(value, dropped, bool(SECRET_KEY.search(str(key))))
                continue
            scalar = isinstance(value, (int, float, str)) and not isinstance(value, bool)
            out[key] = _coordinate(value, dropped) if _is_coordinate(key) and scalar else clean_value(value, dropped)
        return out
    if isinstance(node, list):
        return [clean_value(v, dropped) for v in node]
    if isinstance(node, str) and not text_ok(node):
        dropped.append(node)
        return None
    return node


# THE SHAPE EACH ALLOWLISTED ATTRIBUTE MUST HAVE. A key on the allowlist is
# not a licence for any value under it: a name in ``currency``, a dict of
# strings in ``options`` or a token in ``today`` has the right key and the
# wrong shape. Each function returns the value cut to its shape, or _DROP.


def _number(value: object) -> object:
    """A real number ``numeric`` admits: NaN and an infinity are cut."""
    if value is None:
        return None
    if isinstance(value, (int, float)) and numeric(value):
        return value
    return _DROP


def _unit(value: object) -> object:
    if value is None or (isinstance(value, str) and len(value) <= 16 and text_ok(value)):
        return value
    return _DROP


def _snake(value: object) -> object:
    return value if value is None or (isinstance(value, str) and SNAKE.match(value)) else _DROP


def _options(value: object) -> object:
    """A select's option labels: short, word-like, no digits at all."""
    if value is None:
        return None
    if not isinstance(value, list):
        return _DROP
    return [v for v in value if isinstance(v, str) and text_ok(v) and LABEL.match(v)
            and not re.search(r"\d", v)]


def _series_rows(value: list[Any]) -> list[Json]:
    """The rows of a series that state more than a bare number, Tibber's ``startsAt`` as
    the ``starts_at`` the product reads the same: a key with a capital leaves no document."""
    return [{"starts_at" if key == "startsAt" else key: held for key, held in item.items()}
            for item in value if isinstance(item, dict)]


def _series(value: object) -> object:
    """A price series: rows of a time and a number, nothing else."""
    if value is None:
        return None
    if not isinstance(value, list):
        return _DROP
    rows = []
    for item in _series_rows(value):
        row = {k: v for k, v in item.items()
               if (k in SERIES_TIME_KEYS and isinstance(v, str) and ISO_TIME.match(v))
               or (k in SERIES_VALUE_KEYS and _number(v) is not _DROP)}
        if set(row) & SERIES_TIME_KEYS and set(row) & SERIES_VALUE_KEYS:
            rows.append(row)
    return rows


def _time(value: object) -> object:
    return value if value is None or (isinstance(value, str) and ISO_TIME.match(value)) else _DROP


ATTRIBUTE_SHAPES: dict[str, Callable[[object], object]] = {
    **{k: _unit for k in ("unit_of_measurement", "temperature_unit",
                          "wind_speed_unit", "precipitation_unit", "forecast_unit")},
    **{k: _snake for k in ("device_class", "state_class", "hvac_action", "forecast_kind")},
    **{k: _number for k in ("temperature", "wind_speed", "precipitation", "min",
                            "max", "step", "min_temp", "max_temp", "target_temp_step",
                            "current_temperature", "power_kw")},
    **{k: _series for k in ("raw_today", "raw_tomorrow", "today", "tomorrow", "forecast")},
    "options": _options,
    "currency": lambda v: v if v is None or (isinstance(v, str) and CURRENCY.match(v)) else _DROP,
    "start_time": _time,
    "end_time": _time,
    **{k: lambda v: v if v is None or isinstance(v, bool) else _DROP
       for k in ("heat_pump_on", "assumed_state")},
}
assert set(ATTRIBUTE_SHAPES) == ATTRIBUTE_KEYS


def _entry_shape(key: str, value: object) -> object:
    """An entry key naming an entity holds entity ids and nothing else."""
    if key.endswith("_entity"):
        if value in (None, "") or (isinstance(value, str) and ENTITY_ID.match(value)):
            return value
        return _DROP
    if key.endswith("_entities"):
        if isinstance(value, (list, tuple)):
            return [v for v in value if isinstance(v, str) and ENTITY_ID.match(v)]
        return _DROP
    return _text_shape(key, value) if isinstance(value, str) else value


def _text_shape(key: str, value: str) -> object:
    """A setting's text: written again where ``STRUCTURED`` reads it, else one word."""
    if key in STRUCTURED and value.strip():
        said = structured(key, value)
        return _DROP if said is None else said
    if re.search(r"\s", value):
        return _DROP  # free text: a name, an address -- dropped, never masked
    return value


def _keep_keys(section: object, allowed: frozenset[str], dropped: list[str],
               shape: Callable[[str, object], object] | None = None) -> Json:
    out: Json = {}
    for key, value in (section if isinstance(section, dict) else {}).items():
        secret = bool(SECRET_KEY.search(str(key)))
        shaped = _DROP if secret or key not in allowed else (
            shape(key, value) if shape else value)
        if shaped is _DROP:
            _collect_strings(value, dropped, secret)
            continue
        if shaped != value:
            _collect_strings(value, dropped)
        out[key] = shaped
    return cast(Json, clean_value(out, dropped))  # a dict cleans to a dict



def _attr_shape(key: str, value: object) -> object:
    return ATTRIBUTE_SHAPES[key](value)


def sanitise(raw: Json, conf: frozenset[str], dropped: list[str]) -> Json:
    """The export payload cut down to the allowlist.

    ``dropped`` collects every string removed, so the caller can prove none
    of them survived anywhere else in the payload.
    """
    out = dict(raw)
    entry = dict(raw["entry"])
    entry["data"] = _keep_keys(entry.get("data"), conf, dropped, _entry_shape)
    entry["options"] = _keep_keys(entry.get("options"), conf, dropped, _entry_shape)
    out["entry"] = entry
    states: Json = {}
    for entity_id, rows in raw["states"].items():
        clean_rows = []
        for updated, state, attrs, reported in rows:
            if attrs is not None:
                if isinstance(attrs, Mapping) and any(k in attrs for k, _ in PV_FORECAST_SPELLING):
                    pv_rows, pv_unit, pv_kind, pv_err = parse_pv_forecast_attributes(attrs)
                    if pv_rows is not None:
                        attrs = dict(attrs)
                        attrs["forecast"] = [
                            {"start": s.isoformat(),
                             **({"end": e.isoformat()} if e is not None else {}),
                             "value": v}
                            for s, e, v in pv_rows
                        ]
                        attrs["forecast_unit"] = pv_unit
                        attrs["forecast_kind"] = pv_kind
                attrs = _keep_keys(attrs, ATTRIBUTE_KEYS, dropped, _attr_shape)
            # A state's text is judged by the closing ``clean_value``, as every string is.
            clean_rows.append([updated, state, attrs, reported])
        states[entity_id] = clean_rows
    out["states"] = states
    return cast(Json, clean_value(out, dropped))  # a dict cleans to a dict


class Credential(str):
    """A dropped value that sat under a credential-named key: its copy in a kept
    string is dropped too, and a copy as a number refuses the document."""


def _collect_strings(node: object, into: list[str], secret: bool = False) -> None:
    """Collect what was dropped: every value under a credential-named key, as a
    ``Credential`` the leak check must not find again, and every string that
    fails ``text_ok`` elsewhere, counted only.
    A plain label dropped only for sitting under an unlisted key ("Hot water",
    a friendly name) may legitimately appear elsewhere, so it is not collected."""
    if isinstance(node, bool) or node is None:
        return
    if isinstance(node, (str, int, float)):
        text = str(node)
        if text and secret:
            into.append(Credential(text))
        elif text and isinstance(node, str) and not text_ok(node):
            into.append(text)
    elif isinstance(node, dict):
        for key, value in node.items():
            _collect_strings(value, into, secret or bool(SECRET_KEY.search(str(key))))
    elif isinstance(node, list):
        for value in node:
            _collect_strings(value, into, secret)


def _no_credential(value: object) -> bool:
    """Nothing a credential-named key can leak: empty, or a bool -- a flag such as
    ``tibber_reauth_started``, which ``_collect_strings`` skips too (D15-s1-04)."""
    return isinstance(value, bool) or value in (None, "", [], {})


def _too_precise(key: str, value: object) -> int | None:
    """A coordinate's decimal places when it holds more than may leave, else ``None``."""
    places = json_decimal_places(value) if _is_coordinate(key) else None
    return places if places is not None and places > MAX_COORDINATE_DECIMALS else None


def _walk(node: object, path: str, found: list[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else str(key)
            if SECRET_KEY.search(str(key)) and not _no_credential(value):
                found.append(f"{here}: a credential-named key carries a value")
            if places := _too_precise(key, value):
                found.append(f"{here}={value!r}: {places} decimals")
            if value is None or structured(key, value) != value:
                _walk(value, here, found)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            _walk(value, f"{path}[{i}]", found)
    elif isinstance(node, str) and not text_ok(node):
        found.append(f"{path}: " + ("an address-like token (a word, then a house number)"
                                    if ADDRESS.search(node) else "text outside the allowlist"))


def violations(payload: object, conf: frozenset[str] | None = None) -> list[str]:
    """Every place ``payload`` breaks a shape rule; ``refusals`` adds the mask's,
    and empty there means committable.

    Without ``conf`` the entry's keys are judged by shape only; ``check_file``
    always passes the installed allowlist.
    """
    found: list[str] = []
    _walk(payload, "", found)
    if not isinstance(payload, dict):
        return found
    return found + _entry_violations(payload.get("entry") or {}, conf) + _state_violations(
        payload.get("states") or {})


def _entry_violations(entry: Json, conf: frozenset[str] | None) -> list[str]:
    found = []
    for section in ("data", "options"):
        block = entry.get(section) or {}
        for key in block:
            if (conf is not None and key not in conf) or not KEY.match(str(key)):
                found.append(f"entry.{section}.{key}: not an entry key of this integration")
            elif _entry_shape(key, block[key]) != block[key]:
                found.append(f"entry.{section}.{key}: " + (
                    "must hold entity ids only" if re.search(r"_entit(y|ies)$", key)
                    else "free text"))
    return found


def _state_violations(states: Json) -> list[str]:
    found = []
    for entity_id, rows in states.items():
        if not ENTITY_ID.match(str(entity_id)):
            found.append(f"states.{entity_id}: not an entity id")
        for i, row in enumerate(rows if isinstance(rows, list) else []):
            attrs = row[2] if isinstance(row, list) and len(row) > 2 else None
            if attrs is None:
                continue
            if not isinstance(attrs, dict):
                found.append(f"states.{entity_id}[{i}]: attributes are not an object")
                continue
            for key in attrs:
                if key not in ATTRIBUTE_KEYS:
                    found.append(f"states.{entity_id}[{i}].{key}: attribute outside the allowlist")
                elif _attr_shape(key, attrs[key]) != attrs[key]:
                    found.append(f"states.{entity_id}[{i}].{key}: not the shape this attribute has")
    return found


def _carries_less(held: object, kept: object) -> bool:
    """Whether ``kept``, the document's copy of ``held``, lacks a part of it."""
    if kept is None:
        return held not in (None, "", [], {}, ())
    if isinstance(kept, dict):
        return any(_carries_less(value, kept.get(key)) for key, value in cast(Json, held).items())
    return isinstance(kept, list) and (
        len(cast("list[Any]", held)) != len(kept) or any(map(_carries_less, cast("list[Any]", held), kept)))


def withheld(entry: Json, doc: Json, conf: frozenset[str]) -> list[str]:
    """The settings of ``entry`` that ``doc`` does not carry whole, by name and never by
    value, so a replay can say which house it is not (D15-s1-73). A key outside ``conf``
    is not this integration's, so its name is not given away either."""
    kept = doc["entry"]
    return sorted({str(key) for section in ("data", "options")
                   for key, value in (entry.get(section) or {}).items()
                   if key in conf and _carries_less(value, kept[section].get(key))})


def unstated(entity_id: str, rows: Iterable[list[Any]], live: Mapping[str, Any] | None) -> list[str]:
    """The attributes the replay reads of ``entity_id`` that no row holds: those its ``live``
    state states, or without one those its domain states (``DECLARED``)."""
    held = {key for row in rows for key, value in (row[2] or {}).items() if value is not None}
    wanted = set(DECLARED.get(entity_id.split(".", 1)[0], ())) if live is None else {
        key for key in ATTRIBUTE_KEYS if live.get(key) not in (None, "", [], ())
    } | {"forecast" for name, _spec in PV_FORECAST_SPELLING if live.get(name)}
    return sorted(wanted - held)


def _cut_series(before: Json, after: Json) -> set[str]:
    """The price series of ``before`` that ``after`` holds with fewer rows."""
    return {key for key, shape in ATTRIBUTE_SHAPES.items() if shape is _series and isinstance(before.get(key), list)
            and len(_series_rows(before[key])) > len(after.get(key) or ())}


def _lacking(eid: str, held: list[list[Any]], kept: list[list[Any]], live: Mapping[str, Any] | None) -> list[str]:
    """The attributes of a mapped entity that its ``kept`` rows do not state, or hold cut short."""
    return sorted({*unstated(eid, kept, live)}.union(
        *(_cut_series(before[2], after[2]) for before, after in zip(held, kept) if before[2])))


def unread(raw: Json, sealed: Json, live: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """What ``sealed`` lacks of the states it was made from, by entity. ``states`` and
    ``options``: ``raw``, the masked document, held a state or a select's option that the
    rules for text refused. ``unrecorded``: mapped, and the recorder gave no row.
    ``attributes``: what the replay reads and no row states, or a price series cut short.
    ``live`` holds the attributes each entity has now, under its masked id."""
    rows = [(eid, before, after) for eid, held in raw["states"].items()
            for before, after in zip(held, sealed["states"][eid])]
    lacking = {eid: _lacking(eid, raw["states"][eid], kept, live.get(eid))
               for eid in sealed["inputs"] if (kept := sealed["states"].get(eid))}
    return {"states": sorted({eid for eid, before, after in rows if _carries_less(before[1], after[1])}),
            "options": sorted({eid for eid, before, after in rows
                               if before[2] and _carries_less(before[2].get("options"), after[2].get("options"))}),
            "unrecorded": [eid for eid in sealed["inputs"] if not sealed["states"].get(eid)],
            "attributes": {eid: keys for eid, keys in lacking.items() if keys}}


def with_declared(entity_id: str, rows: Iterable[list[Any]], live: Mapping[str, Any] | None) -> list[list[Any]]:
    """``state_rows``' rows of ``entity_id`` with what it declares of itself (``DECLARED``) as
    ``live`` states it, on each row that carries attributes and lacks it. The recorder never
    stores it: a mode word can be read only beside its options, and a set-point be written
    only on its own step and inside its own range (D15-s3-03)."""
    said = {key: list(value) if isinstance(value, tuple) else value
            for key in DECLARED.get(entity_id.split(".", 1)[0], ())
            if (value := (live or {}).get(key)) not in (None, "", [], ())}
    return [[updated, state, {**attrs, **{key: value for key, value in said.items() if attrs.get(key) in (None, [])}}
             if isinstance(attrs, Mapping) else attrs, reported] for updated, state, attrs, reported in rows]


# --- building the document ----------------------------------------------------


def mapped_entities(node: object) -> set[str]:
    """Every value in the entry spelled like an entity id, at any depth."""
    found: set[str] = set()
    if isinstance(node, str) and ENTITY_ID.match(node):
        found.add(node)
    elif isinstance(node, dict):
        for value in node.values():
            found |= mapped_entities(value)
    elif isinstance(node, list):
        for value in node:
            found |= mapped_entities(value)
    return found


def state_rows(records: Iterable[tuple[Any, Any, Any, Any]]) -> list[list[Any]]:
    """``[updated, state, attributes | None, reported | None]`` rows of
    ``(updated, state, attributes, reported)`` records, oldest first.

    Attributes are written only when they differ from the previous row's, so
    a thermometer's unchanged unit is not repeated a thousand times a day.
    """
    rows: list[list[Any]] = []
    last_attrs: object = object()
    for updated, state, attrs, reported in records:
        row = [updated, state, None, reported]
        if attrs != last_attrs:
            row[2] = attrs
            last_attrs = attrs
        rows.append(row)
    return rows


# --- masking every entity id ---------------------------------------------------


def _role_claims(entry: Json, conf: frozenset[str] | None) -> Iterable[tuple[object, str]]:
    """``(value, role)`` for every entry value that may name an id, options before
    data, keys in order: with ``conf`` only the keys ``sanitise`` keeps, each
    through ``_entry_shape`` as ``sanitise`` shapes it, so the roles agree with those ``_unmasked``
    re-derives from the sanitised entry, where a dropped key or item is gone."""
    for section in ("options", "data"):
        block = entry.get(section)
        for key, value in sorted(block.items() if isinstance(block, dict) else ()):
            if conf is not None and (key not in conf or SECRET_KEY.search(str(key))):
                continue
            if conf is not None:
                # the one predicate ``sanitise`` applies; a _DROP it returns is no str,
                # so the consumer's id test passes it over
                value = _entry_shape(str(key), value)
            role = re.sub(r"_entit(y|ies)$", "", str(key))
            if not isinstance(value, list):
                yield value, role
                continue
            for i, item in enumerate(value, start=1):
                yield item, f"{role}_n{i}"


def entity_roles(entry: Json, price_series_entity: str | None,
                 conf: frozenset[str] | None = None) -> dict[str, str]:
    """``{id: <domain>.<role>}`` for every id the entry holds under a key
    (``_role_claims``), then the price series as ``price``. An id keeps its first
    role; a role a second id would take leaves that id to the hash."""
    roles: dict[str, str] = {}

    def claim(eid: object, role: str) -> None:
        if isinstance(eid, str) and ENTITY_ID.match(eid) and eid not in roles:
            rid = f"{eid.split('.', 1)[0]}.{role}"
            if rid not in roles.values():
                roles[eid] = rid

    for value, role in _role_claims(entry, conf):
        claim(value, role)
    for role in ("price", "price_series"):
        claim(price_series_entity, role)
    return roles


def hashed_id(entity_id: str, key: str) -> str:
    """``<domain>.e_<10 hex>``: an HMAC of the id keyed by the entry id, which the
    document does not carry, so the same install masks an id the same way every
    export and a guessed street cannot be hashed to match it."""
    digest = hmac.new(key.encode(), entity_id.encode(), hashlib.sha256).hexdigest()
    return f"{entity_id.split('.', 1)[0]}.e_{digest[:10]}"


def mask_ids(doc: Json, key: str, conf: frozenset[str] | None = None) -> Json:
    """``doc`` with every entity id, at any depth and as any dict key,
    renamed through ``entity_roles`` else ``hashed_id``: one mapping."""
    roles = entity_roles(doc.get("entry") or {}, doc.get("price_series_entity"), conf)

    def rename(node: object) -> object:
        if isinstance(node, str) and ENTITY_ID.match(node):
            return roles.get(node) or hashed_id(node, key)
        if isinstance(node, dict):
            return {rename(k): rename(v) for k, v in node.items()}
        if isinstance(node, list):
            return [rename(v) for v in node]
        return node

    return cast(Json, rename(doc))


def _entity_ids(node: object, into: set[str]) -> set[str]:
    """Every string spelled like an entity id in ``node``, a dict's keys too --
    ``states``' and any other: ``mask_ids`` renames every key it can."""
    if isinstance(node, str) and ENTITY_ID.match(node):
        into.add(node)
    elif isinstance(node, dict):
        for k, v in node.items():
            _entity_ids(k, into)
            _entity_ids(v, into)
    elif isinstance(node, list):
        for v in node:
            _entity_ids(v, into)
    return into


def _unmasked(payload: object) -> list[str]:
    """The ids in ``payload`` ``mask_ids`` did not produce: neither hashed nor the role
    the document's own entry gives them; longest first."""
    if not isinstance(payload, dict):
        return []
    roles = entity_roles(payload.get("entry") or {}, payload.get("price_series_entity"))
    return sorted((i for i in _entity_ids(payload, set())
                   if not HASHED_ID.match(i) and roles.get(i) != i), key=len, reverse=True)


def mask_violations(payload: object) -> list[str]:
    """The unmasked ids, counted and never named."""
    left = _unmasked(payload)
    if not left:
        return []
    street = sum(1 for i in left if ADDRESS.search(i.split(".", 1)[1]))
    return [f"{len(left)} entity id(s) not masked to a role or a hashed id"
            + (f", {street} holding an address-like token (a word, then a house number)"
               if street else "")]


def refusals(payload: object, conf: frozenset[str] | None = None) -> list[str]:
    """``violations`` and ``mask_violations``, each message with every unmasked id
    and address-like token in it replaced by its class: what ``seal`` refuses and
    ``--check`` prints, so a refusal never repeats what it refuses."""
    unsafe = _unmasked(payload)
    out = []
    for line in violations(payload, conf) + mask_violations(payload):
        for eid in unsafe:
            line = line.replace(eid, "<unmasked id>")
        out.append(ADDRESS.sub("<address-like token>", line))
    return out


def document(
    *, time_zone: str, window: tuple[str, str], recorder_schema: int | None,
    entry: Json, inputs: Iterable[str], published: Iterable[str],
    price_series_entity: str | None, states: dict[str, list[list[Any]]],
    conf: frozenset[str] | None = None,
) -> Json:
    """The unsanitised ``hpo-replay/1`` document, every entity id masked
    (``mask_ids``, keyed by the entry's id); ``seal`` makes it writable."""
    return mask_ids({
        "format": FORMAT,
        "time_zone": time_zone,
        "window": {"start": window[0], "end": window[1]},
        "recorder_schema": recorder_schema,
        "entry": {
            "version": entry.get("version"),
            "minor_version": entry.get("minor_version"),
            "data": entry.get("data", {}),
            "options": entry.get("options", {}),
        },
        "inputs": sorted(inputs),
        "published": sorted(published),
        "price_series_entity": price_series_entity,
        "states": states,
    }, str(entry.get("entry_id") or ""), conf)


def _copy(value: str) -> re.Pattern[str]:
    """``value`` as a whole token: not a digit or letter run's middle, so a
    dropped ``4829137`` is no copy inside ``14829137.5``."""
    return re.compile(rf"(?<![A-Za-z0-9]){re.escape(value)}(?![A-Za-z0-9])")


_ROW_FIELDS = ("updated", "state", "attributes", "reported")


def _scan(node: object, path: str, found: dict[str, set[int]],
          creds: list[re.Pattern[str]]) -> object:
    """``node`` with each kept string holding a credential's copy nulled, and
    ``found`` the place of every copy that cannot be dropped (a number, a key)
    -- the place only. An ISO time is never a copy: a credential that reads
    like a date fragment ("2026-10") sits inside every timestamp by chance.
    Text dropped for its shape alone is not searched: a string holding it
    breaks the same shape rule, so ``sanitise`` dropped that string too."""
    if path == "states" and isinstance(node, dict):
        return {eid: [[_scan(cell, f"states[{eid}].{field}", found, creds)
                       for field, cell in zip(_ROW_FIELDS, row)]
                      if isinstance(row, list) else row for row in (rows or [])]
                for eid, rows in node.items()}
    if isinstance(node, dict):
        for key in node:
            _hit(str(key), f"{path or '<top>'}: a key", found, creds)
        return {k: _scan(v, f"{path}.{k}" if path else str(k), found, creds)
                for k, v in node.items()}
    if isinstance(node, list):
        return [_scan(v, f"{path}[]", found, creds) for v in node]
    return _scan_leaf(node, path, found, creds)


def _scan_leaf(node: object, path: str, found: dict[str, set[int]],
               creds: list[re.Pattern[str]]) -> object:
    if isinstance(node, str) and not ISO_TIME.match(node) and any(c.search(node) for c in creds):
        return None
    if isinstance(node, (int, float)) and not isinstance(node, bool):
        _hit(json.dumps(node), path, found, creds)
    return node


def _hit(text: str, place: str, found: dict[str, set[int]],
         copies: list[re.Pattern[str]]) -> None:
    for i, copy in enumerate(copies):
        if copy.search(text):
            found.setdefault(place, set()).add(i)


def seal(raw: Json, conf: frozenset[str]) -> Json:
    """``raw`` sanitised, every string holding a copy of a dropped value dropped
    too; ``Refused`` when a copy survives where it cannot be dropped (a number,
    a key) -- naming its place, never the value -- or the result still breaks a
    rule of ``refusals``, an unmasked id or an address-like token among them."""
    dropped: list[str] = []
    clean = sanitise(raw, conf, dropped)
    creds = sorted({str(s) for s in dropped if isinstance(s, Credential)
                    and len(s) >= LEAK_MIN_CHARS and s.lower() not in STATE_WORDS})
    found: dict[str, set[int]] = {}
    clean = cast(Json, _scan(clean, "", found, [_copy(v) for v in creds]))
    if found:
        raise Refused(
            f"refusing to write: {len(set().union(*found.values()))} dropped "
            "credential value(s) survive elsewhere in the payload, at "
            + ", ".join(sorted(found)[:8]))
    left = refusals(clean, conf)
    if left:
        raise Refused("refusing to write: " + "; ".join(left[:5]))
    return clean
