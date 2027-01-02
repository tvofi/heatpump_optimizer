"""seed.py <port> <token file>: onboards the throw-away user and posts the readings a home would have."""
import datetime as dt, json, math, os, sys, time, urllib.parse, urllib.request
base, keep = f"http://127.0.0.1:{sys.argv[1]}", sys.argv[2]
def call(path, body=None, token=None, form=False):
    data = None if body is None else (urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode())
    head = {} if form or body is None else {"Content-Type": "application/json"}
    if token: head["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(base + path, data, head), timeout=30) as r: return json.loads(r.read() or b"null")
for _ in range(240):
    try: call("/api/onboarding"); break
    except Exception: time.sleep(1)
if not os.path.exists(keep):
    code = call("/api/onboarding/users", {"client_id": base + "/", "name": "Lab", "username": "lab", "password": "lab-lab-lab", "language": "en"})["auth_code"]
    tok = call("/auth/token", {"client_id": base + "/", "grant_type": "authorization_code", "code": code}, form=True)
    for step in ("core_config", "analytics"):
        try: call(f"/api/onboarding/{step}", {}, tok["access_token"])
        except Exception as e: print("onboarding", step, e)
    try: call("/api/onboarding/integration", {"client_id": base + "/", "redirect_uri": base + "/"}, tok["access_token"])
    except Exception as e: print("onboarding integration", e)
    json.dump({**tok, "hassUrl": base, "clientId": base + "/"}, open(keep, "w"))
tok = json.load(open(keep))
new = call("/auth/token", {"client_id": base + "/", "grant_type": "refresh_token", "refresh_token": tok["refresh_token"]}, form=True)
tok.update(new); tok["expires"] = int((time.time() + tok["expires_in"]) * 1000); json.dump(tok, open(keep, "w"))
zone = dt.timezone(dt.timedelta(hours=1)); day = dt.datetime.now(zone).replace(hour=0, minute=0, second=0, microsecond=0)
def rows(d): return [{"start": (d + dt.timedelta(hours=h)).isoformat(), "end": (d + dt.timedelta(hours=h + 1)).isoformat(), "value": round(0.9 + 0.6 * math.sin(h / 24 * 2 * math.pi), 3)} for h in range(24)]
put = lambda i, s, a: call(f"/api/states/{i}", {"state": str(s), "attributes": a}, tok["access_token"])
put("sensor.nordpool_se3", 1.1, {"unit_of_measurement": "SEK/kWh", "currency": "SEK", "friendly_name": "Electricity price", "raw_today": rows(day), "raw_tomorrow": rows(day + dt.timedelta(days=1)), "tomorrow_valid": True})
for i, s, n, k, u in (("living_room", 20.6, "Living room", "temperature", "\u00b0C"), ("garden", -3.1, "Garden", "temperature", "\u00b0C"), ("hot_water_tank", 47.5, "Hot water tank", "temperature", "\u00b0C"), ("pump_power", 900, "Heat pump power", "power", "W")):
    put(f"sensor.{i}", s, {"unit_of_measurement": u, "device_class": k, "state_class": "measurement", "friendly_name": n})
print("seeded", call("/api/config", token=tok["access_token"])["version"])
