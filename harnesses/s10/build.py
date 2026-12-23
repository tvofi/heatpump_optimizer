"""Writes rows.tsv and votes.json from two fi_check.py outputs: python3 build.py <base.tsv> <main.tsv>"""
import json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
rd=lambda p:[l.rstrip("\n").split("\t") for l in open(p)]
base,main=rd(sys.argv[1]),rd(sys.argv[2])
assert len(base)==len(main)==67
out=[]; nothold=[]; hold_at_main=0
for b,m in zip(base,main):
    n,h,kind,scope,v,ev,occ,key,quote=b
    at="yes" if m[4]=="HOLDS" else "no"
    hold_at_main+=v=="HOLDS" and at=="yes"
    out.append(f"D6-s10-01\t#{n} {h} {key} [{kind if kind=='false' else 'lost fact'}; {scope}]\t{v}\t{ev}\t{at}\n")
    if v!="HOLDS": nothold.append({"where":f"#{n} {key} [{scope}]","quote":quote,"why":ev})
(HERE/"rows.tsv").write_text("".join(out))
cnt=lambda k,s=None,v="HOLDS":sum(r[2]==k and r[4]==v and (s is None or r[3]==s) for r in base)
behaviour=[
 {"rows":[1,39],"severity":"medium","owner":"away.py","what":"a configured minimum of 14 is raised to 15 by Economy or an open window; with 16, Economy's night floor is 14.5"},
 {"rows":[11],"severity":"medium","owner":"config_flow.py (thermal_model.dhw_enabled_from_config)","what":"saving a hot water time frame leaves planning off when dhw_enabled is stored False"},
 {"rows":[17],"severity":"medium","owner":"pump_arbiter.py","what":"the feedback start hold writes 35 under a controller low limit of 45"},
 {"rows":[36],"severity":"low","owner":"sensor.py","what":"observe-mode disinfection switch state is published by no sensor"},
 {"rows":[38],"severity":"medium","owner":"optimizer.py / sensor.py","what":"a cap that puts the room under the comfort floor changes no published reason and publishes no breach"},
 {"rows":[42],"severity":"medium","owner":"coordinator.py (_FACTORY_VOID)","what":"resetting learned values keeps the room-heat-source coefficient and decay time"},
 {"rows":[50],"severity":"low","owner":"legionella.py (OffStepNotice)","what":"after the fixing options save reloads, the off-step notice is never cleared by the new instance"}]
vote={
 "id":"D6-s10-01","seat":"s10","vote":"weaken","severity":"medium",
 "finder_number":67,"my_number":cnt("false")+cnt("lost"),
 "my_number_split":{"false":cnt("false"),"lost_fact_fi_still_true":cnt("lost"),
   "false_fi_only":cnt("false","fi-only"),"false_also_in_en":cnt("false","also-in-en"),"lost_fi_only":cnt("lost","fi-only"),
   "not_holding":len(nothold),"behaviour_rows":sum(len(b["rows"]) for b in behaviour)},
 "metric_definition":"of the 67 quoted fi sentences present in fi.json, those an executed check (or a file assertion, for wording) finds contradicted by the code (false), or omitting a fact en states and the code bears out (lost)",
 "method":"fi_check.py: one row per sentence; drivers of verifier seats s8/s9/s11 for shared facts, probe_x.py for the rest; wording rows are my judgement over asserted labels",
 "rerun":{"command":"PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s10/recheck.py",
   "result":"67 texts, 21 finnish-only at base (load1 2.70, thread_factor 1.00) and at main (load1 2.88)",
   "perturbation_result":"--fix-code 67->66; --fix-text 67->58 (12 finnish-only); both as stated"},
 "attacks":[
  {"attack":"contention","outcome":"counts; immune (load1 2.5-3.0)"},
  {"attack":"null control","outcome":"not a cost/gain claim; per-row control arms used (25 C reading seeds the slab; one entry_id boosts one; power-meter-less and room-only arms)"},
  {"attack":"perturbation strength","outcome":"--fix-text replaces the very words the wording probes look for, so it shows no more than string presence; wording rows rest on judgement"},
  {"attack":"loose translation is not false","outcome":"9 fi-only wording rows do not hold: 3,4,5,28,33,35,55,58,60"},
  {"attack":"pedantic","outcome":"row 47 does not hold"},
  {"attack":"lost fact is not falsehood","outcome":"7 rows (19-23,66,67) stay true in Finnish; counted apart; 'pre-filled' confirmed on a real options save"},
  {"attack":"stub reachability","outcome":"no row rests on FakeHass executor or coroutine behaviour; rows 57 (switch age), 62 (learner), 63 (entry list) patch an input; the stub Store is process-global and was cleared per row"},
  {"attack":"severity","outcome":"medium stands: user-visible wrong help and notices with bounded cost; lost facts and wording rows are low"}],
 "sentences_total":67,"sentences_hold":cnt("false")+cnt("lost"),"sentences_not_hold":nothold,
 "sentences_not_checked":[
  "multi-claim sentences (rows 30, 31 and others) were checked on the contradicted clause only",
  "rows 9, 10, 12: the second occurrence (options page, package-prefix route, where the register text is true) not re-executed",
  "the finder's 85-units-of-3253 figure"],
 "still_at_main":"yes","still_at_main_detail":f"{hold_at_main} of {cnt('false')+cnt('lost')} holding rows hold at main; no verdict differs; fi.json and en.json are identical",
 "kind":"both","behaviour_rows":behaviour,
 "owner_module":"translations/fi.json and strings.json for text; modules per behaviour row",
 "notes":["closest judgement calls: rows 14, 27, 37, 48, 61 (held) and 3-5, 28, 55 (not held)",
  "rows 9/10/12 are false at the setup-wizard location only; row 46 is false for ON (2 attempts per boost), an OFF is retried; row 59 is false without a power switch",
  "rows 29, 30, 6 (a write at duty Off/Observe under No cooling circuit) and 57 (10 min pause) graded text: the code behaviour looks deliberate"]}
(HERE/"votes.json").write_text(json.dumps([vote],ensure_ascii=False,indent=1))
print(vote["my_number"],vote["my_number_split"],vote["still_at_main_detail"])
