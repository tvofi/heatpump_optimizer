"""At main before the pull request and now: what diagnostics say about a house whose emitters stay at the nameplate."""
import sys; R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R]
from dataclasses import replace
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer import emitters as E
p=ThermalParameters(mixing_valve_mode="manual",buffer_tank_volume=500.,lower_floor_emitter="radiators")
for lab,ch in (("combi",dict(dhw_combi_tank_enabled=True)),("second source",dict(second_source=True)),("floors unanswered",dict(two_zone_enabled=True,lower_floor_emitter=None)),("no valve",dict(mixing_valve_mode="none"))):
    q=replace(p,**ch)
    try:
        from custom_components.heatpump_optimizer import emitter_evidence as X; v=X.diagnostics_view(X.EmitterEvidence(),q)
    except ImportError:
        from custom_components.heatpump_optimizer import emitter_learning as X; v=X.EmitterLearner().diagnostics_view(q)
    print(f"{lab:18s} kept at nameplate because {E.evidence_stay(q)}; diagnostics say stands_still={v['stands_still']}")
