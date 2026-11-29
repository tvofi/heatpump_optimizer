Fix review: merge a43ab8657973c711bf862094ee57f12d8251318a

bus-nonce: 63d1de5ed1c9cd1838f48710d6724e0e
pending-ci: gate

This is round 5 of #3956. Verdicts 84fccb2f55 (362356a680), e3365bbbe4 (8a72d142a4), 32a15ae2db (12c87ed6ff) and d864ae9826 (7f41ba584d, review/3956 e89f62ec5a) came before it. I reviewed head a43ab8657973c711bf862094ee57f12d8251318a, base b34a7a2386, and the body names it. `review_carry.py 7f41ba584d a43ab86` prints FRESH-REVIEW. The round is its delta, `git diff 7f41ba584d a43ab86`: two files, tests/case_select.py (`_write_mod`) and dev/audit/harnesses/ci3885_sampling.py (the baseline control). There is no main merge and no production or gate file.

## Prior block (d864ae9826)

- Item 1 (stale cs_mod bytecode) is resolved. With bytecode on, `env -u PYTHONDONTWRITEBYTECODE python3 tests/case_select.py --self-test` in venv-ci's python 3.14.7 printed `PASSED (61 checks)` on 5 of 5 runs. With bytecode off (`PYTHONDONTWRITEBYTECODE=1`) it printed PASSED on 1 of 1 (`ev/selftest.txt`). The same command printed `2 FAILED (61 checks)` on 4 of 4 runs at 7f41ba584d (d864ae9826 `evidence/selftest.txt`).
- Mutation: I deleted the `unlink(missing_ok=True)` line in `_write_mod`. With bytecode on, 3 of 3 runs printed `2 FAILED (61 checks)`. Two runs failed the "sampled: a FULL|SCOPED plan over a failing span" pair, and one failed the "CLI: run --sample ..." / "CLI null: ..." pair from the restore race. These are the same two row pairs the body reports (`ev/mutant_unlink.txt`). Restored, the tree is clean.
- Item 2 (no baseline control) is resolved. Under the same mutant, with the caller exporting `PYTHONDONTWRITEBYTECODE=1`, `ci3885_sampling.py mutants` printed `BASELINE RED: the unmutated self-test exits 1 with 2 failing: [...]; no kill is counted over a red baseline` and exited 1. So the arm strips the variable and refuses to count kills (`ev/mutant_unlink.txt`). At the head it prints `BASELINE: the unmutated self-test passes` and `MUTANTS: 23 of 23 killed`, rc 0 (`ev/harness_mutants.txt`).
- The earlier blocks still hold settled at this head. The prior reviewer's driver `rev_mutants.py` (sha1 89229ebfb96497e6bd358a90437462f0e26e077d, from d864ae9826 `evidence/`) prints 7 KILLED and 0 SURVIVED with bytecode on, now over a green baseline (`ev/rev_mutants_bytecode_on.txt`). `ci3885_sampling.py routes` prints `ROUTE MUTANTS: 3 of 3 killed`, rc 0 (`ev/routes.txt`).

## Red checks

- `merge_train.py classify a43ab86 --pr 3956` printed `WAIT ... pending: gate red: none` on every run from 17:32 to 18:02 UTC, 30 runs at about 60 s intervals (`ev/classify.txt`). No owed red is concluded at this head, so no answer is owed yet. When the review packet was rendered, `tests / nightly-status` read failure, but it is not in the owed-reds set (`ev/owed-reds.txt`). The prior owed red, `tests / fast (3.14)` shard 1/4 at 7f41ba584d, is answered in the body's `## Red checks`. Its cause is item 1, now fixed and mutation-proven above. The process state given there is (c): the fixer's shell exported `PYTHONDONTWRITEBYTECODE=1`. The countermeasure is the harness's environment strip, and I demonstrated it above.

## Evidence

- RESULT setup: `cloud-setup.sh --check` OK. `role_pack.py render fix-review` rc 0. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty. review_packet printed `REFUSE introduced-red: unreadable` because instrument-self-tests was in progress at render, so I re-read the live state through classify, as above.
- RESULT merge: `git merge-tree --write-tree origin/main a43ab86` exited 0 (`ev/merge-tree.txt`).
- RESULT version: the three-dot diff from b34a7a2386 touches no VERSION, manifest, RELEASE_NOTES.md or tests/golden/ path (grep rc 1).
- RESULT harness: the finder's harness is none. This is an owner-ruled CI item (#3885 item 2). `ci3885_sampling.py` is the fixer's own instrument, so I disclose it as the builder's. Its `mutants` arm now carries a baseline control, which I demonstrated firing under the unlink mutant.
- RESULT forward-carry: `dev/programme/carries/carry-3885.json` is at the head, and its item 2 entry states its null control and a re-measure instruction. carry_audit in the packet: 3 routed, 0 unrouted.
- Figures not re-derived, because this round's delta moves no line that `plan` or `run` executes: the census, the 252/65 span table and the 612.6/588.2/619.6 s wall times. I did not re-run `tests/entities.py` whole either: CI's `tests / fast (3.14)` is the authority on it at this head and is still pending (pending-ci above).
- RESULT head-moved: at the probe push the branch tip was ce7aa7ceb0e3a391aeb5590e266e2403c3782b71, merge-main.yml's "ci: merge main" of main 7095f4ac45 (#3870, #3949) onto a43ab86. `review_carry.py a43ab86 ce7aa7ceb0` printed `CARRY` (0 of 1 branch-only commits are non-merge; `ev/review_carry_ce7aa7.txt`). So this verdict attaches to a43ab86 and carries to ce7aa7ceb0 under C4. An earlier run, before I fetched main, printed FRESH-REVIEW. I did not re-run this review's measurements at ce7aa7ceb0. The PR's own diff moves only in `tests/case_closures.json`'s `files` header list. There the git-resolved merge places main's new `fault_log.py` after `flow_anchor.py`, not in sorted order, and both files are listed (611 entries). CI at ce7aa7ceb0 grades that merge.
- Policy: the tests.yml `HPO_CASE_SEED` line is a gate-file and policy change. It needs the owner's approving review before merging, and that approval is not this seat's to give. The PR is still a draft.

## Findings

- Note: re-cut-owed: this is round 5. fix-review.md says a re-cut is owed from the fourth round, and the round-4 verdict d864ae9826 said so too. This delta settles every prior block with a 25-line test-fixture and harness repair, and no review of it found a defect in `plan`, `draw` or `sampled`. Whether to re-cut anyway is the dispatcher's call. Carry: dismissed: a dispatch decision for the orchestrator, recorded here, not a defect this PR could settle

## Friction

none
