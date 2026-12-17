head=1bd00f75dd43287c5f3a490e1435907bc929b30a
target=1bd00f75dd43287c5f3a490e1435907bc929b30a
main=691da7bf33366739c4fbd99fe5b2537020acc741
merged-tree=0ab61aeb2b1a421ae5cb91c8d918a3ed8fce03c9 (unmerged: conflicted tree, not a clean merge)
run.sh rc=n/a MODE: not run (merge conflict)
selftests rc=n/a not run
structure rc=n/a
policy_lint rc=n/a brief_lint rc=n/a
closure-no-copies rc=n/a
VERDICT: CONFLICT

git merge --no-edit origin/main left content conflicts the merge drivers could not resolve:
dev/audit/harnesses/r11_outside_hybrid_source.py
(both sides add to dev/audit/harnesses/r11_outside_hybrid_source.py after the "single/two-zone" loop; HEAD's part-4 block vs main's block.)
TOKENS input_tokens=10 output_tokens=2338 cache_creation_input_tokens=31526 cache_read_input_tokens=294395 turns=5
METER started=2026-12-17T01:36:48Z finished=2026-12-17T01:38:46Z wall_s=118 logs_bytes=0 model=claude-sonnet-5-5
