"""D6-s10-01 verifier: one row per grouped fi.json sentence. Run from a tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <this dir>/fi_check.py <out.tsv>
Metric: of the 67 quoted sentences still in fi.json, those the executed check (or the stated file assertion) finds
contradicted by the code (kind=false) or missing a fact the en text states and the code bears out (kind=lost).
Drivers for shared facts are the verifier seats' own (../s8, ../s9, ../s11); the rest is ./probe_x.py."""
import json, sys, logging
from pathlib import Path
logging.disable(logging.CRITICAL)
HERE=Path(__file__).resolve().parent
sys.path[:0]=["tests/hastub","tests","custom_components",str(HERE),str(HERE.parent/"s8"),str(HERE.parent/"s9"),str(HERE.parent/"s11")]
from homeassistant.helpers import storage
import sv_check as V, check as D, h as H, probe_x as X

T="custom_components/heatpump_optimizer/translations/"
def leaves(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from leaves(v,p+"."+k if p else k)
    else: yield p,o
FI=dict(leaves(json.load(open(T+"fi.json")))); EN=dict(leaves(json.load(open(T+"en.json"))))
def fi(k): return FI[k]

def t(f): r=f(); return bool(r[0]), r[1]
def h(n): return lambda: t(H.CHECKS[n])
def x(fn,pred): 
    def go():
        r=fn(); return bool(pred(r)), str(r)
    return go
def lit(holds, note, *asserts):
    """A wording judgement: the verdict is the verifier's; the labels it rests on are asserted from the files."""
    def go():
        for key, sub in asserts: assert sub in fi(key), (key, sub)
        return holds, "judgement: "+note
    return go
def lost(key, missing_fi, en_has, extra=None):
    def go():
        k=[p for p in FI if p.endswith("data_description."+key) or (key.endswith(".description") and p.endswith(key))][0]
        assert all(w in EN[k] for w in en_has), "en lacks"
        absent=not any(w.lower() in FI[k].lower() for w in missing_fi)
        ev=f"en has {en_has}; fi lacks {missing_fi}={absent}"
        if extra:
            ok,e=extra(); ev+="; "+e; absent=absent and ok
        return absent, ev
    return go
prefill=x(X.r19c, lambda r: r[-1].get("firing_kwh")==8.0 and r[-1].get("decay_hours")==1.5)
def factors():
    r=X.r19(); o=r[0]; return o["stove"]["factor"]==1.0 and o["air-to-air"]["factor"]==3.0, f"preset factor stove/air-to-air {o['stove']['factor']}/{o['air-to-air']['factor']}"
reg=lambda: t(D.c_register)
def mass(): return lit(False,"'asteeseen varastoitunut lämpö' is unidiomatic for 'heat stored per degree' but states nothing the code contradicts; unit kWh/°C stands beside it")()
grammar=lambda: lit(False,"'Ei jäähdytyspiiriä on päällä' lacks the quotes round the setting's exact label; ungrammatical, not false",("options.step.entities_pump.data.no_cooling_circuit","Ei jäähdytyspiiriä"))()

# order = quotes.json order
C=[
 ("false","en",h("economy_never_below_15")), ("false","en",lambda:t(V.c_max_temp)),
 ("false","fi",mass), ("false","fi",mass), ("false","fi",mass),
 ("false","en",lambda:t(V.c_off_mode_write)), ("false","en",lambda:t(D.c_wood)), ("false","en",lambda:t(D.c_wood_tank)),
 ("false","en",reg), ("false","en",reg), ("false","en",x(X.r11,lambda r:all(o[-1]=="dhw_on=False" for o in r))), ("false","en",reg),
 ("false","en",x(X.r13b,lambda r:"baseline {'entity_id': 'number.flow', 'value': 48.0}" in r)),
 ("false","fi",lit(True,"'säännöllinen käyrä' = 'regular curve', not the weather curve (file says 'lämmityskäyrä' for the heating curve)",("options.step.entities.sections.indoor.data_description.space_setpoint_unit","säännöllinen käyrä"),("options.step.heat_curve.title","Lämmityskäyrän"))),
 ("false","en",lambda:t(D.c_min_lift)), ("false","en",lambda:t(V.c_off_writes)),
 ("false","en",x(X.r17,lambda r:r.endswith("[35]"))), ("false","en",lambda:t(V.c_low_limit_only)),
 ("lost","fi",lost("room_source_a_kind",["takka","uuni","ilmalämpö"],["masonry stove","air-to-air"])),
 ("lost","fi",lost("room_source_a_firing_kwh",["esitäyt","valmiiksi","tyypin mukaan"],["Pre-filled"],prefill)),
 ("lost","fi",lost("room_source_a_burn_hours",["esitäyt","valmiiksi","tyypin mukaan"],["Pre-filled"],prefill)),
 ("lost","fi",lost("room_source_a_decay_hours",["esitäyt","valmiiksi","jäähty"],["Pre-filled","cooling"],prefill)),
 ("lost","fi",lost("room_source_a_factor",["1,0","3,0"],["1.0","~3.0"],factors)),
 ("false","en",lambda:t(V.c_rated_cap)), ("false","en",lambda:t(D.c_tiles)), ("false","en",lambda:t(D.c_sweep_dhw)),
 ("false","fi",lit(True,"'mitattu lämpö mitatun tehon yli' says heat in excess of power; en 'metered heat over metered power' is the quotient",("options.step.entities_metering.sections.meters.data_description.heat_pump_power_source","tehon yli"))),
 ("false","fi",lit(False,"'Automaattinen' is the plain Finnish for the option shown as 'Auto (...)'; a reader identifies it",("selector.meter_source.options.auto","Auto ("))),
 ("false","en",lambda:t(V.c_off_mode_write)), ("false","en",lambda:t(V.c_observe_mode_write)),
 ("false","en",x(X.r31,lambda r:r["flow"][1]==35.0 and r["return"][1]==30.0 and r["return"][3]==30.0)),
 ("false","en",lambda:t(V.c_dhw_30)),
 ("false","fi",lit(False,"the duty states are paraphrased (not startable / idle-instead), matching en; the sensor labels remain recognisable",("entity.sensor.duty_step.state.not-startable","Varaaja liian lämmin"),("entity.sensor.duty_step.state.idle-instead","Joutotila sen sijaan"))),
 ("false","en",lambda:t(V.c_backup)),
 ("false","fi",lit(False,"'apu' for helper is a poor term (file elsewhere 'apuri') but claims nothing false",("options.step.entities_metering.sections.meters.data_description.heat_pump_cop_entity","apuri"))),
 ("false","en",h("observe_state_on_sensor_attributes")),
 ("false","fi",lit(True,"'varaustilaanturi' (charge/reservation-state sensor) names no sensor; the headroom sensor is labelled 'tehomarginaali'",("entity.sensor.cost_power_headroom.name","tehomarginaali"))),
 ("false","en",x(X.r38b,lambda r:r[0.5][0]<19 and r[0.5][1]==r[None][1] and X.r38()["publishers"]=={k:0 for k in ("sensor.py","binary_sensor.py","payload.py","climate.py")})),
 ("false","en",x(lambda:(H.bands(14.0,"auto",False),H.bands(14.0,"auto",True)),lambda r:r[1][0]>r[0][0])),
 ("false","en",lambda:t(V.c_recovery)), ("false","en",lambda:t(V.c_factory)),
 ("false","en",x(X.r42,lambda r:r[0] and r[2]["a"]["coeff_samples"]==50 and r[2]["a"]["tau_samples"]==30)),
 ("false","en",lambda:t(D.c_freq_watchdog)), ("false","en",lambda:t(V.c_solve_recent)), ("false","en",lambda:t(D.c_readback)),
 ("false","en",lambda:t(V.c_retry)),
 ("false","en",lambda:(False,"code rounds up to whole days: "+H.CHECKS["blocked_days"]()[1]+"; 'due 1 day ago' one hour late is rounding a reader accepts (pedantic)")),
 ("false","fi",lit(True,"'ottaa vain {step} askelia' says 'takes only {step} steps', not steps of size {step}",("issues.dhw_legionella_off_step.description","vain {step} askelia"))),
 ("false","en",lambda:t(D.c_retry_day)), ("false","en",lambda:t(V.c_offstep)), ("false","en",lambda:t(V.c_currency)),
 ("false","en",lambda:t(D.c_fee_tenths)),
 ("false","en",x(X.r53,lambda r:"by a warm reading []" in r)),
 ("false","en",lambda:t(V.c_lower_page)),
 ("false","fi",lit(False,"'Aseta pumpuksi X °C' has the wrong case but reads as setting the pump to X; not a false claim",("issues.dhw_setpoint_below_disinfection.fix_flow.step.confirm.title","Aseta pumpuksi"))),
 ("false","en",lambda:t(V.c_setpoint_bounded)),
 ("false","en",x(X.r57b,lambda r:"1: None" in r and "9: None" in r)),
 ("false","fi",grammar), ("false","en",lambda:t(D.c_cooling5)), ("false","fi",grammar),
 ("false","fi",lit(True,"'lattia' is only the physical floor in Finnish; the reason code names the minimum-temperature bound, so the sensor reads as raising floor heat (closest call of the wording rows)",("entity.sensor.plan_narrative.state.room_floor","lattiaa"))),
 ("false","en",x(X.r62,lambda r:r[1][2]=="not_below_configured")),
 ("false","en",x(X.r63b,lambda r:"[2, 1]" in r)), ("false","en",lambda:t(D.c_house_mass)),
 ("false","en",x(X.r65,lambda r:"EUR/m" in r)),
 ("lost","fi",lost("tank_coupling.description",["two_tank","nelitie","jätä pois","ennallaan"],["two_tank_4way","Omit"])),
 ("lost","fi",lost("pump_inlet.description",["jätä pois","ennallaan"],["Omit"])),
]

Q=json.loads((HERE/"quotes.json").read_text())
assert len(Q)==len(C)==67
ALL={v for v in FI.values() if isinstance(v,str)}
rows=[]; tally={}
for n,(q,(kind,lang,fn)) in enumerate(zip(Q,C),1):
    keys=[k for k in q["keys"] if " ".join(q["fi"].split()) in " ".join(str(FI.get(k,"")).split())]
    storage._DISK.clear(); storage._VERSIONS.clear()
    if not keys: v,ev="GONE","sentence no longer in fi.json"
    else:
        try:
            ok,ev=fn(); v="HOLDS" if ok else "NOT"
        except Exception as e: v,ev="ERROR",f"{type(e).__name__}: {e}"[:300]
    scope="fi-only" if lang=="fi" else "also-in-en"
    tally[(kind,scope,v)]=tally.get((kind,scope,v),0)+1
    rows.append((n,q["id"],kind,scope,v," ".join(str(ev).split())[:420],len(keys),q["keys"][0],q["fi"]))
out=Path(sys.argv[1])
out.write_text("".join("\t".join(map(str,r))+"\n" for r in rows))
for r in rows: print(r[0],r[1],r[2],r[3],r[4],r[5][:170])
for k,v in sorted(tally.items()): print("RESULT",*k,v)
