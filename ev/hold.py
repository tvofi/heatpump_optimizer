import sys,os
sys.path[:0]=[os.path.join(os.getcwd(),'tools/audit')]
import importlib,re
pr=importlib.import_module('product_reads')
c=pr.census
from pathlib import Path
root=Path(os.getcwd())
try: lines=list(c.d16(root))
except Exception: lines=list(c.d16(str(root)))
mods=sorted({l.split(" ",2)[1].split(":",1)[0].rsplit("/",1)[-1].removesuffix(".py") for l in lines if l.startswith("hold ")})
print(os.getcwd().rsplit('/',1)[-1],'missing',sorted(set(mods)-set(pr.HOLD_MODULES)),'HOLD',pr.HOLD_MODULES)
print([l for l in lines if l.startswith('hold ') and ('disinf' in l or 'pump_mode' in l)][:6])
