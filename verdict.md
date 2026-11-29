Fix review: merge 085dd50be479462958db4f52ed5ba20cb816e8eb

bus-nonce: a770e09528cd355d650bb00e8f9f11b5

## Summary

This is round 8 of #3869. It is a delta review (fix-review.md step 12) against the merge verdict `probe/rev-3869-b84d2e62` (889da909) at bdbb266c61. `review_carry.py bdbb266c61 085dd50be4` prints FRESH-REVIEW, because `tests/closures.json` at the head is not a plain driver merge of the reviewed head (ev/review_carry.txt). The delta is two bot commits:
- 3cf7686dd5 (`ci: re-record closures`, github-actions): the `closures-autofix` repair of `tests / closures` red at bdbb266c61 (job 141249800840).
- 085dd50be4 (`ci: merge main`, github-actions): an automatic merge of origin/main 258b090997.

No production line moves, so nothing widens the review.

## Evidence

- Head: `085dd50be479462958db4f52ed5ba20cb816e8eb` (ev/HEAD.txt). `git merge-tree --write-tree origin/main <head>` exits rc=0 with no conflict (ev/merge-tree.txt).
- The main merge is automatic. `git merge-tree --write-tree 3cf7686dd5 258b090997`, with the repository's drivers installed, gives tree 468f3457465d, which is byte-identical to the head's tree. The drivers printed `LEDGER-MERGE: resolved tests/structure_budgets.json` (`module_excess_loc: 21607 + both deltas = 21598`) and `LEDGER-MERGE: resolved tests/closures.json`. There is no hand resolution.
- The closures re-record is earned (step 14). The only closure that changes is `tests/features_plan.py`, which gains `custom_components/heatpump_optimizer/frost_hold.py` and `supply_hold.py`. The other edits are timing (`seconds`) fields. `tests/features_plan.py:32` imports `frost_hold` for the T2f check that bdbb266c61 added, so the dependency is real and the old closure was under-scoped (ev/bot-closures.diff).
- Production delta: the added and removed lines of the three-dot `custom_components/` diff are identical at bdbb266c61 and at the head, 513 lines each (ev/prod-delta.txt).
- Seam script: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head prints `ALL 28 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (ev/fp_head.log).
- Claims (step 4): `python3 tests/env_drift.py --all` at the head prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0 (ev/env_drift.log).
- Freeze and ratchet: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/fs.txt).
- Versions (step 5): the three-dot diff touches none of `VERSION`, the manifest and `RELEASE_NOTES.md`.
- Packet (ev/review-packet.md): no refusals and no advisories. `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted`. `FIGURES: 23 resolved, 0 not verified, 0 refused`.
- Red checks (step 11):
  - At bdbb266c61, run 46231487934 had these reds: `tests / closures` (UNDER-SCOPED, repaired by the bot's 3cf7686dd5, which `ci-autofix.md` names as answered by naming it), `budget-raise-gate`, `pr-contract`, `gate`, and the `nightly-*` checks.
  - The `nightly-*` checks are outside the `owed-reds` set, so no answer is owed.
  - `budget-raise-gate` is red by design until the mandate approval that follows this verdict. The raise judgement in the earlier rounds still holds, and this delta adds no budget row.
- CI at this head: `merge_train.py classify 085dd50be4 --pr 3869` exited 4 at 09:00:20Z, after WAIT rc 3 from 08:43Z on (ev/classify.log). Its line: `APPROVAL-OWED 085dd50be479462958db4f52ed5ba20cb816e8eb 2 budget raise(s), first tests/ci_budgets.json: script_runs_full_case_pr: 68 -> 70 (a cap went up): a raise is the owner's (0013): tvofi's approval is on bd28b10a8059, not this head 085dd50be479: an approval covers only the commit it was given on`. This is APPROVAL-OWED: the only red is the budget raise's approval, which follows this verdict, so the head is judged GREEN.
- Not re-derived: the earlier rounds' heavy figures (the mutation table, archscore dS, harness counts). They come from CI and from the earlier verdicts, and the production code under them is unchanged.

## Notes

- Note: root-cause-unanswered: `tests / closures` at bdbb266c61 is not named in the body's `## Red checks`. The body names only the cd137bdc44 instance. The red is the UNDER-SCOPED shape that `ci-autofix.md` repairs, and the bot repaired it in 3cf7686dd5. Carry: dismissed: paperwork on an autofix-repaired UNDER-SCOPED red; the body update is the relay's.
- Note: stale-body: the body's `## Head` names bdbb266c61 and does not mention 3cf7686dd5 or 085dd50be4. Both are bot commits and add no line the review reads beyond the closures. Carry: dismissed: the orchestrator's body script re-keys it at the next update.
- Note: pr-contract red at bdbb266c61 (job 141259638177): the log's tail shows only the carry audit, `4 routed, 0 unrouted`, and its cause could not be read from that tail. Its state at this head is the one classify reads. Carry: dismissed: classify at this head decides it.

## Findings

none
