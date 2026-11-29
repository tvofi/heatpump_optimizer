import re,subprocess,sys
from pathlib import Path
sys.path.insert(0,"tests"); import closure as _closure
c=[s for s in _closure.test_scripts() if Path(s).name not in _closure.SLOW_GATED]
t=Path("tools/coverage/coverage_tree.sh").read_text()
d=re.search(r"^DERIVED=\$\(.*?\)$",t,re.M|re.S); f=re.search(r"^\s*fast\)\s+(SCRIPTS=.*?) ;;$",t,re.M)
o=subprocess.run(["bash","-c",f'{d.group(0)}\n{f.group(1)}\nprintf "%s\\n" "$SCRIPTS"'],capture_output=True,text=True)
cov=o.stdout.split(); print(f"closures={len(c)} coverage_fast={len(cov)} total={len(c)+len(cov)} surface_in_closures={'tests/features_surface.py' in c} surface_in_cov={'features_surface' in cov}")
