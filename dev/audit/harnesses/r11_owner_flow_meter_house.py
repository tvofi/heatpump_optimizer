"""R11-OWNER-FLOW-METER-HEAT, item (d): does a house-circuit meter after the valve help the house learner?

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/r11_owner_flow_meter_house.py [--passes N]

Synthetic installs only; no private data. Design-branch harness: it never merges.

A replay of the house heat-loss fold (``fabric_learning.fold_house_heat_loss``
on ``ThermalModel.simulate_step``), shaped as the coordinator runs it: each
15-minute interval the learner's model is replayed from the observed state
(room, upper and lower floors, buffer and wood tank are probes; the slab is
unsensed, so the learner carries its own replayed slab, as
``_propagated_slab`` does), the residual is the fitted zone's observed minus
predicted temperature (``learned_zone_temperature``), and the scale folds.
Plant: 0 degC outdoor, the pump on for one hour and off the next, 6 kW of
heat while on; 192 steps per pass, the scale carried across passes.

The truth plant is the same model at perturbed parameters. Arms (what the
learner's replay is given):

* ``hp``    -- the heat-pump-loop meter: ``measured_heat_kw`` = the pump's heat
  (P1's input, entering at the store).
* ``house`` -- both meters: the pump's heat at the store, and the house meter's
  interval heat at the emitter node. The emitter-node input is PROTOTYPED
  here by wrapping ``_single_valve_rates`` and ``_valve_two_zone_delivery``
  (no production code): the replay first runs unforced to read the model's
  own emitter heat per stability sub-step, then again with each sub-step's
  emitter heat scaled by metered mean / modelled mean, split between
  circuits and between the two tanks in the model's own proportions, and the
  store stepped with that draw. The interval total is the meter's; the
  sub-step shape is the model's.
* ``house_only`` -- the house meter without a heat-pump-loop meter: the pump's
  heat at the store is the model's own inference (``measured_heat_kw`` None).
* ``house_flat`` -- the losing alternative: the metered mean applied flat to
  every sub-step. Printed so the reason it lost is reproducible.

Rows: R2 single-zone, 200 L buffer behind a manual valve (no secondary
source); R3 two-zone, 200 L buffer plus a 500 L wood tank behind a 4-way
valve (the owner's topology). A direct plant without buffer or valve is not
a row: both meters read the same water there, nothing enters between them.

Perturbations of the truth plant: P0 none (null control), PC true scale 1.3
(positive control), U02/U10 0.2 / 1.0 kW of water-borne heat into the store
the learner is not told of (R2: an immersion element or solar coil in the
buffer; R3: the wood fire into the wood tank), SLAB slab transfer x1.2, EDT
emitter design flow-to-zone difference x1.3.

Printed per row, perturbation and arm: ``RESULT row pert arm scale=<s>
bias=<%>``, bias the converged scale (the last pass's mean) against the true
scale, in percent. The run is void unless P0 reads 0.00 and PC +30.00 (as
scale 1.30) on the ``house`` arm of every row; exit 2 then.
"""
from __future__ import annotations

import argparse
import sys

import numpy as np

from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.fabric_learning import fold_house_heat_loss, learned_zone_temperature
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import house

DT = 0.25
STEPS = 192
OUTDOOR = 0.0
PUMP_HEAT_KW = 6.0
PUMP_ELEC_KW = 2.0

ROWS = {
    "R2": dict(two_zone=False, over=dict(
        buffer_tank_volume=200.0, mixing_valve_mode="manual")),
    "R3": dict(two_zone=True, over=dict(
        buffer_tank_volume=200.0, mixing_valve_mode="manual",
        wood_furnace_enabled=True, wood_tank_volume=500.0,
        topology_layout="two_tank_4way")),
}
PERTS = {
    "P0": {}, "PC": {"scale": 1.3}, "U02": {"unseen": 0.2}, "U10": {"unseen": 1.0},
    "SLAB": {"slab": 1.2}, "EDT": {"edt": 1.3},
}

# The prototype emitter-node input: None off, else the house meter's kW.
_HOUSE_KW: list[float | None] = [None]
# Per-sub-step forced emitter heat, consumed one per valve-law call.
_QUEUE: list[float] = []
# The truth plant's emitter heat per call, for the meter to read.
_EMITTED: list[float] = []
_real_single = tm._single_valve_rates
_real_two = tm._valve_two_zone_delivery


def _single(p, T_buf, T_slab, thermal_power, *args):
    q, dT_buf, refused = _real_single(p, T_buf, T_slab, thermal_power, *args)
    if _HOUSE_KW[0] is None:
        _EMITTED.append(float(q))
        return q, dT_buf, refused
    q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - tm.TANK_ROOM_AMBIENT_TEMP)
    c_buf = tm._buffer_capacity(p)
    q = _HOUSE_KW[0]
    dT = (thermal_power - q - q_buf_loss) / c_buf
    dt_hours = args[-1]
    cap = max(0.0, p.buffer_max_temp - T_buf) / max(dt_hours, 1e-6)
    return q, min(dT, cap), max(0.0, dT - cap) * c_buf


def _two(p, state, *args):
    q_rad, q_floor, wood_draw, q_wood_loss, c_w = _real_two(p, state, *args)
    if _HOUSE_KW[0] is None:
        _EMITTED.append(float(q_rad + q_floor))
        return q_rad, q_floor, wood_draw, q_wood_loss, c_w
    total = q_rad + q_floor
    want = _HOUSE_KW[0]
    if total <= 0.0:
        rad = p.radiator_power_fraction
        return rad * want, (1.0 - rad) * want, 0.0, q_wood_loss, c_w
    k = want / total
    return q_rad * k, q_floor * k, wood_draw * k, q_wood_loss, c_w


def _queued(fn):
    def call(*args):
        if not _QUEUE:
            return fn(*args)
        _HOUSE_KW[0] = _QUEUE.pop(0)
        try:
            return fn(*args)
        finally:
            _HOUSE_KW[0] = None
    return call


tm._single_valve_rates = _queued(_single)
tm._valve_two_zone_delivery = _queued(_two)


def _params(row: dict, pert: dict, truth: bool) -> ThermalParameters:
    cfg = house(two_zone=row["two_zone"], dhw=False, **row["over"])
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    if truth:
        p.house_heat_loss_scale = pert.get("scale", 1.0)
        p.slab_heat_transfer *= pert.get("slab", 1.0)
        p.emitter_design_delta_t *= pert.get("edt", 1.0)
    return p


def run(row_key: str, pert_key: str, arm: str, passes: int) -> float:
    row, pert = ROWS[row_key], PERTS[pert_key]
    pt = _params(row, pert, truth=True)
    pl = _params(row, pert, truth=False)
    truth, learner = ThermalModel(pt), ThermalModel(pl)
    two_tank = pt.two_tank_modelled
    state = ThermalState(
        room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=OUTDOOR,
        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=40.0, dhw_charge_under_way=False,
        wood_tank_temperature=50.0 if two_tank else None)
    est_slab = state.slab_temperature
    scale, last = 1.0, []
    for n in range(passes):
        for i in range(STEPS):
            on = (i // 4) % 2 == 0
            q_hp = PUMP_HEAT_KW if on else 0.0
            elec = PUMP_ELEC_KW if on else 0.0
            _HOUSE_KW[0] = None
            _EMITTED.clear()
            nxt = truth.simulate_step(
                state, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_hp,
                external_heat_kw=pert.get("unseen", 0.0))
            meter = float(np.mean(_EMITTED))
            pl.house_heat_loss_scale = scale
            observed = tm._copy_state_with(state, slab_temperature=est_slab)
            q_in = None if arm == "house_only" else q_hp
            if arm != "hp":
                _EMITTED.clear()
                learner.simulate_step(observed, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_in)
                own = list(_EMITTED)
                mean = float(np.mean(own))
                _QUEUE[:] = (
                    [meter] * len(own) if arm == "house_flat" or mean <= 0.0
                    else [x * meter / mean for x in own])
            pred = learner.simulate_step(
                observed, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_in)
            _QUEUE.clear()
            est_slab = float(pred.slab_temperature)
            residual = learned_zone_temperature(nxt, pl) - learned_zone_temperature(pred, pl)
            delta_t = learned_zone_temperature(state, pl) - OUTDOOR
            step = fold_house_heat_loss(scale, pl, residual, delta_t, DT)
            if step is not None:
                scale = float(np.clip(step[1], 0.1, 5.0))
            if n == passes - 1:
                last.append(scale)
            state = nxt
    return float(np.mean(last))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--passes", type=int, default=10)
    args = ap.parse_args()
    void = False
    for row_key in ROWS:
        for pert_key, pert in PERTS.items():
            truth_scale = pert.get("scale", 1.0)
            for arm in ("hp", "house", "house_only", "house_flat"):
                s = run(row_key, pert_key, arm, args.passes)
                bias = (s / truth_scale - 1.0) * 100.0
                print(f"RESULT {row_key} {pert_key} {arm} scale={s:.4f} bias={bias:+.2f}")
                if arm == "house" and pert_key in ("P0", "PC") and abs(bias) >= 0.005:
                    void = True
    if void:
        print("VOID: a control on the house arm did not read exact", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
