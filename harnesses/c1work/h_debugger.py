# Counts consecutive pairs in debugger._attempts' order where the later attempt restores a cut
# the earlier made (contradicting "each cut deeper than the one before"). Arg: optional module copy.
import sys; sys.path.insert(0, sys.path[0])
from load import load
import os
d = load('debugger', sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None)
b = {'manifest': {}, 'payload_snapshots': [1, 2, 3], 'trace': [{'x': 1}, {'x': 2}]}
docs = [{'window': {'start': 'a', 'end': 'z'}}, {'window': {'start': 'm', 'end': 'z'}}]
if os.environ.get('NULL'):
    b = {'manifest': {}, 'payload_snapshots': [1, 2], 'trace': []}; docs = docs[:1]
att = list(d._attempts(b, docs))
def cuts(a):
    s = set(); dr = a['manifest']['dropped']
    for x in dr:
        s.add(x.split(':')[0])
    return s
print(sum(1 for p, q in zip(att, att[1:]) if not cuts(p) <= cuts(q)))
