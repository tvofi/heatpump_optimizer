"""D1 R12-pre k3 pa1: an assistant reply escapes parse_tuning_answer as an exception.

Metric: escaped = how many hostile hpo-suggest/1 replies make
assistant.parse_tuning_answer (driven through the real parse_setup_answer and
through the options flow's parse_tuning_answer with the real setup catalogue)
raise instead of returning a _ParsedSuggestions with error/refused set.
Keyed on whether the call returns, the value both flows read.
Hostile arms: (1) a number item whose value is a 400-digit JSON integer
(float() -> OverflowError in _validate_number); (2) a reply nested 100000
arrays deep (json.loads -> RecursionError, not ValueError, in
_parse_json_envelope). Each arm through two entry points: 4 calls.
Command:  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/assistant_escape.py [--perturb] [--null]
Expected: baseline escaped=4; --perturb 0; --null 0 (value 1e400 -> inf, nested 50 deep).
Perturbation (--perturb, in memory): _validate_number refuses on OverflowError
and the envelope's json.loads maps RecursionError to ValueError.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, sys, tempfile, time, types

_TMP = tempfile.mkdtemp(prefix="pa1_assistant_")
ap = argparse.ArgumentParser()
ap.add_argument("--perturb", action="store_true")
ap.add_argument("--null", action="store_true")
args = ap.parse_args()
t_proc0, t_thr0 = time.process_time(), time.thread_time()

from heatpump_optimizer import assistant as a

if args.perturb:
    _orig_vn = a._validate_number

    def _validate_number(item, val):
        try:
            return _orig_vn(item, val)
        except OverflowError:
            return False, "out-of-range", f"number too large for {item.key}"

    a._validate_number = _validate_number
    a._KIND_VALIDATORS["number"] = _validate_number

    def _loads(text, **kw):
        try:
            return json.loads(text, **kw)
        except RecursionError as err:
            raise ValueError(str(err)) from err

    a.json = types.SimpleNamespace(loads=_loads, dumps=json.dumps)

num_key = next(k for k, v in a._SETUP_CATALOG.items() if v.kind == "number")
big = "1e400" if args.null else "1" + "0" * 400
depth = 50 if args.null else 100000
replies = [
    '{"format":"%s","items":[{"key":"%s","value":%s,"reason":"r"}]}' % (a.ANSWER_FORMAT_VERSION, num_key, big),
    "[" * depth + "]" * depth,
]
catalog = a.CatalogSnapshot(items=a._SETUP_CATALOG, marked_keys=frozenset(a._SETUP_CATALOG),
                            all_option_keys=a._SETUP_ALL_KEYS,
                            owning_pages={k: "quick_setup" for k in a._SETUP_CATALOG})
entries = [
    ("parse_setup_answer", lambda t: a.parse_setup_answer(t)),
    ("parse_tuning_answer", lambda t: a.parse_tuning_answer(t, catalog, {}, lambda _c: (False,) * 5)),
]
escaped = 0
for i, text in enumerate(replies):
    for name, fn in entries:
        try:
            r = fn(text)
            print(f"arm {i} {name}: returned error={r.error!r} refused={[x.reason_class for x in r.refused]}")
        except BaseException as err:  # noqa: BLE001
            escaped += 1
            print(f"arm {i} {name}: RAISED {type(err).__name__}")

proc, thr = time.process_time() - t_proc0, time.thread_time() - t_thr0
print(f"RESULT escaped={escaped} calls")
print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    swapins = int(next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:  # noqa: BLE001
    swapins = -1
print(f"RESULT swapins={swapins}")
