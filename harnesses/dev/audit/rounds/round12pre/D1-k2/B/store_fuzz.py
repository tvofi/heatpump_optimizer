"""D1 step 2, upgrade lines `<store> v1 (no earlier version)`: 200 seeded mutants of each
store's healthy v1 record, loaded through the real loader by a full entry setup.

Metric (per store): over N seeded mutants of the healthy payload (type swaps, missing keys,
NaN/inf spellings, negative/huge numbers, wrong nesting, truncation, strings where dicts go,
root replaced), the count of mutants whose run (setup -> background first solve -> one more
cycle -> unload, tests/harness.py:ha_setup_entry on a real-loop hass) shows
  escape      an exception out of setup/refresh/unload or a background task
  failed      last_update_success False after the background first cycle or the next one
              (the next cycle runs only when the setup phase was not clean: nothing to repeat)
  repeat      a WARNING+ template absent from the healthy run, logged in setup/first cycle
              AND again in the next cycle (the corrupt part was not reset)
  silent      the loaded record differs from healthy, the store's next save differs from the
              mutant (something was reset) and no WARNING+ line names it (informational)
Count key: the run's own outcome (escapes, last_update_success, log templates), never an input
attribute.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py <store> [N=200] [seed=12] [start=0]
          (N mutants that differ from the healthy record are driven, from mutant index `start` on;
          a top-up after an earlier run that counted unchanged mutants passes start=<its last index + 1>)
Expected: escape=0 failed=0 repeat=0 per store at baseline unless a finding names the store.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: 4-core sandbox, load quoted.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import copy  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402

import common as C  # noqa: E402

KEYS = {"scenario_offer": f"{C.const.DOMAIN}_scenario_offer"}


def key_of(store: str) -> str:
    return KEYS.get(store, C.PFX + store)


def _paths(obj, path=()):
    out = [path]
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(_paths(v, path + (k,)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(_paths(v, path + (i,)))
    return out


def _get(obj, path):
    for p in path:
        obj = obj[p]
    return obj


def _replacements(v, rng):
    num = isinstance(v, (int, float)) and not isinstance(v, bool)
    reps = []
    # type swaps
    if num:
        reps += [str(v), "12,5", True, [v], {"v": v}]
    elif isinstance(v, bool):
        reps += ["true", 1, 2, None]
    elif isinstance(v, str):
        reps += [123, 1.5, v[: len(v) // 2], v + "x", "", [v], {"s": v}, "2099-01-01T00:00:00+00:00"]
    elif v is None:
        reps += [0, "", "null", {}, []]
    elif isinstance(v, dict):
        reps += ["garbage", [], list(v.values()), {}, 7, None,
                 dict(list(v.items())[: len(v) // 2])]
    elif isinstance(v, list):
        reps += ["garbage", {}, v[: len(v) // 2], v + v, {str(i): x for i, x in enumerate(v)}, 7, None, [v]]
    # non-finite spellings, negative and huge
    reps += ["NaN", "Infinity", "-Infinity", 1e308, -1.0, -1e9, 1e14, 2**53, 0, -0.0]
    if num:
        reps += [-abs(v) - 1, v * 1000, v * 1e9]
    return reps


def mutate(healthy, rng):
    m = copy.deepcopy(healthy)
    ops = []
    for _ in range(rng.choice((1, 1, 1, 2, 2, 3))):
        paths = _paths(m)
        path = rng.choice(paths)
        if path == () and rng.random() < 0.7 and len(paths) > 1:
            path = rng.choice(paths[1:])
        if path == ():
            new = rng.choice([[], "garbage", 5, None, [m]])
            ops.append(("root", repr(new)[:40]))
            m = new
            continue
        parent = _get(m, path[:-1])
        if rng.random() < 0.2:
            try:
                del parent[path[-1]]
                ops.append(("del", path))
                continue
            except (KeyError, IndexError, TypeError):
                pass
        new = rng.choice(_replacements(_get(m, path), rng))
        parent[path[-1]] = copy.deepcopy(new)
        ops.append(("set", path, repr(new)[:40]))
    return m, ops


def main() -> int:
    store = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    base_seed = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    payloads = C.seed()
    key = key_of(store)
    if store == "manual_plan" and not payloads.get(key):
        # the seeder persists no override ({}); a live one, written by its own to_dict
        from heatpump_optimizer.manual_plan import ManualOverride, parse_channel
        now = C.dt_util.now().replace(second=0, microsecond=0)
        exp = now + C.timedelta(hours=6)
        payloads[key] = ManualOverride(
            space_slots=parse_channel([{"start": (now + C.timedelta(hours=1)).isoformat(),
                                        "end": (now + C.timedelta(hours=3)).isoformat()}], exp),
            dhw_slots=[], expires_at=exp, created_at=now).to_dict()
    healthy_payload = payloads[key]
    healthy = C.run(payloads, cycles=1)
    hv = C.verdict(healthy, healthy)
    clean = C.warn_templates(healthy, ("setup", "c1", "unload"))
    print(f"control healthy: escapes={healthy['escapes']} success={healthy['success']} verdict_flags="
          f"{[k for k, v in hv.items() if v]}")
    counts = {"escape": 0, "failed": 0, "repeat": 0, "new_error": 0, "warned": 0, "unchanged": 0}
    examples: dict[str, list] = {k: [] for k in counts}
    t0 = time.time()
    skipped = 0
    start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    driven, i = 0, start - 1
    while driven < n:  # n mutants that differ from the healthy record are driven
        i += 1
        rng = random.Random(base_seed * 100003 + i * 7919 + sum(map(ord, store)))
        mutant, ops = mutate(healthy_payload, rng)
        if mutant == healthy_payload:
            counts["unchanged"] += 1
            continue
        driven += 1
        out = C.run({**payloads, key: mutant}, cycles=1, skip_clean=clean)
        v = C.verdict(out, healthy)
        # setup holds the load and the first full cycle; c1 is the next cycle
        early = C.warn_templates(out, ("setup",)) - C.warn_templates(healthy, ("setup", "c1", "unload"))
        late = C.warn_templates(out, ("c1",)) - C.warn_templates(healthy, ("setup", "c1", "unload"))
        skipped += bool(out.get("skipped_next"))
        flags = {
            "escape": v["escape"],
            "failed": not out.get("setup_success", False) or (bool(out["success"]) and not out["success"][-1]),
            "repeat": bool(early & late),
            "new_error": bool(v["new_error"]),
            "warned": bool(early),
        }
        for k, on in flags.items():
            if on:
                counts[k] += 1
                if len(examples[k]) < 4:
                    examples[k].append({"i": i, "ops": ops, "escapes": out["escapes"],
                                        "task_errors": out.get("task_errors"),
                                        "repeat": sorted(early & late)[:3], "errors": v["new_error"][:3]})
    for k, v in counts.items():
        print(f"RESULT {store}_{k}={v} mutants")
    print(f"RESULT {store}_driven={driven} mutants (seeds {start}..{i})")
    print(f"RESULT {store}_next_cycle_skipped_clean={skipped} mutants")
    for k, ex in examples.items():
        if k in ("escape", "failed", "repeat", "new_error"):
            for e in ex:
                print(f"EXAMPLE {k} {json.dumps(e, default=str)[:900]}")
    print(f"RESULT wall_s={time.time() - t0:.0f} s")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
