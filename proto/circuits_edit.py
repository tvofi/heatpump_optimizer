"""circuits_edit.py TREE: section 3's edit on emitter part 2's snapshot 1e047a5b3d. Every zone's conductance behind a valve is read from one list."""
import sys
R = sys.argv[1] + "/custom_components/heatpump_optimizer/"
def sub(f, *pairs):
    s = open(R + f).read()
    for a, b, n in pairs:
        assert s.count(a) == n, (f, a, s.count(a))
        s = s.replace(a, b)
    open(R + f, "w").write(s)
sub("emitters.py", ("def radiator_share(", '''def zone_conductances(p: ThermalParameters) -> np.ndarray:
    """Each zone's circuit behind the valve, kW/K, in the order of the zones."""
    legacy = getattr(p, "legacy", p)  # the spike's arm only: a switched house stores no groups, so part 4 has no such line
    if legacy.emitter_evidence <= 0.0 or evidence_stay(legacy) is not None:
        return nameplate_emitters(p).total * zone_arrays(p.zone_groups).emitter_share
    circuits = emitter_circuits(legacy)
    return np.array(circuits[:2] if p.two_zone_enabled else [circuits.total])


def radiator_share(''', 1), ("from . import mixing_valve", "import numpy as np\n\nfrom . import mixing_valve", 1),
    ("from .wood_fuel import wood_furnace_on", "from .wood_fuel import wood_furnace_on\nfrom .zone_groups import zone_arrays", 1))
sub("valve_store.py", ("valve_ua(p) * zones.emitter_share", "zone_conductances(p)", 3), ("nameplate_emitters, radiator_share", "nameplate_emitters, radiator_share, zone_conductances", 1))
sub("zone_physics.py", ("float((ua * zones.emitter_share / zones.c_node).max())", "float((circuits / zones.c_node).max())", 1),
    ("    ua, c_buf = valve_ua(p), buffer_capacity(p)\n", "    circuits, c_buf = zone_conductances(p), buffer_capacity(p)\n    ua = float(circuits.sum())\n", 1),
    ("from .zone_groups import", "from .emitters import zone_conductances\nfrom .zone_groups import", 1))
sub("sysid.py", ("ua = gives * valve_ua(p)", "ua = zone_conductances(p)", 1), ("from .emitters import emitter_circuits", "from .emitters import emitter_circuits, zone_conductances", 1))
