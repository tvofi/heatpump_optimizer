"""The heat pump's COP law pieces the nameplate curve and a user map share.

Outside request #4002 (Markus8510): a performance map, outdoor x supply ->
COP, measured or taken from a datasheet, replaces the nameplate curve and the
flow-lift factor when the user enters one. This module owns the map's parse,
its validation, its fingerprint and its interpolation, and the Carnot lift
ratio that :meth:`ThermalModel.flow_lift_factor`, the batch twin and the map's
above-range rule all compute. No ``homeassistant`` import: the options flow
and ``thermal_model`` call in.

Interpolation is bilinear on the rectilinear grid, written once as
elementwise numpy so the scalar law (a 0-d input) and the batch twin (one row
per tank) run the same float operations. Outside the grid, outdoor is held at
the edge column, and supply below the bottom row at the bottom row. Supply above
the top row pays the Carnot ratio of the supply to the top row on the top row's
COP. That ratio is taken at one fixed outdoor, so a flat top row stays flat in
outdoor: a ratio varying with outdoor falls as the weather warms. No figure
passes the Carnot COP at its own supply and outdoor, which is convex in supply:
a line between two points under it can run over it.
"""

from __future__ import annotations

import hashlib
import logging
import math
import re
from dataclasses import dataclass
from functools import cached_property
from collections.abc import Callable
from typing import Any, TypedDict

import numpy as np

# Validation bounds of a map's axes and values: a map row outside these is a
# typo or a unit slip (Fahrenheit, a percentage), never a heat pump.
MAP_POINTS_MIN = 2
MAP_POINTS_MAX = 16
MAP_OUTDOOR_RANGE_C = (-40.0, 40.0)
MAP_SUPPLY_RANGE_C = (20.0, 80.0)
MAP_COP_RANGE = (1.0, 10.0)
# The lift ratio's floor, the nameplate law's since #776.
CARNOT_RATIO_FLOOR = 0.25

# The options flow's error keys, one per refusal (strings.json, translations).
ERROR_INVALID = "cop_map_invalid"
ERROR_RAGGED = "cop_map_ragged"
ERROR_POINTS = "cop_map_points"
ERROR_AXIS_ORDER = "cop_map_axis_order"
ERROR_OUTDOOR_RANGE = "cop_map_outdoor_range"
ERROR_SUPPLY_RANGE = "cop_map_supply_range"
ERROR_COP_RANGE = "cop_map_cop_range"
ERROR_ABOVE_CARNOT = "cop_map_above_carnot"
ERROR_INVERTED = "cop_map_inverted"

_LOGGER = logging.getLogger(__name__)
_SEPARATORS = re.compile(r"[;\t ]+")
#: The thermal store's key for the law its learned COP scale is a ratio to:
#: a map's fingerprint, written only under a map (absent is the nameplate).
ANCHOR_KEY = "cop_law_anchor"


class CopMapError(ValueError):
    """A map text the parser refuses; ``key`` is the options flow's error key."""

    def __init__(self, key: str) -> None:
        super().__init__(key)
        self.key = key


@dataclass(frozen=True)
class CopMap:
    """A validated performance map.

    ``cop[j][i]`` is the COP at ``supply_c[j]`` and ``outdoor_c[i]``.
    ``includes_defrost`` declares whether the values already carry the
    frosting band's defrost losses (an EN 14511 table or a measured map do),
    in which case the learned defrost derate is not applied on top.
    """

    outdoor_c: tuple[float, ...]
    supply_c: tuple[float, ...]
    cop: tuple[tuple[float, ...], ...]
    includes_defrost: bool = True

    @cached_property
    def grid(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The axes and values as arrays, built once per map."""
        return (np.asarray(self.outdoor_c, dtype=float), np.asarray(self.supply_c, dtype=float),
                np.asarray(self.cop, dtype=float))

    @cached_property
    def fingerprint(self) -> str:
        """12 hex of a sha256 over the canonical axes, values and the defrost
        property: the learned COP scale is a ratio to the law it learned on,
        so a different fingerprint re-anchors it."""
        canon = "o=%s;s=%s;c=%s;d=%d" % (
            ",".join(map(repr, self.outdoor_c)), ",".join(map(repr, self.supply_c)),
            "|".join(",".join(map(repr, row)) for row in self.cop), int(self.includes_defrost))
        return hashlib.sha256(canon.encode()).hexdigest()[:12]


def _row_values(line: str) -> list[float]:
    tokens = [t for t in _SEPARATORS.split(line.strip()) if t]
    try:
        values = [float(t.replace(",", ".").replace("−", "-")) for t in tokens]
    except ValueError as err:
        raise CopMapError(ERROR_INVALID) from err
    if not all(np.isfinite(values)):
        raise CopMapError(ERROR_INVALID)
    return values


def parse_map(text: str, includes_defrost: bool = True, stored: bool = False) -> CopMap | None:
    """The map a text describes, ``None`` for an empty text.

    The first non-blank line is the outdoor axis in °C; each following line is
    a supply °C then one COP per outdoor point. ``;``, tab or spaces separate,
    a decimal comma reads as a point, and a line starting ``#`` is a comment.
    Raises :class:`CopMapError` naming the first refusal. ``stored``: a map
    saved before the upside-down check stays in force until it is saved again.
    """
    lines = [ln for ln in str(text or "").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return None
    outdoor = _row_values(lines[0])
    rows = [_row_values(ln) for ln in lines[1:]]
    if any(len(r) != len(outdoor) + 1 for r in rows):
        raise CopMapError(ERROR_RAGGED)
    supply = [r[0] for r in rows]
    key = _grid_refusal(outdoor, supply, [r[1:] for r in rows])
    if key is not None and not (stored and key == ERROR_INVERTED):
        raise CopMapError(key)
    return CopMap(tuple(outdoor), tuple(supply), tuple(tuple(r[1:]) for r in rows), bool(includes_defrost))


def carnot_cop(supply_c: Any, outdoor_c: float) -> Any:
    """Ideal Carnot heating COP for ``supply_c`` over ``outdoor_c``, elementwise
    in supply; ``inf``, no bound, where the lift is not positive or not finite."""
    with np.errstate(invalid="ignore"):  # an infinite pair has no lift, and so no bound
        lift = np.subtract(supply_c, outdoor_c)
    return np.divide(np.add(supply_c, 273.15), lift, out=np.full(lift.shape, math.inf),
                     where=(lift > 0.0) & np.isfinite(lift))[()]


def derated_cop(cop: Any, factor: Any) -> Any:
    """``cop * factor`` floored at the resistive bound 1.0 wherever ``cop >= 1.0``."""
    prod = cop * factor
    if type(cop) in (int, float) and type(factor) in (int, float):
        return 1.0 if cop >= 1.0 and prod < 1.0 else prod
    return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]


def derated_factor(cop: Any, factor: Any) -> Any:
    """:func:`derated_cop` per unit of ``cop``: ``factor`` itself, bit for
    bit, wherever the resistive bound does not bind."""
    return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]


def _grid_refusal(outdoor: list[float], supply: list[float], values: list[list[float]]) -> str | None:
    """The first rule a rectangular grid breaks, as its error key, or ``None``."""
    if not all(MAP_POINTS_MIN <= len(axis) <= MAP_POINTS_MAX for axis in (outdoor, supply)):
        return ERROR_POINTS
    if any(b <= a for axis in (outdoor, supply) for a, b in zip(axis, axis[1:])):
        return ERROR_AXIS_ORDER
    for key, axis, bounds in ((ERROR_OUTDOOR_RANGE, outdoor, MAP_OUTDOOR_RANGE_C),
                              (ERROR_SUPPLY_RANGE, supply, MAP_SUPPLY_RANGE_C),
                              (ERROR_COP_RANGE, [v for row in values for v in row], MAP_COP_RANGE)):
        if not all(bounds[0] <= v <= bounds[1] for v in axis):
            return key
    return _physics_refusal(outdoor, supply, values)


def _physics_refusal(outdoor: list[float], supply: list[float], values: list[list[float]]) -> str | None:
    """The refusal of a well-formed grid no heat pump can have, or ``None``."""
    for s, row in zip(supply, values):
        for o, v in zip(outdoor, row):
            if v > carnot_cop(s, o):
                return ERROR_ABOVE_CARNOT
    # A table typed upside down: the hottest supply above the coolest at every
    # outdoor. One column may stand so in a measured map, and a frosting band
    # can lower a warmer column, so neither of those is refused.
    if all(hottest > coolest for coolest, hottest in zip(values[0], values[-1])):
        return ERROR_INVERTED
    return None


def map_errors(text: Any, field: str) -> dict[str, str]:
    """The options flow's verdict on a map text (#4002): the refusal's error
    key on ``field``, empty for a map that parses or for none. A text the law
    would refuse is named at save, not priced as the nameplate unseen."""
    try:
        parse_map(text)
    except CopMapError as err:
        return {field: err.key}
    return {}


def map_from_config(text: Any, includes_defrost: Any) -> CopMap | None:
    """The configured map, or ``None`` when unset or unparseable (never a guess)."""
    try:
        return parse_map(text if isinstance(text, str) else "", bool(includes_defrost), stored=True)
    except CopMapError:
        return None


def carnot_ratio(rating_c: float, t_out_c: float, flow_c: Any, ref_c: float, maximum: Callable[..., Any] = np.maximum) -> Any:
    """The Carnot COP at ``flow_c`` over the one at ``ref_c``, floored at
    :data:`CARNOT_RATIO_FLOOR`: the one lift ratio of the scalar law
    (``maximum=max``), the batch twin and the map's above-range rule, which
    are elementwise in ``flow_c``. The callers apply their own rule for a
    flow at or below ``ref_c``.

    The ratio of two Carnot COPs falls as outdoor rises. Past the nameplate
    rating ``rating_c`` that drop outruns the 2.5 %/K curve and inverts COP
    (#776), so the outdoor the ratio sees is capped there; colder is
    unchanged. The nameplate factor's own 0.3 floor pins it below
    ``rating_c - (1.0 - 0.3) / 0.025``, and a pinned factor cannot outrun the
    ratio's fall either. So the cap has a floor: inside the floored band the
    ratio is frozen at the band's edge (#928), which leaves the product flat
    there. Edit this together with the factor line in
    ``ThermalModel._cop_law`` if the floor or the slope ever changes.
    """
    low = rating_c - (1.0 - 0.3) / 0.025
    t_out = (low if t_out_c < low else rating_c if t_out_c > rating_c else t_out_c) + 273.15
    # A minimum lift of 1 K keeps this finite as outdoor approaches the flow.
    flow_k = flow_c + 273.15
    carnot_flow = flow_k / maximum(flow_k - t_out, 1.0)
    carnot_ref = (ref_c + 273.15) / max(ref_c + 273.15 - t_out, 1.0)
    return maximum(CARNOT_RATIO_FLOOR, carnot_flow / carnot_ref)


def map_cop(cop_map: CopMap, outdoor_c: float, supply_c: Any, lift_outdoor_c: float) -> Any:
    """The map's COP at ``outdoor_c`` and ``supply_c`` (elementwise in supply).

    Bilinear inside the grid; outdoor held at the edge columns; supply held at
    the bottom row below it. Above the top row, the top row's COP times
    :func:`carnot_ratio` of the supply to the top row's supply, taken at the
    rating outdoor ``lift_outdoor_c``, the ratio's own cap. Never above
    :func:`carnot_cop`, and the resistive 1.0 where an input is not finite.
    """
    xo, ys, z = cop_map.grid
    o = np.clip(outdoor_c, xo[0], xo[-1])
    known = np.isfinite(supply_c) & np.isfinite(outdoor_c)
    s = np.where(known, supply_c, ys[0])
    sc = np.clip(s, ys[0], ys[-1])
    i = np.clip(np.searchsorted(xo, o, side="right") - 1, 0, len(xo) - 2)
    j = np.clip(np.searchsorted(ys, sc, side="right") - 1, 0, len(ys) - 2)
    wo = (o - xo[i]) / (xo[i + 1] - xo[i])
    ws = (sc - ys[j]) / (ys[j + 1] - ys[j])
    low = z[j, i] * (1.0 - wo) + z[j, i + 1] * wo
    high = z[j + 1, i] * (1.0 - wo) + z[j + 1, i + 1] * wo
    value = low * (1.0 - ws) + high * ws
    above = s > ys[-1]
    if np.any(above):
        value = np.where(above, value * carnot_ratio(lift_outdoor_c, lift_outdoor_c, s, float(ys[-1])), value)
    value = np.where(known, np.minimum(value, carnot_cop(s, outdoor_c)), 1.0)
    return value[()]  # a 0-d input reads back as a numpy scalar, as the nameplate law's


def law_anchor(cop_map: CopMap | None) -> str | None:
    """The COP law a learned scale is a ratio to: the map's fingerprint, ``None`` for the nameplate."""
    return None if cop_map is None else cop_map.fingerprint


class CopBasis(TypedDict, total=False):
    """The learning view's COP basis keys (``payload.LearningView`` declares them too)."""

    cop_basis: str


def basis_view(cop_map: CopMap | None) -> CopBasis:
    """The learning view's COP basis: ``map`` under a map, nothing on the nameplate,
    so a nameplate install's published payload is as it was."""
    if cop_map is None:
        return {}
    return {"cop_basis": "map"}


def anchor_entry(cop_map: CopMap | None) -> dict[str, str]:
    """The store's anchor entry: written only under a map, so a nameplate store stays as it was."""
    return {} if cop_map is None else {ANCHOR_KEY: cop_map.fingerprint}


def law_moved(stored: Any, cop_map: CopMap | None) -> bool:
    """Whether a stored learner payload learned its COP scale on another law than ``cop_map``'s.

    The scale is a ratio to the law in force, and no law maps one base onto
    another, so a payload from another law restarts it rather than re-expressing it.
    """
    return bool(stored.get(ANCHOR_KEY) != law_anchor(cop_map))


def priced(params: Any, outdoor_c: float, supply_c: Any, tank: bool, derate: Callable[[], float]) -> Any:
    """The COP law under ``params.cop_map``, scalar (0-d) or per tank.

    The map replaces the nameplate factor and the flow lift. The learned
    ``cop_scale`` multiplies it. The learned defrost derate, read by ``derate``,
    multiplies it only when one is learned and the map declares no defrost. The product is held
    under the Carnot COP, which a learned scale could carry it past, and the
    resistive floor of 1.0 holds as on the nameplate law.
    ``supply_c`` ``None`` prices the reference flow; a store's water (``tank``)
    is floored at it first, so a cold tank earns no boost (D2-s2-01), while a
    curve flow below it is the machine's own supply and reads the lower rows.
    """
    ref = params.cop_flow_reference_temp
    if supply_c is None:
        supply_c = ref
    elif tank:
        supply_c = np.fmax(supply_c, ref)
    cop = map_cop(params.cop_map, outdoor_c, supply_c, params.cop_reference_temp) * params.cop_scale
    if params.defrost_derate is not None and not params.cop_map.includes_defrost:
        cop = cop * derate()
    return np.maximum(np.minimum(cop, carnot_cop(supply_c, outdoor_c)), 1.0)


def map_lift(params: Any, outdoor_c: float, supply_c: float) -> float:
    """The map's COP at ``supply_c`` over its COP at the reference flow: the
    health watch's lift normalisation under a map (#1067)."""
    m, rating = params.cop_map, params.cop_reference_temp
    return float(map_cop(m, outdoor_c, supply_c, rating) / map_cop(m, outdoor_c, params.cop_flow_reference_temp, rating))


def scale_key(stored: Any, cop_map: CopMap | None, key: str) -> str | None:
    """The key a stored learned COP scale is read from: ``key``, or ``None``
    where the payload learned it on another law (:func:`law_moved`), so the
    scale starts at the configured one with no samples. Logs the restart."""
    if not law_moved(stored, cop_map):
        return key
    _LOGGER.info("The COP law changed (performance map); the learned COP scale starts again")
    return None


#: The curve a COP-health baseline bucket was judged on, by its stored key's
#: suffix. "4" is a pre-v5.3.0 space-curve bucket and is kept as one; "4:dhw"
#: is the hot-water curve's own baseline. "4:lift" is the space baseline
#: normalised by the nameplate lift (#1067) and "4:maplift" by a map's own
#: ratio (#4002), so no baseline mixes two normalisations. A COP sensor's
#: samples keep their own of each (:func:`sensor_curve`), so none mixes a
#: heat meter's ratio with the sensor's either.
_BASELINE_CURVES: dict[str, bool | str] = {
    "": False, "dhw": True, "lift": "lift", "maplift": "maplift",
    "sensor": "sensor", "sensor:dhw": "sensor:dhw", "sensor:lift": "sensor:lift", "sensor:maplift": "sensor:maplift"}


def sensor_curve(curve: bool | str, sensor: bool) -> bool | str:
    """The baseline curve a sample on ``curve`` is kept under: ``curve`` itself, or a COP ``sensor``'s own."""
    tag = "dhw" if curve is True else curve or ""
    return curve if not sensor else f"sensor:{tag}" if tag else "sensor"


def hot_water_curve(curve: bool | str) -> bool:
    """Whether a baseline curve is a hot-water one, a heat meter's or a COP sensor's."""
    return curve is True or curve == "sensor:dhw"


def lift_curve(cop_map: CopMap | None) -> str:
    """The baseline curve of a lift-normalised watch under the law in force."""
    return "lift" if cop_map is None else "maplift"


def baseline_bucket(key: Any) -> tuple[int, bool | str]:
    """A stored baseline key as its ``(outdoor bucket, curve)``; raises
    ``ValueError`` or ``KeyError`` on a key no save wrote."""
    text, _, tag = str(key).partition(":")
    return int(text), _BASELINE_CURVES[tag]


def baseline_key(bucket: tuple[int, bool | str]) -> str:
    """:func:`baseline_bucket`'s inverse: the key the store keeps a bucket under."""
    return f"{bucket[0]}:{'dhw' if bucket[1] is True else bucket[1]}" if bucket[1] else str(bucket[0])
