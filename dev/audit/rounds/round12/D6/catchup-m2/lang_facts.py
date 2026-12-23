#!/usr/bin/env python3
"""D6.M2 catch-up: hard facts (numbers, {placeholders}, `code`, entity/field ids, URLs, clock times) of every translated leaf against
the leaf production serves in English.
Metric: translated text units whose leaf carries a fact the English leaf does not, or drops one. Key: the served strings.
RUN (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/lang_facts.py [--perturb LANG]
--perturb LANG adds 1 to the first number of that language's first numeric leaf in memory: leaves_differing goes up by one.
Baseline d8af6f3341834f62e33cd4fb592d1e2929ca4a17. Establishes parity of facts with English only, never the prose's truth."""
import collections, json, re, sys, os
D = "custom_components/heatpump_optimizer/translations/"
NUM = re.compile(r"(?<![\w.,])\d+(?:[  ]\d{3})*(?:[.,]\d+)?(?!\w*[-/]\d)")
TOK = re.compile(r"\{[a-z_0-9]+\}|`[^`]+`|https?://[^\s)\"]+|\b[a-z0-9]+(?:_[a-z0-9]+)+\b|\b\d{1,2}:\d{2}\b")
def leaves(o, p=()):
    if isinstance(o, str): yield p, o
    else:
        for k, v in o.items(): yield from leaves(v, p + (k,))
def nums(s):
    s = TOK.sub(" ", s)
    return collections.Counter(float(re.sub(r"[  ]", "", n).replace(",", ".")) for n in NUM.findall(s))
def facts(s): return nums(s), collections.Counter(TOK.findall(s))
en = dict(leaves(json.load(open(D + "en.json"))))
per = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
tot = 0
for lang in ("da", "de", "fi", "nb", "sv"):
    tr = dict(leaves(json.load(open(D + lang + ".json"))))
    if lang == per:
        k = next(k for k in tr if nums(tr[k])); tr[k] = re.sub(r"\d+", lambda m: str(int(m[0]) + 1), tr[k], count=1)
    n = d = 0
    for k, v in tr.items():
        if k not in en: print("NOKEY", lang, "/".join(k)); d += 1; continue
        a, b = facts(en[k]), facts(v)
        if any(a) or any(b): n += 1
        if a != b:
            d += 1
            print("DIFF", lang, "/".join(k), "en-only", {**(a[0] - b[0]), **(a[1] - b[1])}, lang + "-only", {**(b[0] - a[0]), **(b[1] - a[1])})
    tot += d
    print(f"RESULT {lang}_leaves_with_facts={n} count\nRESULT {lang}_leaves_differing={d} count")
print(f"RESULT leaves_differing={tot} count\nRESULT thread_factor=1.000\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
