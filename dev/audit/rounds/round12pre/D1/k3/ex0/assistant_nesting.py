"""D1 k3 ex0 -- assistant answer parser: a deeply nested JSON answer escapes the envelope's except.

Metric: escaped = number of hostile answers (of the 3 nested-depth probes 10**5, 2*10**5, 5*10**5
  brackets, fed once through assistant.parse_setup_answer and once through
  assistant.parse_tuning_answer's setup catalog via answer_from_structured->parse_setup_answer)
  for which an exception escapes the real parser instead of a refusal (error key). Key: whether the
  production call raises; a refusal ("unknown-format"/"malformed-item") counts 0.
Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex0/assistant_nesting.py [--perturb]
Expected: baseline escaped=6 (+-0); --perturb (RecursionError added to _parse_json_envelope's except,
  and answer_from_structured guarded the same way) escaped=0. Null control: depth 1000 -> 0 escaped both arms.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Instrumented symbol: heatpump_optimizer.assistant:_parse_json_envelope (via parse_setup_answer),
  heatpump_optimizer.assistant:answer_from_structured.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util
import sys
import time

PERTURB = "--perturb" in sys.argv
_t0p, _t0t = time.process_time(), time.thread_time()


def load_patched(modname, edits):
    spec = importlib.util.find_spec(modname)
    with open(spec.origin, encoding="utf-8") as fh:
        src = fh.read()
    for old, new in edits:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    exec(compile(src, spec.origin, "exec"), mod.__dict__)
    return mod


import heatpump_optimizer  # noqa: E402,F401
if PERTURB:
    a = load_patched("heatpump_optimizer.assistant", [
        ("        doc = json.loads(text, parse_constant=_reject_constant)\n    except (ValueError, TypeError):",
         "        doc = json.loads(text, parse_constant=_reject_constant)\n    except (ValueError, TypeError, RecursionError):"),
        ("    return json.dumps(mapped)",
         "    try:\n        return json.dumps(mapped)\n    except (TypeError, ValueError, RecursionError):\n        return \"\""),
    ])
else:
    from heatpump_optimizer import assistant as a


def nested(depth):
    return '{"format":"hpo-suggest/1","items":' + "[" * depth + "]" * depth + "}"


def nested_obj(depth):
    inner = []
    cur = inner
    for _ in range(depth):
        nxt = []
        cur.append(nxt)
        cur = nxt
    return {"format": "hpo-suggest/1", "items": [{"key": "k", "value_number": 1, "reason": "r", "x": inner}]}


def escapes(fn):
    try:
        fn()
        return 0
    except RecursionError:
        return 1


def run(depths):
    n = 0
    for d in depths:
        n += escapes(lambda d=d: a.parse_setup_answer(nested(d)))
        n += escapes(lambda d=d: a.parse_setup_answer(a.answer_from_structured(nested_obj(d))))
    return n


print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT escaped={run((100_000, 200_000, 500_000))} count")
print(f"RESULT null_control_escaped={run((1000,))} count")
_pc, _tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={(_pc / _tc) if _tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    with open("/proc/vmstat", encoding="ascii") as fh:
        print("RESULT swapins=" + next(l.split()[1] for l in fh if l.startswith("pswpin")))
except (OSError, StopIteration):
    print("RESULT swapins=unknown")
