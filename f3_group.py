"""One zone group of radiators: the night as delivered (base, head), and with the slab pair read from the zones the dynamics run."""

import nights as N
K = N.E
def house(tree, em, **base):
    K = tree["const"]
    g = [{"group_id": "house", "label": "House", "emitter_kind": em, "area_share": 140.0, "ua_share": 140.0, "emitter_share": 140.0, "solar_share": 140.0, "from_house": True}]
    return tree["thermal_model"].ThermalParameters.from_config({K.CONF_HEATED_AREA: 140.0, K.CONF_LOWER_EMITTER: "radiators", K.CONF_ZONE_GROUPS: g, **base})
S = N.H["sysid"]
own = lambda p: (float(sum(z.slab_mass_kwh_per_k for z in p.zones)), float(sum(z.slab_transfer_kw_per_k for z in p.zones)))
real = S.declared_slab
for em in ("direct", "slab"):
    for sky in ((0., 0.), (5., 0.)):
        print("one group", em, "sky", sky)
        pb, ph = house(N.B, em), house(N.H, em)
        print("   ", N.line("base", N.house_night(N.B, pb, ph, sky=lambda h: sky)))
        print("   ", N.line("head", N.house_night(N.H, ph, ph, sky=lambda h: sky)))
        S.declared_slab = own
        print("   ", N.line("zones", N.house_night(N.H, ph, ph, sky=lambda h: sky)), flush=True)
        S.declared_slab = real
