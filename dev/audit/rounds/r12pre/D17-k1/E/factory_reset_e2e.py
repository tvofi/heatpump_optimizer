"""D17-k1 E: Options > Reset to factory defaults, both documented scopes, end to end.

Oracle (strings.json options.step.factory_reset.description):
  Settings: "Your sensors and other assigned entities, the zones and emitters, the hot water
  tank, valve and furnace layout ... are kept, so the optimizer stays connected to your house."
  Learned values: "everything the optimizer has learned about your house is forgotten".
Metrics (each a count, key = what the coordinator set up AFTER the reset reads):
  RESULT wiring_lost = room-source entity keys the model read before a Settings reset and does
     not read after (room_source.read_entity_keys on the rebuilt coordinator's config), plus 1
     if the combi tank layout (ThermalParameters.dhw_combi_tank_enabled) flipped.
  RESULT learned_survivors = 1 if the room-source surface coefficient learned before a Learned
     values reset is still the coefficient the rebuilt coordinator uses (room_source.learned_spec).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/factory_reset_e2e.py [--perturb]
Expected at 20d2f3a9: wiring_lost=3 (surface + flag keys, combi), learned_survivors=1.
--perturb: entry_config.FACTORY_KEPT gains room_source_a_kind and dhw_combi_tank_enabled, and the
room-source store joins the reset's voided stores: wiring_lost=0, learned_survivors=0.
Machine: shared sandbox, linux.
"""
import sys, asyncio, types
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import options_flow, hass_with_states, tail, BASE
from homeassistant.util import dt as dt_util
from homeassistant.config_entries import ConfigEntryState
from heatpump_optimizer import coordinator as cm, entry_config, room_source, boost
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

PERTURB = "--perturb" in sys.argv
if PERTURB:
    entry_config.FACTORY_KEPT = types.MappingProxyType({
        **entry_config.FACTORY_KEPT, const.CONF_ROOM_SOURCE_A_KIND: "x", const.CONF_DHW_COMBI_TANK_ENABLED: "x"})
    _orig_stores = cm._restored_stores
    cm._restored_stores = lambda c: (*_orig_stores(c), boost._room_source_store(c))
    cm._FACTORY_VOID = (*cm._FACTORY_VOID, ("room_source", None))

from heatpump_optimizer import mixing_valve
MODE = sorted(mixing_valve.THROTTLING_MODES)[0]
CFG = {
    **BASE,
    const.CONF_ROOM_SOURCE_A_KIND: "stove",
    const.CONF_ROOM_SOURCE_A_ZONE: "both",
    const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.stove_surface",
    const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.stove_lit",
    const.CONF_DHW_COMBI_TANK_ENABLED: True,
    const.CONF_BUFFER_TANK_VOLUME: 300.0,
    const.CONF_MIXING_VALVE_MODE: MODE,
}
CFG_LEARN = {k: v for k, v in CFG.items() if k != const.CONF_ROOM_SOURCE_A_FLAG_ENTITY}  # no flag: coeff learned


async def boot(hass, entry):
    c = HeatPumpOptimizerCoordinator(hass, entry)
    for load in (c._dhw_learner.async_load_profile, c._dhw_learner.async_load_draws,
                 c._async_load_thermal_learning, c._async_load_price_model,
                 c._async_load_accuracy, c._async_load_snapshots):
        await load()
    await boost.restore_room_source(c, c.effective_config)
    entry.runtime_data, entry.state = c, ConfigEntryState.LOADED
    return c


async def reset_through_flow(cfg, scope, entry_id, seed=None):
    hass = hass_with_states({"sensor.stove_surface": FakeState("45")})
    flow, entry, _ = options_flow(data={}, options=dict(cfg), hass=hass)
    entry.entry_id = entry_id
    c = await boot(hass, entry)
    if seed:
        await seed(c)
    booted = []

    async def setup(eid):
        booted.append(await boot(hass, entry))
        return True
    hass.config_entries.async_setup = setup
    res = await flow.async_step_factory_reset({"scope": scope, "confirm": True})
    return c, booted[-1] if booted else None, res, entry


async def main():
    # --- Settings scope: is the wiring kept? -------------------------------------------
    old, new, res, entry = await reset_through_flow(CFG, "settings", "fr_e17_s")
    keys_before = room_source.read_entity_keys(old.effective_config)
    keys_after = room_source.read_entity_keys(new.effective_config)
    lost_keys = sorted(keys_before - keys_after)
    kept_entities = sorted(k for k in lost_keys if {**entry.data, **entry.options}.get(k))
    combi_b = old._ctx._thermal_params.dhw_combi_tank_enabled
    combi_a = new._ctx._thermal_params.dhw_combi_tank_enabled
    print(f"settings reset: result={res.get('reason')}; room-source keys read before={sorted(keys_before)} "
          f"after={sorted(keys_after)}; lost-but-still-assigned={kept_entities}")
    print(f"settings reset: combi tank enabled {combi_b} -> {combi_a}; combi active "
          f"{old._ctx._thermal_params.combi_tank_active} -> {new._ctx._thermal_params.combi_tank_active}")
    mv = (old.effective_config.get(const.CONF_MIXING_VALVE_MODE), new.effective_config.get(const.CONF_MIXING_VALVE_MODE))
    print(f"null control: listed wiring key mixing_valve_mode {mv[0]} -> {mv[1]}")
    print(f"RESULT null_wiring_lost={int(mv[0] != mv[1])}")
    wiring_lost = len(kept_entities) + int(combi_b != combi_a)

    # --- Learned scope: is the room-source coefficient forgotten? ------------------------
    async def seed(c):
        st = room_source.states_for(c)
        st["a"] = room_source.SlotState(coeff_kw_per_k=0.9, coeff_samples=40, stored_kwh=2.0,
                                        last_at=dt_util.now())
        await boost.persist_room_source(c, c.effective_config, throttle=False)
        c._apply_cop_scale(1.13)
        c._cop_samples = 20
        await c._async_save_thermal_learning()
    old, new, res, entry = await reset_through_flow(CFG_LEARN, "learners", "fr_e17_l", seed)
    spec = {s.slot: s for s in room_source.specs(new.effective_config)}["a"]
    st = room_source.states_for(new).get("a", room_source.SlotState())
    used = room_source.learned_spec(spec, st).surface_coeff
    print(f"learners reset: result={res.get('reason')}; configured coeff={spec.surface_coeff} "
          f"coeff_learned={spec.coeff_learned}; coefficient in use after reset={used} "
          f"(learned before: 0.9, samples after={st.coeff_samples})")
    survivors = int(abs(used - 0.9) < 1e-9)
    print(f"null control: voided learner cop_scale after reset={new._cop_scale} (learned 1.13)")
    print(f"RESULT null_learned_survivors={int(abs(new._cop_scale - 1.13) < 1e-9)}")
    # --- confirm unticked: the menu comes back, nothing changes ---------------------------
    hass = hass_with_states()
    flow, entry, _ = options_flow(data={}, options=dict(CFG), hass=hass)
    c = await boot(hass, entry)
    before = dict(entry.options)
    res = await flow.async_step_factory_reset({"scope": "both", "confirm": False})
    unticked_changed = int(res.get("type") != "menu" or entry.options != before or bool(hass.config_entries.unloaded))
    print(f"confirm unticked: type={res.get('type')} step={res.get('step_id')} unloaded={hass.config_entries.unloaded}")
    print(f"RESULT unticked_changed={unticked_changed}")
    print(f"RESULT wiring_lost={wiring_lost}")
    print(f"RESULT learned_survivors={survivors}")
    tail()

asyncio.run(main())
