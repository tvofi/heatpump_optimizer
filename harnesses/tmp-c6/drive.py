import subprocess, json, os, sys
WT=os.path.abspath("tmp-c6/wt6"); SP=os.path.abspath(".")
def sh(cmd):
    r=subprocess.run(cmd,shell=True,cwd=WT,capture_output=True,text=True,executable="/bin/bash")
    return (r.stdout.strip().splitlines() or [""])[-1] + ("" if r.returncode==0 else f" [rc={r.returncode} {r.stderr.strip()[-200:]}]")
FLOOR="python3 -c \"import json,re,sys;fl=json.load(open('hacs.json'))['homeassistant'];t=' '.join(open(sys.argv[1]).read().split());print(sum(1 for m in re.finditer(r'(20\\d\\d\\.\\d+\\.\\d+)([^.;:]{0,45})',t) if m.group(1)!=fl and re.search(r'floor',m.group(2)) and not re.search(r'used to|absent at|at the 2024',m.group(2))))\" "
F=[]
def add(**k): F.append(k)
add(key="exceptions", file="tests/hastub/homeassistant/exceptions.py",
  harness="python3 -c \"import re,subprocess;t=open('tests/hastub/homeassistant/exceptions.py').read();print(sum(1 for n in sorted(set(re.findall(r'async_on_\\w+',t))) if subprocess.run(['git','grep','-q','-w',n,'--','custom_components','tests/hastub/homeassistant/helpers','tests/harness.py'],capture_output=True).returncode))\"",
  pert=[("``async_on_load``","``async_on_unload``")],
  null="python3 -c \"import re,subprocess;t=open('tests/hastub/homeassistant/helpers/update_coordinator.py').read();print(sum(1 for n in sorted(set(re.findall(r'async_on_\\w+',t))) if subprocess.run(['git','grep','-q','-w',n,'--','custom_components','tests/hastub/homeassistant/helpers','tests/harness.py'],capture_output=True).returncode))\"")
for key,f,old,new in [
 ("config_entries","tests/hastub/homeassistant/config_entries.py","floor to 2025.2.0","floor to 2025.6.0"),
 ("data_entry_flow","tests/hastub/homeassistant/data_entry_flow.py","declared 2025.2.0","declared 2025.6.0"),
 ("sensor","tests/hastub/homeassistant/components/sensor.py","Home Assistant 2025.2.0 -- the floor","Home Assistant 2025.6.0 -- the floor"),
 ("history","tests/hastub/homeassistant/components/recorder/history.py","read at the 2025.2.0","read at the 2025.6.0"),
 ]:
    add(key=key,file=f,harness=FLOOR+f,pert=[(old,new)],null=FLOOR+"tests/hastub/homeassistant/helpers/service.py")
add(key="update_coordinator",file="tests/hastub/homeassistant/helpers/update_coordinator.py",harness=FLOOR+"tests/hastub/homeassistant/helpers/update_coordinator.py",
  pert=[("the 2025.2.0 floor it warns","the 2025.6.0 floor it warns"),("(2025.2.0, the manifest floor)","(2025.6.0, the hacs.json floor)")],null=FLOOR+"tests/hastub/homeassistant/helpers/service.py")
add(key="dt",file="tests/hastub/homeassistant/util/dt.py",
  harness="PYTHONPATH=tests/hastub python3 -c \"from homeassistant.util import dt;d=' '.join(dt.as_utc.__doc__.split());print(int('both clocks are naive' in d and dt.now().tzinfo is not None and dt.utcnow().tzinfo is not None))\"",
  pert=[("Under the default identity-timezone stub both clocks are naive.","Under the default identity-timezone stub both clocks are aware in UTC.")],
  null="PYTHONPATH=tests/hastub python3 -c \"from homeassistant.util import dt;from datetime import datetime;x=datetime(2026,1,1);print(int('identity' in dt.__doc__ and dt.as_local(x) is not x))\"")
add(key="entity_registry",file="tests/hastub/homeassistant/helpers/entity_registry.py",
  harness="PYTHONPATH=tests/hastub python3 -c \"import dataclasses as d;from homeassistant.helpers import entity_registry as e;doc=' '.join(e.async_entries_for_device.__doc__.split());print(int('models no \\`\\`disabled_by\\`\\`' in doc and 'disabled_by' in [f.name for f in d.fields(e.RegistryEntry)]))\"",
  pert=[("the stub models no ``disabled_by``, so the flag is\n    accepted and every entry of the device is returned.","the stub ignores ``disabled_by`` here, so the flag is\n    accepted and every entry of the device is returned.")],
  null="PYTHONPATH=tests/hastub python3 -c \"import dataclasses as d;from homeassistant.helpers import entity_registry as e;print(int('capabilities' in [f.name for f in d.fields(e.RegistryEntry)]))\"")
GOLD="python3 -c \"import re,ast,sys;t=' '.join(open(sys.argv[1]).read().split());d={n.name for n in ast.walk(ast.parse(open('tests/golden.py').read())) if isinstance(n,(ast.FunctionDef,ast.ClassDef))};print(sum(1 for n in re.findall(r'golden\\.py\\`\\`.s \\`\\`(\\w+)\\`\\`',t) if n not in d))\" "
add(key="selector",file="tests/hastub/homeassistant/helpers/selector.py",harness=GOLD+"tests/hastub/homeassistant/helpers/selector.py",
  pert=[("``tests/golden.py``'s ``fingerprint``","``tests/golden.py``'s ``schema_fingerprint``")],null=GOLD+"tests/hastub/homeassistant/data_entry_flow.py")
BIN="python3 -c \"import re,sys;W={'two':2,'three':3,'four':4,'five':5};t=' '.join(open(sys.argv[1]).read().split());n=open('custom_components/heatpump_optimizer/binary_sensor.py').read().count('_attr_device_class = BinarySensorDeviceClass');print(abs(W[re.search(r'the (\\w+) binary sensors that declare',t).group(1)]-n))\" "
add(key="binary_sensor",file="tests/hastub/homeassistant/components/binary_sensor.py",harness=BIN+"tests/hastub/homeassistant/components/binary_sensor.py",
  pert=[("Without it the three binary sensors","Without it the four binary sensors")],
  null="python3 -c \"print(open('custom_components/heatpump_optimizer/binary_sensor.py').read().count('_attr_device_class = BinarySensorDeviceClass')-4)\"")
add(key="md_tables",file="tests/md_tables.mjs",
  harness="python3 -c \"import subprocess,re;t=re.sub(r'\\n// ',' ',open('tests/md_tables.mjs').read());tr=subprocess.run(['git','ls-files','--error-unmatch','dev/audit/rounds/round9/D5/s1/md_tables.mjs'],capture_output=True).returncode==0;print(int(tr and \\\"not in main's tree\\\" in t))\"",
  pert=[("(evidence-only, not in\n// main's tree,","(evidence-only, frozen at its\n// baseline,")],
  null="python3 -c \"import subprocess;print(subprocess.run(['git','ls-files','--error-unmatch','tools/policy/vendor/markdown-it.min.js'],capture_output=True).returncode)\"")
QUOTE="python3 -c \"import re,sys;t=' '.join(open(sys.argv[1]).read().split());c=' '.join(open('CLAUDE.md').read().split());q=re.findall(r'CLAUDE.md rule 1: \\\"([^\\\"]+)\\\"',t);print(sum(1 for x in q if x not in c))\" "
add(key="lane_skip",file="tests/lane_skip.py",harness=QUOTE+"tests/lane_skip.py",
  pert=[('(CLAUDE.md rule 1: "main goes red within one burst instead\nof never")','(CLAUDE.md rule 1: "a wrong closure reddens main at the next one")')],
  null="python3 -c \"import re;c=' '.join(open('CLAUDE.md').read().split());print(int('a wrong closure reddens main at the next one' not in c))\"")
add(key="harness_headers",file="tests/harness_headers.py",
  harness="PYTHONPATH=tests/hastub:custom_components:tests python3 -c \"import harness_headers as h;from pathlib import Path;ex=set(h._discover());print(sum(1 for p in sorted(Path('dev/audit/rounds').glob('round*/D*/*.py')) if p.name!='__init__.py' and h.expected_from(p) and str(p) not in ex))\"",
  pert=[('            and "live-header" in p.read_text()\n            and p.relative_to(ROOT).as_posix() not in live','            and expected_from(p)\n            and p.relative_to(ROOT).as_posix() not in live')],
  null="PYTHONPATH=tests/hastub:custom_components:tests python3 -c \"import harness_headers as h;print(len(set(h.declared_live())-set(h._discover())))\"")
add(key="harness",file="tests/harness.py",
  harness="python3 -c \"import subprocess,os,sys;wt=os.getcwd();t=' '.join(open('tests/harness.py').read().replace('#','').split());r=subprocess.run([sys.executable,'-c','import sys;sys.path.insert(0,sys.argv[1]);import harness;print(len(harness.SHIPPED_LANGS))',wt+'/tests'],cwd='/',env={**os.environ,'PYTHONPATH':wt+'/tests/hastub'},capture_output=True,text=True);print(int('Read relative to the working directory' in t and r.returncode==0 and int(r.stdout.split()[-1])>0))\"",
  pert=[("checked without anyone remembering to add it to each script. Read relative\n# to the working directory, as every suite path is (tests/run.sh runs from\n# the repository root).","checked without anyone remembering to add it to each script. Read from\n# this file's own tree (_ROOT), whatever the working directory.")],
  null="python3 -c \"import subprocess,os,sys;wt=os.getcwd();r=subprocess.run([sys.executable,'-c','import sys;sys.path.insert(0,sys.argv[1]);import harness;print(len(harness.SHIPPED_LANGS))',wt+'/tests'],cwd='/',env={**os.environ,'PYTHONPATH':wt+'/tests/hastub'},capture_output=True,text=True);print(r.returncode)\"")
TAG="python3 -c \"import re,json,sys;t=open(sys.argv[1]).read();tag=json.load(open('tests/ha_floor_names.json'))['tag'];print(sum(1 for v in re.findall(r'(?:--tag |home-assistant:)(20\\d\\d\\.\\d+\\.\\d+)',t) if v!=tag))\" "
add(key="ha_floor",file="tests/ha_floor.py",harness=TAG+"tests/ha_floor.py",
  pert=[("[--tag 2025.2.0]","[--tag 2025.6.0]"),("home-assistant:2025.2.0","home-assistant:2025.6.0")],
  null="python3 -c \"import json;print(int(json.load(open('tests/ha_floor_names.json'))['tag']!=json.load(open('hacs.json'))['homeassistant']))\"")
add(key="nightly_status",file="tests/nightly_status.py",
  harness="PYTHONPATH=tests python3 -c \"import re,nightly_status as n;W={'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8};t=' '.join(open('tests/nightly_status.py').read().split());m=re.search(r'SKIPS all (\\w+) lanes',t);q=re.search(r'as a shape \\\"([^\\\"]+)\\\"',t);c=' '.join(open('.cursor/rules/brief-citations.mdc').read().split());print(int(W[m.group(1)]!=len(n.REQUIRED_LANES))+int(q.group(1) not in c))\"",
  pert=[("run SKIPS all four lanes","run SKIPS all eight lanes"),('names `FIXTURE ok: N error(s)` as a shape\n"designed to print beside a clean exit, which is exactly the shape that lets a\nreal error be waved through".','names `FIXTURE ok: N error(s)` as a shape\n"is always an error".')],
  null="PYTHONPATH=tests python3 -c \"import nightly_status as n;print(len(n.REQUIRED_LANES)-8)\"")
add(key="ha_contract",file="tests/ha_contract.py",
  harness="PYTHONPATH=tests/hastub:tests python3 -c \"import re,ha_contract as h;W={'seven':7,'eight':8,'nine':9,'ten':10};t=' '.join(open('tests/ha_contract.py').read().split());d=sum(1 for e in h.INVENTORY.values() if e.disposition=='divergent');a=int(re.search(r'report all (\\d+) inventory entries',t).group(1));print(int(W[re.search(r'The (\\w+) DIVERGENT entries',t).group(1)]!=d)+int(a!=len(h.INVENTORY)))\"",
  pert=[("# The nine DIVERGENT entries","# The seven DIVERGENT entries"),("report all 90 inventory entries","report all 135 inventory entries")],
  null="PYTHONPATH=tests/hastub:tests python3 -c \"import ha_contract as h;print(int(h.UPSTREAM!=__import__('json').load(open('hacs.json'))['homeassistant']))\"")
add(key="nightly_ha",file="tests/nightly_ha.py",
  harness="PYTHONPATH=tests/hastub:tests python3 -c \"import ast,re,inspect,nightly_ha as n;src=inspect.getsource(n.option_resubmit);tup=[c for c in ast.walk(ast.parse(src)) if isinstance(c,ast.Tuple)][0];W={'three':3,'four':4,'five':5,'six':6};w=re.search(r'(\\w+) pages save nothing',n.option_resubmit.__doc__).group(1).lower();print(abs(W[w]-len(tup.elts)))\"",
  pert=[("Four pages save nothing","Five pages save nothing")],
  null="PYTHONPATH=tests/hastub:tests python3 -c \"import nightly_ha as n;print(abs(len(n.A6_STORE_CASES)-4))\"")
add(key="env_drift",file="tests/env_drift.py",
  harness="PYTHONPATH=tests/hastub:tests python3 -c \"import env_drift as e;print(sum(1 for f in (e.may_drift_error,e._may_drift) if '4183' not in f.__doc__ and 'confidence_margins' in e.MAY_DRIFT_ALLOWED))\"",
  pert=[("``RUNNER_CONDITIONAL_1208`` movers and the #1207 directive's\n    ``RUNNER_CONDITIONAL_1207`` set), so","``RUNNER_CONDITIONAL_1208`` movers, the #1207 directive's\n    ``RUNNER_CONDITIONAL_1207`` set and the #4183 code-declared set), so"),
        ("the ``RUNNER_CONDITIONAL_1207`` set (owner directive #1207 comment\n      c1329fe, same removal condition).","the ``RUNNER_CONDITIONAL_1207`` set (owner directive #1207 comment\n      c1329fe, same removal condition), and the #4183 code-declared set.")],
  null="PYTHONPATH=tests/hastub:tests python3 -c \"import env_drift as e;t=open('tests/env_drift.py').read();i=t.index('MAY_DRIFT_ALLOWED = (');print(int('#4183' not in t[i-300:i]))\"")
add(key="manual_plan",file="tests/manual_plan.py",
  harness="PYTHONPATH=tests/hastub python3 -c \"from homeassistant.util import dt;t=' '.join(open('tests/manual_plan.py').read().replace('#','').split());print(int(\\\"the test stub's clock is naive\\\" in t and dt.now().tzinfo is not None))\"",
  pert=[("# times, while the test stub's clock is naive, and it is precisely the","# times, as the test stub's clock now does too, and it is precisely the")],
  null="PYTHONPATH=tests/hastub python3 -c \"from homeassistant.util import dt;print(int(dt.now().tzinfo is None))\"")
add(key="mutation_table",file="tests/mutation_table.py",
  harness="PYTHONPATH=tests/hastub:tests python3 -c \"import glob,mutation_table as m;n=len(glob.glob('tests/mutation_ledger/killed_by/**/*.json',recursive=True));inv=len(m.inventory());t=open('tests/mutation_table.py').read();print((t.count(\\\"of the ledger's 232 kills\\\") if n!=232 else 0)+(t.count('3816 sites the sampled pool never draws') if inv>3816 else 0))\"",
  pert=[("holds 197 of the ledger's 232 kills","holds most of the ledger's kills"),("features.py holds 197 of the ledger's 232 kills","features.py holds most of the ledger's kills"),("# 3816 sites the sampled pool never draws","# sites the sampled pool never draws")],
  null="python3 -c \"import glob;print(int(len(glob.glob('tests/mutation_ledger/killed_by/**/*.json',recursive=True))==0))\"")
for key,f,o,n in [("host_probe","tests/host_probe.py","per-interpreter value -- and tests/ci_ratchet.py reads","per-interpreter value. Then tests/ci_ratchet.py reads"),
  ("issue996_count","tests/issue996_count.py","(v5.1.7's search-path chaos, #992's valve_storage_small_tank) were seeded\ninto the thread","(v5.1.7's search-path chaos, #992's valve_storage_small_tank) were seeded. They went\ninto the thread"),
  ("layout","tests/layout.py","ordered\ncategories of globs,","ordered\ncategories of globs. It holds")]:
    add(key=key,file=f,harness=f"python3 {SP}/out/c6_c5count.py {f}",pert=[(o,n)],null=f"python3 {SP}/out/c6_c5count.py tests/hastub/homeassistant/helpers/service.py")
out={}
for x in F:
    path=os.path.join(WT,x["file"]); orig=open(path).read()
    before=sh(x["harness"]); null=sh(x["null"])
    txt=orig
    if x["pert"]=="C5":
        # split the first over-40-word sentence: insert '. Then' at its midpoint word
        sys.path.insert(0,os.path.join(SP,"out")); import importlib
        lib=importlib.import_module("c6_c5count_lib")
        pass; import text_ledger as tl
        done=False
        for _,_,k,t in tl.units_of(x["file"],orig,"D5"):
            ls=lib.long_sentences(k,t)
            if ls:
                sen=ls[0][1]; words=sen.split(); mid=len(words)//2
                # find a word near mid that appears once in file and insert a period after it
                for j in range(mid,len(words)-3):
                    w=words[j]
                    if w.isalpha() and orig.count(" "+w+" ")>=1:
                        idx=orig.find(" "+words[j]+" "+words[j+1])
                        if idx>0:
                            txt=orig[:idx+1+len(w)]+". So"+orig[idx+1+len(w):]; done=True; break
                break
        x["pert_desc"]="split the first >40-word sentence into two (insert '. So' at its middle)"
    else:
        for o,n in x["pert"]:
            assert o in txt, (x["key"],o)
            txt=txt.replace(o,n,1)
        x["pert_desc"]="; ".join(f"replace {o!r} with {n!r}" for o,n in x["pert"])
    open(path,"w").write(txt)
    try: after=sh(x["harness"])
    finally:
        open(path,"w").write(orig); subprocess.run(["git","checkout","--",x["file"]],cwd=WT)
    out[x["key"]]=dict(file=x["file"],harness=x["harness"],before=before,after=after,null=x["null"],null_out=null,pert=x["pert_desc"])
    print(x["key"],"before",before,"after",after,"null",null)
json.dump(out,open(os.path.join(SP,"tmp-c6/runs.json"),"w"),indent=1)
