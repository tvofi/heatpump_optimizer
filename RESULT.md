head=42d95295b485513948b08af6cdc625ba4ade8769
target=HEAD
main=7aaeca63f4714c93fc586e68efb0b3bde8ec762a
merged-tree=3783bc613641ddc41620e2f88b5f2b50e8b4e26c
run.sh rc=0 MODE: no MODE line printed by run.log (unconfirmed)
selftests rc=2 (replay of 70 steps: scope, launch and 68 selected; 69 rc=0, prepr rc=2)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES:
- gate: run.rc=0; run.log has 67 lines containing the text FAIL, not yet classified (likely negative-control output); no MODE line found.
- selftests: first replay had replay faults (scope step not run, regret-oracle PY not rendered); fixed in replay2 and re-run. Final: 69 of 70 rc=0.
- prepr self-test: 627 passed, 1 failed: 6b 'passes a scoped script its committed closure covers (null control)' got '0:scoped recordings are covered; left to CI' wanted '0:scoped recordings are covered'. Cause not settled (code vs replay environment).
- CI-proxy comms addendum (remote script + inbox) not run; addendum rule 7 says comms failure never blocks the work. Named here.
- stress.py not run (only required if a check fails under load).

== TAIL of step-prepr.log (rc=2, last 60 lines) ==
  ok   the main flow starts the summary after step 1 and ends on its result line
  ok   merged_steps: tests/structure.py passes on HEAD merged with a clean main (the (d) arm's null control)
  ok   (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes
  ok   a full run's merged_steps leaves ci predict to step 6d
  ok   (e) under PREPR_SKIP_CODE a ci predict red on the merged main is refused
  ok   and passes once main is green again (the (e) arm's null control)
  ok   a head that does not merge cleanly with main is refused, never measured on HEAD alone
  ok   receipt: a passing run with a body writes <HEAD sha> <tree sha> in the git dir
  ok   receipt: PREPR_SKIP_CLOSURES alone still writes one
  ok   receipt: a refused run writes none
  ok   receipt: a run with no body writes none
  ok   receipt: a PREPR_SKIP_CODE run (app_push --reuse) writes none
  ok   receipt: any other PREPR_SKIP_* writes none
  ok   receipt: a dirty tree writes none
  ok   receipt: HEAD moved past the run's start (a commit landing mid-run) is refused and writes none
  ok   receipt: a run whose start HEAD was not read writes none
  ok   receipt: --body-check writes none
  ok   body_push: the receipt at the code head becomes the Prepr: trailer
  ok   body_push: a receipt at a sha not in the code head gives none, and names it
  ok   body_push: a receipt whose tree is not the head's gives none, and names it
  ok   body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none
  ok   (a) a PREPR_SKIP_CODE run takes no heavy slot and drops the code-keyed steps
  ok   (a) and runs tests/structure.py and ci predict on HEAD merged with main, once each
  ok   (a) a run with a body removes an earlier receipt first, so one that writes none leaves none
  ok   (a, receipt) a receipt ref at HEAD's tree covers the code lane: no heavy slot, the code-keyed steps dropped
  ok   (a, receipt) null control: with the ref deleted nothing covers it
  ok   (a, receipt) an uncovered receipt hands step 3h's trigger the paths it did not measure
  ok   (a, hotfix) the main flow on a hotfix branch prints the scope line and the hotfix code-steps line, not a receipt reuse
  ok   (a, hotfix) null control: the caller's skips set, the same branch prints no scope line and the receipt line
  ok   (hotfix) a roster-classed hotfix branch prints the scope line and the hotfix code-steps line (never a receipt claim), and defaults both skips on in this shell only
  ok   (hotfix) null control: a non-hotfix branch prints nothing and sets neither skip
  ok   (hotfix) an explicit empty PREPR_SKIP_CODE (a full code run) wins; the closures default stays
  ok   (hotfix) an explicit empty PREPR_SKIP_CLOSURES wins; the code default stays
  ok   (hotfix) explicit values pass through unchanged and, both set, no scope line; a caller's own value is still a receipt reuse
  ok   (hotfix) the hotfix code-steps line is keyed to the roster's scoping, not to the value: a caller's literal PREPR_SKIP_CODE=hotfix is a receipt reuse
  ok   (hotfix) end to end: hotfix_class answers 1 for the roster's hotfix group only, through gate_priority.py --hotfix
  ok   (hotfix) null control: the same fixture's lease priority is 2 and 1, so the 1 / 0 above is the class, not the priority
  ok   (hotfix) the main flow decides the scope once, before REUSE is read from PREPR_SKIP_CODE
  ok   (P806) app_push:* caller defaults to PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1
  ok   (P806) null control: non-app_push caller leaves skips unset
  ok   (P806) PREPR_FULL='<reason>' skips both app_push and hotfix scoping
  ok   (P806) PREPR_FULL clears inherited PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES
  ok   (P806) receipt_cover is skipped when PREPR_FULL is set
  ok   (P806) blank PREPR_FULL refuses (exit 2)
  ok   (P806) code_steps_line names scoped default rather than a receipt
  ok   (P806) scopes_ledger_line refuses a D5 ledger seat over max_units
  ok   (P806) scopes_ledger_line checks all seats of a dim when ledger.max_units changes
  ok   (P806) scopes_ledger_line passes once scopes.json raises/recuts the seat (null control)
  ok   (P806) scopes_ledger_line skips when no D5/D6 ledger file changed
  ok   (P841) tools/pr/hunks.py self-test passes
  ok   (P841) lang_subsets_line prints advisory SUBSET line for strict language subset
  ok   (P841) lang_subsets_line stays silent when no subset literal is added (null control)
  ok   (P839) rule C advises when body omits a drawn LINE_REVERT site
  ok   (P839) rule C still advises when body names the line with no outcome word
  ok   (P839) rule C still advises on 'No proof for m.py:2 yet.'
  ok   (P839) rule C still advises on 'PENDING m.py:2 LINE_REVERT'
  ok   (P839) rule C is silent when body names PROOF for the LINE_REVERT site (null control)
  ok   (P839) rule C skips when no LINE_REVERT is drawn (null control)

627 passed, 1 failed

TOKENS input_tokens=142 output_tokens=52849 cache_creation_input_tokens=165428 cache_read_input_tokens=4583572 turns=70
METER started=2026-12-23T00:18:21Z finished=2026-12-23T02:22:08Z wall_s=7427 logs_bytes=1334704 model=claude-haiku-5-5
