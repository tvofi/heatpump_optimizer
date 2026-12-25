"""python3 takeout.py <scratch tree>: apply group R1 (the told COP, told outdoor and unmetered-cap terms of sysid) and R2 (ledger's exact branch)."""
import sys, pathlib, re
R = pathlib.Path(sys.argv[1]) / "custom_components/heatpump_optimizer"
def ed(f, reps):
    p = R / f; s = p.read_text()
    for a, b in reps: assert s.count(a) == 1, (f, a[:60], s.count(a)); s = s.replace(a, b)
    p.write_text(s)
s = (R / "sysid.py").read_text()
def between(a, b): i = s.index(a); return s[i:s.index(b, i)]
ed("sysid.py", [
 (between("#: One-sigma log width on told COP", "\n#: The 95 % critical value"), ""),
 (between("    rooms, outdoors, powers, dts, measured = series\n\n    def told(", "            None if two_zone is None else replace("),
  "\n    def told(m: float = 1.0, t: float = 1.0) -> _PathError:\n        return _path_error(\n            *series, (slab_pair[0] * m, slab_pair[1] * t),\n"),
 ("    up_c, dn_c = np.exp(COP_PRIOR_LOG_SD), np.exp(-COP_PRIOR_LOG_SD)\n", ""),
 (between("        ((up_s, 1.0, 1.0, 0.0)", "    )\n    shifts"), "        ((up_s, 1.0), (dn_s, 1.0)),\n        ((1.0, up_s), (1.0, dn_s)),\n"),
 (between("#: The largest blend weight of a night", "def adoption_decision("), ""),
 ("        weight if result.heat_metered else min(weight, UNMETERED_WEIGHT_CAP),\n", "        weight,\n"),
 (between("    #: Every heating sample the fit read was the pump's", "    reason: str = \"\"\n\n    def as_dict"), ""),
 (between("        return replace(\n            self._slab_outcome(", "    def _slab_outcome("), "        return self._slab_outcome(best_x, rooms, dts, error, slab_mass, slab_transfer, told_error)\n\n"),
])
ed("ledger.py", [("energy * (1.0 - share) if share else energy", "energy * (1.0 - share)")])
