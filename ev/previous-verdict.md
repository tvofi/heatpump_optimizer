Fix review: merge d5a26c4daff19847f8f4a668f07accb65efedd4f

bus-nonce: rev4032-1796246787
pending-ci: gate

## Round

First round (no previous verdict), full scope, from a detached worktree at d5a26c4daff19847f8f4a668f07accb65efedd4f. Roles diff merge-base...origin/main under dev/governance/roles/ is empty, so the contract is current.

## Evidence

- RESULT mutation: 10 mutants applied to `git archive` copies of the head, each run against its file's own self-test; 10 KILLED, 0 survived. Two null controls (the unmutated copy) pass: cloud_dispatch 194 checks, 0 failed; handoff_push 7 checks, 0 failed. The killed mutants are the PR's named mut:tgcase, mut:tgtwo, mut:cdtwin and mut:hptwin, plus `ref_topic` without `.lower()`, `branch_of` reverted to the raw id, the design topic reverted to `group_id`, and three of the reviewer's own: `seat_refs` returning only the dispatch ref, `held_ref` ignoring the two-spellings refusal, and `held_ref` resolving against no held refs. The failing check names are in ev/mutants.txt.
- RESULT self-tests at head: topic_grammar.py ok (the case-sensitive git arm ran; there is no folded directory on this host, as the body says); roster_lib.py 126 checks, 0 failed (ev/selftests-quick.txt).
- RESULT both ends (carry 0), with the reviewer's own harness ev/carry0_harness.py (an origin holding `design/<spelling>`, read by `cloud_dispatch.design_tip(repo, "R10-BIG")`): base `r10-big` MISSED and `R10-BIG` FOUND; head `r10-big` FOUND and `R10-BIG` FOUND (null control). This matches the body (ev/carry0.txt).
- RESULT class: the body's enumeration rule re-run at base b622014654 returns 20 sites (ev/class-rule-base.txt). Each one is either closed in the diff (cloud_dispatch design_tip / design_approved / round_context / design_line / refusals / verdict read, `roster_lib.branch_of`) or dispositioned in the body. The reviewer spot-read the dispositions: orchestrator_tick.py builds `have` lower-cased from `refs/heads/design/*`, and owed_watch.py compares `r.lower()`. Both are case-insensitive readers, as the body says. No seat is left open.
- RESULT import consumers: roster_lib.py now imports topic_grammar.py. Every tracked copy or restore of roster_lib.py also brings topic_grammar.py: the pr-contract.yml and governance.yml restore lists, the pr_args.sh snapshot, the prepr.sh carry_line arm, the pr_args.sh glob copy and hooks_setup.py's copytree. There are also copies of pr_cap.py / merge_train.py without roster_lib.py (pr_args.sh arms; train.sh:158; merge_pr.sh:352), but those predate this PR and are not changed by it.
- RESULT fail-closed: handoff_push.sh sets `pipefail` (line 10), so a failed `git ls-remote` reaches the `*)` REFUSE arm rather than passing as "no twin".
- RESULT figure (census): re-run at 2026-12-02T21:40Z: `topic_grammar.py census` prints 4 colliding sets over 17,843 ls-remote lines, and the body's independent awk count also prints 4 (ev/census.txt). The body's 6 included the two R11-OUTSIDE-HYBRID-SOURCE pairs, which are not on origin now. The two instruments agree at both times.
- RESULT merge with main: `git merge-tree --write-tree origin/main d5a26c4` rc 0 at origin/main 7c9ffb609d. No conflict.
- RESULT VERSION, manifest version, RELEASE_NOTES heading and tests/golden: untouched (empty three-dot diff stat).
- RESULT archscore: body `dS +0.0000 NULL`; no budget file moved, so no metric movement needs earning.
- CI: merge_train.py classify polled from 21:39Z to 22:09Z, every ~75 s. Every run printed `WAIT d5a26c4daff19847f8f4a668f07accb65efedd4f pending: gate red: none` (ev/classify.log). The review is complete, so this returns with `pending-ci: gate`.

## Red checks

- governance / policy-docs is in the owed-reds set. The body answers it as inherited from main, on the machinery ratchet's target. The reviewer checked that: at the base b622014654, `machinery_ratchet.py --check` with base = head = b622014654 prints `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca)`, and the head prints the same line against that base (ev/policy-docs-red.txt). The red is inherited, not introduced. Current origin/main 7c9ffb609d has been re-anchored and passes (`ok target nonproduction_merges 452 <= 454 + band 5`), so the train's re-proof on current main should not carry this red.

## Notes

- Note: figure: the body quotes 6 colliding sets at render time and `454 ... 295 merge(s)` for the ratchet. At review time these read 4 sets (origin has moved) and 453 / 296 at base b622014654 (the body measured them at an earlier main). The direction and conclusion are the same in both cases. These are paperwork notes, not blocks.

## Findings

- The carry-0 both-ends figure in the body was taken with an out-of-tree one-off harness (`$SCRATCH/harness.py` sha1 f22005f9b588). The reviewer rebuilt it as ev/carry0_harness.py and reproduced the figure at both ends. The in-tree cloud_dispatch self-test check "a design ref the designer pushed in the id's case is read through the lower-case composition" pins the same behaviour, and the cdheldcompose mutant kills it. Carry: dismissed: behaviour pinned by an in-tree self-test check; reviewer's rebuild is in ev/
