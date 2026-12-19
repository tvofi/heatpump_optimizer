"""D10 platinum / inject-websession + async-dependency census (non-finding harness).

Metric: over custom_components/heatpump_optimizer/*.py, (a) calls constructing an
HTTP client session (aiohttp.ClientSession / TCPConnector, httpx.Client /
AsyncClient, requests.*, urllib.request.urlopen, http.client.*Connection);
(b) calls to async_get_clientsession / async_create_clientsession /
get_async_client; (c) imports of third-party modules outside homeassistant,
voluptuous, aiohttp, numpy, scipy, threadpoolctl and the stdlib.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D10/websession.py
Expected at baseline: own_sessions=0 shared_session_calls=3 foreign_imports=0 (exact).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR linux container.
Perturbation: replace async_get_clientsession(hass) in open_meteo.py with
aiohttp.ClientSession() -> own_sessions=1, shared_session_calls=2.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, pathlib, sys

print("thread_factor=1 (pinned)")
OWN = {"ClientSession", "TCPConnector", "AsyncClient", "Client", "urlopen",
       "HTTPConnection", "HTTPSConnection"}
OWN_MODS = {"aiohttp", "httpx", "requests", "urllib", "http"}
SHARED = {"async_get_clientsession", "async_create_clientsession", "get_async_client",
          "create_async_httpx_client"}
ALLOWED = {"homeassistant", "voluptuous", "aiohttp", "numpy", "scipy", "threadpoolctl"}
own = shared = 0
foreign = []
for p in sorted(pathlib.Path("custom_components/heatpump_optimizer").glob("*.py")):
    t = ast.parse(p.read_text(encoding="utf-8"))
    for n in ast.walk(t):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            base = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ""
            if name in SHARED:
                shared += 1; print("SHARED", f"{p.name}:{n.lineno}", name)
            elif name in OWN and (base in OWN_MODS or name in {"ClientSession", "urlopen"}):
                own += 1; print("OWN", f"{p.name}:{n.lineno}", base, name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            if isinstance(n, ast.ImportFrom) and (n.level or not n.module):
                continue
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module]
            for m in mods:
                top = m.split(".")[0]
                if top not in sys.stdlib_module_names and top not in ALLOWED:
                    foreign.append(f"{p.name}:{n.lineno} {m}")
for f in foreign:
    print("FOREIGN", f)
print(f"RESULT own_sessions={own}")
print(f"RESULT shared_session_calls={shared}")
print(f"RESULT foreign_imports={len(foreign)}")
