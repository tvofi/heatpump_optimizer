batch=85a2eff633efa79f7d189eba34dd99517b943d71
tree=a351f4e06de427a1b826e5f59e433c965c1023de
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=e
replay of governance.yml instrument-self-tests (pull_request path, SELFTESTS=all from selftest_scope select: MODE FULL) in the batch worktree; steps run in order scope, launch, rest in order, app-approval and verdict-bus last, unread last
scope rc=0 seconds=0 (select: MODE: FULL -- every step runs; 134 gated ids)
launch rc=0 seconds=0
policy-lint-mutants rc=0 seconds=270
fragment-check rc=0 seconds=1
lane-skip-decision rc=0 seconds=0
probe-bridge rc=0 seconds=0
plan-public rc=0 seconds=2
outside-intake rc=0 seconds=12
bottleneck-alert rc=0 seconds=0
scorecard rc=0 seconds=3
toolchain rc=0 seconds=2
replay_draws rc=0 seconds=0
round-metrics rc=0 seconds=47
token-ledger rc=0 seconds=2
session-yield rc=0 seconds=4
plant-recall rc=0 seconds=3
finder-overlap rc=0 seconds=3
owner-only-launcher rc=0 seconds=77
corpus-mirror rc=0 seconds=108
leak-detectors rc=0 seconds=2
owner-only-channel rc=0 seconds=107
loop-ledger rc=0 seconds=39
field-coverage rc=0 seconds=21
day-chart rc=0 seconds=0
comment-poster rc=0 seconds=0
record-predicate-sweep rc=0 seconds=0
push-script-decisions rc=0 seconds=2
app-push rc=0 seconds=56
merge-main-bot rc=0 seconds=0
superseded-run-canceller rc=0 seconds=2
figure-block rc=0 seconds=0
dependabot-merge-decision rc=0 seconds=0
dependency-graph-census rc=0 seconds=0
app-verdict-poster rc=0 seconds=5
budget-raise-gate rc=0 seconds=5
machinery-ratchet rc=0 seconds=10
codeql-leg-scope rc=0 seconds=0
merge-fast-path rc=0 seconds=0
p3-move-ledger-and rc=0 seconds=0
temp-or-machine-path rc=0 seconds=1
bare-array-expansion rc=0 seconds=1
push-names-the-host rc=0 seconds=20
sweep-template rc=0 seconds=1
orchestrator-tick rc=0 seconds=5
selftest-wiring rc=0 seconds=0
review-strength-enumerator rc=0 seconds=7
critical-path-and-flow rc=0 seconds=1
body-patch rc=0 seconds=37
regret-oracle rc=0 seconds=49
self-tests-outside-seat rc=1 seconds=284
ci-watcher rc=0 seconds=3
cloud-dispatcher rc=0 seconds=15
cloud-relay rc=0 seconds=246
obligations-ledger rc=0 seconds=4
post-merge-record-line rc=0 seconds=0
post-merge-bookkeeping rc=0 seconds=6
roster-queue-runner rc=0 seconds=3
owed-line-reader rc=0 seconds=0
topic-grammar rc=0 seconds=0
detached-launcher rc=0 seconds=1
delivery-row-writer rc=0 seconds=0
failure-log-reader rc=0 seconds=1
features-block rc=0 seconds=0
mutant-driver rc=0 seconds=38
handoff-push rc=0 seconds=3
handover-prompt rc=0 seconds=0
pr-merger rc=0 seconds=28
moved-path-reader rc=0 seconds=0
plan-table rc=0 seconds=0
gantt-drift rc=0 seconds=0
plan-page rc=0 seconds=2
dispatch-cap rc=0 seconds=0
ci-priority rc=0 seconds=0
open-driver rc=0 seconds=2
seat-gen rc=0 seconds=7
proof-watcher rc=0 seconds=0
ref-pruner rc=0 seconds=2
round-closeout rc=0 seconds=2
programme-pulse rc=0 seconds=2
record-row-generator rc=0 seconds=0
gh-read-run rc=0 seconds=1
resume-renderer rc=0 seconds=0
review-packet rc=0 seconds=5
review-carry rc=0 seconds=5
roster-editor rc=0 seconds=27
roster-ops-mutation-harness rc=0 seconds=7
stamp-round-close-mutation rc=0 seconds=0
ledger-mutation-harness rc=0 seconds=2
mandate-guard-mutation-harness rc=0 seconds=1
roster-library rc=0 seconds=4
roster-sync-reconciler rc=0 seconds=1
twin-run-reader rc=0 seconds=0
seat-venv-recipe rc=0 seconds=2
gh-call-log-shim rc=0 seconds=8
cloud-setup-profile rc=0 seconds=1
state-doc-writer rc=0 seconds=14
outside-contract rc=0 seconds=5
tick-loop rc=0 seconds=118
heartbeat-andon rc=0 seconds=2
beat-job-rows rc=0 seconds=72
selftest-absorb rc=0 seconds=5
hooks-setup rc=0 seconds=177
offline-spy rc=0 seconds=1
agy-local-ports rc=0 seconds=3
throwaway-git-helper rc=0 seconds=0
merge-train rc=0 seconds=90
head-readiness rc=0 seconds=0
carry-check-and-the rc=0 seconds=1
train-launcher rc=0 seconds=36
figure-check rc=0 seconds=0
figure-census rc=0 seconds=0
pin-rule rc=0 seconds=1
github-rest-client rc=0 seconds=0
ci-prelude rc=0 seconds=0
ci-shards rc=0 seconds=1
gate-predicate rc=0 seconds=0
gate-sweep rc=0 seconds=0
code-scanning-alert-lister rc=0 seconds=0
ruleset-cut-over-instrument rc=0 seconds=1
sweep-driver rc=0 seconds=0
gantt-and-verdict-audit rc=0 seconds=31
survivor-list rc=0 seconds=0
ci-probe-instrument rc=0 seconds=3
code-scanning-wait rc=0 seconds=0
ci-predictor rc=0 seconds=162
local-alert-lister rc=0 seconds=1
alert-lister-mutants rc=0 seconds=0
prepr rc=0 seconds=0
open-pr rc=0 seconds=0
pr-args rc=0 seconds=0
beatd rc=0 seconds=0
update-pr rc=0 seconds=0
selftest-scope rc=0 seconds=16
selftest-scope-mutants rc=0 seconds=42
app-approval rc=0 seconds=45
verdict-bus rc=1 seconds=168
unread rc=0 seconds=0

ungated/skipped by replay (not run): strace install, setup-python (PY from python3 on PATH), upload-artifact x2, drift and the read-set keep (SELFTEST_TRACE empty on pull_request)

RERUNS (same worktree, alone; and plain BASE 528a8c1 checkout):
self-tests-outside-seat: replay rc=1, batch rerun rc=1, base rerun rc=0
verdict-bus: replay rc=1, batch rerun rc=0, base rerun rc=0

VERDICT: FAIL -- two checks are red: (1) self-tests-outside-seat rc=1 on the batch, rc=0 on BASE: red only on the batch, and the batch-only cause is commit 996bbb31a8 (fix(actuation): R12-SEAM-actuation-release), which changes custom_components/heatpump_optimizer/pump_mode.py and disinfection.py and is reached only through #4854 (its head a1f7a189 merges it; #4859 head 8eddad6c does not contain that commit), so #4854 is the pull request to drop; not verified by testing #4859 alone. (2) verdict-bus rc=1 on the first run, rc=0 on the batch rerun and rc=0 on BASE: a lock null control (P354) failed once and passed twice; the rule for a rerun pass is not in the brief, so it is reported as FAIL, not PASS.

--- FAIL self-tests-outside-seat rc=1
FAIL lines: "SELF-TEST FAILED"; "every module with a log_held site in d16-writes is in HOLD_MODULES: got ['disinfection', 'pump_mode'], want []"
last 60 lines of log (79 lines):
ok D7 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4970loc, s2:6f/4970loc, s3:6f/4970loc]
ok D9 mode=cells seats=3 universe=130 [s1:130f/117961loc, s2:130f/117961loc, s3:130f/117961loc]
ok D10 mode=cells seats=3 universe=151 [s1:151f/117961loc, s2:151f/117961loc, s3:151f/117961loc]
ok D11 mode=cells seats=3 universe=1778 [s1:1778f/0loc, s2:1778f/0loc, s3:1778f/0loc]
ok D12 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
ok D17 mode=cells seats=3 universe=136 [s1:136f/94527loc, s2:136f/94527loc, s3:136f/94527loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
ok D0 mode=cells seats=3 universe=3 [s1:3f/22786loc, s2:3f/22786loc, s3:3f/22786loc]
ok D1 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
FAIL D2 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/arbiter_record.py', 'M3', None)
ok D3 mode=cells seats=3 universe=217 [s1:12f/32134loc, s2:18f/18889loc, s3:187f/66938loc]
ok D4 mode=cells seats=3 universe=18 [s1:18f/27830loc, s2:18f/27830loc, s3:18f/27830loc]
ok D5 mode=cells seats=10 universe=1128 [s1:17f/0loc/0u, s2:621f/0loc/0u, s3:64f/46981loc/0u, s4:66f/70980loc/0u, s5:92f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:34f/0loc/0u, s9:69f/0loc/0u, s10:66f/0loc/0u]
ok D6 mode=files seats=11 universe=430 [s1:13f/0loc/0u, s2:70f/0loc/0u, s3:1f/0loc/0u, s4:1f/23434loc/0u, s5:166f/0loc/0u, s6:96f/67387loc/0u, s7:43f/0loc/0u, s8:2f/0loc/0u, s9:2f/0loc/0u, s10:1f/0loc/0u, s11:35f/27140loc/0u]
ok D7 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4970loc, s2:6f/4970loc, s3:6f/4970loc]
ok D9 mode=cells seats=3 universe=130 [s1:130f/117961loc, s2:130f/117961loc, s3:130f/117961loc]
ok D10 mode=cells seats=3 universe=151 [s1:151f/117961loc, s2:151f/117961loc, s3:151f/117961loc]
ok D11 mode=cells seats=3 universe=1778 [s1:1778f/0loc, s2:1778f/0loc, s3:1778f/0loc]
ok D12 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=129 [s1:129f/94527loc, s2:129f/94527loc, s3:129f/94527loc]
ok D17 mode=cells seats=3 universe=136 [s1:136f/94527loc, s2:136f/94527loc, s3:136f/94527loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
   D16 and D17 arms: 5/5 held
   coverage arm drop D10's universe: refused=True names ['custom_components/heatpump_optimizer/py.typed']=True
   coverage arm strip tests/ and blueprints/ globs: refused=True names ['tests/closure.py', 'blueprints/automation/notifications.yaml']=True
   coverage arms dead/unreasoned exclusion: refused=True/True
   coverage arm exclude a covered path: refused=True; null control custom_components/heatpump_optimizer/optimizer.py covered=True
   harness-citation arms: True, null True
   harness-citation arm over 19 briefs: True
   ledger arms: live True, cap refused True, line refused True/True/True/True; D5 at its cap True, one under refuses s7 True
   D5 comment-line arms: plant measured True, outside refused True, D6 null refused True, no line refused True, narrow refused True, unstatic refused True
   default verdict: live True, no D10 refused True, uncited refused True
   default invocation: live rc=0, blueprints dropped rc=1
   yardstick records: covered=True, refused without the exclusion=True
   evaluation arms: 68/68 held; --round 1 rc=1; --open-cards rc=2, marked rc=0, unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']
   population arms: 28/28 held
SELF-TEST passed (every perturbed scope refused)
leaving out d12-installs: tests/doc_claims.py runs its arms
SELF-TEST passed (167 arms)
SELF-TEST FAILED
  every module with a log_held site in d16-writes is in HOLD_MODULES: got ['disinfection', 'pump_mode'], want []

--- FAIL verdict-bus rc=1
FAIL lines: "bus self-test: 271 checks, 1 failed" in the first run (the check was a dead holder lock null control, P354); the batch rerun and the base rerun both print "bus self-test: 271 checks, 0 failed"
last 60 lines of log (328 lines):
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>
  ok   and dispatches once the group's carries name the pull request (P310, the null control)
  ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
  ok   null control: the same line under another group's head ref is still refused
  ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
  ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
  ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
  ok   watch --once under a live watcher's lock refuses and names its pid (P102)
  ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
  ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
  ok   ... its first line the contributor's, with the provenance line and the fork's evidence
  ok   ... under a dispatch record whose reviewer is outside:<login>
  ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
  ok   ... and the throwaway worktree of main is gone
  ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
  ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
  ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
  ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
  ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
  ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
  ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
  ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
  ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
  ok   adopt refuses a blocked verdict, moving nothing
  ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
  ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
  ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
  ok   adopt refuses an evidence path with a space, moving nothing
  ok   adopt refuses a body main's policy_lint refuses, moving nothing
  ok   adopt refuses a body main's carry_audit refuses, moving nothing
  ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
  ok   adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 271 checks, 1 failed

--- RERUN LOGS (last 3 lines each)
rerun-base-38.log (328 lines):
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 271 checks, 0 failed
rerun-base-55.log (1450 lines):

35 passed, 0 failed
agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing
rerun-batch-38.log (328 lines):
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 271 checks, 0 failed
rerun-batch-55.log (79 lines):
SELF-TEST passed (167 arms)
SELF-TEST FAILED
  every module with a log_held site in d16-writes is in HOLD_MODULES: got ['disinfection', 'pump_mode'], want []
TOKENS input_tokens=192 output_tokens=62767 cache_creation_input_tokens=278037 cache_read_input_tokens=9302767 turns=96
METER started=2026-12-23T12:27:38Z finished=2026-12-23T13:51:32Z wall_s=5034 logs_bytes=1163468 model=withheld-per-repo-rule
