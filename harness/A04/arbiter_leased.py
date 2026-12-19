#!/usr/bin/env python3
"""A04 / D5 C1: pump_arbiter._leased's docstring against _leased, executed.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
The docstring: "``duty``, or ``None`` once a hot-water-only stretch outlives its lease."
Drive: a hot-water-only stretch begun 3 h ago (past LEASE_MINUTES and COLD_LEASE_MINUTES), at
0 °C outdoors, in two houses: one under the plan's room temperature, one above it.
Key of the count: an outlived stretch for which _leased returns something other than None
(the docstring's answer) -- counted over the two houses.
Null control: the stretch inside its lease (30 min ago, LEASE_MINUTES 90): the docstring says
``duty`` and _leased returns ``duty`` in both houses (null_mismatches=0).
"""
import argparse, os, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, "tests", "hastub"))

from custom_components.heatpump_optimizer import pump_arbiter as pa  # noqa: E402

now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
plan = SimpleNamespace(timestamps=[now - timedelta(minutes=5)], optimal_setpoints=[21.0])


def run(room_c: float, since_min: float) -> object:
    inp = SimpleNamespace(state=SimpleNamespace(outdoor_temperature=0.0, room_temperature=room_c),
                          plan=plan, room_c=lambda: room_c)
    held = SimpleNamespace(dhw_since=now - timedelta(minutes=since_min))
    return pa._leased(inp, held, "dhw", now)


outlived = {room: run(room, 180.0) for room in (20.0, 23.0)}
inside = {room: run(room, 30.0) for room in (20.0, 23.0)}
mism = sum(v is not None for v in outlived.values())
null = sum(v != "dhw" for v in inside.values())
print(f"# outlived lease: {outlived}; inside lease: {inside}")
print(f"RESULT outlived_not_none={mism}")
print(f"RESULT null_mismatches={null}")
