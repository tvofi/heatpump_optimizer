import json
SP="/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad"
fails=json.load(open("fails.json"))
rd=lambda n:open(n).read().strip()
H5=rd("H5.txt");HB=rd("HB.txt");HC=rd("HC.txt");HCB=rd("HCB.txt");HT=rd("HT.txt")
HCONST=open("h_const.py").read()
P="custom_components/heatpump_optimizer/"
HBLK='python3 -c \'import sys,subprocess;t=open(sys.argv[1]).read();print(0 if subprocess.run(["git","ls-files","*BLOCKED.md"],capture_output=True,text=True).stdout.strip() else t.count("BLOCKED.md"))\' '
HADR='python3 -c \'import sys,re,subprocess;t=open(sys.argv[1]).read();d=subprocess.run(["git","grep","-hoE","^#+ *ADR-[0-9]{3}","--","*.md"],capture_output=True,text=True).stdout;print(sum(1 for a in re.findall(r"ADR-[0-9]{3}",t) if a not in d))\' '
def h5(f): return 'python3 -c \''+H5.replace("'","\\'")+'\' '+P+f
def units(f):
    return "; ".join(f"{u} (line {l}: {','.join(c)})" for u,l,c in fails[f])
def ev(f): return [f"{P}{f}:{l}" for u,l,c in fails[f]]
F=[]
def add(n,f,claim,harness,metric,pert,null,sev,fix,crit,cls):
    F.append(dict(id=f"D5-k3-c0-{n}",dimension="D5",claim=claim+" Failing units: "+units(f),evidence=ev(f),harness=harness,metric=metric,perturbation=pert,null_control=null,severity=sev,owning_seam=P+f,fix=fix,criterion=crit,**{"class":cls}))
add(1,"config_flow.py",
 "C1/C2 (precise: true, resolvable): the heat_curve divider comment (config_flow.py:1814-1820) says 'DEFAULT_*_TOPIC still fills a key left alone only when the surface exists (coordinator._ecl110_topic)'. No DEFAULT_*_TOPIC constant and no _ecl110_topic exist anywhere in the package, and const.py:1727 states the DEFAULT_*_TOPIC trio was deleted (R5-D12-01), so the comment contradicts both the code and its sibling comment. Also in this file: C4 '# Added in v2.8.0' (history only, no reason); C3 docstrings that only restate the identifier (module, class, __init__, async_step_temperature/thermal/weather_sensitivity, async_get_options_flow, options __init__) and 20 '# -- <step>' dividers that restate the step literal of the rows below; C5 'Item 32' (undefined) and 43 sentences over 40 words.",
 "python3 -c \""+HT+"\" "+P+"config_flow.py",
 "count of names the config_flow.py comment cites (coordinator._ecl110_topic, a DEFAULT_*_TOPIC constant) that have no definition in the other production modules",
 "delete the comment's last sentence ('DEFAULT_*_TOPIC still fills ... (coordinator._ecl110_topic).') in a copy under $SP/tmp-c0/pert/config_flow.py: before 2, after 0",
 "same harness on const.py (which says the trio was deleted and cites no _ecl110_topic): 0",
 "low","Drop the last sentence of the heat_curve comment (no shipped topic default exists); make the C3 docstrings say something the name does not, and split the long sentences.","C1","bug")
add(2,"const.py",
 "C1 (precise: true): three comment units contradict the code they sit on. (a) const.py:838 says POSITIVE_PARAM_FLOOR is read by \"__init__.py's _positive() schema guard\"; __init__.py has no _positive (it is services.py:385, moved there with the handlers, #222). (b) const.py:908-914 is one comment unit whose first paragraph documents the power-feedback default (R10-WATER-SETPOINT-FEEDBACK) but it sits on CONF_FROST_HOLD; CONF_/DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK at lines 919-920 carry no comment. (c) const.py:1820 says current_action['mode'] is 'written by four producers' and names them; boost.overlay, boost._zero_blocked and sysid.override_action also write a literal mode (tests/entities.py's own _ACTION_PRODUCERS lists sysid.override_action, but not boost). Also: C2 BODY.md on branch handoff-body/r10-ghc-research (1735, not tracked); C3 module docstring; C5 17 units citing an undefined 'item N' and 43 sentences over 40 words.",
 "python3 - "+P+"const.py <<'EOF'\n"+HCONST+"EOF",
 "number of the three stale const.py comment claims (a) _positive in __init__.py, (b) power-feedback paragraph not on its constant, (c) a production mode writer the producer list does not name, that the code contradicts",
 "fix each in a copy under $SP/tmp-c0/pert/: baseline 3; (a) __init__.py's->services.py's: 2; (b) also move the 3-line power-feedback paragraph above CONF_SPACE_SETPOINT_POWER_FEEDBACK: 1; (c) also name sysid.override_action and boost.overlay / boost._zero_blocked: 0",
 "same script on climate.py (none of the three comments present): 0",
 "low","Name services.py's _positive(); move the power-feedback paragraph onto its own constant; list every mode producer (or say 'at least'); drop the branch-only BODY.md pointer; define or drop 'item N'.","C1","bug")
add(3,"battery.py",
 "C1 (precise: true): battery.build's docstring (battery.py:230) says that without slab_max the view 'falls back to the comfort ceiling', and the comment at battery.py:290 says the slab cap 'was comfort_max + 6.0', implying the offset is gone. The code still falls back to comfort_max + 6.0 (battery.py:313-315), i.e. 6 K above the comfort ceiling. Every in-tree caller passes slab_max (coordinator.py:10849), so no published value is wrong today; a reader changing the fallback is misled.",
 "python3 -c \""+HB+"\" "+P+"battery.py",
 "|slab max_temperature - comfort_max| that battery.build returns with slab_max omitted, minus the offset the build docstring states (K)",
 "copy under $SP/tmp-c0/pert/battery.py with the docstring saying 'falls back to the comfort ceiling plus 6 °C': before 6.0, after 0.0; code-side fix (comfort_max + 6.0 -> comfort_max) in a package copy also reads 0.0",
 "the same build call with slab_max=30.0, measuring max_temperature - 30.0: 0.0",
 "low","Say the fallback is comfort_max + 6 °C (or make the code fall back to the ceiling) and reword 'This was' so it does not imply the offset is gone.","C1","bug")
add(4,"climate.py",
 "C1 (precise: true): the _measured docstring (climate.py:195) says the sensor platform gates 'six temperature sensors' on reading_ok; sensor.py gates seven (IndoorTemp, SlabTemp, UpperFloorTemp, LowerFloorTemp, FloorReturnTemp, BufferTankTemp, DHWTemperature, all via _MeasuredTemperatureMixin with device class temperature, all created unconditionally). Also: C3 docstrings restating async_setup_entry, the class name and __init__; C5 three sentences over 40 words.",
 "python3 -c \""+HC+"\" "+P+"climate.py",
 "|number of sensor.py classes gated by _MeasuredTemperatureMixin with device_class temperature - the number word in climate.py's 'gates N temperature sensors'|",
 "copy under $SP/tmp-c0/pert/climate.py with 'six' -> 'seven': before 1, after 0",
 "sensor.async_setup_entry instantiates exactly 7 of those classes (grep -cE of the seven constructors in sensor.py prints 7), equal to the class count, so the count itself carries no artefact",
 "low","Say seven (or drop the number), and make the restating docstrings carry content or delete them.","C1","bug")
add(5,"comfort_band.py",
 "C1 (precise: true): the module docstring (comfort_band.py:1, second paragraph) says the climate entity's slider writes target_temperature 'with the slider's own maximum sitting one degree *above* the configured ceiling'. climate.py:123-124 sets _attr_max_temp = config.max_temperature (offset 0); the +1 was removed (climate.py:110-121 records it). Also C5: six sentences over 40 words.",
 "python3 -c \""+HCB+"\" "+P+"comfort_band.py "+P+"climate.py",
 "|offset the comfort_band docstring claims for the climate slider maximum (1 K) - the offset climate.py applies to config.max_temperature (K)|",
 "copy under $SP/tmp-c0/pert/comfort_band.py with the clause removed: before 1.0, after 0.0",
 "comfort_band.py read against a climate.py copy whose _attr_max_temp is max_temperature + 1 (the state the docstring describes): 0.0",
 "low","Put the docstring's account of the two unchecked writers in the past tense, or replace it with the current callers (services, coordinator, config flow).","C1","bug")
add(6,"accuracy.py",
 "C2 (precise: resolvable): two units cite 'BLOCKED.md departure A' (ScaleDither docstring, accuracy.py:924, with branch handoff-wip/r11-outside-self-setting-pump-p2) and 'BLOCKED.md departure B1' (PROBE_VOID_CAP comment, accuracy.py:853); no BLOCKED.md is tracked. Also C5: 'item 14' in the module docstring is undefined, and 17 sentences exceed 40 words.",
 HBLK+P+"accuracy.py",
 "count of BLOCKED.md citations in the file while no tracked path ends in BLOCKED.md",
 "copy under $SP/tmp-c0/pert/accuracy.py with 'BLOCKED.md departure' -> 'the departure': before 2, after 0",
 "same harness on boost.py: 0",
 "low","State the departure's content in place (or point at a tracked record) instead of a branch-only BLOCKED.md; split long sentences.","C2","hygiene")
add(7,"boost.py",
 "C2 (precise: resolvable): BoostState.mode_since's comment (boost.py:196) and note_mode_change's docstring (boost.py:588) cite ADR-005; no tracked document defines ADR-005 (it is cited in tests and dev/programme only). Also C5: eight sentences over 40 words.",
 HADR+P+"boost.py",
 "count of ADR-NNN citations in the file with no tracked markdown heading defining that ADR",
 "copy under $SP/tmp-c0/pert/boost.py with ' (ADR-00N)' removed: before 2, after 0",
 "same harness on accuracy.py (no ADR citation): 0",
 "low","Replace the ADR number with the rule it stands for (boost answers 'is the mode live' from what note_mode_change was told), or land the ADR.","C2","hygiene")
add(8,"away.py",
 "C2 (precise: resolvable): parse_return_time's docstring (away.py:669) cites ADR-008 for 'the one parser of a return time'; no tracked document defines ADR-008, and the tree cites ADR-008 for other designs (learning_freeze.py:1 'one freeze predicate'; tests/features.py:95702 'one predicate per plant question'), so the number does not identify a decision. Also C5: two sentences over 40 words.",
 HADR+P+"away.py",
 "count of ADR-NNN citations in the file with no tracked markdown heading defining that ADR",
 "copy under $SP/tmp-c0/pert/away.py with ' (ADR-008)' removed: before 1, after 0",
 "same harness on accuracy.py: 0",
 "low","Drop the ADR number (the sentence already states the rule) or cite a tracked design path.","C2","hygiene")
add(9,"circulation.py",
 "C2 (precise: resolvable): the module docstring (circulation.py:1) cites ADR-004 for the pumps' one owner; no tracked document defines ADR-004.",
 HADR+P+"circulation.py",
 "count of ADR-NNN citations in the file with no tracked markdown heading defining that ADR",
 "copy under $SP/tmp-c0/pert/circulation.py with ' (ADR-004)' removed: before 1, after 0",
 "same harness on accuracy.py: 0",
 "low","Drop the ADR number or cite a tracked design path.","C2","hygiene")
for n,f,extra in [(10,"__init__.py","plus a C3 docstring restating async_setup_entry (305)"),(11,"binary_sensor.py",""),(12,"button.py","plus 'item 18' and 'item 19' (undefined) in two class docstrings"),(13,"comfort_learning.py","")]:
    import subprocess
    add(n,f,f"C5 (easy to understand): sentences over 40 words in this file's D5 units{(', '+extra) if extra else ''}.",
     h5(f),"count of sentences over 40 words across the file's D5 units (paragraph, bullet and sentence-final punctuation splits)",
     "split the first long sentence at a mid-sentence word in a copy under $SP/tmp-c0/pert/c5_"+f+": "+{10:"before 4, after 3",11:"before 2, after 1",12:"before 1, after 0",13:"before 1, after 0"}[n],
     "same harness on approach.py: 0","low","Split the long sentences"+("; define or drop 'item N'" if n==12 else "")+".","C5","hygiene")
with open(SP+"/out/c0_findings.jsonl","w") as o:
    for x in F: o.write(json.dumps(x,ensure_ascii=False)+"\n")
print(len(F))
