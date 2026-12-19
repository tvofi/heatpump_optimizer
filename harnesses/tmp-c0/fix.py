import sys
p=sys.argv[1];h=open(p).read().splitlines()
h[2]='a=int(bool(re.search(r"__init__\\.py\'s\\s*#?\\s*``_positive\\(\\)``",src)) and "def _positive(" not in (pkg/"__init__.py").read_text())'
open(p,"w").write("\n".join(h)+"\n")
