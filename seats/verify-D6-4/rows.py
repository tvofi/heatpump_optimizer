"""Rows of each seat's LEDGER.tsv with the sentence they stand for. Run from the tree: python3 rows.py false|sample"""
import sys,random,json,re
sys.path.insert(0,'tools/audit')
import text_ledger as tl
R='dev/audit/rounds/round13/D6'; C={}
def text(u):
    f=u.split('#')[0]
    if f not in C: C[f]={r[0]:r for r in tl.enumerate_units('.',[f],'D6')}
    r=C[f].get(u)
    return ' '.join(str(r[3]).split()) if r else '??'
def rows(s): return [l.rstrip('\n').split('\t') for l in open(f'{R}/{s}/LEDGER.tsv',encoding='utf-8')][1:]
if __name__=='__main__':
    for s in ('s8','s9','s10'):
        rs=rows(s)
        if sys.argv[1]=='false': rs=[r for r in rs if r[5]=='false']
        else: rs=random.Random(13).sample([r for r in rs if r[5]=='true'],30)
        for i,r in enumerate(rs,1):
            print(f"\n{s} [{i}] {r[0].replace('custom_components/heatpump_optimizer/','')} L{r[1]}\n  TEXT {text(r[0])}\n  RES {r[4][:260]}"+(f"\n  TRUTH {r[6][:300]}" if r[6] else ''))
