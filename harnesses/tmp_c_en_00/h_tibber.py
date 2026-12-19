"""D6 c_en_00 harness: does the Tibber price fetch read HOURLY prices, as en.json's
tibber_token description says ("Used to read your hourly electricity prices.")?
Usage (from a tree root): PYTHONPATH=tests/hastub python3 h_tibber.py [ROOT]
Drives production price_model.pull_prices with a fake aiohttp session that records
each GraphQL body and answers a well-formed quarter-hour payload. Key: the resolution
of the FIRST query production sends and the step length of the rows it returns.
RESULT false_rows = number of en.json units claiming "hourly" Tibber prices whose
claim the delivered rows contradict (0 when the fetch is hourly)."""
import sys, os, json, asyncio, datetime as dt
root = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(root, 'tests/hastub')); sys.path.insert(0, root)
from custom_components.heatpump_optimizer import price_model as pm
bodies = []
start = dt.datetime(2026, 12, 19, tzinfo=dt.timezone.utc)
def series(step_min, n):
    return [{"total": 1.0, "startsAt": (start + dt.timedelta(minutes=step_min*i)).isoformat(), "level": "NORMAL"} for i in range(n)]
class Resp:
    def __init__(s, body): s.status = 200; s.body = body
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def json(s):
        q = 'QUARTER_HOURLY' in s.body
        step = 15 if q else 60
        return {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
            "current": series(step, 1)[0], "today": series(step, 96 if q else 24), "tomorrow": []}}}]}}}
class Session:
    def post(s, url, data=None, headers=None, timeout=None):
        bodies.append(data); return Resp(data)
status, rows = asyncio.run(pm.pull_prices(Session(), {"price_source": "tibber", "tibber_token": "x"}))
first_quarter = 'QUARTER_HOURLY' in bodies[0]
steps = None
if status == 'ok' and len(rows) > 1:
    a = rows[0].get('starts_at'); b = rows[1].get('starts_at')
    try: steps = (dt.datetime.fromisoformat(str(b)) - dt.datetime.fromisoformat(str(a))).total_seconds() / 60
    except Exception: steps = None
en = json.load(open(os.path.join(root, 'custom_components/heatpump_optimizer/translations/en.json')))
claims = []
def walk(v, p):
    if isinstance(v, dict):
        for k, x in v.items(): walk(x, p + [k])
    elif isinstance(v, str) and 'hourly electricity prices' in v and p[-1] == 'tibber_token': claims.append('.'.join(p))
walk(en, [])
print('queries_sent', len(bodies), 'first_query_quarter_hourly', first_quarter, 'status', status, 'rows', len(rows) if status == 'ok' else rows, 'row_step_min', steps)
print('hourly_claim_keys', len(claims))
hourly_delivered = status == 'ok' and steps is not None and steps >= 60
print('RESULT false_rows=%d' % (0 if hourly_delivered else len(claims)))
