"""Every „quoted“ UI name in the chunk's de units, looked up among de.json leaf strings (names, titles, labels, option labels)."""
import json, re, sys
P = 'custom_components/heatpump_optimizer/translations/'
de = json.load(open(P + 'de.json'))
D = '/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/tmp_c_de_01/'
m = json.load(open(D + 'map.json'))
labels = set()
def walk(v, path=()):
    if isinstance(v, dict):
        for k, x in v.items(): walk(x, path + (k,))
    elif isinstance(v, str):
        if len(v) < 90: labels.add(v.strip())
walk(de)
QUOTE = re.compile(r'„([^“]+)“')
want = sys.argv[1:] and [int(x) for x in sys.argv[1:]]
miss = 0; tot = 0
for i, o in enumerate(m):
    if want and i not in want: continue
    for q in QUOTE.findall(o['text']):
        if re.search(r'\d{1,2}:\d{2}|^[A-Z][a-z]{2}-|weekdays|weekend|hp$|E5', q): continue
        tot += 1
        ok = q in labels
        if not ok: miss += 1
        print(i, 'OK ' if ok else 'MISS', q)
print(f'RESULT quoted={tot} unmatched={miss}')
