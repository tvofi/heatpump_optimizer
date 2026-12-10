Fix review: merge 84a25b3f9e7f55a0d647a6b234c4d8ad287f0b12

bus-nonce: efd5d5711e78af123d9c6e9abd64d705
pending-ci: gate

## Review scope

This is a later round (round 2 of this seat's dispatch chain) over the reviewed head 76746dc12f2a1d9b114e79d6491fced9455dad2e. The packet scope is `delta`. `review_carry.py 76746dc1 84a25b3f` prints `FRESH-REVIEW`, because 53da8adfc3 is not the automatic merge of its parents. So the review covers that merge's hand resolution and the PR's own diff at this head. Nothing under `custom_components/**` or `www/**` changes, so the review is not widened. No D12 matrix is owed, and no kernel run applies.

## Findings

- Residual: none. The previous verdict had no open finding, and this delta adds none. Carry: dismissed: no defect found in the delta, nothing to hand on

## Evidence

- RESULT merge resolution: 53da8adfc3 (main 2ebc53eb34 into c0e5aa428a) differs from `git merge-tree --write-tree` of its parents only in `tests/mutation_survivors.json`, the one conflicted path. 84a25b3f9e has the same tree as 53da8adfc3.
- RESULT merge resolution (`ev/survivors_check.py`, `ev/survivors_check.txt`): this is a three-way check against base 6ece58f66e.
  - Rows: head 217, branch 238, main 217, base 238.
  - Main removed 21 rows, all coordinator.py. The branch added and removed none.
  - The head key set equals the three-way expected set.
  - No row value differs from the expected value, where expected is the branch row with any field main changed taken from main.
  - Unowned rows at the head: 0. This matches the commit message's account.
- RESULT own diff (`ev/own-diff-compare.txt`): the PR's own diff (merge base...head) has the same per-file patch as at the reviewed head, with three exceptions:
  - `tests/mutation_survivors.json`, which differs only by main's 21 removals.
  - Two triage files the branch had amended (`manual_plan.py/build_override.CMP_BOUND.bc7e64fc`, `sensor.py/_gap_energy_rate.CMP_BOUND.6c88eaac`). These dropped out of the diff because main moved those anchors to `tests/mutation_ledger/killed_by/`. The anchors are absent from the survivor register at both main and the head.
- RESULT routing figure: `tests/mutation_table.py --routing --today 2026-12-10` prints `MUTATION ROUTING @2026-12-10: 217 open, 217 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0. This holds at the head and on the merge with origin/main 975a8ee04d (`ev/routing.txt`), and matches the body's figure at 53da8adf.
- RESULT checks at the head: `tests/structure.py` prints `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure-head.txt`). `PYTHONPATH=tests/hastub python3 tests/mutation_table.py` prints `MUTATION TABLE PASSED (empty scope)`, with no production line changed (`ev/mutation_table-head.txt`).
- RESULT vacuous probe: `vacuous_probe.py --head 84a25b3f --base 2ebc53eb34 --body BODY` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous.txt`). No production line changes, so no mutation proof applies to this delta. The previous round's 31 hand mutants were run against identical mutation_table.py and test patches.
- RESULT conflict check: `git merge-tree --write-tree origin/main(975a8ee04d) 84a25b3f` exits rc 0 (`ev/merge-tree.txt`).
- RESULT untouched: VERSION, the manifest, RELEASE_NOTES, goldens, claim files and `*_budgets.json` show no change across merge base...head (`ev/untouched.txt`, empty).
- RESULT live head: over REST, PR #4130's head is 84a25b3f9e7f55a0d647a6b234c4d8ad287f0b12.
- RESULT packet: `review_packet.py` refused `head-ready` and `required-red`. Its GraphQL read of the live head failed with 403, so it fell back to a digest taken while CI was still running. Classify over REST decides CI (`ev/classify-*.txt`).
- RESULT `tests / nightly-status` is red. It is not in the `merge_train.py owed-reds` set, so it owes no `## Red checks` answer.
- RESULT CI wait: `merge_train.py classify 84a25b3f --pr 4130` was polled from 18:08 to 18:37 UTC. Every read printed `WAIT 84a25b3f9e7f55a0d647a6b234c4d8ad287f0b12 pending: gate red: none`, rc 3 (`ev/classify-poll.txt`). At 18:37 the jobs still running were `tests / closures`, `tests / coverage` and `governance / instrument-self-tests`. The review is otherwise complete, so the verdict carries `pending-ci: gate` for the relay.
