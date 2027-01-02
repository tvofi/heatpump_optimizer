"""A refused Tibber token in a real Home Assistant: is a refresh ever scheduled again, and what is on the phone. usage: core_auth.py <empty dir> <port>"""
import re,sys,pathlib
src=(pathlib.Path(__file__).parent/"core_outage.py").read_text()
src=src.replace('CASE, ROOT, PORT = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])','CASE, ROOT, PORT = "prices", Path(sys.argv[1]), int(sys.argv[2])')
a=src.index("    good = bad = 0"); b=src.index("    sys.stdout.flush()",a)
src=src[:a]+'''    from custom_components.heatpump_optimizer import coordinator as C, messages
    messages.STEADY = dt.timedelta(seconds=5)
    print("before: next refresh armed", coord._unsub_refresh is not None, "updates ok", coord.last_update_success, flush=True)
    async def refused(*a, **k):
        return "reauth", C.PriceFailure("refused")
    good, C.pull_prices = C.pull_prices, refused
    phone.clear(); await coord.async_refresh(); await asyncio.sleep(12)
    flows = [(f["context"]["source"], f["step_id"]) for f in hass.config_entries.flow.async_progress()]
    up = sorted((i.removesuffix("_" + eid), r.translation_key) for (d, i), r in ir.async_get(hass).issues.items() if d == base.DOMAIN and r.active)
    print("refused: next refresh armed", coord._unsub_refresh is not None, "| sign-in asked", flows, "| repairs", up, "| phone", phone, flush=True)
    C.pull_prices = good; phone.clear(); await coord.async_refresh(); await asyncio.sleep(2)
    print("signed in: next refresh armed", coord._unsub_refresh is not None, "ok", coord.last_update_success, flush=True)
'''+src[b:]
exec(compile(src,str(pathlib.Path(__file__)),"exec"))
