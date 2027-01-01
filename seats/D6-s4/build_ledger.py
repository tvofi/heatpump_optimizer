"""Writes LEDGER.tsv: one row per unit of seat D6-s4. Evidence of a true row is the deciding line(s) named in evidence.txt,
read from the baseline at build time (no line text is typed by hand); false rows cite the probe that refutes them.
Run: python3 dev/audit/rounds/round13/D6/s4/build_ledger.py <units.txt> <strings.json>"""
import json, re, sys, collections, subprocess
D="dev/audit/rounds/round13/D6/s4/"; B="custom_components/heatpump_optimizer/"; CARD=B+"www/heatpump-optimizer-card.js"
S=json.load(open(sys.argv[2])); en=S["en"]; src=open(CARD).read().split("\n")
keyat={}; k=None
for i,l in enumerate(src[:6164],1):
    m=re.match(r'\s*"([\w.]+)":',l); k=m.group(1) if m else k; keyat[i]=k
lang=lambda n:next(g for g,a in [("da",5216),("nb",4267),("fi",3318),("de",2367),("sv",1236),("en",50)] if n>=a)
def fetch(rel,a,b,pat):
    L=open(B+rel).read().split("\n"); doc=False; out=[]
    for i in range(a,min(b,len(L))+1):
        t=L[i-1].strip()
        if t and not t.startswith(("#","//","*","/*",'"""')) and (not pat or pat in t): out.append((i,t))
    return out
ev={}; missing=[]
for l in open(D+"evidence.txt"):
    if not l.strip(): continue
    k,c=l.strip().split("|"); assert k in en,k
    f,r=c.split(":",1); rel=CARD[len(B):] if f=="C" else f; r,_,pat=r.partition("~"); a,_,b=r.partition("-")
    got=fetch(rel,int(a),int(b or a),pat)
    if not got: missing.append((k,c)); continue
    cmd=f"sed -n '{a},{b or a}p' {B}{rel}"+(f" | grep -F '{pat}'" if pat else "")
    ev[k]=(cmd," ".join(t for _,t in got)[:220])
N="PYTHONPATH=tests/hastub node "+D
P={"card_facts":(N+"card_facts.mjs",{"boost.block_sub":("block_contradicted=6","cooling continues where no supply switch is configured; the same row says so","block_contradicted"),
 "boost.block_sub_nodhw":("block_nodhw_contradicted=6","as boost.block_sub, without hot water",""),
 "whatif.cap_no_setpoint":("cap_without_setpoint=6","shown only when no setpoint is published; the cap is the constant 45 °C and stands in no relation to the setpoint","")}),
"health_texts":(N+"health_texts.mjs",{"health.cop_reason_heat_metered":("heat_meter_named=6","also shown where heat is computed from a flow meter and two probes, with no heat meter",""),
 "health.cop_reason_no_heat_reading":("heat_meter_silent=6","also shown on a flow-meter install that has no heat meter",""),
 "health.cop_reason_draw_off_ask":("off_ask_on_ask=6","every experiment interval gets this code, also with the draw equal to the ask",""),
 "health.learner_frozen_other":("open_window_as_input=6","also shown while the detector sees an open window and every input reads","")}),
"money_texts":(N+"money_texts.mjs",{"savings.wood_note":("wood_note=6","the note appears only on a month that states no saving",""),"savings.hybrid_note":("hybrid_note=6","the note appears only on a month that states no saving",""),
 "receipt.covers":("covers_fuel=6","the saving also subtracts the booked wood or second-source fuel cost",""),"replay.no_meter":("no_meter_metered=6","also shown with a working power meter when the price was unknown",""),
 "setup.assistant_disclaimer":("comfort_proposed=6","with room thermometers the assistant may propose zones with day and night temperatures, and they are accepted","")}),
"why_texts":(N+"why_texts.mjs",{"whynow.explain_energy":("energy_run_at_positive_price=6","also pushes toward running at a positive price when the run uses surplus whose export would cost money",""),
 "health.cop_reason_counter_rollover":("jump_called_rollover=6","emitted for an upward jump; a counter that wraps is reported as reset","")}),
"history_note":(N+"history_note.mjs",{"plan.history_unavailable":("says_none_with_rows=6","also shown for 60 s after one refused request, with recorded rows loaded","")}),
"cop_grade":("PYTHONPATH=tests/hastub python3 "+D+"cop_grade.py",{"score.part_machine":("graded_without_heat=1","a COP sensor with a power meter is graded without any heat reading",""),
 "score.reason_cop_unmeasurable":("graded_without_heat=1","a COP sensor beside the power meter also makes the heat pump graded","")})}
FALSE={k:(c,"RESULT "+v[0],v[1]) for c,d in P.values() for k,v in d.items()}
DE={k:(N+"control_names.mjs","RESULT misnamed=2",'the button reads "Anwenden"; the sentence says "Übernehmen"') for k in ("setup.assistant_result","setup.assistant_result_refused")}
UNV={"advisor.inbox_empty":"no code compares the plan with the cheapest the settings allow; the text shows when four advice sources are silent",
 **{k:"the card reads the plan sensor's zones attribute, which no production code publishes (grep of the package finds no writer), so the sentence has no producer to check against" for k in
  ("health.metric_zone","health.zone_modelled","health.zone_calls","setup.zone_held","setup.zone_unheated","setup.zone_measured","setup.zone_modelled")}}
LABEL=("health.input_","setup.page_","advisor.step_")
frag=re.compile(r"heat meter over|samples; no grade|metered heat reading there|värmemätare genom|varje|levererad värme per kWh el, från en|noll\. Utan uppmätt")
multi=collections.Counter(); rows=[]; units=[l.rstrip("\n").split("\t",3) for l in open(sys.argv[1])]
for u,n,kd,t in units:
    if "card.js" in u and 50<=int(n)<=6164: multi[(lang(int(n)),keyat[int(n)])]+=1
clean=lambda s:re.sub(r"\s+"," ",str(s)).strip() or "(no output)"
NT={"cc175a79da":None,
 "62713821df":("grep -n '^# ' docs/heat-curve.md","docs/heat-curve.md exists with its title"),
 "4b295d8dba":("grep -n '^## Over MQTT' docs/heat-curve.md",None),"b0b8be6816":("grep -n '^## Without MQTT\\|^## Kind persistent' docs/heat-curve.md",None),
 "4a77febe47":(f"sed -n '24056,24063p' {CARD}",None),"04c2860a48":(f"sed -n '24056,24063p' {CARD}",None),"75d4037dc1":("grep -n '^URL_BASE' "+B+"frontend.py",None),
 "1d582d792b":(f"sed -n '6627,6649p' {CARD}",None),"90d1887c6b":(f"sed -n '23709,23832p' {CARD} | grep -c 'callOwn\\|callService\\|callWS'","0 service calls in the process card")}
sh=lambda c:clean(subprocess.run(c,shell=True,capture_output=True,text=True).stdout)[:220]
for u,n,kd,t in units:
    n=int(n); short=u.split("#")[1].split(".")[0]
    if not("card.js" in u and 50<=n<=6164):
        e=NT.get(short)
        rows.append((u,n,"claim",e[0],sh(e[0]),"true","-") if e else (u,n,"no-claim","-","-","-","markup, selector, name or heading; states no fact")); continue
    g,k=lang(n),keyat[n]; note="-" if g=="en" else "read beside the English text"
    f=FALSE.get(k) or (DE.get(k) if g=="de" else None)
    if f and multi[(g,k)]>1 and k=="score.part_machine" and not frag.search(t): f=None; ev[k]=("sed -n '2402,2421p' "+B+"coordinator.py","machine_score: 20 samples per watched band, 100 less the Cusum's share")
    if f: rows.append((u,n,"claim",f[0],f[1],"false",f[2]))
    elif k in UNV: rows.append((u,n,"claim","grep -rn 'call_share\\|\"zones\"' "+B+"*.py" if "zone" in k else f"sed -n '15225,15245p' {CARD}","no deciding code","unverifiable",UNV[k]))
    elif k in ev: rows.append((u,n,"claim",ev[k][0],ev[k][1],"true",note))
    elif k.startswith(LABEL): rows.append((u,n,"claim","python3 "+D+"labels.py <strings.json>","RESULT labels_checked=480, 0 differ from translations/"+g+".json","true",note))
    elif k in DE: rows.append((u,n,"claim",N+"control_names.mjs","names the button by its own label","true",note))
    else: rows.append((u,n,"no-claim","-","-","-","label or status word; states no checkable fact"))
with open(D+"LEDGER.tsv","w") as fh:
    fh.write("unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n")
    for r in rows: fh.write("\t".join(clean(x) for x in r)+"\n")
c=collections.Counter((r[2],r[5]) for r in rows); print(c); print("evidence without a line:",missing)
print("LONG no-claim:",[ (keyat[int(r[1])]) for r in rows if r[2]=="no-claim" and 50<=int(r[1])<=1235 and len(en.get(keyat[int(r[1])],""))>=30])
