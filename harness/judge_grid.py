"""judge_grid.py <checkout>: slab_seed.judge's answer over a grid of readings, rooms and pump duties; prints a digest and the count of True."""
import hashlib, sys; R = sys.argv[1]; sys.path[:0] = [R + "/custom_components", R + "/tests/hastub"]
from types import SimpleNamespace as N
from heatpump_optimizer import slab_seed as S
out = []; notices = N(report=lambda *a, **k: None)
for v in (None, 15., 20., 25., 30., 33., 34., 38., 48.):
    for room in (18., 21., 23.):
        for dhw in (False, True):
            for space in (False, True):
                for seen in (False, True):
                    for st in (False, True):
                        rd = N(ok=v is not None, value=v, ok_value=v, entity_id="sensor.r"); sg = N(mode_observed=seen, mode=N(dhw=dhw, space_heat=space), defrosting=False)
                        a = (rd, room, sg, st); out.append(S.judge(*a) if "notices" not in S.judge.__code__.co_varnames else S.judge(notices, None, *a))
print(len(out), sum(out), hashlib.sha256(repr(out).encode()).hexdigest()[:16])
