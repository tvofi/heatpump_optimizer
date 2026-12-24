head=a1a526e370141d46425db3c3501e6fd39c3299f9
target=a1a526e370141d46425db3c3501e6fd39c3299f9
merged=852ac96b123c31c0f20d8958e825a509d6b86785
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=5afc5e98266c3fa7fd6723971e824e3ff2a231be
Commands (planned, each with rc or NOT RUN):
tests/structure.py rc=0
tests/class_ratchet.py rc=0
tests/owner_only_channel.py rc=2
tools/pr/ci_predict.py --self-test rc=1
tools/pr/prepr.sh --self-test rc=2
tests/entities.py rc=0
FAIL tests/owner_only_channel.py rc=2: last 40 lines follow
    python3: can't open file '<path> [Errno 2] No such file or directory
FAIL tools/pr/ci_predict.py --self-test rc=1: last 40 lines follow
      ok   null control: a script with no recording adds 0 s
      ok   class-ratchet: every class in class_ratchet.json declares its `reads`
      ok   class-ratchet: class-ratchet runs under --record-self-tests and by name, never on a default call
      ok   class-ratchet: select: the config selects every ratcheted class
      ok   class-ratchet: select: a tests/hastub module selects the three classes that import the package, and N-finally-return
      ok   class-ratchet: select: a translation selects only N-leaf-imports-solver
      ok   class-ratchet: select: tools/audit/enumerate.py and a round's D1/s3/out file select N-swallowed-failure
      ok   class-ratchet: select: manifest.json selects the three classes that find the tree by it
      ok   class-ratchet: select: a nested package .py selects the recursive classes and no top-level-only one
      ok   class-ratchet: domain: every tracked file the 24 quick enumerators open selects its class
      ok   class-ratchet: domain null: a read outside every scope, and a class the hook read nothing for, are named
      ok   class-ratchet: domain: the hook follows a child process given a PYTHONPATH of its own
      ok   class-ratchet: select: empty and non-py docs diffs select no class
      ok   class-ratchet: select: www JS is skipped under --no-card and selected without it
      ok   class-ratchet: select: tools/other.py selects only N-finally-return
      ok   class-ratchet: select: tools/replay/export.py selects N-finally-return and N-silent-zero
      ok   class-ratchet: select: services.yaml selects only N-step-grid
      ok   class-ratchet: select: top-level package .py selects every known class
      ok   class-ratchet: select: touching an enumerator selects that class and N-finally-return
      ok   class-ratchet: select: touching ratchet.py selects every known class
      ok   class-ratchet: select: a round-directory read selects its class with no round hardcoded
      ok   class-ratchet: select: a class with no `reads`, or one that is no list, fails closed on any non-empty diff
      ok   class-ratchet: null control 1 (non-production diff) skips enumerators even when tree holds a seam
      ok   class-ratchet: null control 2 (clean production diff) runs selected classes and passes
      ok   class-ratchet: positive control (planted +1 seam) predicts fast refusal
      ok   class-ratchet: repairs() names tests/class_ratchet.py on a CLASS RATCHET prediction only
      ok   class-ratchet: drop control emits advisory note and keeps rc=0
      ok   class-ratchet: pure deletion of a production file is selected by predict() (not dropped by tracked filter)
      ok   class-ratchet: silent enumerator predicts refusal
      ok   class-ratchet: a seam line the count does not hold predicts refusal
      ok   class-ratchet: a timed-out enumerator is silent, never a count
      ok   class-ratchet: a timed-out enumerator predicts refusal
      ok   class-ratchet: an enumerator failing on `import voluptuous` is a note
      ok   class-ratchet: an enumerator failing on `import heatpump_optimizer.gone` is a refusal
      ok   class-ratchet: a missing enumerator is named missing
      ok   class-ratchet: a diff deleting the config predicts refusal; a tree without one, untouched, does not
      ok   class-ratchet: a config-only diff recording a count below the tree predicts refusal
      ok   class-ratchet: unreadable class_ratchet.json predicts refusal
      ok   every JOB value is a name gate.REQUIRED owes
    ci_predict self-test: 2 failed
FAIL tools/pr/prepr.sh --self-test rc=2: last 40 lines follow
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
    
    612 passed, 20 failed
VERDICT: NOT RUN
