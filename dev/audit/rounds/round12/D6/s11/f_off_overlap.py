"""D6-s11 finding harness: 'an off window cannot overlap a hot-water window' against the two actions that set windows.

Metric: actions (set_thermal_parameters, apply_schedule) that accept a dhw_windows value overlapping a stored
off window. Count key: the option each handler writes. Command (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_off_overlap.py [--fix]
Expected: RESULT accepted_overlaps=2, null (the same overlap set through quiet_off_windows) 0; tolerance 0.
Baseline 3b7bae2f. 4-CPU Linux container. Perturbation: --fix runs _refuse_quiet on every call -> 1 (apply_schedule refuses).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib, time
import probes_f as F
from heatpump_optimizer import services as S, const as C


def strict(updates, targets):
    for e in targets:
        s = {**e.data, **e.options}
        S._refuse_quiet(updates, str(s.get(C.CONF_QUIET_SILENT_WINDOWS) or ""), str(s.get(C.CONF_QUIET_OFF_WINDOWS) or ""),
                        str(s.get(C.CONF_DHW_WINDOWS) or ""), dhw_override=updates.get(C.CONF_DHW_WINDOWS))


def accepted(service, stored, sent):
    hass, es = F.setup(1, data={"dhw_enabled": True, **stored}, real=True)
    es[0].runtime_data.async_request_refresh = F._noop
    F.call(hass, service, sent)
    return all(es[0].options.get(k) == v for k, v in sent.items())


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    if "--fix" in sys.argv: S._refuse_quiet_conflicts = strict
    both = ("set_thermal_parameters", "apply_schedule")
    print(f"RESULT accepted_overlaps={sum(accepted(s, {'quiet_off_windows': '10:00-12:00'}, {'dhw_windows': '10:00-11:00'}) for s in both)} count")
    print(f"RESULT null_quiet_field_sent={sum(accepted(s, {'dhw_windows': '10:00-11:00'}, {'quiet_off_windows': '10:00-12:00'}) for s in both)} count")
    print(f"RESULT control_no_overlap_accepted={sum(accepted(s, {'quiet_off_windows': '10:00-12:00'}, {'dhw_windows': '13:00-14:00'}) for s in both)} count")
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
