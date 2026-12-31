"""Live rosters: containment between carries, how moved carries are held, and the rule's reading of every group."""
import sys, json, collections, copy, os
sys.path.insert(0, 'tools/audit/seat')
import roster_lib as R
from statistics import median
for f in sys.argv[1:]:
    raw = json.load(open(f)); G = {g['group']: g for g in raw['groups']}
    C = [(g, i, c, R.carry_text(c), R.carry_mark(c)) for g in G for i, c in enumerate(G[g].get('carry') or []) if isinstance(c, str)]
    L = sorted(len(t) for *_, t, _ in C)
    print('==', os.path.basename(f), 'groups', len(G), 'carries', len(C), 'text length min/5th/median', L[0], L[len(L)//20], median(L), 'under 60 chars:', sum(l < 60 for l in L))
    pairs = [(a, b) for a in C for b in C if a[:2] != b[:2] and a[3] in b[3]]
    same = [(a, b) for a, b in pairs if a[0] == b[0]]
    print('containing pairs', len(pairs), 'of which equal', sum(a[3] == b[3] for a, b in pairs), 'strictly longer', sum(a[3] != b[3] for a, b in pairs), 'inside one group', len(same))
    for a, b in [p for p in pairs if p[0][3] != p[1][3]][:14]:
        k = b[3].find(a[3]); print('  LONGER', a[0], a[1], a[4] and a[4][0], '<', b[0], b[1], b[4] and b[4][0], '| before:', repr(b[3][:k][-60:]), '| text:', repr(a[3][:50]), '| after:', repr(b[3][k+len(a[3]):][:60]))
    how = collections.Counter()
    for g, i, c, t, m in C:
        if m and m[0] == 'moved':
            ds = [d for d in G.get(m[1], {}).get('carry') or []]
            how['exact' if any(R.carry_text(d) == t for d in ds) else 'suffix' if any(R.carry_text(d).endswith(t) for d in ds) else 'substring' if any(t in d for d in ds) else 'none'] += 1
    print('moved carries held at their first destination:', dict(how))
    st = collections.Counter(); 
    for g, i, c, t, m in C:
        s = (G[g].get('resume') or {}).get('stage')
        if m is None and not R.carry_receivable(G[g]): st[s] += 1
    print('unmarked carries at a group that cannot receive one, by its stage:', dict(st))
    read = R.load_roster_file(f); done = [g['group'] for g in read['groups'] if g['resume'].get('stage') in R.DONE_STAGES]
    print('reads done as shipped:', len(done), 'of them with an unmarked carry:', sum(any(R.carry_mark(c) is None for c in G[g].get('carry') or []) for g in done))
