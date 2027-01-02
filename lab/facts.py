"""facts.py <port> <token file> <label>: is the page there before and after prices arrive, is the box there, is a plan there."""
import json, sys, asyncio, subprocess, aiohttp
port, keep, label = sys.argv[1:4]; base = f"http://127.0.0.1:{port}"
async def main():
    import time, urllib.parse, urllib.request
    t = json.load(open(keep)); body = urllib.parse.urlencode({"client_id": base + "/", "grant_type": "refresh_token", "refresh_token": t["refresh_token"]}).encode()
    for _ in range(120):
        try: t.update(json.loads(urllib.request.urlopen(base + "/auth/token", body, timeout=5).read())); break
        except OSError: time.sleep(0.5)
    json.dump(t, open(keep, "w"))
    tok = json.load(open(keep))["access_token"]
    async with aiohttp.ClientSession(headers={"Authorization": f"Bearer {tok}"}) as s:
        for _ in range(15):
            try:
                if (await (await s.get(base + "/api/config")).json()).get("state") in ("RUNNING",): break
            except Exception: pass
            await asyncio.sleep(1)
        async def panel():
            async with s.ws_connect(base + "/api/websocket", max_msg_size=0) as sock:
                await sock.receive_json(); await sock.send_json({"type": "auth", "access_token": tok}); await sock.receive_json()
                await sock.send_json({"id": 1, "type": "get_panels"}); p = (await sock.receive_json())["result"].get("heatpump_optimizer")
                return "yes, " + str(len(p["config"]["cards"])) + " card, " + str(p["config"]["cards"][0].get("space_entity")) if p else "no"
        async def entry(): return (await (await s.get(base + "/api/config/config_entries/entry?domain=heatpump_optimizer")).json())[0]
        for _ in range(60):
            e = await entry()
            if e["state"] in ("setup_retry", "loaded"): break
            await asyncio.sleep(1)
        first = f"no prices yet ({e['state']}): page {await panel()}; card file {(await s.get(base + '/heatpump_optimizer_static/heatpump-optimizer-card.js')).status}"
        subprocess.run(["python3", "seed.py", port, keep], check=True, capture_output=True)
        await s.post(base + f"/api/config/config_entries/entry/{e['entry_id']}/reload")
        for _ in range(60):
            plan = [x for x in await (await s.get(base + "/api/states")).json() if x["attributes"].get("plan_kind") in ("space",)]
            if plan and plan[0]["state"] not in ("no plan", "unknown", "unavailable"): break
            await asyncio.sleep(1)
        t = (plan[0]["attributes"].get("setup_topology") or {}) if plan else {}
        print(f"{label}: {first} | then ({(await entry())['state']}): page {await panel()}; box {[('done ' if r['done'] else '') + r['label'] for r in t['first_steps']] if 'first_steps' in t else 'no'}; gaps {len(t.get('sensor_gaps', []))}; plan {plan[0]['state'] if plan else None}")
asyncio.run(main())
