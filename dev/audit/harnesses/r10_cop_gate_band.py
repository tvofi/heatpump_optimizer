#!/usr/bin/env python3
"""R10-COP-GATE-E (#3106): drawn power against the flow set-point between the duty gate and the ceiling.

Reads every recorded replay fixture under ``tests/replay/`` (format: each
``states[entity]`` a list of ``[last_changed, state, attrs, last_updated]``)
whose ``entry.options`` name a flow set-point and a power entity. A
set-point step counts when it lies strictly inside the band,
``pump_arbiter.FLOW_GATE_C + draw_range.GATE_TOLERANCE_K`` to the configured
ceiling (``thermal_model.configured_flow_heat_c`` on the entry's options) less ``draw_range.CEILING_TOLERANCE_K``.
It counts only when the mode entity reads space heat alone (``pump_mode.resolve`` is
``MODE_HEAT``) for the whole step: a combined or hot-water mode's draw is
not the space set-point's. Its draw is the last power reading inside the
step (the settled one), and a step with no reading is not counted.

Per fixture one ``RESULT`` line: ``steps`` (counted), ``distinct_c``
(distinct set-points among them) and, where ``distinct_c >= 3``, the fitted
``gain_kw_per_k`` (least squares), ``max_resid_kw`` (the largest departure
from that line), ``bound_kw`` and ``verdict``. The bound is #3106's decision
rule: ``draw_range.AGREE_TOLERANCE`` times the line's draw at the configured
ceiling; ``verdict=non-linear`` (a new design group) where the residual
exceeds it, ``verdict=linear`` (a recorded refusal, with the number) where it
does not. Fewer than three distinct set-points fit no line and its
curvature: ``fit=none`` and no verdict, which is also what a flat-price
recording, whose set-point never moves, must print.

    PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py [--synthetic|--self-test] [FIXTURE.json ...]

Each ``FIXTURE.json`` named is read beside the committed ones (an owner's
recording kept out of the tree). It is a replay document as above, or a
diagnostics download or bare debug bundle, whose replay half (the bundle's
``replay``, unwrapped by ``tools/replay/debug_ingest.py``'s
``unwrap_download``) is what is read. A wrapper with no readable replay half
(none collected, or the bundle not inline) prints ``steps=0`` and
``REFUSED=<reason>`` instead of a fit. Before #3106's recut it read its own
top level and printed ``steps=0 fit=none``, indistinguishable from a replay
half with no in-band step.

Null control: ``--synthetic`` adds a fixture made here, four in-band steps
drawing exactly ``0.1 kW/K`` above the gate, through the same pairing. It
must read ``distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0``, so a fixture
reading ``fit=none`` lacks the data rather than the instrument a fit. It also
adds ``synthetic-download`` (that fixture as the replay half of a diagnostics
download: the same line, the control that the wrapper is read through). It adds
``synthetic-wrapper`` (a download whose bundle has no replay half: the null,
``steps=0 REFUSED=no-replay-half``). It adds ``synthetic-bowed`` (four in-band steps
drawing more at both ends than in the middle, the shape the owner's
2026-11-14 measurement saw: ``verdict=non-linear``) and ``synthetic-flat``
(four steps at one set-point, the flat-price null: ``fit=none``).
``--self-test`` runs the five and exits 1 on any other line or a missing one.
"""
from __future__ import annotations

import glob
import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)


def steps(data: dict) -> list[tuple[float, float]]:
    from heatpump_optimizer import draw_range, pump_arbiter, pump_mode
    from heatpump_optimizer.thermal_model import configured_flow_heat_c

    opts = data.get("entry", {}).get("options", {})
    sp_id, pw_id = opts.get("space_setpoint_entity"), opts.get("heat_pump_power_entity")
    mode_id = opts.get("heat_pump_mode_entity")
    if not sp_id or not pw_id or opts.get("space_setpoint_unit", "flow") != "flow":
        return []
    states = data["states"]
    lo = pump_arbiter.FLOW_GATE_C + draw_range.GATE_TOLERANCE_K
    hi = configured_flow_heat_c(opts) - draw_range.CEILING_TOLERANCE_K
    at = lambda row: datetime.fromisoformat(row[0])  # noqa: E731
    sps = [(at(r), float(r[1])) for r in states.get(sp_id, []) if _num(r[1])]
    pws = [(at(r), float(r[1])) for r in states.get(pw_id, []) if _num(r[1])]
    modes = [(at(r), pump_mode.resolve(r[1])) for r in states.get(mode_id, [])] if mode_id else []
    out = []
    for i, (start, sp) in enumerate(sps):
        end = sps[i + 1][0] if i + 1 < len(sps) else datetime.max.replace(tzinfo=timezone.utc)
        if not lo < sp < hi:
            continue
        held = [m for t, m in modes if t <= start][-1:] + [m for t, m in modes if start < t < end]
        if held != [pump_mode.MODE_HEAT] * len(held) or not held:
            continue
        inside = [kw for t, kw in pws if start <= t < end]
        if inside:
            out.append((sp, inside[-1]))
    return out


def _ingest():
    spec = importlib.util.spec_from_file_location(
        "hpo_debug_ingest", ROOT / "tools" / "replay" / "debug_ingest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replay_half(doc: dict) -> tuple[dict | None, str | None]:
    """``(replay document, None)``, or ``(None, why)`` for a wrapper with none to read."""
    if "entry" in doc and "states" in doc:
        return doc, None
    bundle = _ingest().unwrap_download(doc)
    if "schema" not in bundle:
        return None, "not-a-bundle"
    if bundle.get("inline") is False:
        return None, "bundle-not-inline"
    replay = bundle.get("replay")
    if isinstance(replay, dict) and "entry" in replay and "states" in replay:
        return replay, None
    return None, "no-replay-half"


def line(doc: dict) -> str:
    from heatpump_optimizer.thermal_model import configured_flow_heat_c

    replay, why = replay_half(doc)
    if replay is None:
        return f"steps=0 REFUSED={why}"
    return fit(steps(replay), configured_flow_heat_c(replay.get("entry", {}).get("options", {})))


def _num(s: object) -> bool:
    try:
        float(s)  # type: ignore[arg-type]
        return True
    except (TypeError, ValueError):
        return False


def fit(points: list[tuple[float, float]], ceiling_c: float) -> str:
    from heatpump_optimizer.draw_range import AGREE_TOLERANCE

    xs = sorted({sp for sp, _ in points})
    if len(xs) < 3:
        return f"steps={len(points)} distinct_c={len(xs)} fit=none"
    n = len(points)
    mx = sum(p[0] for p in points) / n
    my = sum(p[1] for p in points) / n
    gain = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)
    resid = max(abs(y - (my + gain * (x - mx))) for x, y in points)
    bound = AGREE_TOLERANCE * (my + gain * (ceiling_c - mx))
    verdict = "non-linear" if resid > bound else "linear"
    return (f"steps={n} distinct_c={len(xs)} gain_kw_per_k={round(gain, 6)} max_resid_kw={round(resid, 6)}"
            f" bound_kw={round(bound, 6)} verdict={verdict}")


def synthetic(pairs=tuple((c, 0.1 * (c - 25.0)) for c in (30.0, 35.0, 40.0, 45.0))) -> dict:
    """Hourly set-point steps, each read ``kw`` 20 minutes in; default the linear control."""
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    sp = [[(t0 + timedelta(hours=i)).isoformat(), str(c), None, None] for i, (c, _) in enumerate(pairs)]
    pw = [[(t0 + timedelta(hours=i, minutes=20)).isoformat(), str(round(kw, 6)), None, None]
          for i, (_, kw) in enumerate(pairs)]
    return {"entry": {"options": {"space_setpoint_entity": "number.sp", "heat_pump_power_entity": "sensor.p",
                                  "heat_pump_mode_entity": "select.m", "space_setpoint_unit": "flow"}},
            "states": {"number.sp": sp, "sensor.p": pw, "select.m": [[t0.isoformat(), "Heating", None, None]]}}


def controls() -> dict[str, dict]:
    bundle = {"schema": "hpo-debug/2", "manifest": {"replay": None}}
    return {"synthetic-linear": synthetic(),
            "synthetic-download": {"home_assistant": {}, "data": {"debug": {**bundle, "replay": synthetic()}}},
            "synthetic-wrapper": {"home_assistant": {}, "data": {"debug": {**bundle, "replay": None}}},
            "synthetic-bowed": synthetic(((30.0, 2.0), (35.0, 0.5), (40.0, 0.5), (45.0, 2.0))),
            "synthetic-flat": synthetic(tuple((40.0, 1.5) for _ in range(4)))}


LINEAR = "steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0 bound_kw=0.45 verdict=linear"
SELF_TEST = {"synthetic-linear": LINEAR,
             "synthetic-download": LINEAR,
             "synthetic-wrapper": "steps=0 REFUSED=no-replay-half",
             "synthetic-bowed": "steps=4 distinct_c=4 gain_kw_per_k=0.0 max_resid_kw=0.75 bound_kw=0.1875 verdict=non-linear",
             "synthetic-flat": "steps=4 distinct_c=1 fit=none"}


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        bad, docs = 0, controls()
        for name, want in SELF_TEST.items():
            got = line(docs[name]) if name in docs else "MISSING"
            bad += got != want
            print(f"{'ok' if got == want else 'FAIL'}: {name} {got}")
        return 1 if bad else 0
    named = [a for a in sys.argv[1:] if not a.startswith("--")]
    reader = _ingest().read_download
    fixtures = {path: reader(Path(path)) for path in sorted(glob.glob("tests/replay/*.json")) + named}
    if "--synthetic" in sys.argv[1:]:
        fixtures.update(controls())
    for name, data in fixtures.items():
        print(f"RESULT {name} {line(data)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
