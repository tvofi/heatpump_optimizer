"""Reviewer's own: break each part shadow() leans on, run gate.main() as ci.yml does, and compare rc and the
non-SHADOW output with (a) the same tree unbroken and (b) the baseline gate.py. argv: <trial tree> <main tree>"""
import contextlib, importlib.util, io, json, os, sys, tempfile, time, threading, socket
from pathlib import Path
from unittest import mock

T, M = Path(sys.argv[1]), Path(sys.argv[2])


def load(tree, tag):
    for m in [m for m in sys.modules if (getattr(sys.modules[m], "__file__", "") or "").startswith(str(tree.parent))]:
        del sys.modules[m]
    sys.path.insert(0, str(tree / "tools/ci"))
    spec = importlib.util.spec_from_file_location("gate", tree / "tools/ci/gate.py")
    g = importlib.util.module_from_spec(spec); sys.modules["gate"] = g; spec.loader.exec_module(g)
    sys.path.pop(0)
    return g


base, new = load(M, "m"), load(T, "t")
for _g in (base, new): _g.GATE_ABSENT_MAX_S = _g.GATE_WAIT_MAX_S = 0
NAMES = sorted(set(n for v in new.REQUIRED.values() for n in v))


def world(kind_pass=True, attempts=1, prelude="success", drop=()):
    jobs = [{"name": "prelude", "status": "completed", "conclusion": prelude, "started_at": "t1", "runner_id": 1, "steps": []}]
    for n in NAMES:
        if n in drop: continue
        jobs.append({"name": n, "status": "completed", "conclusion": "success" if kind_pass else "failure",
                     "started_at": "t1", "runner_id": 1, "steps": []})
    def get(path, params=None):
        if path.endswith("/pulls/7"):
            return 200, {}, {"state": "open", "head": {"sha": "H", "repo": {"full_name": "o/r"}}, "base": {"ref": "main"}}
        if path.endswith("ci.yml/runs"):
            return 200, {}, {"workflow_runs": [{"id": 1, "display_title": "CI code pr=7 base=main sha=H", "status": "completed",
                                                "run_attempt": attempts, "created_at": "t0"}]}
        return 200, {}, {"jobs": [dict(j) for j in jobs]}
    return get


def run(g, get, att=1, prelude="success", plant=None, stdout=None, event="pull_request"):
    ev = {"action": "synchronize", "pull_request": {"number": 7, "base": {"ref": "main"}, "head": {"sha": "H"}}}
    buf = stdout or io.StringIO()
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(buf), \
            mock.patch.object(g, "reaches_custom_components", lambda b, h: True):
        # defaults bound at def time, so patch the functions' defaults too
        for f in ("judge", "shadow"):
            fn = getattr(g, f, None)
            if fn and fn.__defaults__:
                fn.__defaults__ = tuple((lambda b, h: True) if getattr(x, "__name__", "") == "reaches_custom_components" else x
                                        for x in fn.__defaults__)
        Path(d, "e.json").write_text(json.dumps(ev))
        ctxs = [mock.patch.dict(g.__dict__, plant or {})]
        with ctxs[0]:
            try:
                rc = g.main(["--pr", "7", "--base", "main", "--kind", "code" if prelude == "success" else ""], get, None, {
                    "GITHUB_EVENT_NAME": event, "GITHUB_EVENT_PATH": str(Path(d, "e.json")), "GITHUB_SHA": "H",
                    "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": str(att),
                    "WORKSET": " ".join(g.workset("code", "7")) if prelude == "success" else "", "FAST_SHARDS": ""})
            except BaseException as e:  # noqa: BLE001
                rc = f"RAISED {type(e).__name__}"
    if stdout: return rc, None, None
    ls = buf.getvalue().splitlines()
    return rc, [x for x in ls if not x.startswith("SHADOW ")], [x for x in ls if x.startswith("SHADOW ")]


bad = n = 0
def cmp(label, got, want):
    global bad, n
    n += 1; ok = got == want; bad += not ok
    print(("same    " if ok else "CHANGED ") + label + ("" if ok else f": {got} want {want}"))


def raiser(e):
    def f(*a, **k): raise e
    return f

class Weird(Exception):
    def __str__(self): raise ValueError("no str")

WORLDS = {"green": (dict(), 1, "success"), "red": (dict(kind_pass=False), 1, "success"),
          "absent": (dict(drop=("codeql / codeql", "hassfest / hassfest")), 1, "success"),
          "cancelled prelude, attempt 2": (dict(prelude="cancelled", drop=NAMES), 2, "cancelled")}
real_gate, real_read = new.gate, new.read_api
def gate_rec(e):
    return lambda ctx, api: (raiser(e)() if api.get("record") is not None else real_gate(ctx, api))
def read_hist(fn):
    return lambda *a, history=False, **k: fn() if history else real_read(*a, history=history, **k)
def spin():
    t = time.monotonic()
    while time.monotonic() - t < 5: pass
def swallow():          # a read whose own code catches Exception, as a retry loop would
    t = time.monotonic()
    while time.monotonic() - t < 3:
        try: time.sleep(3)
        except Exception: pass
PLANTS = {
    "attempts raises KeyError": {"attempts": raiser(KeyError("x"))},
    "attempts returns None": {"attempts": lambda *a: None},
    "attempts returns junk": {"attempts": lambda *a: [{"tests / typing": ("completed",)}]},
    "by_record raises": {"by_record": raiser(RecursionError("deep"))},
    "began raises": {"began": raiser(TypeError("x"))},
    "lane raises": {"lane": raiser(TypeError("x"))},
    "gate with a record raises": {"gate": gate_rec(ZeroDivisionError("x"))},
    "gate with a record raises MemoryError": {"gate": gate_rec(MemoryError())},
    "history read raises ApiError": {"read_api": read_hist(raiser(new.ghapi.ApiError("p", 500)))},
    "history read raises RateLimited": {"read_api": read_hist(raiser(new.ghapi.RateLimited("p", 1)))},
    "history read spins past the bound": {"read_api": read_hist(spin), "SHADOW_MAX_S": 1},
    "history read swallows the alarm": {"read_api": read_hist(swallow), "SHADOW_MAX_S": 1},
    "SHADOW_RECORDS empty": {"SHADOW_RECORDS": {}},
    "SHADOW_RECORDS malformed": {"SHADOW_RECORDS": {"x": {}}},
    "RECORD_UNITS holds every unit": {"RECORD_UNITS": tuple(new.UNITS)},
    "SystemExit in the shadow": {"read_api": read_hist(raiser(SystemExit(0)))},
    "an exception whose str raises": {"read_api": read_hist(raiser(Weird()))},
    "non-ASCII error text": {"read_api": read_hist(raiser(ValueError("caf\u00e9 \u2014")))},
    "a lone surrogate in the error text": {"read_api": read_hist(raiser(ValueError("\udcff")))},
}
for w, (kw, att, pre) in WORLDS.items():
    b, t = run(base, world(attempts=att, **kw), att, pre), run(new, world(attempts=att, **kw), att, pre)
    print(f"-- {w}: rc {b[0]}, first line {b[1][:1]}; SHADOW lines {len(t[2])}")
    cmp(f"{w}: unbroken against main", t[:2], b[:2])
    for label, plant in PLANTS.items():
        g = run(new, world(attempts=att, **kw), att, pre, plant)
        cmp(f"{w}: {label}", g[:2], b[:2])
# a deciding read that fails
for label, e in (("ApiError", lambda m: m.ghapi.ApiError("p", 500)), ("RateLimited", lambda m: m.ghapi.RateLimited("p", 1))):
    b, t = run(base, raiser(e(base))), run(new, raiser(e(new)))
    cmp(f"a deciding {label}", t[:2], b[:2])
# an ASCII stdout, as under LC_ALL=C with no UTF-8 mode
for w in ("green",):
    kw, att, pre = WORLDS[w]
    out = io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict")
    g = run(new, world(**kw), att, pre, {"read_api": read_hist(raiser(ValueError("caf\u00e9")))}, stdout=out)
    cmp(f"{w}: ASCII stdout and a non-ASCII error text", g[0], 0)
# the real client against a server that never answers: does the bound hold through ghapi's retries?
srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(8)
os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1"
real = lambda *a: new.ghapi.get(f"http://127.0.0.1:{srv.getsockname()[1]}/x")
t0 = time.monotonic(); g = run(new, world(), 1, "success", {"attempts": real, "SHADOW_MAX_S": 2})
cmp("the real client hanging", (g[0], g[1]), (0, ["PASS"])); print(f"        took {time.monotonic() - t0:.1f} s of a 2 s bound; {g[2]}")
print(f"RESULT shadow_attack={n} changed={bad}")
