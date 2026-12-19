"""V2 for D1-k3-6: records on the ROOT logger (any logger, any level) emitted during
one real validate_tibber_token call (plus the calling flow does nothing extra: read),
per failure class; and the number of distinct verdicts across the failure classes.
Metric: root_records[probe]; diagnosable = probes with >=1 record carrying exc_info or the exception text."""
import asyncio, logging, sys
sys.path.insert(0, "custom_components")
from unittest import mock
from heatpump_optimizer import config_flow as cf

class Cap(logging.Handler):
    def __init__(s): super().__init__(logging.NOTSET); s.r = []
    def emit(s, rec): s.r.append(rec)

class Resp:
    def __init__(s, status, body): s.status = status; s._b = body
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def json(s):
        if isinstance(s._b, BaseException): raise s._b
        return s._b

class Sess:
    def __init__(s, behaviour): s.b = behaviour
    def post(s, *a, **k):
        if isinstance(s.b, BaseException): raise s.b
        return Resp(*s.b)

probes = {
    "network_oserror": OSError("Network unreachable"),
    "timeout": asyncio.TimeoutError(),
    "200_non_json": (200, ValueError("Attempt to decode JSON with unexpected mimetype")),
    "200_json_null": (200, None),
    "programming_error": AttributeError("'NoneType' object has no attribute 'post'"),
}
async def main():
    root = logging.getLogger(); root.setLevel(logging.NOTSET)
    verdicts = set(); diag = 0
    for name, b in list(probes.items()) + [("NULL_ok", (200, {"data": {"viewer": {"name": "x"}}})), ("NULL_401", (401, None))]:
        cap = Cap(); root.addHandler(cap)
        with mock.patch.object(cf, "async_get_clientsession", lambda h, b=b: Sess(b)):
            v = await cf.validate_tibber_token(object(), "tok")
        root.removeHandler(cap)
        rel = [r for r in cap.r if not r.name.startswith("asyncio")]
        d = any(r.exc_info or str(b) in r.getMessage() for r in rel) if rel else False
        if not name.startswith("NULL"): verdicts.add(v); diag += d
        print(f"RESULT {name}: verdict={v} root_records={len(rel)} diagnosable={int(d)}")
    print(f"RESULT distinct_verdicts_over_5_failures={len(verdicts)} diagnosable_failures={diag}/5")
asyncio.run(main())
