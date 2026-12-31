"""D5-s1 reader-path troubles (M1): places where one of three readers is stuck, sent wrong or told two things.

Metric: rows of TROUBLE whose document quote and whose contradicting line both still stand in the tree (S1).
Run (baseline export root): PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/reader_paths.py [--perturb DOC]
Expected: the RESULT values in REPORT.md, tolerance 0 (counts). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
Hooks: tools/audit/text_ledger.py:outline (the document universe).
Key: the sentence the reader reads. Perturbation: --perturb DOC drops the quoted sentences of DOC in memory, as a rewrite would; its count goes to 0, every other document's stays (null control).
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k,"1")
import sys,re,time,collections
from pathlib import Path
sys.path.insert(0,'tools/audit')
import text_ledger as T
PF=sys.argv[sys.argv.index("--perturb")+1] if "--perturb" in sys.argv else None
C,R,H,B,K='docs/configuration.md','README.md','docs/how-it-works.md','docs/dashboard-card.md','docs/CONTRIBUTING.md'
P='custom_components/heatpump_optimizer/'
# reader (A new user, B configuring a feature, C developer), document, quote, kind, file that shows it, its text, expected number of matches there (None: at least one)
TROUBLE=[
('B',C,r'see \*A mode select that shows its own write\*','dead-end',C,r'A mode select that shows its own write',1),
('B',R,r'Follows the \W*Outdoor Temperature\W* sensor below','dead-end',R,r'Outdoor Temperature \(Optimizer\) \|',None),
('B',R,r'compressor frequency set on\s+the\s+same options page','dead-end',C,r'compressor frequency',None),
('A',R,r'Nothing\s+is\s+sent\s+unless\s+you\s+pick\s+an\s+entity\s+and\s+submit','contradiction',P+'assistant_flow.py',r'description=\{\"suggested_value\": sole\}',None),
('C',R,r'can still owe a mutation proof, a claim file entry and a closure recording','contradiction',K,r'`tests/closures\.json`, `tests/golden/`.*?Refused',None),
('C',R,r'Using an LLM to prepare a contribution is a reasonable shortcut','missing-fact',K,r'any other account is refused|If you are not on the allowlist',None),
('B',C,r'when the pre-fill\s+offer is switched on','contradiction',P+'config_flow.py',r'if user_input is None and not self\._quick_path:\s+self\._quick_path = True\s+return await self\.async_step_device_prefill',None),
('B',C,r'a `sensor` in L/min, L/s, m³/h or kg/s','contradiction',P+'const.py',r'"L/h"|"l/h"|LITERS_PER_HOUR|l/h',None),
('B',C,r'the \*\*hot water set-point\*\* on the hot water page','dead-end',P+'strings.json',r'(?i)"hot water set-point"',0),
('B',C,r'and\s+the\s+other\s+six\s+act\s+on\s+the\s+runnin','contradiction',P+'coordinator.py',r'async_update_entry\(entry, data=settings\[0\], options=settings\[1\]\)',None),
('B',H,r'and the all-off\s+plan','contradiction',H,r'(?s)all-off.*?hot water|hot water.*?all-off',None),
('B',B,r'saving includes wood heat without counting','contradiction',B,r'states? no saving',None)]
t0,c0=time.process_time(),time.thread_time(); per=collections.Counter(); kinds=collections.Counter()
docs=[f for f in T.seat_files("D5-s1",os.environ.get("REPO","."),"9b111749abb52c7e075c7b6c1f5afe1ebb2d0894") if f.endswith('.md')]
uni=sum(k=='document' for f in docs for _,k,_ in T.outline(f,T.read('.',f)))
for rd,doc,q,kind,ev,pat,want in TROUBLE:
    s=Path(doc).read_text()
    if PF==doc: s=re.sub(q,'',s)
    n=len(re.findall(pat,Path(ev).read_text())); live=bool(re.search(q,s)) and (n==want if want is not None else n>0)
    per[doc]+=live; kinds[kind]+=live
    print(('trouble ' if live else 'gone    ')+rd,doc,s[:0]+kind,'|',q[:60],'|',ev,n)
print(f"RESULT documents={uni} documents"); print(f"RESULT reader_troubles={sum(per.values())} places")
for d,n in sorted(per.items()): print(f"RESULT troubles_in_{d}={n} places")
for d,n in sorted(kinds.items()): print(f"RESULT kind_{d}={n} places")
print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=%s"%[l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')][0])
