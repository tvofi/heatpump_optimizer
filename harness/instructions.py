import sys,os;R=sys.argv[1];os.chdir(R);sys.path[:0]=[R+"/tests/hastub",R+"/custom_components",R+"/tests"]
import importlib.util
s=importlib.util.spec_from_file_location("fr",R+"/dev/audit/rounds/round4/D7/sysid_estimator_frontier.py");m=importlib.util.module_from_spec(s);sys.modules["fr"]=m;s.loader.exec_module(m)
from heatpump_optimizer import zone_physics as z
p=m._plant("typical_slab",100.0)
for i in range(int(sys.argv[2])): m._drive(p,.02,20260913+i)
