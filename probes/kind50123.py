"""How common home 50123's fate is among its kind: random_homes.py's draw with an on/off pump on flat heating asks; the other settings drawn. Real coordinator.
args: first, one past the last, output[, earlier: each starts from the true scale v12.0.0 had learned]"""
import json, sys
LO, HI, OUT, EARLIER = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], "earlier" in sys.argv[4:]
sys.argv = ["random_homes.py", "0", "0", "/dev/null", "real"]
import random_homes as rh  # noqa: E402
from real_house import RealHouse  # noqa: E402
plain = rh.draw_case
def drawn(case):
    c = plain(case); c.update(lead="cycle", space_asks="flat")
    if EARLIER: c["start"] = "earlier"
    return c
rh.draw_case = drawn
def go(n):
    last = []
    class K(RealHouse):
        def __init__(self, *a, **k): super().__init__(*a, **k); last.append(self)
    r = rh.run(n, K); h = last[-1]
    r.update(verdict=h.cop.scale_response, found=[k for k in ("echo", "echo_hot") if getattr(getattr(h.cop, k, None), "echo", None) is not None])
    return r
if __name__ == "__main__":
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2, multiprocessing.get_context("fork")) as ex, open(OUT, "w") as out:
        for r in ex.map(go, range(LO, HI)): out.write(json.dumps(r) + "\n"); out.flush()
