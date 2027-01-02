"""Which probe each of a plant's two stores reads, records and falls back on. Pure over the settings."""
from __future__ import annotations

from typing import NamedTuple

TANKS = ("dhw", "buffer")


class StoreProbes(NamedTuple):
    """Probes and fallback order for a plant's hot-water and buffer slots."""

    direct_dhw: str
    read_lower: bool
    record: tuple[str, ...]
    dhw: tuple[str, ...]
    buffer: tuple[str, ...]


def store_probes(
    one_store: bool,
    dhw_entity: str | None,
    buffer_entity: str | None,
    *,
    read_lower: bool = True,
) -> StoreProbes:
    """Single owner mapping store settings and probe IDs to read/record/fallback roles."""
    dhw_id, buf_id = dhw_entity or None, buffer_entity or None
    if not one_store:
        return StoreProbes("dhw", True, TANKS, ("dhw",), ("buffer",))
    if read_lower and dhw_id is not None and buf_id is not None and dhw_id != buf_id:
        return StoreProbes("dhw", True, TANKS, TANKS, ("buffer",))
    if dhw_id is None and buf_id is None:
        return StoreProbes("dhw", False, (), (), ())
    single = "dhw" if dhw_id is not None else "buffer"
    return StoreProbes(single, False, (single,), (single,), ("buffer",) if read_lower else (single,))
