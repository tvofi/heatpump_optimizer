"""Reviewer-built on the finder's m7lib and rv_open_seams' plant anchor: a hub handed to a helper whose parameter is annotated a scalar."""
import sys
g=sys.argv[1]; sys.argv[1]="hub"
import rv_open_seams as R, m7lib as L
W="    setattr(cfg, 'comfort_weight', 1.0)\n"
arms={"control":(f"_m7_bump({R.CF})","def _m7_bump(cfg):\n"+W),
 "scalar_param":(f"_m7_bump({R.CF})","def _m7_bump(cfg: float):\n"+W),
 "scalar_optional_param":(f"_m7_bump({R.CF})","def _m7_bump(cfg: 'float | None'):\n"+W),
 "reduce":(f"import functools\nfunctools.reduce(lambda _a, cfg: _m7_bump(cfg), [{R.CF}], None)","def _m7_bump(cfg):\n"+W)}
L.run("hub_solve_writes",{g:R.hub(*arms[g])})
