import sys,os,asyncio,ast
sys.path[:0]=["tests","custom_components"]
from pathlib import Path
from datetime import datetime,timedelta,timezone
from harness import *
from harness import FakeEntry,FakeHass,FakeState,Results,UTC
R=Results("probe")
import numpy as np
from types import SimpleNamespace
from heatpump_optimizer import price_model as _rmt_pm
from heatpump_optimizer import const as _rmt_const
R.section("#4502: external price rows are bounded by market plausibility, not finiteness only")
_rmt_t0 = datetime(2026, 3, 2, 6, 0, tzinfo=UTC)
_rmt_e_rows = [{"start": (_rmt_t0 + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(4)]
_rmt_e_rows[1] = {"start": _rmt_e_rows[1]["start"], "value": 1e300}
_rmt_e_rows[2] = {"start": _rmt_e_rows[2]["start"], "value": -5.0}
_rmt_parsed_e = _rmt_pm.prices_from_entity_attributes({"raw_today": _rmt_e_rows}, vat=1.0, surcharge=0.0)
_rmt_parsed_t = _rmt_pm.prices_from_tibber_payload({
    "data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 1.2},
        {"startsAt": (_rmt_t0 + timedelta(hours=1)).isoformat(), "total": 1e300},
        {"startsAt": (_rmt_t0 + timedelta(hours=2)).isoformat(), "total": -1e5},
    ]}}}]}}
})
_rmt_all_bad = _rmt_pm.prices_from_entity_attributes({"raw_today": [
    {"start": _rmt_t0.isoformat(), "value": 1e300}
]})
_rmt_vnd = _rmt_pm.prices_from_entity_attributes(
    {"unit_of_measurement": "VND/kWh", "raw_today": [{"start": _rmt_t0.isoformat(), "value": 3000.0}]},
    vat=1.0, surcharge=0.0,
)
R.check(
    "entity and Tibber ingress drop implausible prices, keep negative spot and VND (#4502)",
    isinstance(_rmt_parsed_e, list) and [r["total"] for r in _rmt_parsed_e] == [0.5, -5.0, 0.5]
    and isinstance(_rmt_parsed_t, list) and [r["total"] for r in _rmt_parsed_t] == [1.2]
    and isinstance(_rmt_all_bad, str)
    and isinstance(_rmt_vnd, list) and len(_rmt_vnd) == 1,
    f"e={_rmt_parsed_e!r} t={_rmt_parsed_t!r} all_bad={_rmt_all_bad!r} vnd={_rmt_vnd!r}",
)
import asyncio as _rmt_asyncio  # noqa: E402
from types import SimpleNamespace as _RmtNS  # noqa: E402

_rmt_bool_kept = _rmt_pm._keep_plausible_rows(
    [
        {"total": True, "starts_at": _rmt_t0.isoformat()},
        {"total": False, "starts_at": (_rmt_t0 + timedelta(hours=1)).isoformat()},
        {"total": 1.5, "starts_at": (_rmt_t0 + timedelta(hours=2)).isoformat()},
    ],
    1000.0,
)
class _RmtResp:
    def __init__(self, status, body):
        self.status, self._body = status, body
    async def __aenter__(self):
        return self
    async def __aexit__(self, *_a):
        return False
    async def json(self):
        return self._body
class _RmtSess:
    def __init__(self, replies):
        self._replies = list(replies)
    def post(self, *_a, **_kw):
        return _RmtResp(*self._replies.pop(0))
_rmt_vnd_payload = {
    "data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 2500.0},
        {"startsAt": (_rmt_t0 + timedelta(hours=1)).isoformat(), "total": 3000.0},
    ]}}}]}}
}
_rmt_pull_tib_q = _rmt_asyncio.run(_rmt_pm.pull_prices(
    _RmtSess([(200, _rmt_vnd_payload)]), {_rmt_const.CONF_TIBBER_TOKEN: "tok"}, currency="VND",
))
_rmt_pull_tib_h = _rmt_asyncio.run(_rmt_pm.pull_prices(
    _RmtSess([(200, {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": []}}}]}}}), (200, _rmt_vnd_payload)]),
    {_rmt_const.CONF_TIBBER_TOKEN: "tok"},
    currency="VND",
))
_rmt_pull_ent = _rmt_asyncio.run(_rmt_pm.pull_prices(
    None,
    {_rmt_const.CONF_PRICE_SOURCE: _rmt_const.PRICE_SOURCE_ENTITY, _rmt_const.CONF_PRICE_ENTITY: "sensor.p"},
    _RmtNS(state="2500", attributes={"raw_today": [{"start": _rmt_t0.isoformat(), "value": 2500.0}]}),
    currency="VND",
))
R.check(
    "_keep_plausible_rows rejects bool and pull_prices forwards currency (#4502)",
    [r["total"] for r in _rmt_bool_kept] == [1.5]
    and _rmt_pull_tib_q[0] == "ok" and [r["total"] for r in _rmt_pull_tib_q[1]] == [2500.0, 3000.0]
    and _rmt_pull_tib_h[0] == "ok" and [r["total"] for r in _rmt_pull_tib_h[1]] == [2500.0, 3000.0]
    and _rmt_pull_ent[0] == "ok" and [r["total"] for r in _rmt_pull_ent[1]] == [2500.0],
    f"bool={_rmt_bool_kept!r} tib_q={_rmt_pull_tib_q!r} tib_h={_rmt_pull_tib_h!r} ent={_rmt_pull_ent!r}",
)

import logging as _rmt_logging  # noqa: E402


class _RmtOwner:
    pass


class _RmtCap(_rmt_logging.Handler):
    def __init__(self):
        super().__init__(level=_rmt_logging.INFO)
        self.records = []

    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))


_rmt_owner = _RmtOwner()
_rmt_bad_rows = [{"total": 1e300, "starts_at": _rmt_t0.isoformat()}, {"total": 1.5, "starts_at": (_rmt_t0 + timedelta(hours=1)).isoformat()}]
_rmt_good_rows = [{"total": 1.5, "starts_at": _rmt_t0.isoformat()}]
_rmt_log = _rmt_logging.getLogger("heatpump_optimizer.log_latch")
_rmt_cap = _RmtCap()
_rmt_prev_lvl = _rmt_log.level
_rmt_log.addHandler(_rmt_cap)
_rmt_log.setLevel(_rmt_logging.INFO)
try:
    _rmt_pm._keep_plausible_rows(_rmt_bad_rows, 1000.0, owner=_rmt_owner)
    _rmt_pm._keep_plausible_rows(_rmt_bad_rows, 1000.0, owner=_rmt_owner)
    _rmt_pm._keep_plausible_rows(_rmt_good_rows, 1000.0, owner=_rmt_owner)
    _rmt_pm._keep_plausible_rows(_rmt_bad_rows, 1000.0, owner=_rmt_owner)
    _rmt_q_bad = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 1e300},
    ]}}}]}}}
    _rmt_h_ok = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"startsAt": _rmt_t0.isoformat(), "total": 1.5},
    ]}}}]}}}
    _rmt_qh_owner = _RmtOwner()
    _rmt_qh_start = len(_rmt_cap.records)
    _rmt_asyncio.run(_rmt_pm.pull_prices(_RmtSess([(200, _rmt_q_bad), (200, _rmt_h_ok)]), {_rmt_const.CONF_TIBBER_TOKEN: "tok"}, owner=_rmt_qh_owner))
    _rmt_asyncio.run(_rmt_pm.pull_prices(_RmtSess([(200, _rmt_q_bad), (200, _rmt_h_ok)]), {_rmt_const.CONF_TIBBER_TOKEN: "tok"}, owner=_rmt_qh_owner))
finally:
    _rmt_log.setLevel(_rmt_prev_lvl)
    _rmt_log.removeHandler(_rmt_cap)
_rmt_direct_lvls = [lvl for lvl, _ in _rmt_cap.records[:_rmt_qh_start]]
_rmt_qh_warns = [m for lvl, m in _rmt_cap.records[_rmt_qh_start:] if lvl == _rmt_logging.WARNING]
R.check(
    "_keep_plausible_rows latches repeated warnings through log_held and clears on recovery (#4502)",
    _rmt_direct_lvls == [_rmt_logging.WARNING, _rmt_logging.INFO, _rmt_logging.WARNING]
    and len(_rmt_qh_warns) == 1,
    f"direct={_rmt_cap.records[:_rmt_qh_start]!r} qh_warns={_rmt_qh_warns!r}",
)

# --- R12-SEAM-solver-publish: #4361, #4362, #4441, #4657, #4660, #4661 ---

sys.exit(R.close("plan probe"))
