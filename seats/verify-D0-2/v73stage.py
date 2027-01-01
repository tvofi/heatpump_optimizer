"""V2 for D0-s2-73 (verify-D0-2): the fault alone, without what the solve does after it.
METRIC stage_gain = score of production's _resolved_runs minus its score with the headroom beside hot water free, on the SAME
  candidates, hot water and scope, per call (positive: the pin costs). `last` is the call of the solve's final commit.
RUN: cd ~/audit-r13-D0-s2 && PYTHONPATH=tests/hastub python3 ~/verify-D0-2/v73stage.py PRICE     NULL: PRICE=flat
"""
import json, sys  # noqa: E401
import vlib as L
tt = L.TimingTracker()
for we in ("winter_cold", "winter_mild", "shoulder"):
    for z in ("single-zone", "two-zone"):
        c = f"{sys.argv[1]}/{we}/{z}/dhw/flow-setpoint-behind-valve/24h"; b = L.cell(c); real, g = L.om._resolved_runs, []

        def both(opt, dhw, maxiter, scoped):
            a = real(opt, dhw, maxiter, scoped)
            if dhw is not None:
                with L.arm("free73"):
                    q = real(opt, dhw, maxiter, scoped)
                fl = L.runs.floor_kw(opt.model.params.min_electrical_power)
                if a and q:
                    g.append((a[0] - q[0], int((L._stage_other(opt, dhw) >= fl - 1e-9).sum())))
            return a
        L._stage_other = lambda o, d: L.om.project_planned_levels(d, o.model.params.min_electrical_power, o.model.params.max_electrical_power)
        with L.mock.patch.object(L.om, "_resolved_runs", both):
            L.H(b["model"], b["opt_cfg"]).optimize(inputs=L.inputs(b, b["state"], 0, 96))
        v = [x for x, _ in g]
        print("ROW", json.dumps(dict(cell=c, calls=len(v), dhw_steps=g[-1][1] if g else 0, gains=sum(x > 1e-3 for x in v), losses=sum(x < -1e-3 for x in v), best=max(v, default=0), worst=min(v, default=0), last=v[-1] if v else 0)), flush=True)
tt.emit()
