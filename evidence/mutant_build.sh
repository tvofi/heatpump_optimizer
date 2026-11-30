#!/bin/bash
# usage: mk.sh NAME FILE PYEXPR(old) PYEXPR(new)
set -e
D=$HOME/mut/$1; rm -rf $D; mkdir -p $D
git -C $HOME/wt archive 44b9da037abf967cfac030cfb97f608457b50c10 | tar -x -C $D
python3 - "$D/$2" "$3" "$4" <<'PY'
import sys
p,o,n=sys.argv[1:]
s=open(p).read()
assert s.count(o)==1,(p,s.count(o))
open(p,'w').write(s.replace(o,n))
PY
echo built $1
