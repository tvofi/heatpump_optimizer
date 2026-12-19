"""Per-unit token parity of de.json against the en.json leaf at the same key path.
Tokens: numbers (de decimal comma normalised), {placeholders}, snake_case identifiers, units."""
import json, re, sys, collections
SP = '/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/tmp_c_de_01/'
m = json.load(open(sys.argv[1] if len(sys.argv) > 1 else SP + 'map.json'))
NUM = re.compile(r'(?<![\w.,])[-−–]?\d+(?:[.,]\d+)*(?![\w])')
def nums(s, de=False):
    out = []
    for x in NUM.findall(s or ''):
        x = x.replace('−', '-').replace('–', '-')
        if de:
            # German: 1.000 thousands, 0,5 decimal
            if re.fullmatch(r'-?\d{1,3}(\.\d{3})+', x): x = x.replace('.', '')
            x = x.replace(',', '.')
        else:
            if re.fullmatch(r'-?\d{1,3}(,\d{3})+', x): x = x.replace(',', '')
        x = x.lstrip('-') if False else x
        try: out.append(str(float(x.lstrip('-'))))
        except ValueError: out.append(x)
    return out
PH = re.compile(r'\{[a-z_0-9]+\}')
ID = re.compile(r'\b[a-z]+(?:_[a-z0-9]+)+\b')
UNIT = re.compile(r'(°C|°F|\bK\b|kWh|\bkW\b|\bW\b|%|\bmin\b|\bh\b|\bs\b|l/min|L/min|\bl\b|\bL\b|bar|Hz)')
res = []
for o in m:
    de_s, en_l, de_l = o['text'], o['en_leaf'] or '', o['de_leaf']
    en_n = collections.Counter(nums(en_l)); de_n = collections.Counter(nums(de_s, True))
    extra = [k for k in de_n if k not in en_n]
    ph_extra = [p for p in PH.findall(de_s) if p not in en_l]
    id_extra = [p for p in ID.findall(de_s) if p not in en_l]
    # leaf level: en numbers missing from the de leaf (stale translation)
    dl = collections.Counter(nums(de_l, True)); el = collections.Counter(nums(en_l))
    leaf_missing = sorted((el - dl).keys()); leaf_extra = sorted((dl - el).keys())
    res.append(dict(uid=o['uid'], path=o['path'], nums=list(de_n), extra=extra, ph_extra=ph_extra, id_extra=id_extra,
                    leaf_missing=leaf_missing, leaf_extra=leaf_extra, units=sorted(set(UNIT.findall(de_s)))))
json.dump(res, open(SP + 'parity.json', 'w'), ensure_ascii=False)
bad = [r for r in res if r['extra'] or r['ph_extra'] or r['id_extra']]
leafbad = {r['path']: (r['leaf_missing'], r['leaf_extra']) for r in res if r['leaf_missing'] or r['leaf_extra']}
print('RESULT units=%d unit_mismatch=%d leaf_mismatch=%d' % (len(res), len(bad), len(leafbad)))
for r in bad: print('U', r['uid'][-12:], r['path'], r['extra'], r['ph_extra'], r['id_extra'])
for p, v in leafbad.items(): print('L', p, v)
