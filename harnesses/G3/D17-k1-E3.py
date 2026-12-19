"""Lens-2 harness for D17-k1-E3 (independent).
Promise: strings.json options.step.factory_reset.description, Learned values: "everything the
  optimizer has learned about your house is forgotten (...), and learning starts again from the
  settings"; docs/configuration.md:1687-1689 "every learner starts again from the settings".
Setup (differs from the finder's): slot B, a fireplace (stored kind) with a surface probe and
  no coefficient or decay option set (the fireplace preset supplies a decay time, so only the coefficient turns out to be learned; the harness counts whichever the spec marks learned); the learned DECAY TIME (tau) and
  coefficient are seeded and persisted through the production persist path; scopes 'learners'
  and 'both' are run through the options flow.
Metric: learned_fields_in_use_after = how many of (surface coefficient, decay hours) the
  coordinator set up after the reset still takes from the pre-reset learning
  (room_source.learned_spec on that coordinator), and their sample counts.
Control: the COP scale learner, voided by the same reset.
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _l2_reset import *  # noqa
from homeassistant.util import dt as dt_util
from heatpump_optimizer import room_source

CFG = {**BASE, const.CONF_DHW_TANK_VOLUME: 180.0,
       const.CONF_ROOM_SOURCE_B_KIND: "fireplace", const.CONF_ROOM_SOURCE_B_ZONE: "both",
       const.CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "sensor.fp_surf"}
LEARN_COEFF, LEARN_TAU = 0.55, 9.5

async def seed(c):
    st = room_source.states_for(c)
    st["b"] = room_source.SlotState(coeff_kw_per_k=LEARN_COEFF, coeff_samples=31, tau_h=LEARN_TAU, tau_samples=12,
                                    stored_kwh=1.0, last_at=dt_util.now())
    await boost.persist_room_source(c, c.effective_config, throttle=False)
    c._apply_cop_scale(1.21); c._cop_samples = 25
    await c._async_save_thermal_learning()

async def run(scope):
    old, new, res, entry = await reset(CFG, scope, f"l2e3_{scope}", (("sensor.fp_surf", "60"),), seed)
    specs_ = {s.slot: s for s in room_source.specs(new.effective_config)}
    if "b" not in specs_:
        # 'both' also drops the slot's kind (D17-k1-E2); the user re-assigns it on the options page,
        # and the entry is set up again: does the pre-reset learning come back?
        print(f"# {scope}: slot b inactive after the reset (kind dropped); re-assigning kind=fireplace and setting up again")
        entry.options = {**entry.options, const.CONF_ROOM_SOURCE_B_KIND: "fireplace", const.CONF_ROOM_SOURCE_B_ZONE: "both"}
        new = await boot(new.hass, entry)
        specs_ = {s.slot: s for s in room_source.specs(new.effective_config)}
    spec = specs_["b"]
    st = room_source.states_for(new).get("b")
    used = room_source.learned_spec(spec, st)
    n_learned = int(spec.coeff_learned) + int(spec.tau_learned)  # fields the model takes from learning at all
    survivors = int(spec.coeff_learned and abs(used.surface_coeff - LEARN_COEFF) < 1e-9) + int(spec.tau_learned and abs(used.decay_hours - LEARN_TAU) < 1e-9)
    print(f"# {scope}: result={res.get('reason')}; learned flags coeff={spec.coeff_learned} tau={spec.tau_learned}; "
          f"configured coeff={spec.surface_coeff} decay={spec.decay_hours}; in use after: coeff={used.surface_coeff} decay={used.decay_hours}; "
          f"samples after: coeff={getattr(st, 'coeff_samples', None)} tau={getattr(st, 'tau_samples', None)}; cop_scale after={new._cop_scale}")
    print(f"RESULT {scope}_learned_fields_in_use_after={survivors} of {n_learned} learned fields")
    print(f"RESULT {scope}_control_cop_scale_survives={int(abs(new._cop_scale - 1.21) < 1e-9)}")

async def main():
    await run("learners")
    await run("both")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
