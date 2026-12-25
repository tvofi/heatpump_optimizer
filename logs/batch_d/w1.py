"""ablate3 plus W1: count descent-memo hits. rows '<name>+stop' get a learned stop price. arms ship, no_memo."""
import sys, dataclasses
sys.path.insert(0, "<parts>/a7/tools")
import ablate3 as ab

ab.ARMS += ["no_memo"]
_apply, _build = ab.apply_arm, ab.build
for n, spec in list(ab.ALL.items()):
    kind, price, wx, extra = spec
    ab.ALL[n + "+stop"] = (kind, price, wx, {**extra, "_stop": True})


for n, spec in list(ab.ALL.items()):
    kind, price, wx, extra = spec
    if extra.get("_stop") and kind in ("combi", "separate"):
        ab.ALL[n.replace("+stop", "+stopnv")] = (kind, price, wx, {**extra, "mixing_valve_mode": "none", "valve_write_configured": False})


def build(spec, jitter, seed=12345):
    kind, price, wx, extra = spec
    extra = dict(extra)
    stop = extra.pop("_stop", False)
    opt, inputs, mean = _build((kind, price, wx, extra), jitter, seed)
    if stop:
        opt.config = dataclasses.replace(
            opt.config, cycling_cost=opt.config.cycling_cost or 1.0,
            duty_switch_stop_probability=(0.5, 0.5), duty_switch_off_seconds=(300.0, 300.0))
    return opt, inputs, mean


def apply_arm(arm, mean):
    import heatpump_optimizer.optimizer as om
    _apply("ship" if arm == "no_memo" else arm, mean)
    real = om._descend
    for k in ("descends", "with_memo", "hits", "branched_solves"):
        ab.HITS[k] = 0

    def descend(opt, scope, starts, dhw_plan, descent, memo):
        ab.HITS["descends"] += 1
        if memo is not None:
            ab.HITS["with_memo"] += 1
            bounds, _, _, avail = scope
            key = (descent, tuple(bounds), None if avail is None else avail.tobytes(),
                   dhw_plan.tobytes(), tuple(x.tobytes() for x in starts))
            ab.HITS["hits"] += key in memo
        return real(opt, scope, starts, dhw_plan, descent, None if arm == "no_memo" else memo)
    om._descend = descend
    lowest = om._lowest_arm

    def low(opt, through, branch):
        ab.HITS["branched_solves"] += bool(branch)
        return lowest(opt, through, branch)
    om._lowest_arm = low


ab.apply_arm, ab.build = apply_arm, build
if __name__ == "__main__":
    ab.main()
