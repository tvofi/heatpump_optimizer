"""V2 for D1-k3-13: time the production assistant._sanitize_reason directly.
Metric: log-log slope of CPU (time.thread_time, best of 3) vs input length over
n in {4000, 8000, 16000, 32000} chars; slope ~1 linear, ~2 quadratic. Patterns:
'[' * n and '[(' * (n/2) (hostile), 'a' * n (null). Also: does parse_tuning_answer
bound the answer before sanitising? Reported via the char length reaching _sanitize_reason.
"""
import sys, time, math, os, logging
sys.path.insert(0, "custom_components"); sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
from heatpump_optimizer import assistant
NS = [4000, 8000, 16000, 32000]
def cpu(s):
    best = 1e9
    for _ in range(3):
        t = time.thread_time(); out = assistant._sanitize_reason(s); best = min(best, time.thread_time() - t)
    assert len(out) <= assistant._MAX_REASON_CHARS
    return best
def slope(make):
    ts = [cpu(make(n)) for n in NS]
    xs = [math.log(n) for n in NS]; ys = [math.log(max(t, 1e-7)) for t in ts]
    mx, my = sum(xs) / 4, sum(ys) / 4
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs), ts
for name, mk in (("bracket", lambda n: "[" * n), ("bracket_paren", lambda n: "[(" * (n // 2)), ("null_a", lambda n: "a" * n)):
    s, ts = slope(mk)
    print(f"RESULT {name}_slope={s:.2f} cpu_s={[round(t, 4) for t in ts]}")
seen = []
orig = assistant._sanitize_reason
assistant._sanitize_reason = lambda t: (seen.append(len(t)), orig(t))[1]
import json
try:
    assistant.parse_setup_answer(json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": "heated_area_m2", "value": 120, "reason": "[" * 50000}]}))
except Exception as e:
    print("  parse_setup_answer raised", type(e).__name__)
print(f"RESULT max_len_reaching_sanitize={max(seen) if seen else None}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
