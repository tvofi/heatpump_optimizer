head=788c7424a02bbddb2756e65531da23c2273922fa
target=788c7424a02bbddb2756e65531da23c2273922fa
main=870a610b01925eacfc0f9cba97b60791ba08c83c
merged-tree=5c9e2ea7b14bfd713dfa28d1c38ba87ce15e997d
run.sh rc=0 MODE: SCOPED -- 40 script(s) run, 2 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py (79 passed in the first replay; the 6 that failed there did so from my replay's own faults — launch ran without selftest-scope.txt, and regret-oracle's setup-python output was unset — and were re-run with those fixed: launch, regret-oracle, prepr, open-pr, pr-args, beatd, update-pr, unread all rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (printed only)
note: origin/main was already contained in HEAD (merge "Already up to date"); stress.py ran alone at the end of run.sh and the whole run.sh rc was 0.
VERDICT: PASS

TOKENS input_tokens=71 output_tokens=11409 cache_creation_input_tokens=72872 cache_read_input_tokens=2978540 turns=37
METER started=2026-12-17T03:00:47Z finished=2026-12-17T04:40:38Z wall_s=5991 logs_bytes=2909652 model=claude-sonnet-5-5
