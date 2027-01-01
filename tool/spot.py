"""eight diagnoses re-read by machine: the named fact before and after the named merge"""
import subprocess,re,sys
def s(r,p): return subprocess.run(["git","-C",sys.argv[1],"show",f"{r}:{p}"],capture_output=True,text=True).stdout
K="custom_components/heatpump_optimizer/"
def ba(c,p,t): return [t in s(r,p) for r in(c+"^1",c)]
print("n3 menu", [re.findall(r'_P\("(\w+)"',s(r,K+"config_flow.py"))[:4] for r in("2ac50c3b08^1","2ac50c3b08")])
print("n20 setup self-test",ba("2ac50c3b08",K+"debugger.py",'("setup"'))
print("n57 RECORD-OWED",ba("136e835c35","tools/audit/seat/owed_unactioned.py","RECORD-OWED:"))
print("n52 PRODUCTION",ba("180f1b4eed","tools/audit/enumerate.py","PRODUCTION = ("))
print("n8 off writes nothing",ba("cfa2cb07b1",K+"coordinator.py","off writes nothing"))
print("n19 notice in slab_seed",ba("3e0d92eee2",K+"slab_seed.py","floor_return_implausible"))
print("n23 emitter type",ba("e298470e3c",K+"www/heatpump-optimizer-card.js","SETUP_EMITTER_TYPE"))
print("n61 doc line",ba("1171519807","tools/audit/seat/INSTRUMENTS.md","queue_pre_flight"),"gh in tool at birth",'"gh"' in s("1171519807","tools/audit/seat/queue_pre_flight.py"))
