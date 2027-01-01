"""D5-s1 part 2, criteria C3 and C4: an executed screen over every comment unit, and the count of the units judged to fail.

Metric: c3_screen = units of which at most a third of the content words are absent from the statement they sit on (identifiers split,
words stemmed); c4_screen = units of which more than half of the sentences carry a history marker. c3_fail and c4_fail = screened units
that concise_judged.json names as failing after a reading beside the code.
Run (baseline export root): PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/concise.py [--list] [--perturb FILE]
Hooks: tools/audit/text_ledger.py:seat_files and enumerate_units; the statement comes from the file the unit sits in.
Perturbation: --perturb FILE drops the judged units of FILE in memory, as deleting them would; c3_fail_in_<FILE> goes to 0. Null control: the other files' counts stay.
"""
import collections, functools, json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), 'tools/audit']
import text_ledger as T
from blank import blank
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; REPO = os.environ.get("REPO", ".")
PF = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
STOP = set("a an the of to in on for and or is are be it its this that as at by with from into if no not one each every all any per so".split())
HIST = re.compile(r"#\d{2,}|\b(round \d+|used to|previously|formerly|originally|was|were|had|until (?:it|then|#|PR)|no longer|since (?:the|#|PR|v)|added (?:in|by)|"
                  r"moved (?:here|from|out)|renamed|measured (?:at|on|in|by)|found (?:by|in|at)|before the|20\d\d-\d\d-\d\d|D\d+-\w+-?\d*|v\d+\.\d+)\b")
def words(s):
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', s)
    return [re.sub(r'(ing|ed|es|s|e)$', '', w) if len(w) > 3 else w for w in re.findall(r'[a-z]+|\d+(?:\.\d+)?', s.lower()) if w not in STOP]
@functools.lru_cache(None)
def lines(f):
    s = Path(f).read_text(encoding='utf-8'); return s.split('\n'), blank(f, s).split('\n')
def statement(f, ln, kind):
    raw, code = lines(f); i = ln - 1
    if kind == 'docstring':
        j = i - 1
        while j >= 0 and not re.match(r'\s*(async def|def|class)\b', code[j]) and i - j < 15: j -= 1
        return '\n'.join(code[max(j, 0):i + 1]).strip()
    if i < len(code) and code[i].strip(): return code[i].strip()
    while i < len(code) and not code[i].strip(): i += 1
    out, depth = [], 0
    while i < len(code) and len(out) < 6:
        out.append(code[i]); depth += sum(code[i].count(c) for c in '([{') - sum(code[i].count(c) for c in ')]}'); i += 1
        if depth <= 0: break
    return '\n'.join(out).strip()
U = T.enumerate_units('.', T.seat_files("D5-s1", REPO, REF), 'D5')
prior = {r['unit']: r for r in map(json.loads, (H / 'claims_m4.jsonl').read_text().splitlines())}
J = json.loads((H / 'concise_judged.json').read_text()) if (H / 'concise_judged.json').exists() else {}
C = collections.Counter(); out = []
for u, ln, k, t in U:
    f = u.split('#')[0]; st = statement(f, int(ln), k)
    if k == 'comment': st = st.split(t.strip()[:30])[0]  # a trailing sh or js comment is not part of its own statement
    w = set(words(t)); sw = set(words(st))
    sents = [s for s in re.split(r'(?<=[.!?])\s+', t) if re.search('[A-Za-z]{2}', s)]
    c3 = bool(w) and prior[u]['kind'] == 'claim' and len(w - sw) * 3 <= len(w)
    c4 = bool(sents) and 2 * sum(bool(HIST.search(s)) for s in sents) > len(sents)
    C['c3_screen'] += c3; C['c4_screen'] += c4
    p3, p4 = prior[u]['c3'], prior[u]['c4']; C['c3_first_reading'] += bool(p3); C['c4_first_reading'] += bool(p4)
    want = [n for n, s, p in (('c3', c3, p3), ('c4', c4, p4)) if s or p]
    if want: out.append(dict(unit=u, line=int(ln), ask=want, text=t, statement=st))
    for n in want:
        if J.get(u, {}).get(n) == 'fail' and PF != f: C[n + '_fail'] += 1; C[f'{n}_fail_in_{f}'] += 1
        if J and n not in J.get(u, {}): C['unjudged'] += 1
if '--list' in sys.argv:
    for o in out: print(json.dumps(o))
else:
    print(f"RESULT units={len(U)} units")
    for k in ('c3_screen','c4_screen','c3_first_reading','c4_first_reading','c3_fail','c4_fail','unjudged'): print(f"RESULT {k}={C[k]} units")
    for k in sorted(C):
        if '_in_' in k: print(f"RESULT {k}={C[k]} units")
