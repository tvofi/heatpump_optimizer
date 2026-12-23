Fix review: merge c9c44ad65ff945663215ebedaee084a85d8ffc53
pending-ci: gate

Third review: the delta from the block at e933983124f4febcc2f5a67a60101f04b80000ac. Read against the handed-off body (`handoff-body/r12-fix-4885`), whose head line is this head.

## Prior finding: resolved

`check_reviews` counted any owner-account approval without reading its text. `owner_approval` now asks `budget_raise_gate.approval`, judged at the merge, scope `all` where a policy path changes and `code-owned` or `all` elsewhere.

- The second review's probe: all eight cases it admitted at the base are `REFUSED` at the head. `null_owner_plain` and `null_mandate_all` stay `ADMITTED` (`ev/review_probe_*.txt`).
- `r12_4645_review_domain.py`, the fixer's harness: `mandate_corpus=5400`, `mandate_admitted_unowed` 3296 to 0, `mandate_refused_owed=0` at both ends; its earlier metrics are unmoved.
- My own probe: every ordered sequence of one to three reviews out of 14 kinds, on an owned and an unowned path, against an oracle that does not call the gate. Of 5908 cases the base admits 352 unowed and refuses 80 owed; the head has 0 and 0 (`ev/seq_*.txt`).
- Live GitHub, reads only: mandate 7995383668 is accepted, 7761231887 and an id that does not exist are refused (`ev/live.txt`).
- Policy scope: over all tracked files, every path `policy_lint.mjs --corpus-filter` calls policy is policy to the driver. The driver's set is wider (105 against 68), which only asks for the stronger scope.

## Mutation proof

17 one-edit mutants of this delta, each in its own copy, the unmutated copy green (`ev/mutants.txt`): 15 killed, 2 survive, neither admitting anything.

- "any review clears the agent's": equivalent. The entry it removes is written again on the next line.
- "agent text read on any account": see the first note.

Neither survivor is a line the body names as proven. The reported predicate restored fails 16 checks.

## Checks

- Self-tests at the head: agy_cloud_admin_merge 95 (71 at the base), proof_watch 56, budget_raise_gate 320, 0 failed. `r12_4645_deadctl.py`: 33 refusal lines, 0 dead.
- `policy_lint.mjs` against the live rulesets: 0 errors, `bypass_actors` UNCHECKED on the four declared rulesets.
- `tests/doc_claims.py` 478, `tests/harness_headers.py` 112, `tests/class_ratchet.py` failed=0, `tests/structure.py` PASSED (`ev/suite.txt`).
- `tests/entities.py` did NOT finish: my own 1500 s limit killed it (rc 124) after 3281 `ok` lines, with no total printed. Every FAIL line it printed names an `aN:` or `hb:` id from the nightly-HA control section, whose outer checks read `ok`. The body's 3259 total is therefore not confirmed here; CI's gate owes it.
- Merge commit c9c44ad65f: its remerge diff is empty under the ledger driver. Head against main at 1f27f2b044 (it moved during this review) merges cleanly with the ledger driver.
- Ancestry: I ran `git merge-base --is-ancestor <pr head> <this head>` over all 50 open pull requests. Only #4885's own head is an ancestor.
- `VERSION`, the manifest version, the release notes and both claim files are untouched. No budget moves.
- Head re-read before publishing: unmoved.
- Not run: the full gate, the mutation table, archscore, the #4595, #4596 and #4612 companions. No check run exists on this head yet.

## Notes

- Note: untested-conjunct: `_is_owner(u) and` in the agent test of `check_reviews` has no arm. Without it, an App approval whose text reads as an agent's would not supersede the App's earlier change request: 37 more refusals in my sequences, 0 more admissions, so it fails safe. Carry: #4645
- Note: merge-order: #4900 (e5bc927d) conflicts with this head in `tools/policy/field_coverage.mjs`, on the one declaration this branch deletes. I resolved it by the deletion in a scratch merge: `dead=0`, exit 0. This head graded by #4900's copy reads `dead=0`, exit 0, so the policy-docs red clears once #4900 is on main. A resolution by hand may not carry this verdict; if so its delta is that line. Carry: #4595
- Note: dirty-on-github: without the ledger driver the merge with main at 1f27f2b044 conflicts in `tests/closures.json`, so GitHub will show the pull request as conflicting and its checks will not run until main is merged in again. The driver resolves it as a set union, and nothing else conflicts. Do it together with the #4900 merge. Carry: #4595
