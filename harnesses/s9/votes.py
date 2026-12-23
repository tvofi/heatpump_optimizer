import json, csv
from pathlib import Path
out = Path(__file__).parent
rows = list(csv.DictReader(open(out/"rows.tsv"), delimiter="\t", quoting=csv.QUOTE_NONE))
cands = [  # (unit line, what was mutated or counted, observed, harness)
 (19655, "tests/gate_lock.py _free_slot: expired pid-less arm removed", "_gl_heavy_slot_reclaim still (True, ...); it plants no expired lease", "h_b.py b1"),
 (3928, "coordinator.py: self._command_valve_target step unfenced (bare await)", "census requires()=[] and matcher hits [] (the step is not in _P2_FENCED)", "h_b.py b17"),
 (8967, "topology._SLOTS: buffer_room_temp_entity device_class set to None", "no _dc_* check fails; slot absent from the checked setup", "h_b.py b28"),
 (12254, "simulate_plan: planted bounded number field with no disposition", "_ss_findings returns []", "h_d.py 38"),
 (12819, "slider walk: count uses of _slider_coord", "0 uses after construction; a coordinator-side refusal cannot redden it", "h_b.py b39"),
 (4733, "registry facts versus null-control plants", "14 of 32 dict facts have none", "h_d.py 19"),
 (15707, "entity id moved by a renamed translation key", "_bad_ids == []", "h_b.py b49"),
 (20389, "files in both a measured closure and GATE_FILES", "25 such files, orphan_files() == []; exclusivity is not tested", "h_c33.py 59"),
 (23788, "non-comment search of tests/*.py for SEAT_AUTHOR_TOKEN", "no reader, so adding it to a workflow is unnoticed by this script", "h_c61.py 66"),
 (24649, "closure.GATE_FILES += pages.yml", "affected=full while the 'no non-gate workflow forces FULL' predicate stays True", "h_b.py b69"),
 (30713, "added a sixth mode producer to coordinator.py", "emitted-mode set unchanged (9 -> 9)", "h_b.py b84"),
 (39244, "governance.yml policy-docs restore: 'tools/policy/*.mjs' dropped", "the check's predicate stays True", "h_b.py b115"),
 (44936, "mutation-ledger-plan: budget 200 over timeout 150 (as shipped)", "check is string presence and passes", "h_c90.py 127"),
 (45166, "drivers run in reverse order in the fixture", "verdicts and pins byte-identical; each mutant has one killer", "h_b.py b128"),
 (46309, "optimizer.py attribute reads of min_electrical_power renamed", "all three optimizer predicates still True", "h_c90.py 133"),
]
lines = {int(r["line"]) for r in rows if r["file"]=="tests/entities.py"}
for c in cands: assert c[0] in lines, c[0]
common_attacks = [
 {"attack":"contention","outcome":"counts; thread_factor 1.000; load1 1.0 to 5.6 across runs, value unchanged"},
 {"attack":"harness decides truth?","outcome":"no: m4_semantic.py only checks that reader-chosen code strings are present/absent; the false/stale verdict is read from rows/*.jsonl, so 143/4/2 is a reading, not a measurement"},
 {"attack":"perturbation is insensitive to truth","outcome":"replacing docs/HANDOVER.md by docs/HANDOVER_STILL_WRONG.md also gives 142: any edit to a unit un-rows it"},
 {"attack":"pedantry","outcome":"history/provenance, stale line numbers, moved citations, understated counts and loose wording with a true reading were scored holds; see sentences_not_confirmed"},
]
spec = {"D5-s9-01":(143,"tests/entities.py"), "D5-s9-02":(4,"tests/nightly_ha.py"), "D5-s9-03":(2,"tests/plants.py")}
pert = {"D5-s9-01":"HANDOVER path corrected: 142 (1 unrowed)","D5-s9-02":"'Five pages' and the publisher name: 2 (2 unrowed)","D5-s9-03":"'-16 to -8': 1 (1 unrowed)"}
votes=[]
for fid,(fn,f) in spec.items():
    r=[x for x in rows if x["finding_id"]==fid]; false=sum(x["verdict"]=="false" for x in r)
    v={"id":fid,"seat":"s9","vote":"weaken","severity":"low",
       "severity_note":"hygiene; comment text in test scripts, no shipped behaviour. The count shrinks, severity unchanged.",
       "finder_number":fn,"my_number":false,
       "metric_definition":"units among the finder's contradicted ones whose statement my executed check shows false and that would mislead a maintainer (strict on pedantry)",
       "method":"one row and one executed check per unit (out/rows.tsv), run on baseline and main; static facts by ast/count, behaviour by calling the functions or exec-ing the file's own statements",
       "rerun":{"command":"PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_semantic.py","result":f"{fn} (thread_factor 1.000, load1 5.64)","perturbation_result":pert[fid]},
       "attacks":common_attacks,"sentences_total":fn,"sentences_false":false,
       "sentences_not_confirmed":[{"where":f"{x['file']}:{x['line']}","quote":x["quote"],"why":x["note"]} for x in r if x["verdict"]=="holds"],
       "still_at_main":True,"kind":"text","owner_module":None,"seam_rule_ok":False,"duplicate_of":None,
       "harness":["h_lib.py","h_c00.py","h_c13.py","h_c30.py","h_c33.py","h_c61.py","h_c90.py","h_d.py","h_e.py","h_f.py","h_b.py","h_units.py","h_c2c5.py","h_c5strict.py","assemble.py","verdicts.txt"],
       "not_checked":["only the statement the finder marked contradicted was adjudicated in each unit; the other sentences of a multi-sentence unit were not each verified",
                      "units the finder marked true, unverifiable or no-claim",
                      "main: unit text is verbatim present (149/149) and harness observations are unchanged apart from line numbers and one count (closure/GATE_FILES overlap 25 -> 28); code outside those observations was not re-read"]}
    if fid=="D5-s9-01":
        v["kind"]="both"; v["owner_module"]="tests/entities.py"
        v["severity_note"]+=" Behaviour candidates are test weaknesses (low); none was run against the full gate, only the named entities.py check."
        v["behaviour_candidates"]=[{"line":a,"mutation_or_count":b,"observed":c,"harness":d} for a,b,c,d in cands]
        v["subsidiary_numbers"]={"c2_missing_names":"finder battery reproduces 16; individual C2 items not adjudicated","c5_over_40_words":"finder battery reproduces 162; splitter-sensitive: 423 with my '.!?' splitter, 46 when also splitting at ': ; --' and list items"}
        v["seam_rule_note"]="the seam rule re-reads the finder's own ledger; it enumerates no seam independently"
    elif fid=="D5-s9-02": v["subsidiary_numbers"]={"c5_over_40_words":"finder 7 reproduced; mine 16 ('.!?'), 5 (finer)","c2_missing_names":"1 reproduced (_publish_ecl110)"}
    else: v["subsidiary_numbers"]={"c5_over_40_words":"finder 2 reproduced; mine 4 ('.!?'), 2 (finer)"}
    votes.append(v)
json.dump(votes, open(out/"VOTES.json","w"), indent=1, ensure_ascii=False)
print([(v["id"],v["my_number"],len(v["sentences_not_confirmed"])) for v in votes])
