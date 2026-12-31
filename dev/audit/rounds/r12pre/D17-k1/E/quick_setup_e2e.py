"""D17-k1 E: Configure > Quick setup, every question, end to end through a rebuilt coordinator.

Metric: per question, an answer CHANGED on the Configure quick-setup page (strings.json
options.step.quick_setup: "Change an answer and submit, and the thermal model is re-derived
from the questionnaire") must (a) move the documented quantity in the coordinator rebuilt from
the saved entry (a restart), and (b) be what the page suggests on its next render.
RESULT ignored=<count of (question, direction) cases where (a) or (b) fails>.
Key: the coordinator's ThermalParameters / EntryConfig after rebuild, and the
suggested_value the production form renders.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/quick_setup_e2e.py [--perturb]
Expected at 20d2f3a9: ignored=4 (buffer_tank on->off; wood_buffer_tank yes not recorded, so both
its directions; wood top probe cleared but still stored).
--perturb: quick_setup.derive wrapped so a "no" buffer answer writes the shipped default volume and
an absent/cleared probe is written as cleared, and the page posts a cleared probe through:
ignored=1 (only wood_buffer_tank True->False remains: its "no" writes nothing over a stored
tank volume, the same "a no writes nothing" rule as the buffer's).
Machine: shared sandbox, linux.
"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE
from heatpump_optimizer import quick_setup
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

if "--perturb" in sys.argv:
    _orig = quick_setup.derive

    def derive(answers):
        out = _orig(answers)
        if not answers.get("buffer_tank", False):
            out[const.CONF_BUFFER_TANK_VOLUME] = const.DEFAULT_BUFFER_TANK_VOLUME
        if not answers.get("wood_buffer_tank", False):
            out[const.CONF_WOOD_TANK_TOP_ENTITY] = None
            out[const.CONF_WOOD_TANK_BOTTOM_ENTITY] = None
            out[const.CONF_WOOD_TANK_VOLUME] = None
        else:
            for k in (const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY):
                if not answers.get(k):
                    out[k] = None
        return out
    quick_setup.derive = derive
    # the page's baseline carries a stored probe into the answers, so a cleared selector (absent
    # from the post) can never reach derive; the honest fix posts the clearing through:
    _orig_step = config_flow.HeatPumpOptimizerOptionsFlow.async_step_quick_setup

    async def _step(self, user_input=None):
        if user_input is not None:
            user_input = dict(user_input)
            for k in (const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY):
                user_input.setdefault(k, None)
        return await _orig_step(self, user_input)
    config_flow.HeatPumpOptimizerOptionsFlow.async_step_quick_setup = _step

STATES = {"sensor.wtop": FakeState("70"), "sensor.wbot": FakeState("40")}


def coord_of(entry):
    hass = hass_with_states(STATES)
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(entry.data), options=dict(entry.options)))


async def submit(entry_opts, change, drop=()):
    """Render the Configure page over an entry, change answers, submit; return the entry."""
    flow, entry, hass = options_flow(options=entry_opts, hass=hass_with_states(STATES))
    shown = await flow.async_step_quick_setup(None)
    post = untouched_post(shown["data_schema"])
    for k in drop:
        post.pop(k, None)
    post.update(change)
    post["after_save"] = "menu"
    await flow.async_step_quick_setup(post)
    return entry


async def suggested(entry, key):
    flow, _, _ = options_flow(data=entry.data, options=entry.options, hass=hass_with_states(STATES))
    shown = await flow.async_step_quick_setup(None)
    return untouched_post(shown["data_schema"]).get(key)


def p(c):
    return c._ctx._thermal_params


def cfg(c, k):
    return c.effective_config.get(k) if hasattr(c.effective_config, "get") else getattr(c.effective_config, k, None)


async def main():
    cases = []  # (name, ok, detail)

    async def flip(name, key, a, b, read):
        e1 = await submit({}, {key: a})
        c1 = coord_of(e1)
        v1 = read(c1)
        e2 = await submit(dict(e1.options), {key: b})
        c2 = coord_of(e2)
        v2 = read(c2)
        sug = await suggested(e2, key)
        ok = v1 != v2 and sug == b
        cases.append((f"{name} {a}->{b}", ok, f"read {v1!r} -> {v2!r}; page suggests {sug!r}"))

    await flip("two_zone", "two_zone", False, True, lambda c: p(c).two_zone_enabled)
    await flip("two_zone", "two_zone", True, False, lambda c: p(c).two_zone_enabled)
    await flip("buffer_tank", "buffer_tank", False, True, lambda c: p(c).buffer_tank_volume)
    await flip("buffer_tank", "buffer_tank", True, False, lambda c: p(c).buffer_tank_volume)
    await flip("dhw_tank", "dhw_tank", True, False, lambda c: p(c).dhw_enabled)
    await flip("dhw_tank", "dhw_tank", False, True, lambda c: p(c).dhw_enabled)
    await flip("wood_furnace", "wood_furnace", False, True, lambda c: bool(cfg(c, const.CONF_WOOD_FURNACE_ENABLED)))
    await flip("wood_furnace", "wood_furnace", True, False, lambda c: bool(cfg(c, const.CONF_WOOD_FURNACE_ENABLED)))
    await flip("wood_buffer_tank", "wood_buffer_tank", False, True, lambda c: c.entry.options.get(const.CONF_WOOD_TANK_VOLUME, c.entry.data.get(const.CONF_WOOD_TANK_VOLUME)))
    await flip("wood_buffer_tank", "wood_buffer_tank", True, False, lambda c: c.entry.options.get(const.CONF_WOOD_TANK_VOLUME, c.entry.data.get(const.CONF_WOOD_TANK_VOLUME)))
    hl = lambda c: (round(p(c).heat_loss_coefficient, 4), round(p(c).room_thermal_mass, 4),
                    round(p(c).slab_thermal_mass, 4), round(p(c).slab_heat_transfer, 4))
    await flip("building_structure", const.CONF_BUILDING_STRUCTURE, "timber_slab", "masonry", hl)
    await flip("building_era", const.CONF_BUILDING_ERA, "1980_2005", "pre_1960", hl)
    await flip("building_foundation", const.CONF_BUILDING_FOUNDATION, "none", "crawlspace", hl)
    await flip("heated_area_m2", const.CONF_HEATED_AREA, 120.0, 200.0, hl)
    await flip("lower_floor_emitter", const.CONF_LOWER_EMITTER, "floor", "radiators", hl)
    # upper emitter is documented as used only for a two-zone house
    e1 = await submit({}, {"two_zone": True, const.CONF_UPPER_EMITTER: "radiators"})
    e2 = await submit(dict(e1.options), {const.CONF_UPPER_EMITTER: "floor"})
    u1, u2 = coord_of(e1), coord_of(e2)
    z = lambda c: (round(p(c).upper_floor_thermal_mass, 4), round(p(c).radiator_power_fraction, 4))
    cases.append(("upper_floor_emitter (two-zone) radiators->floor", z(u1) != z(u2), f"{z(u1)} -> {z(u2)}"))
    # wood probes: set, then clear (the entity selector posts nothing for a cleared field)
    e1 = await submit({}, {"wood_furnace": True, "wood_buffer_tank": True,
                           const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop",
                           const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wbot"})
    t1 = (cfg(coord_of(e1), const.CONF_WOOD_TANK_TOP_ENTITY), cfg(coord_of(e1), const.CONF_WOOD_TANK_BOTTOM_ENTITY))
    cases.append(("wood probes set", t1 == ("sensor.wtop", "sensor.wbot"), f"{t1}"))
    e2 = await submit(dict(e1.options), {}, drop=(const.CONF_WOOD_TANK_TOP_ENTITY,))
    t2 = cfg(coord_of(e2), const.CONF_WOOD_TANK_TOP_ENTITY)
    cases.append(("wood top probe cleared", not t2, f"top after clear={t2!r}"))
    # untouched: nothing written
    flow, entry, hass = options_flow(options=dict(e1.options), hass=hass_with_states(STATES))
    shown = await flow.async_step_quick_setup(None)
    before = dict(entry.options)
    post = untouched_post(shown["data_schema"]); post["after_save"] = "menu"
    await flow.async_step_quick_setup(post)
    cases.append(("untouched submit writes nothing", entry.options == before and not hass.config_entries.updated,
                  f"updates={hass.config_entries.updated}"))
    bad = [c for c in cases if not c[1]]
    for name, ok, d in cases:
        print(("OK   " if ok else "FAIL ") + name + ": " + d)
    print(f"RESULT cases={len(cases)}")
    print(f"RESULT ignored={len(bad)}")
    tail()

asyncio.run(main())
