import json,os,collections
H=os.path.expanduser('~/live/')
a=json.load(open(H+'a.json'))['rows']['N-postreview-merge-red']
print({k:v for k,v in a.items() if k not in('items',)})
print([(i['merge_sha'][:9],i['reddened_by_merge']) for i in a['items'] if i['reddened_by_merge']])
print(collections.Counter(c['conclusion'] for i in a['items'] for c in i['merge_checks']))
print('empty merge',sum(not i['merge_checks'] for i in a['items']),'empty parent',sum(not i['parent1_checks'] for i in a['items']),'reddened with empty parent',sum(bool(i['reddened_by_merge']) and not i['parent1_checks'] for i in a['items']))
b=json.load(open(H+'b.json'))['rows']
r=b['N-approval-rebuy']; print({k:v for k,v in r.items() if k!='items'})
print(collections.Counter(v['patch_id_status'] for i in r['items'] for v in i['verdicts']), collections.Counter(i['merged_patch_id_status'] for i in r['items']))
for i in r['items']: print(i['pr'],i['unchanged_rebuy_verdicts'],[(v['source'],v['kind'],v['head_sha'][:8],(v['patch_id'] or v['patch_id_status'])[:8],v['matches_merged_patch_id']) for v in i['verdicts']])
g=b['N-gate-yield']; print({k:v for k,v in g.items() if k not in('items','prs','verdicts','out_of_grammar_verdicts')}); print([repr(x['first_line'])[:110] for x in g['out_of_grammar_verdicts']][:10])
c=json.load(open(H+'c.json'))['rows']['N-p2b-assembly-reader']; print({k:v for k,v in c.items() if k!='items'}, collections.Counter((x['workflow_file'],(x['name'] or '')[:20]) for x in c['items']))
d=json.load(open(H+'d.json'))['rows']['N-dispatch-overreach']; print({k:v for k,v in d.items() if k!='items'}, collections.Counter((x['name'] or '')[:25] for x in d['items']))
