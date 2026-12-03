Fix review: blocked ef15214356d61996b007b072eb76204c3ebe26aa tests-unpinned: confirm exits 0 on a signed-not-posted verdict and every self-test check stays green, which cloud_relay records as POSTED

bus-nonce: 16393747fa99ed2f5a09b9223cd20ed2

## Block

- `confirm_post`'s refused branch (tools/audit/seat/bus.sh:1045 at ef15214356d61996b007b072eb76204c3ebe26aa) prints `BUS signed-not-posted <pr> <commit> <cause>` and `return 1`. Mutant `return 1` -> `return 0` on that line: `bash tools/audit/seat/bus.sh --self-test` prints `252 checks, 0 failed` (ev/mut-snp-rc0.diff, ev/mutants.txt). No check pins the exit code. The poster-refusal arm ("part B: a poster refusal after the signature names the signed tip signed-not-posted ...") asserts only the printed line.
- The exit code is load-bearing. tools/audit/seat/cloud_relay.sh:337 (`confirm_run ... && posted ... || unposted`) and :490 (`if why=$(confirm_run ...); then posted ...`) treat confirm rc 0 as POSTED. So that edit would ledger a refused merge verdict as posted and close it out of the confirm-owed retry. That is the signed-and-never-posted state (carry 2) this PR claims to settle. Before this PR the code returned post_verdict's own rc. This diff wrote the line that now decides it.
- Repair: assert `[ $rc != 0 ]` on the poster-refusal arm, as the read-back arm already does. Then re-run the mutation proof with this mutant.

## Evidence

- Mutation proof at ef15214356d61996b007b072eb76204c3ebe26aa, applied in place in a detached worktree, `bash tools/audit/seat/bus.sh --self-test` per mutant (ev/mutants.txt, ev/mut-*.diff, ev/mut-*.txt):
  - Baseline: 252 checks, 0 failed.
  - The PR's five named mutants, re-applied: mintguard 6 failed, readback 1, handoffgate 3, stageverdict 4. The signednotposted printf deletion is covered by readback-print-dropped (1038, 1 failed); the poster-refusal print was not re-run separately.
  - Reviewer's own mutants: notready-mints (review_gate rc 5 -> 0) 8 failed; moved-not-refused (moved cause never matches) 1 failed; snp-rc0 0 failed, a SURVIVOR (Block above).
- Null control: base a5ce51741d production with the head's self-test prints `bus self-test: 252 checks, 15 failed`, rc 1. The 15 failing arms are the ones the body lists (ev/null-control.txt). The body's figure reproduces.
- The stub format matches the real instrument. merge_train.py classify_cmd at ef15214356d61996b007b072eb76204c3ebe26aa emits `<WORD> <sha> pending: ... red: ... stage: <s> <answer> cause: <cause> reds: <n=c ...>` (head_ready.Answer.suffix). STAGE_WORDS maps ready/pending/not-ready to GREEN 0 / WAIT 3 / RED 1, and approval maps to APPROVAL-OWED 4. review_gate's and post_verdict's sed patterns parse that shape. posted_verdict's not-found texts ("... is confirmed and not posted", "... is not verdict/N's tip ...") match confirm_post's case. Its other texts (unread comments, no bus tip) fall to the "cannot confirm" branch, as the body states.
- Figures re-derived at ef15214356d61996b007b072eb76204c3ebe26aa (ev/figures.txt):
  - Production lines: 1229 at 60bf20fb40 and at a5ce51741d, 1242 at head.
  - `git grep` of HPO_BUS_PENDING|CHEAP_CHECKS|pending_checks at the committed head prints nothing. My first run of it raced the null control's file swap; it was re-run against the commit.
  - closure select: `MODE: SCOPED -- 1 script(s) run, 37 scoped out.`
  - structure.py: STRUCTURE RATCHET PASSED.
  - VERSION, custom_components, RELEASE_NOTES.md and tests/golden are untouched (steps 4 and 5).
  - The body's self-test wall time (93.7 s / 92.9 s) was not re-timed.
- Merge: `git merge-tree --write-tree origin/main ef15214356d61996b007b072eb76204c3ebe26aa` exits 0 (tree 2cc840d22a). Merge base 60bf20fb40. Role contracts have no drift against main.
- Mint sites (class, step 6): bus.sh nonces are minted at 460 (adopt), 888 (dispatch) and 940 (dispatch-handoff). 888 and 940 (with a PR) pass review_gate. adopt records an outside reviewer's finished verdict rather than starting a review; its later post is graded by post_verdict's verdict stage. It is outside the reviewer-mint set the claim quantifies.
- CI: `merge_train.py classify ef15214356d61996b007b072eb76204c3ebe26aa --pr 4068` read WAIT (pending: gate, red: none) at every poll, 22:33 to 22:50 UTC (ev/classify-poll.txt). There is no concluded red, so there is no Red checks answer to owe. This is a blocked verdict, so no pending-ci line is given.
- Round: first.
