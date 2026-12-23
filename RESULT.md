batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=e
selftest-scope select: MODE FULL (134 gated steps selected); part e ran the 67 odd-numbered steps plus scope and launch
scope rc=0 seconds=0
launch rc=0 seconds=0
policy-lint-mutants rc=0 seconds=227
lane-skip-decision rc=0 seconds=0
plan-public rc=0 seconds=2
bottleneck-alert rc=0 seconds=0
toolchain rc=0 seconds=2
round-metrics rc=0 seconds=64
session-yield rc=0 seconds=4
finder-overlap rc=0 seconds=2
corpus-mirror rc=0 seconds=143
owner-only-channel rc=0 seconds=107
field-coverage rc=0 seconds=19
comment-poster rc=0 seconds=0
push-script-decisions rc=0 seconds=2
superseded-run-canceller rc=0 seconds=1
dependabot-merge-decision rc=0 seconds=1
app-verdict-poster rc=0 seconds=5
budget-raise-gate rc=0 seconds=5
codeql-leg-scope rc=0 seconds=0
p3-move-ledger-and rc=0 seconds=1
bare-array-expansion rc=0 seconds=1
sweep-template rc=0 seconds=1
selftest-wiring rc=0 seconds=0
critical-path-and-flow rc=0 seconds=1
regret-oracle rc=0 seconds=45
ci-watcher rc=0 seconds=3
cloud-relay rc=0 seconds=266
post-merge-record-line rc=0 seconds=0
roster-queue-runner rc=0 seconds=4
topic-grammar rc=0 seconds=0
delivery-row-writer rc=0 seconds=1
features-block rc=0 seconds=0
handoff-push rc=0 seconds=3
pr-merger rc=0 seconds=27
plan-table rc=0 seconds=0
plan-page rc=0 seconds=2
ci-priority rc=0 seconds=0
seat-gen rc=0 seconds=7
ref-pruner rc=0 seconds=3
programme-pulse rc=0 seconds=2
gh-read-run rc=0 seconds=0
review-packet rc=0 seconds=5
roster-editor rc=0 seconds=30
stamp-round-close-mutation rc=0 seconds=0
mandate-guard-mutation-harness rc=0 seconds=0
roster-sync-reconciler rc=0 seconds=3
seat-venv-recipe rc=0 seconds=1
cloud-setup-profile rc=0 seconds=0
outside-contract rc=0 seconds=7
heartbeat-andon rc=0 seconds=2
selftest-absorb rc=0 seconds=4
offline-spy rc=0 seconds=1
throwaway-git-helper rc=0 seconds=1
head-readiness rc=0 seconds=0
train-launcher rc=0 seconds=36
figure-census rc=0 seconds=0
github-rest-client rc=0 seconds=0
ci-shards rc=0 seconds=1
gate-sweep rc=0 seconds=0
ruleset-cut-over-instrument rc=0 seconds=0
gantt-and-verdict-audit rc=0 seconds=30
ci-probe-instrument rc=0 seconds=2
ci-predictor rc=0 seconds=115
alert-lister-mutants rc=0 seconds=1
open-pr rc=0 seconds=0
beatd rc=0 seconds=0
selftest-scope rc=0 seconds=15
app-approval rc=0 seconds=44
VERDICT: PASS

Steps run, in governance order (number of 134 selected):
1 policy-lint-mutants
3 lane-skip-decision
5 plan-public
7 bottleneck-alert
9 toolchain
11 round-metrics
13 session-yield
15 finder-overlap
17 corpus-mirror
19 owner-only-channel
21 field-coverage
23 comment-poster
25 push-script-decisions
27 app-approval
29 superseded-run-canceller
31 dependabot-merge-decision
33 app-verdict-poster
35 budget-raise-gate
37 codeql-leg-scope
39 p3-move-ledger-and
41 bare-array-expansion
43 sweep-template
45 selftest-wiring
47 critical-path-and-flow
49 regret-oracle
51 ci-watcher
53 cloud-relay
55 post-merge-record-line
57 roster-queue-runner
59 topic-grammar
61 delivery-row-writer
63 features-block
65 handoff-push
67 pr-merger
69 plan-table
71 plan-page
73 ci-priority
75 seat-gen
77 ref-pruner
79 programme-pulse
81 gh-read-run
83 review-packet
85 roster-editor
87 stamp-round-close-mutation
89 mandate-guard-mutation-harness
91 roster-sync-reconciler
93 seat-venv-recipe
95 cloud-setup-profile
97 outside-contract
99 heartbeat-andon
101 selftest-absorb
103 offline-spy
105 throwaway-git-helper
107 head-readiness
109 train-launcher
111 figure-census
113 github-rest-client
115 ci-shards
117 gate-sweep
119 ruleset-cut-over-instrument
121 gantt-and-verdict-audit
123 ci-probe-instrument
125 ci-predictor
127 alert-lister-mutants
129 open-pr
131 beatd
133 selftest-scope
Steps not run by part e (even-numbered, part i): 67
Overrides and notes: PREPR_SKIP_CODE=1 and PREPR_SKIP_CLOSURES=1 were exported for the whole replay under the owner ruling of 2026-12-23 (prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh run scoped), which overrides the brief's unset for those scripts. The launch step's detached prepr, pr-args and update-pr self-tests (part i's waiters) were started and not waited on by this part; the ungated unread step was not run here (part i's concern). The strace and drift steps are not run: SELFTEST_TRACE is off outside a push.
TOKENS input_tokens=94 output_tokens=25962 cache_creation_input_tokens=108229 cache_read_input_tokens=3884464 turns=47
METER started=2026-12-23T16:58:48Z finished=2026-12-23T17:26:13Z wall_s=1645 logs_bytes=423129 model=claude-haiku-5-5
