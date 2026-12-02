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
the edge column and supply below the bottom row at the bottom row; supply above
the top row pays the Carnot ratio of the supply to the top row on the top row's
COP, with the ratio taken at one fixed outdoor so a flat top row stays flat in
outdoor (a ratio varying with outdoor falls as the weather warms).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from functools import cached_property
from typing import Any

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


def _numbers(line: str) -> list[float]:
    tokens = [t for t in _SEPARATORS.split(line.strip()) if t]
    try:
        values = [float(t.replace(",", ".").replace("−", "-")) for t in tokens]
    except ValueError as err:
        raise CopMapError(ERROR_INVALID) from err
    if not all(np.isfinite(values)):
        raise CopMapError(ERROR_INVALID)
    return values


def _within(values: Any, bounds: tuple[float, float]) -> bool:
    return all(bounds[0] <= v <= bounds[1] for v in values)


def parse_map(text: str, includes_defrost: bool = True) -> CopMap | None:
    """The map a text describes, ``None`` for an empty text.

    The first non-blank line is the outdoor axis in °C; each following line is
    a supply °C then one COP per outdoor point. ``;``, tab or spaces separate,
    a decimal comma reads as a point, and a line starting ``#`` is a comment.
    Raises :class:`CopMapError` naming the first refusal.
    """
    lines = [ln for ln in str(text or "").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return None
    outdoor = _numbers(lines[0])
    rows = [_numbers(ln) for ln in lines[1:]]
    if any(len(r) != len(outdoor) + 1 for r in rows):
        raise CopMapError(ERROR_RAGGED)
    supply = [r[0] for r in rows]
    if not (MAP_POINTS_MIN <= len(outdoor) <= MAP_POINTS_MAX and MAP_POINTS_MIN <= len(supply) <= MAP_POINTS_MAX):
        raise CopMapError(ERROR_POINTS)
    if any(b <= a for a, b in zip(outdoor, outdoor[1:])) or any(b <= a for a, b in zip(supply, supply[1:])):
        raise CopMapError(ERROR_AXIS_ORDER)
    if not _within(outdoor, MAP_OUTDOOR_RANGE_C):
        raise CopMapError(ERROR_OUTDOOR_RANGE)
    if not _within(supply, MAP_SUPPLY_RANGE_C):
        raise CopMapError(ERROR_SUPPLY_RANGE)
    if not all(_within(r[1:], MAP_COP_RANGE) for r in rows):
        raise CopMapError(ERROR_COP_RANGE)
    return CopMap(tuple(outdoor), tuple(supply), tuple(tuple(r[1:]) for r in rows), bool(includes_defrost))


def map_problem(text: str) -> str | None:
    """The options flow's verdict on a map text: an error key, or ``None``."""
    try:
        parse_map(text)
    except CopMapError as err:
        return err.key
    return None


def map_from_config(text: Any, includes_defrost: Any) -> CopMap | None:
    """The configured map, or ``None`` when unset or unparseable (never a guess)."""
    try:
        return parse_map(text if isinstance(text, str) else "", bool(includes_defrost))
    except CopMapError:
        return None


def carnot_ratio(t_out_c: Any, flow_c: Any, ref_c: float) -> Any:
    """The Carnot COP at ``flow_c`` over the one at ``ref_c``, both from
    ``t_out_c``, floored at :data:`CARNOT_RATIO_FLOOR`; elementwise in
    ``flow_c``. A minimum lift of 1 K keeps it finite as outdoor approaches
    the flow. The callers apply their own outdoor clip and their own rule for
    a flow at or below ``ref_c``."""
    t_out = t_out_c + 273.15
    carnot_flow = (flow_c + 273.15) / np.maximum(flow_c + 273.15 - t_out, 1.0)
    carnot_ref = (ref_c + 273.15) / max(ref_c + 273.15 - t_out, 1.0)
    if carnot_ref <= 1e-9:
        return 1.0
    return np.maximum(CARNOT_RATIO_FLOOR, carnot_flow / carnot_ref)


def map_cop(cop_map: CopMap, outdoor_c: float, supply_c: Any, lift_outdoor_c: float) -> Any:
    """The map's COP at ``outdoor_c`` and ``supply_c`` (elementwise in supply).

    Bilinear inside the grid; outdoor held at the edge columns; supply held at
    the bottom row below it; above the top row, the top row's COP times
    :func:`carnot_ratio` of the supply to the top row's supply, taken at
    ``lift_outdoor_c``.
    """
    xo, ys, z = cop_map.grid
    o = np.clip(outdoor_c, xo[0], xo[-1])
    s = np.asarray(supply_c, dtype=float)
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
        value = np.where(above, value * carnot_ratio(lift_outdoor_c, s, float(ys[-1])), value)
    return value[()]  # a 0-d input reads back as a numpy scalar, as the nameplate law's


def law_anchor(cop_map: CopMap | None) -> str | None:
    """The COP law a learned scale is a ratio to: the map's fingerprint, ``None`` for the nameplate."""
    return None if cop_map is None else cop_map.fingerprint


def law_moved(stored: Any, cop_map: CopMap | None) -> bool:
    """Whether a stored learner payload learned its COP scale on another law than ``cop_map``'s.

    The scale is a ratio to the law in force, and no law maps one base onto
    another, so a payload from another law restarts it rather than re-expressing it.
    """
    return stored.get(ANCHOR_KEY) != law_anchor(cop_map)
