"""Reviewer's own: the two zone-group rows that read worse in ens.py, again on fresh draws (chosen before looking), with the exact true loss and gains as a
fourth arm. RUN from the head tree: python3 rep.py <base fabric_learning.py> <rows.jsonl> <out.jsonl> <first> <last>"""
import ens as E, rows as R, json, sys
from multiprocessing import get_context
if __name__ == "__main__":
    L = {(d['lay'], d['truth'], d['seed']): d['res'] for d in map(json.loads, open(sys.argv[2])) if d['kind'] == 'learn'}; J = []
    for d in range(int(sys.argv[4]), int(sys.argv[5])):
        for t in ("eve/loss1.25", "eve/mass0.7"):
            r = L['groups', t, d % 4+1]; (bs, bp), (hs, hp) = r['base'], r['head']
            J += [('groups', t, d, a, m) for a, m in (('base', (bs, bp)), ('null', (bs, [x+.001 for x in bp])), ('head', (hs, hp)), ('true', (R.TRUTH[t][1], R.TRUTH[t][0])))]
    with open(sys.argv[3], "a") as f, get_context('fork').Pool(4) as pool:
        for x in pool.imap(E.job, J): f.write(json.dumps(x)+"\n"); f.flush()
