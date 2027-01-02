"""life.py <port> <token file>: what the page does through everything that can happen to a home. Prints one line each."""
import asyncio, json, sys, aiohttp
port, keep = sys.argv[1], sys.argv[2]; base = f"http://127.0.0.1:{port}"; tok = json.load(open(keep)); H = {"Authorization": f"Bearer {tok['access_token']}"}
D = "heatpump_optimizer"
async def main():
    async with aiohttp.ClientSession(headers=H) as s:
        async def rest(m, p, b=None):
            async with s.request(m, base + p, json=b) as r:
                t = await r.text()
                try: return json.loads(t)
                except Exception: return {"status": r.status, "text": t[:200]}
        sock = await s.ws_connect(base + "/api/websocket", max_msg_size=0); n = [0]
        await sock.receive_json(); await sock.send_json({"type": "auth", "access_token": tok["access_token"]}); await sock.receive_json()
        async def ws(**k):
            n[0] += 1; await sock.send_json({"id": n[0], **k})
            while True:
                a = await sock.receive_json()
                if a.get("id") in (n[0],) and a["type"] in ("result",): return a.get("result") if a["success"] else a["error"]
        async def panel():
            p = (await ws(type="get_panels")).get(D); return None if not p else {"title": p["title"], "cards": [c.get("space_entity") for c in p["config"]["cards"]]}
        async def say(what, wait=2.5): await asyncio.sleep(wait); print(f"{what:58} -> {json.dumps(await panel())}", flush=True)
        entries = lambda: rest("GET", "/api/config/config_entries/entry?domain=" + D)
        async def setup(name, page):
            r = await rest("POST", "/api/config/config_entries/flow", {"handler": D, "show_advanced_options": False}); f = r["flow_id"]
            async def go(b): return await rest("POST", f"/api/config/config_entries/flow/{f}", b)
            r = await go({"name": name, "price_source": "entity", "weather_entity": "weather.demo_weather_north" if name.startswith("Heat") else "weather.demo_weather_south"})
            if r.get("step_id") in ("price_sensor",): r = await go({"price_entity": "sensor.nordpool_se3"})
            if "data_schema" not in r: print("STANDS AT", json.dumps(r)[:400]); return r
            body = {}
            for g in r["data_schema"]:
                if "schema" in g: body[g["name"]] = {x["name"]: x["default"] for x in g["schema"] if "default" in x}
                elif "default" in g: body[g["name"]] = g["default"]
            r = await go(body)
            if r.get("type") in ("menu",): r = await go({"next_step_id": next(o for o in r["menu_options"] if "finish" in o)})
            if r.get("step_id") not in ("setup_overview",): print("STANDS AT", json.dumps(r)[:400]); return r
            return await go({} if page is None else {"card_page": page})
        async def option(entry, value):
            r = await rest("POST", "/api/config/config_entries/options/flow", {"handler": entry}); f = r["flow_id"]; out = [r.get("type")]
            for b in ({"next_step_id": "menu_overview_setup"}, {"next_step_id": "setup_overview"}, {"card_page": value}):
                r = await rest("POST", f"/api/config/config_entries/options/flow/{f}", b); out.append(r.get("step_id") or r.get("type"))
            return out
        es = await entries(); print("version", (await rest("GET", "/api/config"))["version"], "homes", [(e["title"], e["state"]) for e in es])
        if "--restart-check" in sys.argv: await say("after a restart of Home Assistant", 0); return
        before = json.dumps([await ws(type="lovelace/dashboards/list"), await ws(type="lovelace/resources")])
        await say("now", 0)
        if not es: r = await setup("Heat pump", True); print("set up, ticked:", r.get("type"), "| closing text:", r.get("description")); await say("a home set up with the box ticked", 6); es = await entries()
        a = es[0]["entry_id"]
        print("reload", await rest("POST", f"/api/config/config_entries/entry/{a}/reload")); await say("the integration reloaded")
        print("options", await option(a, False)); await say("unticked in the settings", 6)
        print("options", await option(a, True)); await say("ticked again in the settings", 6)
        r = await setup("Cottage", False); print("second home, unticked:", r.get("type"), "| closing text:", r.get("description")); await say("a second home without the page", 6)
        rest_ = [e["entry_id"] for e in await entries() if e["entry_id"] != a]
        if rest_:
            b = rest_[0]; print("options", await option(b, True)); await say("the second home ticked too", 6)
            print("disable", await ws(type="config_entries/disable", entry_id=a, disabled_by="user")); await say("the first home disabled", 4)
            print("enable", await ws(type="config_entries/disable", entry_id=a, disabled_by=None)); await say("the first home enabled", 8)
            print("remove", await rest("DELETE", f"/api/config/config_entries/entry/{b}")); await say("the second home removed", 4)
        print("disable", await ws(type="config_entries/disable", entry_id=a, disabled_by="user")); await say("the only home disabled", 4)
        print("enable", await ws(type="config_entries/disable", entry_id=a, disabled_by=None)); await say("and enabled", 8)
        if "--keep" not in sys.argv: print("remove", await rest("DELETE", f"/api/config/config_entries/entry/{a}")); await say("the only home removed", 4)
        after = json.dumps([await ws(type="lovelace/dashboards/list"), await ws(type="lovelace/resources")]); print("dashboards and card files:", "the same as before" if after in (before,) else f"{before} -> {after}")
asyncio.run(main())
