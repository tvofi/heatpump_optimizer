# --- reviewer round-trip (scratch, not committed): production swap log -> harness replay
import importlib.util as _rt_iu
_rt_spec = _rt_iu.spec_from_file_location("rt_h", "dev/audit/harnesses/r11_owner_step_kick.py")
_rt_h = _rt_iu.module_from_spec(_rt_spec); _rt_spec.loader.exec_module(_rt_h)
for _rt_unit in ("flow",):
    _rt_held, _rt_sent = _sk_e2e(True, after=11)
    _rt_rows = [_rt_h._log_row(r) for r in _rt_h.flow_anchor.diagnostics_view(_rt_held.swaps)["passes"]]
    _rt_inst = _sk_ns(lift=5.0, grid=0.5, band=(None, None), ceiling=55.0, first=lambda k, w: None)
    for _rt_r in _rt_rows:
        print("RT row", _rt_r["at"].time(), _rt_r["origin"], "inlet", _rt_r["inlet_c"], "written", _rt_r["written_c"],
              "replay(before,after)", _rt_h._log_pair(_rt_inst, _rt_r), "mappable", _rt_h._mappable(_rt_r))
    print("RT replay_log", _rt_h.replay_log(_rt_inst, _rt_rows))
