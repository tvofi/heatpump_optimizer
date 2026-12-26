import warnings; warnings.simplefilter("ignore")
from heatpump_optimizer import thermal_model as TM, valve_store as VS
from heatpump_optimizer.zone_groups import legacy_zone_groups, zone_arrays
for ev in (0.,.5,1.):
    kw=dict(two_zone_enabled=True,mixing_valve_mode="manual",emitter_evidence=ev)
    p=TM.ThermalParameters(**kw)
    for a in ("lower_floor_emitter","upper_floor_emitter"):
        if hasattr(p,a) and not getattr(p,a): setattr(p,a,"slab" if a[0]=="l" else "radiators")
    z=zone_arrays(legacy_zone_groups(p))
    print("evidence",ev,"two-floor step",[round(float(x),3) for x in VS.two_zone_uas(p)],"zone engine",(VS.valve_ua(p)*z.emitter_share).round(3).tolist())
