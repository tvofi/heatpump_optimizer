"""Flagged prototype: DOB=comma list of arms. Applied once to the tree it runs in."""
from pathlib import Path
p = Path("custom_components/heatpump_optimizer/optimizer.py")
s = p.read_text()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

sub('''_LOGGER = logging.getLogger(__name__)
''', '''_LOGGER = logging.getLogger(__name__)
import os as _os
_ARM = frozenset(x.partition("=")[0] for x in _os.environ.get("DOB", "").split(",") if x)
_ARMV = {k: float(v) for k, _, v in (x.partition("=") for x in _os.environ.get("DOB", "").split(",")) if v}
''')
# 1 refill price never under zero
sub('''    return float(np.percentile(prices, 100.0 * _REFILL_PRICE_QUANTILE))
''', '''    price = float(np.percentile(prices, 100.0 * _REFILL_PRICE_QUANTILE))
    return max(0.0, price) if "refill" in _ARM else price
''')
# 2 one descent stage: continuation in the hot-water path, and over the peak hinge
sub('''    bounds, objective, objective_batch, _ = scope
    pair = _descent_pair(opt, objective, objective_batch, descent)
    res = _multi_start_minimize(
''', '''    bounds, objective, objective_batch, _ = scope
    pair = _descent_pair(opt, objective, objective_batch, descent)
    if not opt.model.params.nzone_active and ("cont" in _ARM and opt.model.params.several_zones or _hinged(opt)):
        return _multi_start_minimize(
            pair[0], starts, bounds, args=(dhw_plan,), maxiter=300, batch_objective=pair[1],
            free_batch=partial(pair[1], held=False),
            move_starts=partial(_smoothed, opt, (objective, objective_batch), pair, bounds, args=(dhw_plan,),
                                descent=descent if _engaged(opt) else _RELAXED if _hinged(opt) else None))
    res = _multi_start_minimize(
''')
sub('''def _with_group_continuation(
''', '''def _hinged(opt: HeatPumpOptimizer) -> bool:
    """A peak has a price and the descent would meet its bare threshold."""
    return "hinge" in _ARM and not _engaged(opt) and opt.config.peak_price_per_kw > 0


def _smoothed(
    opt: HeatPumpOptimizer, true: tuple[Any, Any], pair: tuple[Any, Any], bounds: list[tuple[float, float]],
    cands: list[np.ndarray], maxiter: int, args: tuple[Any, ...] = (), descent: str | None = None,
) -> list[np.ndarray]:
    """The starts moved over the smoothed objective: the ``_CONTINUATION_KEPT`` lowest, and the best start as it stood."""
    law = partial(true[0], descent=descent) if descent else partial(true[0])
    batch = partial(true[1], descent=descent, held=False) if descent else partial(true[1], held=False)
    opt._breach_width_k = _CONTINUATION_WIDTH_K if opt.model.params.several_zones else 0.0
    cands = ranked_starts(lambda x: float(pair[0](x, *args)), _unique_starts([_in_box(x, bounds) for x in cands]),
                          lambda rows: pair[1](rows, *args))
    first = cands[0]
    cands = cands[:int(_ARMV.get("move", 99))]
    try:
        moved = [np.asarray(_lbfgsb_run(law, batch, start, bounds, args, maxiter).x, dtype=float) for start in cands]
    finally:
        opt._breach_width_k = 0.0
    score = batch_scores(moved, lambda x: float(pair[0](x, *args)), lambda rows: pair[1](rows, *args))
    kept = [moved[i] for i in sorted(range(len(moved)), key=score.__getitem__)[:int(_ARMV.get("kept", _CONTINUATION_KEPT))]]
    return _unique_starts([*kept, *([first] if "keep0" in _ARM else [])])


def _in_box(x: np.ndarray, bounds: list[tuple[float, float]]) -> np.ndarray:
    lo, hi = np.array(bounds, dtype=float).T
    return np.asarray(np.clip(x, lo, hi), dtype=float)


def _with_group_continuation(
''')
# the space-only path through the same stage
sub('''            partial(_with_group_continuation, self, len(h.extra_starts or ()), (descent, descent_batch), bounds)
            if self.model.params.nzone_active else partial(''', '''            partial(_with_group_continuation, self, len(h.extra_starts or ()), (descent, descent_batch), bounds)
            if self.model.params.nzone_active else partial(
                _smoothed, self, (objective, objective_batch), (descent, descent_batch), bounds,
                descent=_RELAXED if _engaged(self) or _hinged(self) else None)
            if "one" in _ARM and self.model.params.several_zones or _hinged(self) else partial(''')
# 3 clip
sub('''    candidates = move_starts(list(candidates), maxiter)
''', '''    if "clip" in _ARM:
        candidates = [_in_box(x, bounds) for x in candidates]
    candidates = move_starts(list(candidates), maxiter)
''')
# 4 resolved candidates
sub('''descents(_RESOLVED_CANDIDATES, len(plans[0]))[0]]''', '''descents(min(len(plans), int(_ARMV.get("runs", _RESOLVED_CANDIDATES))), len(plans[0]))[0]]''')
# 5 the floor-zeroed plan
sub('''    if runs.realizable(np.where(cycled, 0.0, space), floor):
        plans.append(space)
    return plans
''', '''    if runs.realizable(np.where(cycled, 0.0, space), floor):
        plans.append(space)
    if "zero" in _ARM:
        drop = (space > 0.0) & (space < floor - 1e-9) & (other <= 0.0) & (lo <= 0.0) & ~cycled
        off = np.where(drop, 0.0, space)
        if drop.any() and runs.realizable(off, floor):
            plans.append(off)
    return plans
''')
# 6 hold schedule from prices alone
sub('''        if not bool(expensive.any()) or not bool(charging.any()):
            return None
''', '''        if "hold" in _ARM and not charging.any():
            charging = np.zeros(n, dtype=bool)
            charging[np.flatnonzero(prices <= p40)[:2]] = True
        if not bool(expensive.any()) or not bool(charging.any()):
            return None
''')
# 7 a level start and a 0.1x one
sub('''        _lower_bound_start(bounds)])


def _dhw_space_starts(''', '''        *([np.full_like(initial_power, reference_kwh / (dt * len(prices)))] if "level" in _ARM else []),
        *([_price_ranked_start(prices, 0.1 * reference_kwh, p_max, dt)] if "tenth" in _ARM else []),
        _lower_bound_start(bounds)])


def _dhw_space_starts(''')
sub('''        ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)])
''', '''        ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION),
        *([np.minimum(ref_kwh / (dt * len(prices)), headroom)] if "level" in _ARM else []),
        *([ranked(0.1 * ref_kwh)] if "tenth" in _ARM else [])])
''')
p.write_text(s)
