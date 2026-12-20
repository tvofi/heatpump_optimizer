head=4eb677790fc8344f762dafcf5beda890d59ad825
target=HEAD
main=not-run (step 1 stopped before merge)
merged-tree=not-run
run.sh rc=not-run (no MODE line; step 1 stopped)
selftests rc=not-run
structure rc=not-run
policy_lint rc=not-run brief_lint rc=not-run
closure-no-copies rc=not-run
VERDICT: HEAD-MOVED

Observed live head of pull/4359/head: d0f5c68532264b78ccf548da4dce2f4ed547c5bb
HEAD 4eb677790fc8344f762dafcf5beda890d59ad825 is an ancestor of it, but the one commit in HEAD..LIVE (first-parent) is
  github-actions[bot]|ci: pin killed mutants
which is not the merge-main bot commit (`github-actions[bot]|ci: merge main`). Per step 1 the seat did not test LIVE and stopped.
Setup check (cloud-setup.sh --check): OK.
TOKENS input_tokens=10 output_tokens=3634 cache_creation_input_tokens=30754 cache_read_input_tokens=296394 turns=5
METER started=2026-12-20T07:17:11Z finished=2026-12-20T07:19:03Z wall_s=112 logs_bytes=0 model=claude-haiku-5-5
