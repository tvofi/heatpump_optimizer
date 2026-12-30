"""Do the emitter kinds and sizes the new form stores reach the plan?"""
import sys; import learner_sim as L; EL,E=L.EL,L.E
from dataclasses import replace
from custom_components.heatpump_optimizer import valve_store as V
Em=E.Emitter; p=L.house(E.EMITTER_RADIATORS); two=replace(p,two_zone_enabled=True,upper_floor_emitter="radiators",lower_floor_emitter=E.EMITTER_FLOOR)
def row(lab,q,learn=.5):
    ids=E.zone_ids(q.two_zone_enabled); l=replace(q,emitter_output=tuple((i,learn) for i in ids)); lr=EL.EmitterLearner(); lr.ensure_specs(l)
    lr.count=50; d=lr.diagnostics_view(l)["zones"][0]
    print(f"{lab:46s} stay={str(E.evidence_stay(q)):20s} ua unlearned {V.valve_ua(q):.4f} | ua learned x{learn} {V.valve_ua(l):.4f} | diagnostics: value {d['value']} source {d['source']} reason {d['reason']}")
row("one zone, one kind, no size",p)
row("one zone, radiators 2 kW",replace(p,zone_emitters=(("house",(Em("radiators",2.),)),)))
row("one zone, radiators 20 kW",replace(p,zone_emitters=(("house",(Em("radiators",20.),)),)))
row("one zone, radiators 3 kW + fans 2 kW",replace(p,zone_emitters=(("house",(Em("radiators",3.),Em("fan_convectors",2.))),)))
row("one zone, radiators 9 kW + floor 80 m2",replace(p,zone_emitters=(("house",(Em("radiators",9.),Em("floor",80.))),)))
row("two zones, one kind each",two)
row("two zones, upper has two kinds",replace(two,zone_emitters=(("upper",(Em("radiators",3.),Em("fan_convectors",2.))),)))
row("two zones, floors unanswered",replace(two,upper_floor_emitter=None,lower_floor_emitter=None))
row("combi tank",replace(p,dhw_combi_tank_enabled=True))
