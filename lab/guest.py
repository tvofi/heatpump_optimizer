"""guest.py <port> <token file> <guest token file>: a family member who is not an administrator."""
import asyncio, json, sys, time, aiohttp
port, keep, guest = sys.argv[1:4]; base = f"http://127.0.0.1:{port}"; tok = json.load(open(keep)); word = "lab-guest"
async def main():
    async with aiohttp.ClientSession() as s:
        sock = await s.ws_connect(base + "/api/websocket", max_msg_size=0); await sock.receive_json(); await sock.send_json({"type": "auth", "access_token": tok["access_token"]}); await sock.receive_json(); n = [0]
        async def ws(**k):
            n[0] += 1; await sock.send_json({"id": n[0], **k}); return (await sock.receive_json())
        u = (await ws(type="config/auth/create", name="Guest", group_ids=["system-users"]))["result"]["user"]["id"]
        print("made", (await ws(type="config/auth_provider/homeassistant/create", user_id=u, username="guest", password=word))["success"])
        f = await (await s.post(base + "/auth/login_flow", json={"client_id": base + "/", "handler": ["homeassistant", None], "redirect_uri": base + "/"})).json()
        r = await (await s.post(base + f"/auth/login_flow/{f['flow_id']}", json={"client_id": base + "/", "username": "guest", "password": word})).json()
        t = await (await s.post(base + "/auth/token", data={"client_id": base + "/", "grant_type": "authorization_code", "code": r["result"]})).json()
        json.dump({**t, "hassUrl": base, "clientId": base + "/", "expires": int((time.time() + t["expires_in"]) * 1000)}, open(guest, "w")); print("guest", "ok" if "access_token" in t else t)
asyncio.run(main())
