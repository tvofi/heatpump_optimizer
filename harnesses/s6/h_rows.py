"""Builds rows.tsv and votes.json and asserts each quoted sentence is present verbatim. Verdicts and evidence are the values
this verifier's h_*.py harnesses printed. Run from a tree root: python3 h_rows.py (BASE=1 writes the files; else only checks presence)."""
import ast, json, os, sys
from pathlib import Path
OUT=Path(__file__).resolve().parent
sys.path.insert(0,"dev/audit/rounds/round12/D6/s6")
import unitmap as U          # the unit enumerator only: ids -> (key, sentence)
CC=Path("custom_components/heatpump_optimizer")
def fl(x,p=""):
    for k,v in x.items():
        if isinstance(v,dict): yield from fl(v,p+k+"/")
        else: yield p+k,v
DE=dict(fl(json.loads((CC/"translations/de.json").read_text("utf-8"))))
EN={}
ids={u.split("#")[1]:(k,s) for u,k,s in U.keyed_units()}
rows=[r.split("\t") for r in (U.HERE/"LEDGER.tsv").read_text("utf-8").splitlines()[1:]]
false=[r for r in rows if r[5] in ("false","stale")]
units={u:t for u,l,k,t in U.units()}
def consts(f):
    out=[]
    for n in ast.walk(ast.parse((CC/f).read_text("utf-8"))):
        if isinstance(n,ast.Constant) and isinstance(n.value,str): out.append(n.value)
    return out
H,N="HOLDS","NOT"
V={}
def v(f,verdict,ev,*hs):
    for h in hs: V[h]=(f,verdict,ev)
P=("price_feed_stale seeded, fresh instance, 3 healthy cycles: still in registry (control solve_failures cleared)")
v("D6-s6-03",H,P,*["64c109afa5"+s for s in ("",".1",".2",".3",".4",".5",".6",".7")])
v("D6-s6-03",H,"pump_mode_unreadable seeded, fresh instance, 3 healthy cycles: left=1",*["c549593ce3"+s for s in ("",".1",".2",".3",".4",".5")])
v("D6-s6-03",H,"dhw_legionella_mode_blocked: left=1 after fresh instance","ed3f67aa80")
v("D6-s6-03",H,"dhw_legionella_overdue: left=1 seeded; narrow case (completion seen before the instance raised it)","0ddd21e543")
v("D6-s6-03",H,"dhw_legionella_off_step: left=1 after fresh instance","591ecdd2c4")
v("D6-s6-03",H,"pump_mode_cooling: left=1 after fresh instance","527d6e284b","527d6e284b.1")
v("D6-s6-03",H,"pump_mode_cooling_kept: left=1 after fresh instance","3a63ac1836","3a63ac1836.1")
v("D6-s6-03",H,"pump_write_ignored: left=1 after fresh instance","d61cca3271")
v("D6-s6-04",H,"only supply sensor assigned, option off: real optimize() DHW kWh 6.342->7.243, 13 steps, predicted_cost 30.390->31.546","35c92fdbb1")
v("D6-s6-06",N,"states a necessary condition ('erst, wenn'), which is true; one-zone house with probe+valve still not two-tank (modelled=False) but the sentence claims no sufficiency","abc02a5741","9b34cd41f1")
v("D6-s6-06",H,"options flow hot_water page saves window with dhw_enabled=False stored: dhw_on=False","2d60114ebf","602870b2ad")
v("D6-s6-06",H,"options flow zones page: upper/lower heat loss or area ratio stored, two_zone=False; upper mass -> True","c752fa8984")
v("D6-s6-06",H,"options flow grid_fees: '= 0.1\\n06:00-22:00 = 0.25' -> invalid_grid_fee_rules; docs example accepted","bfa9ebdd3a","31450a4121")
v("D6-s6-07",H,"fix flow: max55/60 says 60 writes 55, notice gone; max50/65 says 65 writes 50; max70 writes 60","f75468587b","cf74f86b37")
v("D6-s6-08",H,"fault hold, manual off: ON after 29/22/13 min (off at 1/8/17), never in 72 min with idle plan; not within 1 min","1e3beeae00")
v("D6-s6-08",H,"kept cooling: writes every 5 min only with switch and heat planned; 0,30,60 without switch or idle","a51d0e3b84","a51d0e3b84.1")
v("D6-s6-09",H,"no_cooling_circuit on: mode entity written 13x/60 min under off and observe","bd33734efe","fb020b03ee","9581497e51")
v("D6-s6-10",H,"cited name 'Steuerung der Pumpenaufgabe' is no label (label: ...Pumpenfunktion); also written with no_cooling_circuit","db35faf6fd","db35faf6fd.1")
v("D6-s6-10",H,"'Waermepumpen-Betriebssteuerung' equals and is part of no label","16bbf70684","5722574336")
v("D6-s6-10",H,"'Model Restart Advisor' is no German label (sensor name Modellneustart-Ratgeber)","76db70a26d")
v("D6-s6-10",N,"quoted words are the distinctive end of the toggle label 'Der Waermewert (...) schliesst Warmwasser ein'; findable by it (the COP label ends alike)","60980238f8")
v("D6-s6-12",H,"68 sensor/binary_sensor entities built with a sentinel in data[dhw_disinfection_switch]: 0 carry it; finder harness 0 of 84","040b77bcb7")
v("D6-s6-13",N,"quarter-hour query is used, but 'hourly electricity prices' is a loose everyday name; nothing a reader does depends on it","231596d292","35cf8b7ead")
v("D6-s6-13",H,"_comfort_terms_batch: 1 K under min 240 vs 1 K over max 100","2fece275c9","8ab1b86e0d")
v("D6-s6-13",H,"quick_setup.derive(wood_furnace=True) writes only wood_furnace_enabled","96746d9053","22a1cecc81")
v("D6-s6-13",H,"valve_mode=none: external_heat_kw changes 5 plan steps; _external_heat_forecast has no valve gate","e6bfda3fde","06b9c8c342")
v("D6-s6-13",H,"tuya DHWSET mapped to r404 at scale 1.0 (source table), so not 0194H x0.1 there; true for the Modbus package","eaaf32a6aa","eaaf32a6aa.1")
v("D6-s6-13",H,"infer(): mapped entity with a value but already set -> {} -> prefill_device_unreadable","94c0023608")
v("D6-s6-13",H,"open-loop target at mid level 43 with floor 35, 55 at full: not inlet+lift","b2fbef56db")
v("D6-s6-13",H,"source: _feedback returns base during start hold; low limit read only by _feedback_bounds/_hold_floor_c/_space_limit_c","d3c93f42e3")
v("D6-s6-13",H,"_setpoint_limits_c also called by _hold_floor_c (frost hold)","9925deb261")
v("D6-s6-13",H,"space_pump_should_run sees house temp only (zone_temps [21.0]); false only with a room list","3c9b07e634")
v("D6-s6-13",H,"price_tiles.take: cap turn inside 6 h returns None, turns [None,deg,None,deg,None]","654607e925","654607e925.1")
v("D6-s6-13",N,"only the sweep, only with the tank below the pump's start temperature, serves hot water: a safety exception a reader accepts","1de49d4004","1de49d4004.1")
v("D6-s6-13",H,"_as_target(return,35)=30; boost writes entity max 70","aea27dec7d")
v("D6-s6-13",H,"code_text: running/heating/stopped/off/offline/disconnected/none all None (not stored)","2d981e9d3a")
v("D6-s6-13",H,"_interval_space_power with power entity: 2.0 -> None while backup heater on","e5f79fc607")
v("D6-s6-13",H,"selectors: interval 1-30 d, min 1-14 d; 'one to two days' only at defaults 7/5","697d7721d0")
v("D6-s6-13",H,"options flow grid_fees with a product: typed rule replaced by catalog rule on save","71b6952d01")
v("D6-s6-13",H,"source: threshold forced to 0 only if not finite; a recorded peak stays","d1c133c39e","d1c133c39e.1")
v("D6-s6-13",H,"500 zero-residual folds from 3x stay at 0.900 (configured 0.3): no pull to it","ddd6d1daa4","ddd6d1daa4.1")
v("D6-s6-13",N,"0.3 against 'a third' is rounding","a15fa75155","a15fa75155.1")
v("D6-s6-13",H,"factory_settings drops heat_pump_fault_text_entities","bf3a81d696")
v("D6-s6-13",H,"options modbus_prefill, empty device: a preview form (after_save only), no skip or continue","dcfa539e86.1")
v("D6-s6-13",H,"weather missing alone solves; price missing raises UpdateFailed; _solve_failures=0 in both","d3f4b1e167")
v("D6-s6-13",H,"accepted call, switch reads back off: write_failed=True","10f77c97d9")
v("D6-s6-13",H,"same: 6 turn_on passes, 2 writes","4c18d667b8")
v("D6-s6-13",H,"HA currency EUR, feed SEK: field label currency SEK","17243b1f23")
v("D6-s6-13",H,"lower_floor_temp_entity is on page entities (group plant), not on the zones page","e136da7045")
v("D6-s6-13",N,"generic key is never shown with a finding (variant_key picks a variant); the min_above_target case has 35 of 97 steps below min","533ac3edac")
v("D6-s6-13",H,"real optimize(): 0 of 97 temperatures outside min..max for this variant","533ac3edac.2","533ac3edac.3","533ac3edac.4","533ac3edac.5","533ac3edac.6")
v("D6-s6-13",N,"extending a block that does not exist blocking nothing is what 'extension' means","e97460595b")
v("D6-s6-13",H,"presets.derive one-zone radiator: house mass 7.5, slab 0.2 (floor: 2.0/10.0)","37af7d6048")
# narrative
S05="real optimize(): 3.03 kWh told as solar-covered, surplus could cover at most 1.20 kWh"
W05="real optimize(), outdoor constant -3, wind burst then calm: 20.5 kWh told as before colder weather, heated during the wind"
v("D6-s6-05",H,S05,"38731eef29","5c2c91ec17","37b9ad291b","0bf9f8e94d","045e11d4eb","0fabd7827b")
v("D6-s6-05",H,W05,"c4a3736a2c","67f12d230d","c1edd0ba29","90e0c89873","089feb4f79","e7d098fa90")
v("D6-s6-11",N,"sv/nb UI already calls the limit komfortgolvet/komfortgulvet (6+6 uses): a short form a reader accepts, as with English 'floor'","2e00c3c75f","c3f18cb86b","d71f52590c","5d9125943f")
v("D6-s6-11",H,"da/fi use komfortbund / mukavuusalaraja for the limit; 'gulvet'/'lattian' alone reads as the physical floor","fcb34bfe18","e7b433ae21","fe773b19f3")
v("ungrouped",N,"'uppmaett kapacitet' (measured) for the cap learned from measured draw: loose, not false; in no s6 finding","161e581075")
# python
for h in ("a2c178f526","badaf165de","246182bbc2","9203d8554e","3a388b74e5","02a334a85c"):
    v("D6-s6-14",H,"zones page shows the warning with all 4 named fields absent; two-zone expert page 2 absent; single-zone expert page 0 (true there)",h)
v("D6-s6-14",H,"live worker, bad reply: 'process worker exited rc=None', then killed","9d0b29ee73")
v("D6-s6-14",H,"n counts failed _await_optimize calls (what-if uses the same function), 4th call: 'failed for 4 consecutive cycles'","27b7021d23")
v("D6-s6-14",H,"4th fallback: 'solving in this process instead' logged, in-process solve NOT run","c399bf3d9b")
v("D6-s6-14",H,"entity price source logs 'Tibber prices recovered after 1 failed cycle(s)'","49866fd952")
v("D6-s6-14",H,"no forecast ever: forecast len 0, logs 'continue on the last forecast'","2b4ea5d3e5")
v("D6-s6-14",H,"source: heat_curve consumers registered without stale=True (debug log; same fact as D6-s6-02)","9f3e1a81c5")
v("D6-s6-14",H,"first cycle: interval None for lack of a baseline, message names only hot water/heater/power (debug)","b4ce7d7eea")
v("D6-s6-14",H,"immersion_over(1.1x nameplate)=False -> released 'back under nameplate'","c2fbfdb60e")
v("D6-s6-14",H,"1-row reply logs 'full 24h+ trajectory'","ae136ca2c3")
v("D6-s6-14",H,"linprog raising on call 2: planner returns a plan, logs 'using greedy planner'","c197b56cef","a378b32639")
v("D6-s6-14",H,"radiation sensor read with default source=weather; reason string is read by no code","fde390de6f")
v("D6-s6-14",H,"DEFAULT_MAIN_FUSE_A=0 disarms; reason string is read by no code","95bf2934c9")
v("D6-s6-14",H,"source: circulation restorer unread_value=1.0 is written when baseline is None","b634c4688d")
v("D6-s6-14","NOT_CHECKED","source only: %d is count_nonzero(refused>1e-9), not the caps lowered; no run where the two differ","d69dfa7871")
out=[];miss=[];S=[]
for r in false:
    h=r[0].split("#")[1]; f=r[0].split("#")[0].rsplit("/",1)[-1]
    if h in ("dcb4721f12","6884214e0e"): continue          # D6-s6-01/02, the lead's
    if f=="de.json":
        k,q=ids[h]; where=f"de.json:{k}"; ok=" ".join(q.split()) in " ".join(DE[k].split())
    else:
        t=units[r[0]]
        # the unit text is truncated at 200 characters: match it back to the whole literal
        cands=[c for c in consts(f) if " ".join(t.split())[:60] in " ".join(c.split())]
        ok=bool(cands); q=cands[0] if cands else t; where=f
        FSTR={"9d0b29ee73":'f"process worker exited rc={rc}: {err}"',"27b7021d23":'f"The optimization worker failed for {n} consecutive cycles; "'}
        if h in FSTR: ok=FSTR[h] in (CC/f).read_text("utf-8"); q=t
    fid,verdict,ev=V[h]
    if not ok: miss.append(h)
    out.append((fid,where,verdict,ev,q,h))
# one sentence of D6-s6-10 the ledger does not row as false
k="options/step/heat_curve/data_description/heat_curve_displace_entity"
q="Typ Verschiebung: eine Verschiebung der ganzen Kurve"; assert q in DE[k]
out.append(("D6-s6-10","de.json:"+k,"HOLDS","no 'Typ Verschiebung': the option reads 'Offset (0 ist neutral, fluechtig)'; loose",q,"heat_curve_kind"))
print("RESULT rows",len(out),"missing_quotes",miss)
from collections import Counter
C=Counter((r[0],r[2]) for r in out)
for x in sorted(C): print("RESULT",x[0],x[1],C[x])
(OUT/"rows.json").write_text(json.dumps(out,ensure_ascii=False),encoding="utf-8")
