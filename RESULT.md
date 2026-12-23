batch=65a506b610c94c457aa9d5f4c0d0470b61650942
tree=52181deacf19fbc516201a6421cf000433961e6c
base=ed93672c04138000de371b57df5c5c09f228bab3
part=e
selftest replay: selftest_scope select --base BASE --head BATCH gave MODE: FULL (new tools/ file, operation_runner.py); 134 gated steps selected; part e = odd-numbered gated steps (67), scope and launch run first by both parts
scope rc=0 seconds=0
launch rc=0 seconds=0
step 001-policy-lint-mutants rc=0 seconds=230
step 003-lane-skip-decision rc=0 seconds=0
step 005-plan-public rc=0 seconds=1
step 007-bottleneck-alert rc=0 seconds=0
step 009-toolchain rc=0 seconds=1
step 011-round-metrics rc=0 seconds=67
step 013-session-yield rc=0 seconds=3
step 015-finder-overlap rc=0 seconds=2
step 017-corpus-mirror rc=0 seconds=162
step 019-owner-only-channel rc=0 seconds=93
step 021-field-coverage rc=0 seconds=16
step 023-comment-poster rc=0 seconds=0
step 025-push-script-decisions rc=0 seconds=2
step 027-app-approval rc=0 seconds=49
step 029-superseded-run-canceller rc=0 seconds=1
step 031-dependabot-merge-decision rc=0 seconds=0
step 033-app-verdict-poster rc=0 seconds=5
step 035-budget-raise-gate rc=0 seconds=5
step 037-codeql-leg-scope rc=0 seconds=0
step 039-p3-move-ledger-and rc=0 seconds=0
step 041-bare-array-expansion rc=0 seconds=1
step 043-sweep-template rc=0 seconds=0
step 045-selftest-wiring rc=0 seconds=0
step 047-critical-path-and-flow rc=0 seconds=1
step 049-regret-oracle rc=0 seconds=42
step 051-ci-watcher rc=0 seconds=2
step 053-cloud-relay rc=0 seconds=259
step 055-post-merge-record-line rc=0 seconds=0
step 057-roster-queue-runner rc=0 seconds=3
step 059-topic-grammar rc=0 seconds=0
step 061-delivery-row-writer rc=0 seconds=0
step 063-features-block rc=0 seconds=0
step 065-handoff-push rc=0 seconds=2
step 067-pr-merger rc=0 seconds=27
step 069-plan-table rc=0 seconds=0
step 071-plan-page rc=0 seconds=1
step 073-ci-priority rc=0 seconds=0
step 075-seat-gen rc=0 seconds=7
step 077-ref-pruner rc=0 seconds=2
step 079-programme-pulse rc=0 seconds=2
step 081-gh-read-run rc=0 seconds=0
step 083-review-packet rc=0 seconds=5
step 085-roster-editor rc=0 seconds=32
step 087-stamp-round-close-mutation rc=0 seconds=0
step 089-mandate-guard-mutation-harness rc=0 seconds=0
step 091-roster-sync-reconciler rc=0 seconds=2
step 093-seat-venv-recipe rc=0 seconds=1
step 095-cloud-setup-profile rc=0 seconds=0
step 097-outside-contract rc=0 seconds=8
step 099-heartbeat-andon rc=0 seconds=2
step 101-selftest-absorb rc=0 seconds=5
step 103-offline-spy rc=0 seconds=0
step 105-throwaway-git-helper rc=0 seconds=0
step 107-head-readiness rc=0 seconds=0
step 109-train-launcher rc=0 seconds=36
step 111-figure-census rc=0 seconds=0
step 113-github-rest-client rc=0 seconds=0
step 115-ci-shards rc=0 seconds=0
step 117-gate-sweep rc=0 seconds=0
step 119-ruleset-cut-over-instrument rc=0 seconds=0
step 121-gantt-and-verdict-audit rc=0 seconds=34
step 123-ci-probe-instrument rc=0 seconds=3
step 125-ci-predictor rc=0 seconds=157
step 127-alert-lister-mutants rc=0 seconds=0
step 129-open-pr rc=0 seconds=0
step 131-beatd rc=0 seconds=0
step 133-selftest-scope rc=0 seconds=16
NOT RUN by part e: even-numbered steps (part i), unread bg check, prepr/pr-args/update-pr waiters (part i), uses: steps (checkout, setup-node, setup-python); strace/drift steps (SELFTEST_TRACE unset).
NOTE: the driver was killed by a worker restart after 66 steps; app-approval was re-run alone, and scope and launch ran twice as a result.
VERDICT: PASS

TOKENS input_tokens=84 output_tokens=29068 cache_creation_input_tokens=107394 cache_read_input_tokens=3655687 turns=42
METER started=2026-12-23T18:17:07Z finished=2026-12-23T18:44:31Z wall_s=1644 logs_bytes=423129 model=claude-haiku-5-5
