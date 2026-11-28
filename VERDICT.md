Fix review: blocked 78d4d9d03a0ddc921a3d7d1d11a7292374714afb ci-red: required gate and tests / fast (3.14, 1/4) red at this head, inherited from main b0a4ae22 (tests/features.py freeze), not this diff

bus-nonce: 39a71e6b4d9648fb8ef8572941ae922d

## Block

- `merge_train.py classify 78d4d9d03a0ddc921a3d7d1d11a7292374714afb --pr 3949` exits 1: `RED 78d4d9d03a0ddc921a3d7d1d11a7292374714afb pending: none red: gate` (ev/classify.log, ev/classify.txt). C8: a red head takes no merge verdict.
- The red is not this diff's code. `tests / fast (3.14, 1/4)` (job 141093622307, run 46180854614) fails `tests/entities.py` with 3 of 2801 entity checks, all on the tests/features.py freeze: `tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records`. At the merge base b0a4ae22 (origin/main's tip) `git show b0a4ae22:tests/features.py | wc -l` = 105273 and the manifest's `lines` = 104695: main fails the freeze before this PR. The two-dot diff base..head touches neither file (it is only dev/programme/delivery/3949.md, merge_train.py, train.sh). `gate` is red as a result: run 46180854614's gate says `FAIL run(s) [46184327597] at this head are still being judged`, and run 46184327597's gate says `FAIL prelude: failure` (its prelude deferred to run 46180854614). Carry: dismissed: evidence, not a finding; main's red, the orchestrator's to repair on main
- What clears it: main's freeze repaired (features.py netted down to the manifest, or the manifest raised through budget-raise-gate); after that, re-dispatch on the re-run head. The code review below is complete and found nothing blocking. Re-dispatched at a head whose own diff is unchanged, only the CI read needs re-taking. Carry: dismissed: main's own red, repaired on main by the orchestrator; this PR neither caused nor can fix it

## Red checks

- `tests / fast (3.14)` and `gate` are in the owed-reds set (ev/owed-reds.txt). Answer: inherited from main. The cause is main at b0a4ae22, where the freeze manifest (written by #3940, a59a1b0d) is below the features.py line count that later merges left. No cheaper detector belongs to this PR: `tests/entities.py` on main's own push is the detector, and it is main's to fix. Note: body: the body's `## Red checks` reads none. Not a block (C5). Carry: dismissed: evidence, not a finding; the red is main's, answered here
- `tests / nightly-status` is red and not in the owed set: nothing is owed.

Round 1 (first review; full scope). Reviewed from detached worktrees at the head 78d4d9d03a0ddc921a3d7d1d11a7292374714afb and at the merge base b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 78d4d9d03a0ddc921a3d7d1d11a7292374714afb` exit 0, tree 6ba479e5a796a6574f56ebaa15a32433d049309a; the merge base is origin/main's tip b0a4ae22de (0 behind).
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty: the contract read is current.
- RESULT self-test: `merge_train.py --self-test` 850 checks, 0 failed at the head; 841 checks, 0 failed at the merge base (ev/selftest-head.txt, ev/selftest-base.txt). `train.sh --self-test` ok at the head. The body's 841 -> 850 re-derived.
- RESULT mutants (my own driver: import merge_train, run `_skip_readmit_self_test` alone, `python3 -B` so a same-size mutant never reuses stale bytecode; ev/mutants.txt): KILLED READMIT_ON_GREEN not joined to READMIT_SAME_VERDICT, the GREEN test off, the carry test inverted, HeadRed's class on any TIMEOUT-containing red, land's HEAD_MOVED dropped, `--only` ignored, `is_sha` guard off, the fetch deleted, `classify_cmd(..., True)`, the same-verdict match removed. The pre-flight-park branch neutralised survives the new test alone but fails the existing carries 3/18 and carry 19 checks in the full self-test (ev/mutants-full.txt), so it is pinned. Survivors are under Findings.
- RESULT instrument: the real `review_carry.py 5135ba52 78d4d9d03a0ddc921a3d7d1d11a7292374714afb --main origin/main --verdict-only` prints CARRY, rc 0 -- the flags and exit codes `readmit_refusal` relies on exist at the head (exit 0 CARRY, 1 FRESH-REVIEW, 2 cannot decide).
- RESULT class enumeration: the body's grep over production lines (before `def _self_test`, line 5223) returns exactly the three `Stop("approve", "head moved...")` sites (2917, 3110, 3452, each now HEAD_MOVED), the two `raise HeadRed(` sites (3394, 4254, classed in HeadRed itself) and `settle`'s `"TIMEOUT" in red` (4501, a proof-level stop, dispositioned in the body). A wider grep (ev/enumeration.txt) also returns `pre_approval_refusal`'s "the head moved" (3013, a logged pre-approval refusal, not a skip record) and add's HEAD MOVED (1758, refuses an add, not a skip): neither is a seam of this class.
- RESULT drain: `already_held` is called at 1833 (add) and 4834 (`queue_take`); the drain reads only the spool, which only `train_add` writes after `readmit_refusal`, so a READMIT_ON_GREEN skip cannot rejoin without the live re-read; a head moving after the re-read meets land's own head check and HEAD_MOVED.
- RESULT figures: `tests/structure.py` STRUCTURE RATCHET PASSED; `closure.py select` MODE: SCOPED -- 2 script(s) run, 32 scoped out; `archscore score.py --diff` dS +0.0000 NULL (ev/figures.txt). All three match the body.
- RESULT release fields: VERSION, the manifest, RELEASE_NOTES.md and tests/golden untouched in the three-dot diff; no claim file touched, nothing drifts (no production solver path in the diff).
- RESULT head: the body's measured head 5135ba52 carries to 78d4d9d03a0ddc921a3d7d1d11a7292374714afb (review_carry CARRY above; the delta is a main merge and the delivery row).
- RESULT reds: owed-reds set saved at ev/owed-reds.txt; `tests / nightly-status` (failure in the packet digest) is not in it and is owed nothing. CI state: ev/classify.log.
- Note: harness: no finder's harness exists (a proposal measured on train 2's log, not an audit finding); `_skip_readmit_self_test` is the fixer's committed instrument and is disclosed as such in the body.

## Findings

- Surviving mutant: in `Train.readmit_refusal`, `code, line = None, s.why` (the fail-closed branch when `live_classify` raises Stop) changed to `code, line = 0, s.why` survives the full self-test (850 checks, 0 failed): an unreadable classify would re-admit instead of refuse. Not a block: the entry still meets the train's own at-head CI wait (HeadRed) and head check before any approval or merge, so the mis-admit cannot land a red or moved head. Carry: dismissed: the train's at-head CI wait and land's head check re-read the head before any approval, so the unpinned branch cannot merge an unverified head
- Surviving mutants: dropping `cls=HEAD_MOVED` from the carried-approval (2917) and mandate-approval (3110) stops survives; the body discloses both, and the failure mode is today's behaviour (the skip stays ALREADY until a new verdict). Carry: dismissed: disclosed in the body; a survivor restores the pre-PR behaviour, no unsafe admission
