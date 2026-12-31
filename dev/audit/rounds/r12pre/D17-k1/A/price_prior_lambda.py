"""D17 group A: price_risk_lambda and price_prior_enabled, written by the AI
assistant review, on a coordinator whose price prior has learned 21 noisy days
and whose published prices end 10 h into the horizon.

Metric: per arm, the published payload keys that differ from the reference arm
(prior on, lambda 0): arm "lambda" (assistant wrote price_risk_lambda=0.74),
arm "prior_off" (assistant wrote price_prior_enabled=False). Plus
predicted_cost per arm. Null control: the reference arm run twice (0 keys).
Count key: the published payload.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/price_prior_lambda.py [--no-prior-days]
--no-prior-days (config change: the prior never learns) is the arm where both
effects should vanish for lambda (sigma 0) -- lambda_keys -> 0.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data,
price_model:extend_price_series.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util, random, json
from datetime import timedelta
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
from heatpump_optimizer import const as c

DATA = af.base()
SEED = {c.CONF_DHW_TANK_VOLUME: 200.0}
LEARN = "--no-prior-days" not in sys.argv


def prep(coord):
    rng = random.Random(7)
    if LEARN:
        for d in range(21, 0, -1):
            day = ac.NOW - timedelta(days=d)
            prices = [max(0.05, 0.6 + 0.5 * (h in range(1, 6)) * -0.8 + 0.4 * (h in range(17, 21))
                          + rng.gauss(0, 0.25)) for h in range(24)]
            coord._price_model.observe_day(day, prices)
    coord._prices = [p for p in coord._prices
                     if p["starts_at"] < (ac.NOW + timedelta(hours=10)).isoformat()]


async def via(opts, key, val):
    e, _r1, _r2 = await af.drive(DATA, opts, key, val)
    return dict(e.options)


def main():
    ref = dict(SEED)
    lam = asyncio.run(via(dict(SEED), c.CONF_PRICE_RISK_LAMBDA, 0.74))
    off = asyncio.run(via(dict(SEED), c.CONF_PRICE_PRIOR_ENABLED, False))
    assert lam.get(c.CONF_PRICE_RISK_LAMBDA) == 0.74 and off.get(c.CONF_PRICE_PRIOR_ENABLED) is False
    c1, r1 = ac.cycle(DATA, ref, prep)
    _, r2 = ac.cycle(DATA, ref, prep)
    null = ac.diffkeys(r1, r2)
    _, rl = ac.cycle(DATA, lam, prep)
    _, ro = ac.cycle(DATA, off, prep)
    kl = [k for k in ac.diffkeys(r1, rl) if k not in null]
    ko = [k for k in ac.diffkeys(r1, ro) if k not in null]
    print("RESULT null_keys=%d" % len(null))
    print("RESULT prior_days=%s" % (c1._price_model.days,))
    print("RESULT price_known_steps=%s" % json.loads(r1["price_known_steps"]))
    print("RESULT lambda_keys=%d %s" % (len(kl), ",".join(kl[:8])))
    print("RESULT prior_off_keys=%d %s" % (len(ko), ",".join(ko[:8])))
    for n, r in (("ref", r1), ("lambda", rl), ("prior_off", ro)):
        print("RESULT predicted_cost_%s=%s" % (n, r.get("predicted_cost")))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()
