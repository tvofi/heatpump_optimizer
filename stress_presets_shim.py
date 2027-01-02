"""tests/stress.py's three building archetypes, without importing the gate script."""
from heatpump_optimizer import presets as p
B = {"light_new": dict(structure=p.STRUCTURE_TIMBER_CRAWLSPACE, era=p.ERA_POST_2005, heated_area_m2=120, lower_emitter=p.EMITTER_RADIATORS),
     "heavy_old": dict(structure=p.STRUCTURE_MASONRY, era=p.ERA_PRE_1960, heated_area_m2=200, lower_emitter=p.EMITTER_FLOOR),
     "typical_slab": dict(structure=p.STRUCTURE_CONCRETE_SLAB, era=p.ERA_1960_1980, heated_area_m2=150, lower_emitter=p.EMITTER_FLOOR)}
def building(name, two):
    d = p.derive(p.BuildingPreset(**{**B[name], "two_zone": two})); d.pop("heating_response_hours", None); return d
