Fix review: blocked c21accca4e29dd94b4b12a4e054a2793d57663bd class-open: axis d12 unenumerated (e.g. a climate entity as the power switch, left off at the stop once a person moves its set-point)
pending-ci: gate

Group R12-OWNER-POWER-SWITCH-ON-STOP, first round. Reviewed: this group's own diff, `git diff d04e95af87 c21accca4e`, with body 89bdf03604. The dispatch named bede745279; the inbox moved the review to c21accca4e, which differs from it only in `tests/structure_budgets.json` (three rows down).

The ordinary switch path does what the owner decided. The block is on one supported target domain, and on a removal path that the tests cannot see.

## Findings

### 1. BLOCK: a `climate` power switch is left off, at the stop and also at mode Off, once a person changes its set-point

`custom_components/heatpump_optimizer/off_restore.py`, `_a_persons`, used in `_restore_key`. The slot accepts `switch`, `input_boolean` and `climate` (`setup_slots.py`, the heat pump switch row).

`_a_persons` reads `context.user_id` of the current state and takes it for the author of the off. In Home Assistant the context belongs to the last state write, attribute changes included. On a climate entity a signed-in person who raises the target temperature while the optimizer holds the pump off becomes that author. The restore is then skipped and the hold is dropped from the record, so nothing later owes the switch-on. Raising the set-point is what a person does in a house that is getting cold.

Real Home Assistant 2026.12.3 core, climate component and `async_stop`; the harness is below:

| row | base d04e95af87 | head c21accca4e |
|---|---|---|
| climate held off, then stop | no write, off, armed | heat, disarmed |
| the same, the set-point raised by a call without a user (null) | no write, off, armed | heat, disarmed |
| the same, the set-point raised by a person, then stop | no write, off, armed | **no write, off, disarmed** |
| the same, the set-point raised by a person, then the restore of mode Off | **heat**, disarmed | **no write, off, disarmed** |
| head with `_a_persons` disabled, the two person rows | | heat, heat |

The third row fails the owner's decision. The fourth is worse than before this change: with the optimizer turned Off, nothing turns the pump on again. The last row pins the cause.

Wanted: the author of the off, not of the last write. One way is to look at the change from on to off, which the hold's listener already sees. Add rows for a climate target: plain, set-point raised by a person, person's own off.
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

### 2. BLOCK: a removal in a process that never loaded the entry restores nothing

`async_remove_entry` loads `off_restore` only. The power switch is registered by `pump_arbiter` at import, and nothing on that path imports it, so `_STOP_RESTORES` is empty and `async_let_go` returns. The docstring there promises the case ("or the entry was not loaded"), and so does the user text ("or removed").

Fresh process, record armed on disk, switch off, real `async_remove_entry`: no write, still off. Control, the same with `pump_arbiter` imported first: switched on. It needs a restore that failed earlier, then a start with the entry disabled, then the removal, so it is rare; but the check `removing an entry that was never loaded turns on a switch left off` passes only because its file imports `pump_arbiter` at the top, and so pins nothing for this case.
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

### 3. Note: a hold outlives off, unavailable, on

`_watch_holds` ends a hold only on a direct off to on. A switch that drops out and comes back on keeps the hold; a later off at the wall is then switched on at the stop (measured: armed, one switch-on). The optimizer's next on write ends the hold (measured: disarmed, no write), so the window is short. Worth a row beside the fix of finding 1, which touches the same listener.
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

### 4. Note: README, the sentence before the changed one

"Deleting the entry ... stops every command to the heat pump" now precedes a list in which a removal sends one switch-on. Paperwork.
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

### 5. Note: `tests/generality_matrix.py` reads 71 of 73 on both trees

row_006 and row_011 fail with `savings_oob`, identical output at base and head, so not this group's.
Carry: dismissed: batch D's own reds, identical on both trees

## What holds

Real Home Assistant, head (the base writes nothing in any stop row):

| row | result |
|---|---|
| switch held off, stop | one on, disarmed |
| never held off (null) | no write |
| off by a person before the first off write | no write, stays off |
| climate: a person turned it on, then off | no write, stays off |
| the device raises | stop returns at once, still armed |
| the device never answers | stop returns after 10.0 s, still armed |
| off write in flight | off, then on |

Mutation proof, `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: head 391 of 391. Reds with one part removed: shutdown job 2, stop event 1, `_a_persons` 3, the closed writers 2, the removal's restore 2, the stop flag 26. The base's production code under the head's tests: 37. The body's figure for the stop flag is 24; I read 26 over the whole script.

Matrix rows of the brief: no switch, shared with hot water, duty control off, experiment, restart and reload were read from the group's own checks, which pass on the stubs; I did not rebuild those on real Home Assistant.
The next start: a stop that landed leaves nothing armed, so no hold resumes.
User text: one sentence in all six languages and `strings.json`, the same in its three places, and it names the condition and the three occasions.
Diff over d04e95af87: `VERSION`, manifest version, notes and golden or claim files untouched. `tests/structure.py` passes, three budget rows move down, none up. `git merge-tree` with main is clean.

## Not measured

- Cost, comfort, starts and hot water per D12 row in an independent plant, before and after: not run. Finding 1 already leaves a row without heat; the next round owes this comparison.
- The mutants that the body reports as surviving, the architecture score and the golden drift were not run again.
- The red history was not read in this box; it is read once per head before the merge.

## Harness

The reviewer's own, not the finder's. `python real_ha.py <tree> <row>` in an environment with homeassistant 2026.12.3 and numpy; `switch_remove_fresh` takes a third argument `ctl` for its control. Rows: climate_plain, climate_raise_setpoint, climate_auto_raise_setpoint, climate_raise_setpoint_modeoff, climate_person_off, switch_plain, switch_null_never_held, switch_person_first, switch_unavail, switch_unavail_cycle, switch_mode_raise, switch_mode_hang, switch_inflight, switch_remove_fresh.

```python
"""Reviewer's harness: real homeassistant core, entity components and async_stop. usage: real_ha.py <tree> <row>"""
import faulthandler,sys; faulthandler.dump_traceback_later(9 if "dbg" in sys.argv else 50,exit=True)
import asyncio, sys, tempfile, logging
from types import SimpleNamespace, MappingProxyType
tree,row=sys.argv[1:3]
sys.path.insert(0,tree)
import homeassistant.core as hc
from homeassistant.core import HomeAssistant, Context, CoreState
from homeassistant import config_entries, loader
from homeassistant.setup import async_setup_component
from homeassistant.helpers import entity_registry as er, device_registry as dr, area_registry as ar, issue_registry as ir, translation, frame
from homeassistant.components.climate import ClimateEntity, HVACMode, ClimateEntityFeature
from homeassistant.components.climate.const import DATA_COMPONENT as CC
from homeassistant.components.switch import SwitchEntity
logging.basicConfig(level=logging.ERROR)
class Clim(ClimateEntity):
    entity_id="climate.hp"; _attr_should_poll=False; _attr_temperature_unit="°C"
    _attr_hvac_modes=[HVACMode.OFF,HVACMode.HEAT]; _attr_hvac_mode=HVACMode.HEAT; _attr_target_temperature=20.0
    _attr_supported_features=ClimateEntityFeature.TARGET_TEMPERATURE|ClimateEntityFeature.TURN_ON|ClimateEntityFeature.TURN_OFF
    async def async_set_hvac_mode(self,m): self._attr_hvac_mode=m; self.async_write_ha_state(); LOG.append(str(m))
    async def async_turn_on(self): await self.async_set_hvac_mode(HVACMode.HEAT)
    async def async_turn_off(self): await self.async_set_hvac_mode(HVACMode.OFF)
    async def async_set_temperature(self,**k): self._attr_target_temperature=k["temperature"]; self.async_write_ha_state()
class Sw(SwitchEntity):
    entity_id="switch.hp"; _attr_should_poll=False; _attr_is_on=True; mode="ok"
    async def _s(self,on):
        if self.mode=="hang": await asyncio.sleep(60)
        if self.mode=="raise": raise RuntimeError("device")
        if self.mode=="slow": await asyncio.sleep(1)
        self._attr_is_on=on; self.async_write_ha_state(); LOG.append("on" if on else "off")
    async def async_turn_on(self,**k): await self._s(True)
    async def async_turn_off(self,**k): await self._s(False)
LOG=[]
class RD(SimpleNamespace): __hash__=object.__hash__
async def main():
    d=tempfile.mkdtemp(); hass=HomeAssistant(d); hass.config.config_dir=d
    loader.async_setup(hass)
    hass.config_entries=config_entries.ConfigEntries(hass,{}); 
    from homeassistant.bootstrap import async_load_base_functionality
    assert await async_load_base_functionality(hass)
    hass.set_state(CoreState.running)
    from homeassistant.auth import auth_manager_from_config
    hass.auth=await auth_manager_from_config(hass,[],[])
    usr=await hass.auth.async_create_user("p",group_ids=["system-admin"]); U=lambda:Context(user_id=usr.id)
    assert await async_setup_component(hass,"homeassistant",{})
    dom="climate" if row.startswith("climate") else "switch"
    assert await async_setup_component(hass,dom,{})
    ent=Clim() if dom=="climate" else Sw()
    from homeassistant.helpers.entity_component import DATA_INSTANCES
    await hass.data[DATA_INSTANCES][dom].async_add_entities([ent])
    eid=ent.entity_id
    import custom_components.heatpump_optimizer as integ
    from custom_components.heatpump_optimizer import off_restore as o
    data={"heat_pump_switch_entity":eid}
    kw=dict(version=1,minor_version=1,domain="heatpump_optimizer",title="t",data=data,options={},source="user",unique_id=None,entry_id="e1",discovery_keys=MappingProxyType({}),subentries_data=[])
    entry=config_entries.ConfigEntry(**kw)
    st=lambda:hass.states.get(eid).state
    if row=="switch_remove_fresh":   # a process that never loaded the entry: crash left the record armed
        await o._store(hass,"e1").async_save({"armed":{"pump_arbiter_supply":None}})
        await hass.services.async_call("switch","turn_off",{"entity_id":eid},blocking=True); LOG.clear()
        print("pump_arbiter imported:", any(m.endswith(".pump_arbiter") for m in sys.modules))
        if "ctl" in sys.argv: import custom_components.heatpump_optimizer.pump_arbiter
        await integ.async_remove_entry(hass,entry); print(row,LOG,st()); return
    from custom_components.heatpump_optimizer import pump_arbiter as pa, entry_tasks
    entry.runtime_data=RD(tasks=entry_tasks.EntryTasks(hass,entry),_config=data)
    await o.async_setup(hass,entry,data)
    w=lambda on: pa.switch_supply(hass,entry,data,eid,on,"test")
    call=lambda s,ctx=None,**k: hass.services.async_call(dom,s,{"entity_id":eid,**k},blocking=True,context=ctx)
    armed=lambda:"pump_arbiter_supply" in o._RECORDS[entry].armed
    if row!="switch_null_never_held" and row!="switch_person_first": await w(False)
    if row=="switch_person_first": await call("turn_off",U()); await w(False)
    if "raise_setpoint" in row: await call("set_temperature",U() if "auto" not in row else None,temperature=23)
    if row=="climate_person_off": await call("turn_on",U()); await asyncio.sleep(.05); await call("turn_off",U())
    if row.startswith("switch_unavail"):
        ent._attr_available=False; ent.async_write_ha_state(); await asyncio.sleep(.05)
        ent._attr_available=True; ent._attr_is_on=True; ent.async_write_ha_state(); await asyncio.sleep(.05)
        if row.endswith("cycle"): await w(True)
        ent._attr_is_on=False; ent.async_write_ha_state()
    if row.startswith("switch_mode_"): ent.mode=row.split("_")[2]
    if row=="switch_inflight": ent.mode="slow"; await w(True); t=asyncio.create_task(w(False)); await asyncio.sleep(.1)
    before,arm=st(),armed(); LOG.clear(); t0=asyncio.get_running_loop().time()
    if row.endswith("_modeoff"): await o.async_mode_change(hass,entry,data,"off") if False else await o.async_restore(hass,entry,data,"off")
    else: await asyncio.wait_for(hass.async_stop(force=True),40)
    print(f"{row}: before={before} armed={arm} -> writes={LOG} after={st()} armed={armed()} t={asyncio.get_running_loop().time()-t0:.1f}s")
async def top():
    t=asyncio.create_task(main())
    if "dbg" in sys.argv: asyncio.get_running_loop().call_later(5,t.print_stack)
    await t
asyncio.run(top())
```

RESULT blocked findings=2 notes=3
