# beatd.py.md: "--self-test drives cases (a)1-K"; the self-test's CASES table holds the truth.
import re
s=open('tools/audit/seat/beatd.py').read()
table=s[s.index('CASES = {'):s.index('}',s.index('CASES = {'))]
top=max(int(c) for c in re.findall(r'"(\d+)[a-z]*": case',table))
d=open('tools/audit/seat/instruments/beatd.py.md').read()
k=int(re.search(r'cases \(a\)1-(\d+)',d).group(1))
workers=int(re.search(r'^MUTANT_WORKERS = (\d+)',s,re.M).group(1))
print(f"CASES_TOP={top} DOC_TOP={k} MISMATCH={int(top!=k)} | null: four at a time vs MUTANT_WORKERS={workers} MISMATCH_NULL={int(('four at a time' in d) != (workers==4))}")
