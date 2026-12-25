import ast,sys,pathlib,collections
root=pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0,str(root/'tools/audit/classes'))
import n_silent_zero as z
F='tools/audit/round4/D11/d11lib.py dev/audit/rounds/round4/D11/dora_keys.py tools/audit/round4/D11/governance_cost.py tools/audit/seat/flow_metrics.py tools/policy/agreement_py.py tools/audit/seat/topic_grammar.py tools/audit/seat/ledger.py tools/audit/seat/cloud_dispatch.py dev/audit/harnesses/r12_d14_gh_inputs.py dev/audit/harnesses/r10_rca_flush_dispatch.py'.split()
t=[(root/f,ast.parse((root/f).read_text())) for f in F]
s=z.scan(t,z.nonnull_returners(t)); print(sys.argv[1],len(F),'files seams',len(s),dict(collections.Counter(x['family'] for x in s)))
for x in s: print('  ',x['family'],x['file'],x['line'],x['symbol'],x['text'])
