batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=e
setup:fetch-batch rc=0 seconds=1
setup:worktree-tree-check rc=0 seconds=1
setup:merge-driver rc=0 seconds=1
setup:import-numpy-homeassistant rc=0 seconds=1
instrument-self-tests replay (part e: odd numbers, 135 selected, scope and launch not counted): selected=135 ran=68 numbered(1..135)
scope n=- rc=0 seconds=0
launch n=- rc=0 seconds=0
policy-lint-mutants n=1 rc=0 seconds=264
lane-skip-decision n=3 rc=0 seconds=0
plan-public n=5 rc=0 seconds=1
bottleneck-alert n=7 rc=0 seconds=0
toolchain n=9 rc=0 seconds=1
round-metrics n=11 rc=0 seconds=59
session-yield n=13 rc=0 seconds=2
finder-overlap n=15 rc=0 seconds=1
corpus-mirror n=17 rc=0 seconds=115
owner-only-channel n=19 rc=0 seconds=102
field-coverage n=21 rc=0 seconds=21
comment-poster n=23 rc=0 seconds=0
push-script-decisions n=25 rc=2 seconds=1
superseded-run-canceller n=29 rc=0 seconds=1
dependabot-merge-decision n=31 rc=0 seconds=0
app-verdict-poster n=33 rc=0 seconds=5
budget-raise-gate n=35 rc=0 seconds=4
codeql-leg-scope n=37 rc=0 seconds=0
p3-move-ledger-and n=39 rc=0 seconds=0
bare-array-expansion n=41 rc=0 seconds=1
sweep-template n=43 rc=0 seconds=0
selftest-wiring n=45 rc=0 seconds=0
critical-path-and-flow n=47 rc=0 seconds=1
regret-oracle n=49 rc=0 seconds=43
ci-watcher n=51 rc=0 seconds=2
cloud-relay n=53 rc=0 seconds=249
post-merge-record-line n=55 rc=0 seconds=0
roster-queue-runner n=57 rc=0 seconds=3
topic-grammar n=59 rc=0 seconds=0
delivery-row-writer n=61 rc=0 seconds=0
features-block n=63 rc=0 seconds=0
handoff-push n=65 rc=0 seconds=2
pr-merger n=67 rc=0 seconds=28
plan-table n=69 rc=0 seconds=0
plan-page n=71 rc=0 seconds=1
ci-priority n=73 rc=0 seconds=0
seat-gen n=75 rc=0 seconds=7
ref-pruner n=77 rc=0 seconds=2
programme-pulse n=79 rc=0 seconds=2
gh-read-run n=81 rc=0 seconds=0
review-packet n=83 rc=0 seconds=5
roster-editor n=85 rc=0 seconds=29
stamp-round-close-mutation n=87 rc=0 seconds=0
mandate-guard-mutation-harness n=89 rc=0 seconds=0
roster-sync-reconciler n=91 rc=0 seconds=2
seat-venv-recipe n=93 rc=0 seconds=0
cloud-setup-profile n=95 rc=0 seconds=0
outside-contract n=97 rc=0 seconds=5
heartbeat-andon n=99 rc=0 seconds=1
selftest-absorb n=101 rc=0 seconds=4
offline-spy n=103 rc=0 seconds=0
throwaway-git-helper n=105 rc=0 seconds=0
head-readiness n=107 rc=0 seconds=0
train-launcher n=109 rc=0 seconds=8
figure-census n=111 rc=0 seconds=0
github-rest-client n=113 rc=0 seconds=0
ci-shards n=115 rc=0 seconds=0
gate-sweep n=117 rc=0 seconds=0
ruleset-cut-over-instrument n=119 rc=0 seconds=0
gantt-and-verdict-audit n=121 rc=0 seconds=33
mutant-router n=123 rc=0 seconds=0
code-scanning-wait n=125 rc=0 seconds=0
local-alert-lister n=127 rc=0 seconds=0
prepr n=129 rc=0 seconds=25
pr-args n=131 rc=0 seconds=0
update-pr n=133 rc=0 seconds=145
selftest-scope-mutants n=135 rc=0 seconds=43
app-approval n=27 rc=0 seconds=49
unread n=- rc=0 seconds=0
detached (drained, waiter in part i): beatd rc=0 (waiter in other part)
detached (drained, waiter in part i): open-pr rc=0 (waiter in other part)
rerun push-script-decisions alone, batch worktree rc=0 seconds=1 (81 passed, 0 failed)
rerun push-script-decisions alone, plain BASE rc=0 seconds=1 (81 passed, 0 failed)
VERDICT: FAIL -- push-script-decisions rc=2 in the replay (2 FAIL lines, Terminated mid-run, while bg self-tests shared the box); both alone re-runs pass, so the failure is not reproduced alone. No re-run rule counts a red-in-replay as passed; the orchestrator decides.

FAIL lines (push-script-decisions, replay):
  FAIL and pushes the same branch with a clean message (the null control) (got 143, wanted 0)
  FAIL which lands on origin (got 0, wanted 1)

Last 60 lines of push-script-decisions log (host paths redacted):
  ok   before the repair, the contract check refuses the stale head
  ok   write_head reports success on a body that has the heading
  ok   and the section now names the head it was given
  ok   after the repair, the same body passes the contract check
  ok   the rewrite kept every other heading (null control on the repair)
  ok   write_head refuses a `## Head` section containing a code fence
  ok   and leaves the fenced body untouched (null control on the refusal)
  ok   write_head refuses a body with no `## Head` heading
  ok   and leaves that body untouched
  ok   write_head succeeds on a `## Head` section carrying prose beside the SHA
  ok   and the section names the head it was given
  ok   AND THE PROSE SURVIVED -- the section is the record, not a slot for one token
  ok   the repair substitutes one line rather than truncating the section (line count unchanged)
  ok   an unrelated SHA the record cites is left where it stands
  ok   the repaired body passes the contract check at the new head
  ok   AND IS REFUSED AT THE SUPERSEDED ONE -- naming both would empty the `does not name` refusal
  ok   nothing warned: the superseded SHA is gone from the section (null control on the warn below)
  ok   write_head succeeds on a body that already names the head
  ok   and leaves it BYTE-IDENTICAL rather than rewriting it
  ok   write_head succeeds on a section declaring an ABBREVIATED head
  ok   and leaves THAT byte-identical too: an abbreviation names the same commit
  ok   which the contract check accepts, because its test is a substring of the 7-prefix
  ok   write_head succeeds on a section that names no SHA
  ok   and inserts the head under the heading
  ok   leaving that section's prose in place
  ok   and the inserted body passes the contract check
  ok   a section whose PROSE also cites the superseded SHA is still repaired
  ok   and still names the new head first
  ok   and it WARNS, naming the superseded SHA still standing in the prose
  ok   rather than editing the record to suit the check
  ok   the body arm sets the body with the seat token's scopes and succeeds
  ok   and it wrote the body with one REST PATCH, not gh pr edit
  ok   gh pr edit was not called at all
  ok   in order: the write, then the read-back, then the push, and nothing else
  ok   and the live body is byte-identical to the checked body file
  ok   an unchanged body passes the arm again (null control)
  ok   and still reaches the push
  ok   a refused PATCH refuses the arm
  ok   and NOTHING was pushed
  ok   and the refusal keeps its message and names the stage that failed
  ok   a body that reads back different refuses, though the PATCH returned 0
  ok   and NOTHING was pushed
  ok   and names the difference as the reason
  ok   a body that cannot be read back refuses
  ok   and NOTHING was pushed
  ok   and names the failed read, not a difference (the read's status is read)
  ok   no line of this script invokes gh pr edit
  ok   and the body-then-push arm calls body_then_push
  ok   one trailing newline is allowed on the live side
  ok   and on the wanted side
  ok   a trailing space is a difference (null control on the allowance)
  ok   and so are two trailing newlines
  ok   push_branch refuses a commit message naming a host path (#2310)
  ok   and pushes nothing
Terminated
  FAIL and pushes the same branch with a clean message (the null control) (got 143, wanted 0)
  FAIL which lands on origin (got 0, wanted 1)
rm: cannot remove '<tmp>': Directory not empty

79 passed, 2 failed
METER started=2026-12-23T17:48:43Z finished=2026-12-23T18:15:44Z wall_s=1621 logs_bytes=495072 model=withheld
