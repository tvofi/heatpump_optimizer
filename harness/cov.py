"""The coverage marker check of tests/entities.py alone, its own lines executed. usage: cov.py <times>  (cwd = tree)"""
import json,os,re,subprocess,sys,tempfile,yaml
from pathlib import Path
src=Path("tests/entities.py").read_text(); a=src.index("def _cov_steps():"); b=src.index("_COV_TEXT = json.dumps",a)
g=dict(json=json,os=os,re=re,subprocess=subprocess,tempfile=tempfile,Path=Path,_RC_DOCS={"tests.yml":yaml.safe_load(open(".github/workflows/tests.yml"))})
exec(re.search(r"^_GHA_RUN.*?$(?:\n[ \t)\]].*)*",src,re.M).group(0),g)
for i in range(int(sys.argv[1])): exec(src[a:b],g); print(g["_COV_BAD"] or "ok",end=" ")
print()
