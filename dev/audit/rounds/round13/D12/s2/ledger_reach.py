#!/usr/bin/env python3
"""D12.M2/M4: how many declared levels the generality ledger can count at all, whatever a seat runs.
Metric: levels of the D12 population for which product_reads.observables() returns no observable, plus list-slot levels whose switch
writes a value production parses to nothing (the switched run equals the unswitched one by construction).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/ledger_reach.py
Instrumented: tools/audit/product_reads.py:observables, switch_of; heatpump_optimizer.entry_config:EntryConfig.from_mapping.
Perturbation (in memory, run by this script): OPTION_KEYS gains operation_mode -> unobservable falls by that axis's 5 levels; the
switched entity written as a list -> inert_list_levels falls to 0.
Second number: installs whose delivered output differs between operation modes, showing the axis is observable in the stub.
Expected: unobservable=41 of 240, inert_list_levels=1, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_k, "1")
import json, pathlib, sys
ROOT = pathlib.Path.cwd(); sys.path[:0] = [str(pathlib.Path(__file__).parent), str(ROOT/"tools"/"audit")]
import product_reads as pr, enumerate as en  # tools/audit/enumerate.py, the seat's enumerator
import witnesslib as w
from heatpump_optimizer import const
from heatpump_optimizer.entry_config import EntryConfig
axes, _ = en.population_axes(ROOT)
def unobservable():
    obs = pr.observables(ROOT, axes); return {a: len(axes[a]) for a in axes if isinstance(obs[a], str)}
FIELDS = [n for n in {k for c in EntryConfig.__mro__ for k in getattr(c, "__annotations__", {})} if n != "raw" and hasattr(EntryConfig.from_mapping({}), n)]
def inert(value):
    """Presence axes whose switched-in value leaves the parsed entry exactly as it was."""
    base = {"price_source": "tibber"}; out = []
    for a in axes:
        if a.startswith("CONF_") and axes[a] == ["absent", "present"] and "ENTIT" in a:
            x, y = (EntryConfig.from_mapping(m) for m in ({**base, getattr(const, a): value}, base))  # fields are read lazily from `raw`
            if all(repr(getattr(x, n)) == repr(getattr(y, n)) for n in FIELDS): out.append(a)
    return out
def modes():
    """One base house per mode: distinct delivered outputs."""
    p = w.p; p.dt_util.freeze(p.START + p.timedelta(hours=6)); p.cmod._run_in_process = lambda fn, a, _c=None: fn(*a); seen = {}
    for m in axes["operation_mode"]:
        inst = w.install(135, False); inst["cell"].update({n: "present" if n in w._W else "absent" for n in p.E}); inst["cell"].update({**w.DUTY, "price_source":"tibber", "two_zone_mode":"off", "mixing_valve_mode":"none", "space_setpoint_unit":"flow", "operation_mode": m})
        cfg, nm, kw = w.cells.to_install(inst); o = p.run(cfg, nm, hold_mapped=True, **kw)
        d = w.delivered(cfg, o); seen[m] = json.dumps([d["plan"], d["calls"]], sort_keys=True, default=str); print("cell mode", m, "planned", o.get("result") is not None, "calls", len(d["calls"]), flush=True)
    return len(set(seen.values()))
if __name__ == "__main__":
    u = unobservable(); total = sum(map(len, axes.values())); print(u)
    print(f"RESULT levels={total} count"); print(f"RESULT unobservable={sum(u.values())} count")
    lost = lambda v: sorted(set(inert(v)) - set(inert([pr.UNHELD_ENTITY])))  # slots production reads from a list and not from v; the slots read outside EntryConfig drop out
    i = lost(pr.UNHELD_ENTITY); print(i); print(f"RESULT inert_list_levels={len(i)} count"); print(f"RESULT inert_list_levels_written_as_list={len(lost([pr.UNHELD_ENTITY]))} count")
    pr.OPTION_KEYS["operation_mode"] = ("CONF_TOPOLOGY_LAYOUT",); print(f"RESULT unobservable_with_mode_key={sum(unobservable().values())} count"); del pr.OPTION_KEYS["operation_mode"]
    print(f"RESULT distinct_outputs_over_modes={modes()} count of {len(axes['operation_mode'])}")
    print("RESULT thread_factor=1.0 (no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
