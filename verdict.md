Fix review: merge 565086d6329810d92f5a98017cc145d00aa6947b

bus-nonce: 02545acb424544ea3107cde2c7ae4608

## Findings

- Note: body-accuracy: the body says the deleted framing sentence "You check that the numbers are real, not that the code looks right" is contradicted by step 15. Step 15 judges architecture and does not contradict that sentence. The payment still holds, because step 8 and step 14 carry the rule. This is carried over unchanged from round 1 and blocks nothing. Carry: dismissed: wording in the body only, and the payment is sound on step 8's carry
- Pre-existing on main: `owner_only_channel.py`'s SCOPES null arm and `check_scopes.py --self-test` fail at origin/main 025e1231ea06937cd3ccfc1f6f82264e136f9465 exactly as they do at this head. classify reads them as INTRODUCED here. The cure is hotfix #4209, which is still open, at head f844ed53. Carry: #4209

## Evidence

- Round 2: a carry-style re-check under the orchestrator's ruling of 2026-12-10 (mandate 6893738184). The previous verdict was blocked at this same head, on probe/rev-4217-02cbfbfb.
- Head: `pulls/4217` reads 565086d6329810d92f5a98017cc145d00aa6947b, the head the earlier verdict reviewed, so the PR's own diff has not changed. The merge base is still 44bcd608243a2333aecde2f6be61460c67f2bc58. `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the role contract used is current.
- Merge: `git merge-tree --write-tree origin/main 565086d6…` at main 025e1231ea06937cd3ccfc1f6f82264e136f9465 exits 0, a clean merge (tree f973f28666531a017b8d2ac43b7eea8578782650).
- Known-unrelated reds, re-run at main's current tip 025e1231 and at the head (ev/occ-main.txt, ev/occ-head.txt, ev/cs-main.txt, ev/cs-head.txt):
  - `python3 dev/audit/harnesses/owner_only_channel.py` exits 1 at both ends, with `RESULT arms=48 failed=1` and `OWNER-ONLY CHANNEL BROKEN: SCOPES null` both times.
  - `python3 tools/audit/check_scopes.py --self-test --repo .` exits 1 at both ends with `SELF-TEST FAILED`. The same three arms are False at both ends:
    - "null control: the live D5 and D6 pass the cap and the line"
    - "the default verdict passes the live scopes"
    - "the default invocation exits 0 on the live scopes"
  - The output files are not byte-identical between the two ends, but the exit codes and the failing arms match. I did not diff the remaining text line by line.
  
  Under the owner's known-unrelated-red ruling (2026-11-28, restated 2026-11-29), these named `governance / instrument-self-tests` reds (steps 25 and 57) reproduce on main, so they are answered as unrelated and do not block. `instrument-self-tests` is not in the `merge_train.py owed-reds` set.
- classify: `python3 tools/audit/seat/merge_train.py classify 565086d6… --pr 4217` exits 1 with `RED 565086d6329810d92f5a98017cc145d00aa6947b pending: gate red: none introduced: 2`. Its only reds are the two INTRODUCED steps above (ev/classify.txt).
- Live check-runs at the head (ev/checks.txt): every check in the owed-reds set has concluded success. The latest `gate` run is success (02:18 UTC); the earlier 01:34 `gate` failure was superseded at the same head. `tests / nightly-status` is failure but is outside the owed set, so it is owed nothing.
- review_packet render refused on `head-ready` because classify was unreadable: its GraphQL head read returns 403 in a cloud session. I re-read the live checks over REST instead. It also refused on `introduced-red`, for the same two steps as above (ev/review-packet-render.txt).
- Diff ruling: unchanged from round 1. The diff is prose only, in `dev/governance/roles/fixer.md` and `fix-review.md`, plus the delivery row. The round-1 figures came from `policy_lint.mjs --budgets` at both ends, and the null control, vacuous_probe PASS, step-14 redundancy and D12 not-reached checks were all done in round 1. None of them can move at an unchanged head and an unchanged merge base, so they carry. I found nothing new.
