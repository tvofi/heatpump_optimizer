"""w1 plus the lower reuse: count L-BFGS runs actually made; arms *_no_run_once switch fd_gradient.run_once off."""
import w1
ab = w1.ab
ab.ARMS += ["ship_no_run_once", "no_memo_no_run_once"]
_a = ab.apply_arm


def apply_arm(arm, mean):
    import heatpump_optimizer.optimizer as om
    _a("no_memo" if arm.startswith("no_memo") else "ship", mean)
    off = arm.endswith("no_run_once")
    real = om._run_once
    ab.HITS["lbfgsb_runs"] = 0

    def run_once(minimize, batch, fun, x0, **settings):
        def counted(*a, **k):
            ab.HITS["lbfgsb_runs"] += 1
            return minimize(*a, **k)
        return real(counted, None if off else batch, fun, x0, **settings)
    om._run_once = run_once


ab.apply_arm = apply_arm
for n, (kind, price, wx, extra) in list(ab.ALL.items()):
    if n.startswith("c_") and n.endswith("+stop"):
        ab.ALL[n + "2z"] = (kind, price, wx, {**extra, "mixing_valve_mode": "none", "valve_write_configured": False, "two_zone_enabled": True})
if __name__ == "__main__":
    ab.main()
