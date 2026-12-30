"""usage: card_mutants.py <tree> attach|sign   Apply one mutant of the download path to a scratch worktree; then run tests/plan_view.py and tests/card.mjs there."""
import sys
F=sys.argv[1]+"/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"; s=open(F).read()
a,b={"attach":("if (attached) parent.appendChild(a);",""),"sign":('type: "auth/sign_path"','type: "auth/none"')}[sys.argv[2]]
assert s.count(a)==1; open(F,"w").write(s.replace(a,b))
