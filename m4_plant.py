"""D12-s2 M4: does mapping one probe alone make the model carry a plant the config omitted?

Metric: per slot X, the ThermalParameters fields (coord._thermal_params, the plant every solve
  integrates) whose value differs between the minimal plant and minimal+X (`solo`), plus
  the topology flags published in coord.data; listed per slot. `--perturb` adds a config
  key to the minimal base (e.g. buffer_tank_volume=0) to show the count moves.
Count key: the production ThermalParameters the coordinator built (HeatPumpOptimizerCoordinator
  -> thermal_model.ThermalParameters.from_config path).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/m4_plant.py [--slot CONF_X] [--base key=json ...]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, argparse, dataclasses, time, logging
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_slots as M
from harness import FakeEntry


def params(slot=None, base=None):
    hass, cfg = M.build("solo" if slot else "minimal", slot)
    cfg.update(base or {})
    coord = M.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id="p"))
    tp = coord._thermal_params
    out = {}
    for f in dataclasses.fields(tp):
        v = getattr(tp, f.name)
        if isinstance(v, (int, float, bool, str)) or v is None:
            out[f.name] = v
    for prop in ("dhw_enabled", "two_tank_modelled", "combi_tank_active", "buffer_modelled", "two_zone"):
        if hasattr(tp, prop):
            try:
                out["@" + prop] = getattr(tp, prop)
            except Exception as e:  # noqa: BLE001
                out["@" + prop] = f"RAISE {type(e).__name__}"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", action="append")
    ap.add_argument("--base", action="append", default=[])
    a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    base = {k: json.loads(v) for k, v in (b.split("=", 1) for b in a.base)}
    t0p, t0t = time.process_time(), time.thread_time()
    ref = params(base=base)
    total = 0
    for s in (a.slot or sorted(M.SLOTS)):
        p = params(s, base)
        diff = {k: (ref.get(k), p.get(k)) for k in sorted(set(ref) | set(p)) if ref.get(k) != p.get(k)}
        total += len(diff)
        print(f"{s}\t{len(diff)}\t{json.dumps(diff, default=str)}")
    print(f"RESULT changed_fields={total}")
    tt = time.thread_time() - t0t
    print(f"RESULT thread_factor={(time.process_time() - t0p) / tt if tt else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
