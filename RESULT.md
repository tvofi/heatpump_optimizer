head=d9d013efae743b121a2013504e08c3746eebb8e3
target=d9d013efae743b121a2013504e08c3746eebb8e3
main=9e8d9ab5f87b0ee0675a2e0323313b6158453bba
tree=705dea7709083de2a4a3033b9a8d1850d0017621
merged-local=1114c7930c310b5cea98fb755df1ba703b40c257 (origin/main merged into the detached PR head; merge clean)
CMD class_ratchet: rc=0
CMD closures-derive: rc=124
FAIL closures-derive rc=124:   [01:27:54] record tests/features.py    [01:27:54] record tests/entities.py    [01:27:54] record tests/stress.py    [01:27:54] record tests/features_plan.py  
CMD closures-check: rc=1
FAIL closures-check rc=1: closure: no fresh recordings to check against 
NOT RUN: instrument-self-tests coverage gate structure policy brief closure-no-copies
VERDICT: FAIL
