Fix review: blocked e933983124f4febcc2f5a67a60101f04b80000ac class-open: check_reviews counts an owner-account approval whose own text says an agent gave it, with no mandate in force, which decision 0013 and budget_raise_gate.approval refuse

Second review: a delta from the block at 4c25f7eebffe11527fd608d6d26e88c55822d411. I read the current pull request body. pending-ci: gate.

## Blocking

1. **The driver that lifts the ruleset accepts approvals the mandate rule refuses.** The repair of the first review's finding 2 counts any `APPROVED` review at the head by the pinned owner account (`check_reviews`, `_IS_OWNER(r.get("user"))` in `at_head` and again in `owner_ok`). It never reads the review's text. Decision 0013's 2026-10-02 amendment says an agent's review under that account is decisive only when it cites one mandate that covers the act and is in force, and that a mandate does not overrule the owner's own change request.

   I drove both readers with the same reviews on a code-owned path (`ev/review_probe.py`, `ev/review_probe_head.txt`). The driver answers `ADMITTED` where `budget_raise_gate.approval` answers `REFUSED`, for an agent-declared approval that:
   - cites an expired mandate;
   - cites a revoked mandate;
   - cites a grant whose body says an agent posted it, which is the rule this pull request adds;
   - cites a mandate that does not exist;
   - cites no mandate;
   - follows the owner's own `CHANGES_REQUESTED`.

   Nothing earlier on the path catches it: `classify --stage merge` reads check runs, not mandates. The other two merge paths do read the mandate at the merge (`merge_pr.sh` owner mode, `merge_train.py` `policy_gate`). At the merge base the driver read no reviews at all, so this is the reported class left open, not a regression.

   Repair: count an owner-account review only as `budget_raise_gate.approval` does, judged at the merge moment with the scope the act needs (`MANDATE_COVERS_CODE_OWNED`, and `MANDATE_COVERS_POLICY` where a policy path changes). Add a refusing self-test arm for each case above, and for a mandate scoped `budget-raise`. Keep two null controls admitted: the owner's own undeclared approval, and one under a mandate in force. Carry: #4645

## Mandate reader: its refusals hold

`mandate_state`, driven at both ends (`ev/mandate_probe_base.txt`, `ev/mandate_probe_head.txt`):

- Live comments at the head: 7995383668 in force; 7761231887 refused (it was in force at the base); 6893738184 refused at both.
- Synthetic one-line grants: expired, at the instant of expiry, before posting, revoked, edited, impostor account and unknown scope are all refused. A second before expiry is admitted, and a revocation by another account does not count.
- An approval on another commit is refused by both the gate and the driver.
- A raise under a `code-owned` mandate is refused by the gate.

## Prior findings

1. Token-hidden ruleset field: resolved. All nine record and live-read combinations behave as the body says (`ev/record_cells.txt`), and `policy_lint.mjs` against the live rulesets exits 0 with `bypass_actors` printed as unchecked on the declared ones.
2. Outsider approval: resolved for outsiders. The first reviewer's probe now reads `REFUSED` for both, nulls unchanged. The class stays open as above.
3. Stale main: resolved. `r12_4645_review_domain.py` reads `stale_main=REFUSED`, `admitted_uncounted=0`, `refused_counted=0`.
4. Both notes: answered in the body and the instrument page.

## Checks

- Self-tests: agy_cloud_admin_merge 71, proof_watch 56, budget_raise_gate 320; 0 failed.
- My eleven one-edit mutants (expiry, scope, revocation, edited grant, declared grant, both head bindings, outsider counted, main not fetched, owner not needed, App id): 11 killed, unmutated runs green (`ev/hand_mutants.txt`).
- Not run: `tests/entities.py`, `tests/structure.py`, `tests/harness_headers.py`, the full gate, the #4596 and #4612 companions, archscore.

## Notes

- Note: supersession: a later grant does not retire an earlier one. A canonical grant stays in force until it expires or a comment revokes it by id. 7761231887 is refused for its wording, not because 7995383668 followed it. Decision 0013 defines only revocation, so the code matches the rule. Carry: dismissed: the rule names no supersession
- Note: bootstrap red: main's copy of `field_coverage.mjs` still declares `tests/structure.py` pinned, so the red the body describes stays until the one-line predecessor it names is on main. Carry: #4595
