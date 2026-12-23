Fix review: merge ac2eec04b10bfed7b1deb2d5ae143d806c7b79a0

bus-nonce: 35eb743a37584f62c25b2df37ab3d9ec
pending-ci: gate

Round 1, full review of the three-dot diff from c2f41ca8ac4ee9382702b0d19c31ab8dfb575871.

Note: figure: the Null control says "11 self-references plus 8 table/list references" at a8912b46825f7ab650b45c172e1630d8f8c82538; its own grep gives 11 + 10 = 21 (closure.py 2, closures.json 2, case_closures.json 2, selftest_closures.json 4). All 10 are removed at the head.
Note: root-cause-unanswered: `## Red checks` names gate job 158340433360 only. The earlier gate failure 158327152812 and the cancelled gate and arch-score jobs are not named.

## Findings

- Residual: restoring both deleted paths in `tools/ci/selftest_closures.json` alone (reviewer's mutant m4) leaves `selftest_scope.py --self-test` (185 checks, 0 failed) and `static` (0 problems) green, while the same restoration in `tests/closures.json` is refused as PHANTOM. The PR does not claim that refusal. Carry: dismissed: a dead exact path in that table can match only a diff naming that path, so it over-selects and never under-selects

## Evidence

Mutation proof (ev/mutate.py, one worktree each):
- m1, both paths back in tests/closures.json: closure.py check refuses, "files on the INERT list are inside a recorded closure".
- m2, both paths back in tests/closures.json and INERT_EXCEPT: refused as PHANTOM, naming both paths.
- m3, base indices over the 615-path list: 7 index_refusals, as the body says, and case_select --self-test goes to 1 FAILED.
- Null: the unmutated head reaches neither refusal and stops at "no fresh recordings to check against" (an empty --in-dir, by construction).

Re-index (ev/semantic.py, the reviewer's own instrument): every index of tests/case_closures.json decoded to its path at base and head. 617 to 615 files; the one changed set is span 'Nightly leftover A6/A11/A12/A13', which loses exactly the two paths. All other sets, hashes, needs and seconds are equal; 0 unexpected differences.

Class: the card's rule, git grep for both names outside dev/audit, returns 0 lines at the head and 0 in the tree merged with main. The deletion is card E12-R-WORKFLOWS, decision "accepted", in dev/audit/yardstick/round12/EVALUATION.json. dev/audit holds historical records only. No finder harness is named; the card's tracked_check grep is the measure at both ends (21 at a8912b46, 0 at the head).

Figures re-derived: .js files 9 and 7; 37 and 109 lines; closure selftest 137; case_select 89; selftest_scope 185; check-wave-script 310 passed; throwaway_git 0; STRUCTURE RATCHET PASSED; ci_predict no red (against c2f41ca8ac4e here). The 7 remaining scripts fail node --check in both input types. The pasted prepr logs were not re-run.

tests/entities.py at the head, here: ALL 3254 ENTITY CHECKS PASSED, rc=0 (ev/entities.txt; its FAIL lines are the suite's own positive controls). CI's fast shard 2/4 (job 158319949682) also reads ok for it, 816s.

Unmoved: VERSION, RELEASE_NOTES.md, custom_components/ (manifest included) and tests/golden have no diff; claims hygiene ok. No budget moved. The list reductions follow from the two deletions alone.

Merge: merge-tree against main 6502411cdb458605dea7a4404789603bb46815ff exits 0; the ledger driver resolved tests/closures.json. On that merged tree case_select and selftest_scope self-tests pass and closure.py check finds no phantom (ev/merged.txt).

CI: classify prints RED, red: gate, on every run here (last line in ev/classify.log). Gate job 158340433360 failed with "run(s) [51238987148] at this head are still being judged; their gate decides". That run and run 51276412700 ended cancelled at 08:49Z, the owner's queue drain. Every other required context is green, the mutation lane on an empty scope (no production line changed). The latest arch-score job was cancelled; three earlier ones at this head succeeded.
Stand-in: refs/heads/ciproxy/4866-ac2eec04 is not a PASS. It reads "SETUP-REFUSED (withdrawn, covered by the batch)": structure and policy_lint rc=0 and 18 of 137 replay steps rc=0 before the STOP. No -r9 ref existed when read. The batch result therefore still has to settle gate.

Instruments: review_packet.py refused head-ready because GraphQL is unavailable in this seat; the REST classify and check-runs reads stand in for it.
