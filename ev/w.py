exec(open('fin2.py').read())
def tt(x): return d.datetime.fromtimestamp(x,d.UTC).strftime('%Y-%m-%dT%H:%MZ') if x else ''
lk={r['name']:kind(r) for r in lost}
def state(r):
    c=cat(r)
    if r["claim"] and running(r) and c.startswith('claimed'): return 'running'
    if r['name'] in lk:
        k=lk[r['name']]
        if k=='published': return 'finished (STOP says result published)'
        if k=='superseded': return c+', stopped as superseded'
        if not r['hascomms']: return c+', brief had no comms'
    return c
with open('out/table.tsv','w') as f:
    f.write('job\tqueues\tqueued\tclaimed\tfirst_sign\tlast_sign\tresult\tleft_queue\tstate\n')
    for r in sorted(rows,key=lambda r:r['queued']):
        f.write('\t'.join([r['name'],r['q'],tt(r['queued']),tt(r['claim']),tt(r['first']),tt(r['last']),tt(r['result']),tt(r['removed']),state(r)])+'\n')
print(collections.Counter(state(r) for r in rows))
