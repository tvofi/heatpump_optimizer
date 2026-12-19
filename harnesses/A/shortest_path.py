"""D4-k2 A / I2: the shortest config-flow path to an entry, and the required
free values on it that have neither a default nor a picker.

Measures: a breadth-first walk of HeatPumpOptimizerConfigFlow from
async_step_user to create_entry, taking every menu option at every menu
(menus count as pages), submitting each form untouched (the defaults and
suggested values the schema carries) with every entity/device picker the
step refuses empty filled with a synthetic id. When a form re-renders with an
error on a field that is NOT a picker, that field is a required free value
with no usable default: it is counted (once per field per path) and then
filled with a synthetic value so the walk continues. The Tibber probe is
answered "valid" (tests/entities.py's _FlowOKSession), as in the suite.

Count's key: the step results the flow returns (form/menu/create_entry) and
the error keys it re-renders; not the schema markers alone (tibber_token is
marked Optional and still refused blank).

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/shortest_path.py
      ... --perturb-entity-default  (config_flow.DEFAULT_PRICE_SOURCE ->
      "entity" and the user page's default with it: the shortest path's
      required free values must fall from 1 to 0)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
Expected at baseline: shortest_path_pages=4 required_free_no_default=1 paths_explored>=3.
RESULT lines: shortest_path_pages, required_free_no_default, paths_explored,
thread_factor, load1, swapins.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403
import copy  # noqa: E402
from collections import deque  # noqa: E402
from unittest import mock  # noqa: E402

PICKERS = {"EntitySelector", "DeviceSelector", "AreaSelector"}


class _OK:
    class _Resp:
        status = 200

        async def json(self):
            return {"data": {"viewer": {"name": "Home"}}}

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

    def post(self, *a, **k):
        return self._Resp()


def walk():
    flow = new_config()
    start = run(flow.async_step_user(None))
    queue = deque([(flow, start, ["user"], [])])
    done = []
    explored = 0
    while queue:
        flow, result, path, free = queue.popleft()
        explored += 1
        if len(path) > 25:
            continue
        if result.get("type") == "create_entry":
            done.append((path, free))
            continue
        if result.get("type") == "menu":
            for opt in result["menu_options"]:
                if opt.startswith("assistant"):
                    continue  # needs a pasted AI reply: never shortest
                f2 = copy.deepcopy(flow)
                try:
                    r2 = run(getattr(f2, f"async_step_{opt}")(None))
                except Exception as exc:  # a branch the stub cannot drive
                    print(f"  branch {opt} not driven: {type(exc).__name__}")
                    continue
                queue.append((f2, r2, path + [r2.get("step_id") or opt], list(free)))
            continue
        if result.get("type") != "form":
            done.append((path + [f"<{result.get('type')}:{result.get('reason')}>"], free))
            continue
        step = result["step_id"]
        schema = result.get("data_schema")
        kinds = {k: kind(v) for _s, k, _m, v in fields(schema)}
        overrides = {}
        nxt = None
        for _ in range(6):
            f2 = copy.deepcopy(flow)
            answers = untouched(schema, overrides)
            try:
                validated = schema(answers) if schema is not None else answers
            except Exception as exc:  # the schema's own Required / range refusal
                refused = [str(e.path[-1]) for e in getattr(exc, "errors", [exc]) if getattr(e, "path", None)]
                problems = {k: "schema_required" for k in refused}
            else:
                r2 = run(getattr(f2, f"async_step_{step}")(validated))
                if r2.get("type") == "form" and r2.get("step_id") == step and r2.get("errors"):
                    problems = dict(r2["errors"])
                else:
                    nxt = (f2, r2)
                    break
            grew = False
            for key, code in problems.items():
                if key == "base" or key in overrides:
                    continue
                grew = True
                if kinds.get(key) in PICKERS:
                    overrides[key] = f"weather.synthetic" if "weather" in key else f"sensor.synthetic_{key}"
                else:
                    free.append((step, key, code))
                    overrides[key] = "synthetic"
            if not grew:
                break
        if nxt is None:
            print(f"  form {step} could not be passed: {problems}")
            continue
        f2, r2 = nxt
        queue.append((f2, r2, path + ([r2.get("step_id")] if r2.get("type") in ("form", "menu") else []), free))
    return done, explored


def main():
    t0, c0 = time.time(), time.process_time()
    with mock.patch.object(cf, "async_get_clientsession", lambda hass, verify_ssl=True: _OK()):
        done, explored = walk()
    done.sort(key=lambda d: len(d[0]))
    for path, free in done[:6]:
        print(f"  path ({len(path)} pages): {' > '.join(path)}; required free values: {free}")
    path, free = done[0]
    print(f"RESULT shortest_path_pages={len(path)} pages")
    print(f"RESULT required_free_no_default={len({(s, k) for s, k, _c in free})} count")
    print(f"RESULT paths_explored={explored} count")
    footer(t0, c0)


if __name__ == "__main__":
    if "--perturb-entity-default" in sys.argv:
        real = cf._user_credentials_fields

        def entity_first():
            out = {}
            for marker, widget in real().items():
                if str(marker) == cf.CONF_PRICE_SOURCE:
                    marker = type(marker)(cf.CONF_PRICE_SOURCE, default=cf.PRICE_SOURCE_ENTITY)
                out[marker] = widget
            return out

        with mock.patch.object(cf, "DEFAULT_PRICE_SOURCE", cf.PRICE_SOURCE_ENTITY), \
                mock.patch.object(cf, "_user_credentials_fields", entity_first):
            main()
    else:
        main()
