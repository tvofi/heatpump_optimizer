"""Home Assistant's end, real homeassistant package: set_away -> store (JSON) -> restore -> DateTimeEntity.state.
stdin: [[zone, typed, now_iso], ...]; stdout: [{stored, state, active}|{refused}]"""
import sys, json, asyncio
from types import SimpleNamespace as NS
from datetime import datetime
from zoneinfo import ZoneInfo
import homeassistant
assert "hastub" not in homeassistant.__path__[0]
from homeassistant.util import dt as du
from homeassistant.exceptions import ServiceValidationError
from custom_components.heatpump_optimizer import away, services, coordinator, datetime as dtp
C = coordinator.HeatPumpOptimizerCoordinator
async def main():
    out = []
    for zone, typed, now in json.load(sys.stdin):
        du.set_default_time_zone(ZoneInfo(zone))
        n = datetime.fromisoformat(now)
        du.now = lambda tz=None, n=n: n.astimezone(tz or du.DEFAULT_TIME_ZONE)
        saved = {}
        async def persist(c, st): saved["p"] = json.loads(json.dumps(away._override_payload(st)))
        async def ok(*a, **k): return None
        away.persist_override = persist; coordinator.boost.session_restored = ok
        coord = NS(_away_state=away.AwayState(override_active=True), async_request_refresh=ok)
        coord.async_set_away = lambda **k: C.async_set_away(coord, **k)
        services._loaded_coordinators = lambda h: [("e", coord)]
        try: await services.handle_set_away(None, NS(data={"return_time": typed}))
        except ServiceValidationError as e: out.append({"refused": str(e)}); continue
        st = away.apply_override_payload(away.AwayState(), saved["p"])
        ent = dtp.AwayReturnDateTime.__new__(dtp.AwayReturnDateTime)
        ent.coordinator = NS(away_state=st)
        out.append({"stored": saved["p"]["return_time"], "state": ent.state or "unknown", "active": st.override_active})
    json.dump(out, sys.stdout)
asyncio.run(main())
