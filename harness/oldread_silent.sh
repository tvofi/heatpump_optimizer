#!/bin/bash
# small copy of the same question: this tree's files and programs, two commits, one raised cap
set -u
T=$(mktemp -d $HOME/ps-XXXX); H=$T/src; mkdir $H; git -C $HOME/wt/p1 archive HEAD tests tools dev/governance .gitattributes .github custom_components | tar -x -C $H
cd $H; git init -q -b main; git config user.name t; git config user.email t@t; git config uploadpack.allowFilter true; git config uploadpack.allowAnySHA1InWant true
git add -A -f; git commit -qm base; BASE=$(git rev-parse HEAD); git checkout -q -b pr
python3 - <<'P'
import json,re
p='tests/structure_budgets.json'; s=open(p).read(); d=json.loads(s); k=next(k for k,v in d.items() if isinstance(v,int)); print('raised',k,d[k],d[k]+50)
open(p,'w').write(re.sub(r'("%s":\s*)%d'%(re.escape(k),d[k]),r'\g<1>%d'%(d[k]+50),s,count=1))
P
git commit -qam raise; P=$(git rev-parse HEAD)
printf '## Summary\nno raise named\n' > $T/body.md
for mode in full online offline; do
  f=; [ $mode = full ] || f=--filter=blob:none
  git clone -q $f --no-checkout file://$H $T/$mode 2>/dev/null; cd $T/$mode; git checkout -q --detach $P; git checkout -q $BASE -- tools/policy tools/pr
  [ $mode = offline ] && git remote set-url origin file://$T/gone
  python3 -I tools/policy/budget_raise_gate.py --check-body $T/body.md --base $BASE --head $P > $T/out 2>&1; rc=$?
  echo "== $mode: check-body rc=$rc $(head -c 260 $T/out | tr '\n' ' ')"
  k=$(bash -e -c "D=\$(git diff $BASE...$P 2>/dev/null | git hash-object --stdin); echo \$D"); echo "   laneskip step rc=$? diff key=$k"
done
