Fix review: merge b8e4c08382fee7526436661746ddb632c12c42d0

bus-nonce: 66f4e1eba778dfdb763168f5eb25a20e
pending-ci: gate

## Notes

- Note: stale-pin: the body's PROOF line and its prose name `optimizer.py:166`; four main merges moved that line to `optimizer.py:172`, so `vacuous_probe.py` prints rule C `LINE-REVERT UNMEASURED` for `:172`. The reviewer ran the mutant at `:172` (restoring the base text `return _published_levels(clamp, space, p_min, p_max), None`): `tests/features_plan.py` went from 233 passed to 7 of 233 failed (rc=1), green again on the restored head, so the line is killed, not vacuous. Carry: dismissed: a line number shifted by main merges with the kill re-proved at the new line; the body's next refresh restates it

## Evidence

- Round: second (later round over the reviewed head 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f, previous verdict `merge`, no findings to resolve). Scope: delta, per the packet's `## Review scope` line.
- Delta: `git log --first-parent 0954f066..b8e4c083` is four `ci: merge main` commits and nothing else. `review_carry.py` prints FRESH-REVIEW because the branch's own diff differs; per-file comparison of `git diff 187d6b2c 0954f066` against `git diff dc0facba b8e4c083` (both the branch's own diff against its own merge base) differs in exactly two files, both re-records against the moved base: `tests/structure_budgets.json` (`module_excess_loc` base 21552 -> 21547 before, base 21577 -> 21572 now: the same -5 payment, measured against main's new figure) and `tests/closures.json` (the same dhw_approach.py / harness entries; only `seconds` timings differ, and the old `heat_price.py` entry for `tests/doc_claims.py` now comes from main). Every `custom_components/` file's own diff is byte-identical, so no production delta exists and nothing widens the review (fix-review.md step 12). ev/review_carry.txt, ev/budget_base.txt.
- Structure: `python3 tests/structure.py` at the head prints STRUCTURE RATCHET PASSED.
- Mutation (step 1, round note): `vacuous_probe.py --head b8e4c083 --base <merge base> --body BODY.md` prints rule A 0, B 0, C 1; the one C line is answered by the reviewer's own mutant above (ev/vacuous_probe.txt, ev/mutant_optimizer172.txt, ev/head_features_plan.txt).
- Claims (step 4): the three-dot diff from the merge base touches nothing under `tests/golden/`; no claim file changes.
- Version (step 5): the three-dot diff touches none of `VERSION`, the manifest, `RELEASE_NOTES.md`.
- Merge (step 13): `git merge-tree --write-tree origin/main b8e4c083` exits 0; origin/main dc0facbae733e874449a7733d8f349964c8c68a0 is an ancestor of the head (ev/merge_tree.txt).
- Head (step 12): the PR's live head read by REST is b8e4c08382fee7526436661746ddb632c12c42d0, the head measured.
- CI (step 11): `merge_train.py classify b8e4c083 --pr 4224` printed `WAIT ... pending: gate red: none` on every poll from 11:55 to 12:30 UTC (ev/classify.txt); at the last read only `tests / closures` was still in progress. `tests / replay` completed red: `owner-2026-10-30-away.json: cycle_cost [1 offender(s): cpu_ratio 597.8 over its budget 589.7]`, 1 of 206 replay checks (ev/replay_tail.txt); `tests / replay` is not in the set `merge_train.py owed-reds` prints (ev/owed_reds.txt), so it is neither answered nor a block.
- review_packet.py's `head-ready` refusal is its GraphQL read of the live head (HTTP 403 from this seat); the REST read above replaces it.
