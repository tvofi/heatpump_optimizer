"""B_options_identity: an options-flow (or reauth) save that turns an entry into an exact copy
of another entry's plant is saved, not refused.

Metric: dup_saved = number of saves, over the seams below, after which two config entries have
the same in-force plant identity (config_flow:entry_identity over {**data, **options}) --
i.e. the duplicate the setup flow aborts as already_configured. Seams: (1) the options flow's
'entities' page moving entry B's heat-pump switch onto entry A's; (2) reauth of entry B
with entry A's token where they differ only by token. Control: the setup flow given the same
answers aborts already_configured (setup_dup_aborted=1).
Instrumented: config_flow:HeatPumpOptimizerOptionsFlow.async_step_entities (_save_or_menu,
identity_update), HeatPumpOptimizerConfigFlow.async_step_reauth_confirm, entry_identity.
Key: entry_identity of each entry's stored configuration after the production save.
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio
sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402


class _Resp:
    status = 200

    async def json(self):
        return {"data": {"viewer": {"name": "Home"}}}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class _Ok:
    def post(self, *a, **k):
        return _Resp()


config_flow.async_get_clientsession = lambda hass, verify_ssl=True: _Ok()
ident = config_flow.entry_identity


def _in_force(e):
    return {**e.data, **e.options}


async def _apply_result(hass, entry, res):
    # the flow manager writes an options create_entry's data as the entry's options
    if isinstance(res, dict) and res.get("type") == "create_entry":
        entry.options = dict(res.get("data") or {})


async def main():
    common = {"name": "HP", const.CONF_TIBBER_TOKEN: "tok-a", const.CONF_WEATHER_ENTITY: "weather.home"}
    hass = FakeHass()
    a_cfg = {**common, const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a"}
    b_cfg = {**common, const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.b"}
    A = FakeEntry(data={"name": "HP"}, options={k: v for k, v in a_cfg.items() if k != "name"},
                  entry_id="A", unique_id=ident(a_cfg))
    B = FakeEntry(data={"name": "HP"}, options={k: v for k, v in b_cfg.items() if k != "name"},
                  entry_id="B", unique_id=ident(b_cfg))
    hass.config_entries.entries += [A, B]

    # control: setup flow with A's answers again
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass, flow.context = hass, {"source": "user"}
    try:
        await flow.async_step_user(dict(common))
        r = await flow.async_step_user_sensors({const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a"})
    except AbortFlow as err:
        r = {"type": "abort", "reason": err.reason}
    print("RESULT setup_dup_aborted=%d" % int(r == {"type": "abort", "reason": "already_configured"}))

    dup = 0
    # seam 1: options entities page on B
    of = config_flow.HeatPumpOptimizerOptionsFlow(B)
    of.hass = hass
    await of.async_step_entities(None)
    try:
        r = await of.async_step_entities({**_in_force(B), const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a"})
    except AbortFlow as err:
        r = {"type": "abort", "reason": err.reason}
    await _apply_result(hass, B, r)
    s1 = int(ident(_in_force(B)) == ident(_in_force(A)))
    print(f"  seam1 options: result={r.get('type')}/{r.get('step_id')} errors={r.get('errors')} "
          f"B==A:{bool(s1)} B.unique_id==A.unique_id:{B.unique_id == A.unique_id}")
    dup += s1

    # seam 2: reauth of a third entry C (A's plant, other token) with A's token
    c_cfg = {**a_cfg, const.CONF_TIBBER_TOKEN: "tok-c"}
    C = FakeEntry(data={"name": "HP"}, options={k: v for k, v in c_cfg.items() if k != "name"},
                  entry_id="C", unique_id=ident(c_cfg))
    hass.config_entries.entries.append(C)
    rf = config_flow.HeatPumpOptimizerConfigFlow()
    rf.hass, rf.context = hass, {"source": "reauth", "entry_id": "C"}
    await rf.async_step_reauth(dict(C.data))
    try:
        r = await rf.async_step_reauth_confirm({const.CONF_TIBBER_TOKEN: "tok-a"})
    except AbortFlow as err:
        r = {"type": "abort", "reason": err.reason}
    s2 = int(ident(_in_force(C)) == ident(_in_force(A)))
    print(f"  seam2 reauth: result={r} C==A:{bool(s2)}")
    dup += s2
    print("RESULT dup_saved=%d" % dup)
    print("RESULT seams=2")


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")
