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
instrument self-tests extracted (single-line, gated steps run unconditionally): 30
CMD selftest-1: rc=1
FAIL selftest-1 rc=1:   ok   adopt-from-main refuses to run from a tree that is not the main it was handed   ok   adopt refuses when main holds no outside contract, moving nothing   ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989) bus self-test: 271 checks, 1 failed 
CMD selftest-2: rc=0
CMD selftest-3: rc=0
CMD selftest-4: rc=0
CMD selftest-5: rc=0
CMD selftest-6: rc=0
CMD selftest-7: rc=0
CMD selftest-8: rc=0
CMD selftest-9: rc=0
CMD selftest-10: rc=0
CMD selftest-11: rc=0
CMD selftest-12: rc=0
CMD selftest-13: rc=0
CMD selftest-14: rc=0
CMD selftest-15: rc=0
CMD selftest-16: rc=0
CMD selftest-17: rc=0
CMD selftest-18: rc=0
CMD selftest-19: rc=0
CMD selftest-20: rc=0
CMD selftest-21: rc=0
CMD selftest-22: rc=0
CMD selftest-23: rc=0
CMD selftest-24: rc=0
CMD selftest-25: rc=0
CMD selftest-26: rc=0
CMD selftest-27: rc=0
CMD selftest-28: rc=0
CMD selftest-29: rc=0
CMD selftest-30: rc=0
CMD coverage-tree: rc=1
FAIL coverage-tree rc=1: tools/coverage/coverage_tree.sh: line 96: W5P_WORK: set W5P_WORK to a private mktemp -d 
coverage-ratchet: not run (no coverage.json produced at the expected path)
CMD gate-fast: rc=124
FAIL gate-fast rc=124:   [01:53:54] start  python3 tests/case_select.py run tests/entities.py --sample   [01:56:57] ok     node tests/card.mjs (187s)   [02:17:00] ok     python3 tests/case_select.py run tests/entities.py --sample (1386s)   [02:17:00] start  python3 tests/doc_claims.py 
CMD gate-arch: rc=0
CMD structure: rc=0
CMD policy-lint: rc=0
CMD brief-lint: rc=0
CMD closure-no-copies: rc=0
tree after run: 0 tracked paths changed
NOT RUN: none
VERDICT: FAIL
