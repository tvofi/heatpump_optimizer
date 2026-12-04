Fix review: merge e79ea026d6464aa5e381c197b1a2e895a5c51f18

bus-nonce: 23d53a9035106aa8d7620b3854d614ff
pending-ci: gate

## Findings

- None open. All three findings from the prior verdict (blocked b8d6ae0b31 ci-red) are resolved; see Evidence.

## Friction

- A session tool wrote `.git<newline>/hpo-unread.json` (3 bytes, 15:32Z, during setup) into the checkout root, through a git-dir path that ends in a newline. The stop hook then asked on every turn for it to be committed. I declined, because this seat writes only its probe ref. Carry: dismissed: a cloud-session artifact outside this PR's diff, no stage of this PR to receive it

## Evidence

- Head reviewed: e79ea026d6464aa5e381c197b1a2e895a5c51f18 (ev/HEAD.txt). This is a delta review (tvofi 2026-11-09) from the blocked head b8d6ae0b3179a567ae41866c49a2279086a0f6c7. It is round 2 for this seat. The PR's head SHA on GitHub and the body's `## Head` both name e79ea026d6.
- The delta (`git diff b8d6ae0b31 e79ea026d6`, ev/delta.diff) is 1 file and 1 line: the comment at tests/features_plan.py:2519, where `;` becomes `.` and the next clause gains a capital letter. e79ea026d6 has the parents b8d6ae0b31 and d7169cc581, and d7169cc581's own parent is b8d6ae0b31. No main merge is in the delta, and the merge base is still e5428f39dc17. No `custom_components/` line moved, so the review does not widen.
- Prior finding, the Block `ci-red` (tests/doc_claims.py refused the comment at tests/features_plan.py:2517): resolved. At this head, `python3 tests/doc_claims.py` prints `ALL 449 checks PASSED`, rc=0 (ev/doc_claims-head.txt). At b8d6ae0b31 the same command printed `1 of 449 checks FAILED` (the prior verdict's ev/doc_claims-head.txt), which serves as the null control.
- Prior finding, `Note: root-cause-unanswered: tests / mutation at b8d6ae0b31`: resolved. The body's `## Red checks` now answers that run (job 144260223181) as the scheduler's budget refusal (nothing was measured, so no site was measured surviving). It quotes the ratchet line at 1072 against 1072. Its answer for tests / doc_claims names state (b) and the existing cheaper detector. I check that the trigger is answered, not the answer itself (fix-review.md step 11).
- Prior finding, `Note: stale-figure`: resolved. The body now reads `ALL 103 FEATURE CHECKS (PLAN SEAM) PASSED` at b8d6ae0b31 and d7169cc581. It also says `tests/doc_claims.py ALL 449 checks PASSED` at d7169cc581, and that 923ee14e85 reddened it in between. I re-derived both at this head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 103 FEATURE CHECKS (PLAN SEAM) PASSED`, rc=0 (ev/features_plan-head.txt).
- Mutation proof: the delta writes no production line, so it draws no mutant. My six mutants from the prior round stand on unchanged production code (verdict/4037 at 32778c7eb7, ev/mutants.log). So do its finder's-harness both-ends rows (Haswell only). I did not re-take them here.
- `python3 tests/structure.py` at the head prints STRUCTURE RATCHET PASSED (ev/structure.txt).
- Merge: `git merge-tree --write-tree origin/main e79ea026d6` exits 0 against origin/main 69c36b44489d (ev/merge-tree.txt). The head is behind main and merges cleanly.
- `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so this contract is current. The three-dot `--name-only` over VERSION, RELEASE_NOTES.md, the manifest and both claim files prints nothing.
- Owed-reds set: ev/owed-reds.txt. `tests / nightly-status` is red in the packet digest, but it is outside that set and answers nothing.
- CI: `merge_train.py classify e79ea026d6 --pr 4037` printed `WAIT e79ea026d6464aa5e381c197b1a2e895a5c51f18 pending: gate red: none` on every poll from 15:35Z to 16:05Z, about 90 s apart (ev/classify-log.txt). That is about 30 minutes, so this verdict goes out with `pending-ci: gate` and the relay posts it only once CI is green at this head. No owed red was read at this head while I polled.
