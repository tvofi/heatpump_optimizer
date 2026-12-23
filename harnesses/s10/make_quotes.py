"""Run from the BASELINE tree root: writes quotes.json (67 verbatim fi sentences, their keys and the en sentence)."""
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, "tools/audit"); import text_ledger as T
C="custom_components/heatpump_optimizer/translations/"
def leaves(o,p=()):
    if isinstance(o,dict):
        for k,v in o.items(): yield from leaves(v,p+(k,))
    else: yield p,o
fi=json.load(open(C+"fi.json")); en=dict(leaves(json.load(open(C+"en.json"))))
found={}
for p,v in leaves(fi):
    fs,es=T.sentences(v),T.sentences(en.get(p,""))
    for i,s in enumerate(fs):
        h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
        r=found.setdefault(h,{"fi":s,"en":es[i] if len(es)==len(fs) else en.get(p,""),"keys":[]}); r["keys"].append(".".join(p))
ids="""20fa8b79da aa3fc07a14 5ee9f4c534 331f6fa977 7eb641bbe2 569e434431 9ae054e77c 06d22ae0cb 5351f6891b 83e251d25b e8926e37b0 8650cafb96 623b045e36 fa768ecadf 4f7ee36b0d 093fba28ca 8d1b7c921c 844d124f82 b1062cb926 d8a74ee3e5 27e012edf8 5ca9d1d95d d7dfb509d8 c7955459be 6f143d1737 4cc8150dfb 0f5bae794c a0e69476a9 c26bbacfa8 fd8bbaa0d2 a79f04c139 1bd1f03401 0c4f2c1ed3 4445441722 832a1aab17 1d759ba365 7764e7b384 12f2e7096a b8e7acc0e7 ee17fdb1ad f54fe98e80 363a29a850 bde2106c9d 1ef3b58967 611635ea91 d58f6daf40 f7cf551342 0265fc37be 0e9a621812 91500646da 525017e6ea bbd26174e1 09624f73d9 0857ffb0db 95b2ef1755 40fecc347d b41acce847 9bd46ea329 04e3db554e 71cc0b6bd0 9381257442 e912d9a70b d693561dde a3143a0091 0dc0c8a2bb d5568e01df f572336731""".split()
assert len(ids)==67 and all(i in found for i in ids)
Path(__file__).with_name("quotes.json").write_text(json.dumps([{"id":i,**found[i]} for i in ids],ensure_ascii=False,indent=0))
