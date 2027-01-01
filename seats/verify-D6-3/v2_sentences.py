#!/usr/bin/env python3
"""verify-D6-3, V2: tree-only measurements behind D6-s7-01..13, written without the finder's checks.

Metric per finding: number of its named sentences whose deciding code/file, run or parsed here, disagrees.
Command: cd <tree without ._* files> && PYTHONPATH=tests/hastub python3 <this file> [--perturb]
Perturbation: --perturb repairs the DECIDING side in memory (not the sentence); every count must reach 0 where wired.
Machine: linux x86_64, 4 CPUs. Counts: load-independent.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import ast, re, subprocess, sys, time
from pathlib import Path
P="--perturb" in sys.argv
rd=lambda p: Path(p).read_text(errors="replace")
def sh(*a,i=""):
    r=subprocess.run(a,input=i,capture_output=True,text=True,timeout=100); return r.stdout+r.stderr
def out(i,parts):
    for k,(bad,why) in parts.items(): print(f"  {i}{k}: {'CONTRADICTED' if bad else 'holds'} -- {why}")
    print(f"RESULT contradicted[D6-s7-{i}]={sum(bool(b) for b,_ in parts.values())} of {len(parts)} sentences")
def func(src,name):
    m=re.search(rf"^{name}\(\) ?\{{.*?^\}}",src,re.M|re.S); return m.group(0) if m else ""
enum=lambda *a: sh(sys.executable,"-I","tools/audit/enumerate.py",*a).splitlines()
G="dev/governance/"
# 01
grid=[l for l in enum("d0-grid") if "/" in l and not l.startswith("RESULT")]
plants={}
for l in grid:
    q=l.split()[0].split("/"); plants[q[4] if len(q)>4 else "?"]=plants.get(q[4] if len(q)>4 else "?",0)+1
loop=ast.literal_eval(re.search(r"^LOOP_PLANTS = (\(.*?\))",rd("tools/audit/regret_oracle.py"),re.M)[1])
if P: loop=tuple(plants)
noread=sum(n for k,n in plants.items() if k not in loop)
opt=rd("tests/optimality.py"); dhw=ast.literal_eval(re.search(r"^_CERT_DHW_CELLS = (\(.*?^\))",opt,re.M|re.S)[1])
used=len(re.findall(r"in _CERT_DHW_CELLS",opt))
if P: used=0
out("01",{"a":(noread>0,f"d0-grid cells {len(grid)}, no C_real/C_same possible on {noread} (plants {plants}, loop {loop})"),"b":(dhw and used,f"{len(dhw)} DHW cells, {used} certifying loop reads them")})
# 02
ds=enum("d1-solve-state"); selfs=[l for l in ds if "self." in l]
t=ast.parse(rd("custom_components/heatpump_optimizer/coordinator.py")); sites=[]
for c in ast.walk(t):
    if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef)):
        for x in ast.walk(c):
            if isinstance(x,ast.Call) and (getattr(x.func,"id",None) or getattr(x.func,"attr",None)) in ("_await_off_loop","_await_optimize"):
                sites.append((c.name,x.lineno,sorted({f"{a.value.id}.{a.attr}" for g in x.args for a in ast.walk(g) if isinstance(a,ast.Attribute) and isinstance(a.value,ast.Name) and a.value.id=='self'})))
if P: selfs=["x self.hass"]
out("02",{"a":(not selfs,f"census lines {len(ds)}: {ds}; with 'self.': {len(selfs)}; dispatch sites {sites}")})
# 03
tri=" ".join(rd(G+"roles/proposal-triage.md").split()); d11=" ".join(rd(G+"dimensions/D11.md").split())
ex="exempt from the 20% bar only" in tri
if P: ex=False
out("03",{"a":(ex and "not gain (`proposal-triage.md` exempts them)" in d11,"triage: 'exempt from the 20% bar only', so the 10% gain bar still binds; D11: 'not gain (exempts them)'")})
# 04
defs=[str(p) for p in Path("custom_components/heatpump_optimizer").glob("*.py") if re.search(r"^def wood_share\(",rd(p),re.M)]
sys.path[:0]=["custom_components","tests","tests/hastub"]
from heatpump_optimizer import thermal_model as TM, const as C
import dataclasses
f=[x.name for x in dataclasses.fields(TM.ThermalParameters)]
rn=[n for n in f if "ratio" in n or "lower" in n or "two" in n or "zone" in n or n.startswith("heat_loss")]
print("  params:",rn)
TMs=rd("custom_components/heatpump_optimizer/thermal_model.py"); m=re.search(r"def house_heat_loss_base.*?(?=\n    def |\n    @)",TMs,re.S); print("  "+(m[0][:900] if m else "no house_heat_loss_base"))
if P: defs=["custom_components/heatpump_optimizer/thermal_model.py"]
out("04",{"a":(not any("thermal_model" in d for d in defs),f"defined in {defs}")})
# 05
dw=[l for l in enum("d16-writes") if l.startswith("write ")]; calls=[]
for p in Path("custom_components/heatpump_optimizer").glob("*.py"):
    for x in ast.walk(ast.parse(rd(p))):
        if isinstance(x,ast.Attribute) and x.attr=="async_call" and isinstance(x.value,ast.Attribute) and x.value.attr=="services": calls.append(f"{p}:{x.lineno}")
miss=[c for c in calls if not any(re.search(re.escape(c)+r"\b",l) for l in dw)]
if P: miss=[]
out("05",{"a":(miss,f"async_call refs {len(calls)}, census lines {len(dw)}, not listed {miss}")})
# 06
af=rd(".claude/workflows/audit-find.js"); box={b:re.findall(r"'(D[56]-s\d+)'",l) for b,l in re.findall(r"^\s+(B\d+): \{(.*)\}",af,re.M)}
both={b:v for b,v in box.items() if {x[:2] for x in v}=={"D5","D6"}}
if P: both={}
out("06",{"a":(both,f"boxes holding D5 and D6 seats together {both}; words ordering them in audit-find.js: {len(re.findall(r'(?i)D6[^\n]{0,40}before[^\n]{0,20}D5|comment pass',af))}")})
i=af.find("light"); print("  light-use:",[l.strip()[:200] for l in af.splitlines() if re.search(r"\.light|light\b.*(parallel|for)",l)][:12])
# 07
fs=["README.md",*map(str,Path("docs").rglob("*.md")),*map(str,Path("docs").rglob("*.html")),"custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"]
hit=[f for f in fs if re.search(r"(?i)first[\s-]+(hour|60|few hours)|hour one",rd(f))]
if P: hit=["README.md"]
out("07",{"a":(not hit,f"{len(fs)} reader files, 'first hour' in {hit}")})
# 08
d9=rd(G+"dimensions/D9.md"); md=d9.split("## Metric definitions")[1].split("\n## ")[0]; names=re.findall(r"\*\*(.+?)\*\*",md)
core=[f for f in (G+"dimensions/D9.md",G+"roles/COMMON.md","dev/audit/README.md") if re.search(r"(?i)one core|single core|taskset|affinity",rd(f))]
if P: names.append("Solver CPU per cycle"); names.append("memory peak"); core=["x"]
out("08",{"a":(not any("CPU per cycle" in n for n in names),f"D9.md metrics {names}; per-solve RSS attrib/peak metric named: {'rss_attrib' in md}"),"b":(not core,f"'one core' in {core}")})
# 09
fr=rd(G+"roles/fix-review.md"); steps=[int(x) for x in re.findall(r"^(\d+)\. ",fr,re.M)]
d12=[str(p) for d in ("tools/pr","tools/policy") for p in Path(d).rglob("*") if p.is_file() and p.suffix in (".sh",".py",".mjs") and re.search(r"D12[ -]?matrix",rd(p))]
if P: d12=["x"]; steps=steps[:17]
out("09",{"a":(not d12,f"prepr/policy scripts naming a D12 matrix line {d12}"),"b":(max(steps)!=17,f"highest step {max(steps)} vs 'steps 1 to 17'")})
# 10
rm=" ".join(rd("dev/audit/README.md").split()); states=bool(re.search(r"(appends?|adds?) (its|an) `?exemptions`? entry|measure.{0,40}skips",rm))
out("10",{"a":(not states and not P,"audit README names 'the over-20% improvement exemption' and points to proposal-triage.md and ratchet-budgets.md; states no term of it; ratchet-budgets.md does: "+str("The owner's exemption" in rd(G+'rules/ratchet-budgets.md')))})
# 11
q=rd("tools/audit/seat/queue_pre_flight.py"); b=rd("tools/audit/seat/bus.sh"); dp=func(b,"dispatch"); rg=func(b,"review_gate"); tiers=re.findall(r"(?i)\b(haiku|sonnet|opus|fable|mechanical)\b|design/review",q)
c8=re.findall(r"C8",dp+rg)
print("  review_gate:",rg[:1800] or "not a function here"); 
if P: tiers=["haiku"]; c8=["C8"]
out("11",{"a":(not tiers,f"tier words in queue_pre_flight.py {tiers[:4]}"),"b":(not c8,f"C8 in dispatch()+review_gate(): {len(c8)}; C4: {len(re.findall('C4',dp))}; 'classify' calls: {re.findall(r'.*classify.*',dp+rg)[:4]}")})
# 12
sys.path[:0]=["tools/audit"]; import merge_fastpath as MF
gs=MF.grader_specs([rd(p) for p in Path(".github/workflows").glob("*.y*ml")]); cl={f:MF.file_class(f,gs) for f in ("CLAUDE.md",G+"roles/verifier.md",G+"rules/claim-files.md","tests/structure_budgets.json","tests/golden/claimed_drift.txt")}
pf=[l for l in sh("bash","tools/pr/preflight.sh","1").splitlines() if l.strip()]
mp=rd("tools/audit/seat/merge_pr.sh"); loop=re.search(r"case \"\$1\" in\s*--mandate.*?esac",mp,re.S); flag=bool(re.search(r"--merge\)",mp))
if P: cl={k:cl[k] or "policy" for k in cl}; pf=[]; flag=True
out("12",{"a":(not cl["CLAUDE.md"],f"train class {cl}"),"b":(not flag,f"merge_pr.sh has a --merge option arm: {flag}"),"c":(pf,f"{len(pf)} lines on empty stdin: {pf}")})
# 13
av=rd(".claude/workflows/audit-verify.js"); size=int(re.search(r"SHARD_SIZE = Number\(args\?\.shard_size \?\? (\d+)\)",av)[1]); fn=re.search(r"^function shardsFor.*?^}",av,re.M|re.S)[0]; so=re.search(r"^const seatOf.*$",av,re.M)[0]
js=so+"\n"+fn+"\nconst f=[];for(let s=1;s<=3;s++)for(let i=0;i<15;i++)f.push({id:`D6-s${s}-${i}`,scope:`D6-s${s}`});const o=shardsFor(f,%d);console.log(o.length??o)"%(10**6 if P else size)
n=sh("node","-e",js).strip(); out("13",{"a":(n!="1",f"45 findings of 3 seats at SHARD_SIZE {size} -> {n} verifiers")})
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}")
