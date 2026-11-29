Fix review: blocked e8ceb243c2e197ec8e8d8911a4c6d10969f16481 ci-red: tests / closures UNDER-SCOPED (tests/entities.py reads tools/audit/seat/review_carry.py, its closure does not list it) and closures-autofix reported skip-merge-failed, so gate is red at this head and no bot repair is coming

bus-nonce: d82776f02ab60ac0046025f969d4c41e

Round 1 (first review of this PR). Head reviewed: e8ceb243c2e197ec8e8d8911a4c6d10969f16481, the PR head on GitHub at review time.

## Block

- The block is `merge_train.py classify e8ceb243c2e197ec8e8d8911a4c6d10969f16481 --pr 3954`, which printed `RED e8ceb243c2e197ec8e8d8911a4c6d10969f16481 pending: none red: gate` (exit 1) at 04:25:58Z (`ev/classify_poll.log`). C8 does not allow a `merge` verdict at a red head.
- `gate` is red because of `tests / closures` (job 141211859329), a required context in the `owed-reds` set. Its `closure.py check` (SCOPE_CASE full) printed `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/review_carry.py` (`ev/closures_job_141211859329.tail.log`). That read is the new `_recarry_head_fixture` copying `review_carry.py`.
- The repair the body expected from the bot did not happen. `tests / closures-autofix` (job 141226115099) printed `AUTOFIX: skip-merge-failed` and `closures-autofix: skip-merge-failed -- THE REPAIR DID NOT HAPPEN. ... Re-derive the failing script yourself and commit tests/closures.json: ./tests/derive_closures.sh --single <script>`. Per `ci-autofix.md`, the rule against self re-recording no longer applies once the bot reports this. The fixer owes a Linux `./tests/derive_closures.sh --single tests/entities.py` and a commit of `tests/closures.json`.
- The newer handoff tip `handoff/r11-recarry-head-rule` c547643d16 (not an ancestor of this head; review_packet's `handoff-not-applied` refusal) does not repair it either. Its `tests/closures.json` entry for `tests/entities.py` still omits `review_carry.py`.

## Red checks

- `tests / closures`: owed. The body names it UNDER-SCOPED, which answers the trigger under `ci-autofix.md`. It is still red at this head, and that red is the block above.
- `tests / closures-autofix`: not in the owed set. It is red because the repair was skipped (see Block).
- `gate`: owed. It derives from `tests / closures`.
- `tests / nightly-status`: not in the owed set (`merge_train.py owed-reds`), so it is not answered and not a block. Carry: dismissed: evidence, not a finding
- The red history across the range (policy_lint `--pr-body` at this head: `record red-history ... governance / instrument-self-tests, tests / closures, tests / closures-autofix, tests / fast (3.14, 1/4), tests / nightly-status`) is all answered in the body's `## Red checks`. `PR-BODY: 0 error(s)`.

## Findings

- Residual: four `carriedHead` mutants survive the recarry agreement fixture: m2 (drop `r.status === 0`), m3 (drop the `review_carry: CARRY` last-line test), m5 (drop `--not origin/main`) and m7 (drop `sha !== head`). Each is equivalent or already disclosed. review_carry.py exits 0 exactly when its last line is CARRY (its docstring: `Exit: 0 CARRY, 1 FRESH-REVIEW, 2 cannot decide`; the verdict is also the last line), so m2 and m3 are each the other half of one redundant conjunction. m5 is the body's disclosed cost-only bound. For m7, the head cannot be named on this branch because `names(head)` is already false there. Carry: dismissed: equivalent mutants, no behaviour a test could pin
- Residual (unmeasured): a chain mixing the two acceptance paths fails closed. Take a recarry merge followed by a bot plain commit such as `ci: re-record closures` on top of a named head. `autofixChain` stops at the seat-authored merge, and `review_carry.py` answers FRESH-REVIEW for a non-merge commit, so `## Head` stays refused until the body names the merge. This is a refusal, never an unsafe admission, and I did not build the chain. Carry: dismissed: not measured with a control (finding-propagation.md requires measurement before carrying), and fail-closed

## Evidence

- Mutation proof, remerge half: `remerge_main_selftest.py` at head printed `10 checks, 0 failed`. With `--mutant=remergefresh` it printed `10 checks, 3 failed` (`ev/remerge_selftest_*.txt`). These are my own mutants on copies. Deleting the `[ "$step" != fresh ] || why=` line gave `10 checks, 2 failed`. Deleting the override-NOTICE `printf` line gave `10 checks, 1 failed`.
- Mutation proof, train half: `train.sh --self-test` at head printed `ok (... a checkout behind origin/main under tools/ refuses)` in 6.6 s (`ev/train_selftest_head.txt`). Three mutants each made the self-test REFUSE with rc 2: deleting `# mut:trainfresh` (`|add: 0 ran`), replacing `add`'s `checkout_fresh` call with `:` (`|add: 0 ran`), and deleting the NOTICE `printf` (`|allow: 0 ran`).
- Mutation proof, policy_lint half: `ev/rh_driver.py` is `tests/entities.py`'s `_copy_policy_lint_tree` and `_recarry_head_fixture`, extracted verbatim with the two `R.check` predicates. I built it, not the finder. Unmutated, it gives `CHECK1 ok CHECK2 ok`. The killed mutants are m1 (call replaced by `{why:'mutant'}`: clean and unpushed refused), m4 (any exit admits: hand and own_commit admitted) and m6 (no `names` filter: names_main admitted) (`ev/policy_lint_mutants.txt`). Survivors are under Findings.
- Null control: base `policy_lint.mjs` from a59a1b0, run in the head tree on the same chains, gives `clean contract_rc=1 carry_rc=0` and `unpushed contract_rc=1 carry_rc=0`. That reproduces the body's stated disagreement (`ev/null_control_base_policy_lint.txt`).
- Finder's harness at both ends: `grep -c pr_tools_fresh` on train.sh and remerge_main.sh gives 0 and 0 at a59a1b0 and 2 and 2 at the head. This re-derives the body's figure. review_packet names no other finder harness.
- Class: the brief's head movers are recarry, the merge-main bot and the pin bot. The recarry is covered by `carriedHead`. The bots' commits (`ci: merge main`, `ci: re-record closures`, `ci: drop inherited claims`, `ci: pin killed mutants`) are all accepted by `autofixChain` (policy_lint.mjs around 6782-6797, read by an Explore subagent). The figure-block seam of PC-1113-19 was removed by PR 3837, according to the roster carry. Freshness sites at head are open_pr.sh, update_pr.sh, train.sh (launch and add) and remerge_main.sh, the last covering app_push --recarry, which it calls. I found no other recarry entry point.
- `git merge-tree --write-tree origin/main e8ceb243c2` exits 0 at origin/main e041ac248e (`ev/merge_tree.txt`).
- VERSION, the manifest, RELEASE_NOTES.md and tests/golden/ are untouched in the three-dot diff.
- `tests/structure.py` printed `STRUCTURE RATCHET PASSED` at head. `policy_lint.mjs --pr-body` on the live body at this head gives `PR-BODY: 0 error(s)`.
- CI at this head (check-runs API): pr-contract / pr-contract, the four fast shards, mutation, instrument-self-tests, coverage, typing, briefs and arch-score all succeeded. tests / closures failed (see Block).
- The body's `## Head` names e8ceb243c2 directly. Step 7 is satisfied.
- Next round: the review is the delta from e8ceb243c2. Its expected content is the `tests/closures.json` re-record plus c547643d16's one-line fixture change (resolving the scratch directory). That change is in `tests/entities.py`, a diff of the PR's own, so the verdict does not carry through `review_carry.py`.
