import sys,json,collections
sys.argv=['x'];sys.path.insert(0,'/root/work')
import build as B, decide
V=B.rows_out;E={e['id']:e for e in V};FI={f['id']:f for f in B.F}
W=[];w=W.append
w('# Audit round 13, judge, pass 1\n')
w('Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Every verdict is in REPORT.json. Counts decide here, not milliseconds: several runs shared four cores, so `load1` lay between 1 and 14 while I measured; `thread_factor` is quoted beside each number and the timing findings were weighed on call counts and ratios.\n')
c=collections.Counter(e['verdict'] for e in V);w('Totals: '+', '.join(f'{k} {c[k]}' for k in('verified','weakened','refuted','unreproduced','merged'))+f' of {len(V)}.\n')
w('## How it was measured\n')
w('- Trees: a private copy of the baseline without the macOS `._*.py` files its archive carries. Those files make every harness that globs `*.py` stop with a UnicodeDecodeError (met in D12-s1-74, D10-s2-71, D7-s3-72).')
w('- A double was joined only after the canonical finding\'s correction stood on disk in a tree of its own and the other finding\'s unchanged command moved there (`mt.py`, `specs*.json`).')
w('- Where the file reader of this seat refused inline reading, helpers located code and condensed the votes; no helper measured or judged.')
w('- For the refuted findings the finder\'s number was taken again and then the question whether production reaches that state: with the verifier\'s own script where its branch holds one (`jV`), else with my probes (`harness/probes.py`, `probes2.py`, `theme_browser.cjs`).\n')
w('## Doubles joined\n');w('| merged | into | its own harness, before -> after the one correction |\n|---|---|---|')
for i,(k,l,x,y) in sorted(decide.J.items()): w(f'| {i} | {k} | {x} -> {y} (`{l}`) |')
w('\nLooked at and kept apart, with the number that says so:\n')
for x in open('/root/work/apart.txt').read().strip().split('\n'): w('- '+x)
for d in 'D2 D16 D0 D8 D12 D17 D1 D9 D4 D10 D14 D7 D11 D13 D6 D5'.split():
    L=[e for e in V if e['id'].split('-')[0]==d];c=collections.Counter(e['verdict'] for e in L)
    w(f'\n## {d}\n');w(', '.join(f'{k} {v}' for k,v in c.most_common())+'.\n')
    H=[e for e in L if e['measured']=='hand' and e['verdict']!='merged']
    if H:
        w('Measured by hand:\n')
        for e in H:
            a=(B.L.get(e['id']) or {});b=a.get('base') or a.get('own') or next(iter(a.values()),{})
            w(f"- **{e['id']}** {e['verdict']}({e['severity']}), votes {e['votes']}: {e['value']}; load1 {b.get('load1','n/a')}, thread_factor {b.get('tf') or 'n/a'}. `{FI[e['id']]['evidence']['command'][:170]}` {e['note'] if d not in('D5','D6') or e['verdict']!='verified' else ''}")
for p in('sample.md','tail.md'):
    w('\n'+open('/root/work/'+p).read())
open(B.OUT+'/JUDGE.md','w').write('\n'.join(W)+'\n');print(len('\n'.join(W)))
