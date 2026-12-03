Fix review: merge 7c44add4ec530cbc03c932b1d539bc676c3663a0

bus-nonce: 6bfac91288bad8157ea8fef9ef417ee1
pending-ci: gate

## Evidence

- Round 2 of this PR's review (a re-fire). The earlier verdict (probe/rev-4028-rev4028-, tip 559631e9d6c9) reviewed ead95de and returned `blocked head-moved` under a malformed nonce. Since then the record beat reset the PR onto main after the v10.1.16 stamp (b622014654), so `git diff ead95de 7c44add` is 76 files, almost all from main moving. The PR's own three-dot diff was compared in full instead (ev/diff-7c44add.patch).
- The PR's own diff at 7c44add (merge base 1951a954a9 = origin/main): 3 files, all `dev/programme/delivery/<N>.md`. The #4006 row goes open -> merged `7c9ffb6`, the #4012 row goes open -> merged `186d328`, and a new open self-row is added for #4028. There is no production, test or check code, so no mutation proof is owed.
- Each merged row's SHA and title match the REST API: 4006 7c9ffb6 and 4012 186d328, both merged (ev/api-facts.txt). The #4012 row drops the `(R11-CARRY-MACHINERY-CHECK)` suffix that its open row had. This matches the body's "neutral phrasing for a subject no roster group claimed" and does not make the row false.
- `python3 tests/delivery_status.py` at the head prints `every merge in the window carries a row`, which re-derives the body's one figure (ev/delivery_status.txt).
- `record_row.py --automerge-check --pr 4028` at the head: `AUTOMERGE OK #4028 at (live head)` (ev/automerge_check.txt).
- `git merge-tree --write-tree origin/main 7c44add`: exit 0, no conflict (ev/merge-tree.txt).
- Prior finding, GROUP_TAIL refusing lowercase roster groups: not resolved. `tools/audit/seat/record_row.py:630` is unchanged (ev/group_tail.txt). This head passes the automerge check only because it no longer carries the lowercase-group rows. The finding is re-carried below.
- Owed-reds set: `tests / mutation`, `tests / typing`, `validate / validate-hacs` (ev/owed-reds.txt).
- CI at 7c44add when this verdict was written: `WAIT 7c44add4ec530cbc03c932b1d539bc676c3663a0 pending: gate red: none`, after about 30 minutes of polling. `tests / fast`, `tests / typing`, `tests / browser`, `tests / closures`, `tests / graders-head-copy` and `governance / instrument-self-tests` were still queued or running (ev/classify-7c44add.txt). No owed red has concluded at this head, so no `## Red checks` answer is owed.

## Findings

- `tools/audit/seat/record_row.py:630` `GROUP_TAIL` (`[A-Z][A-Z0-9.-]*`) refuses roster group names that contain lowercase letters (for example R11-SEAM-inputs-freshness, R11-SEAM-learners, R11-SEAM-store-cells). Yet `row_line` writes those suffixes itself, so `--automerge-check` refuses rows its own generator wrote. This finding was carried by the round-1 verdict and is unchanged at this head. Fix: widen the class to the roster's group-name alphabet and add a lowercase-group self-test row. Carry: #3394
- Six delivery rows on main still read **open** for pull requests the API reports merged: #3998 6aee1e5, #4005 4a08b5f, #4007 379a761, #4008 6235032, #4009 95e30c6 and #4011 5b5d86f (ev/stale-open-rows-on-main.txt, ev/api-facts.txt). The round-1 head of this PR rewrote them. The beat then reset the PR onto main after the v10.1.16 stamp, and they now fall outside the `<since>..HEAD` window that `record_row.py --enumerate` plans rewrites over. No recorder run will correct them, and `delivery_status.py` still reports OK, because the window check counts only that a row exists. Fix: plan rewrites for `**open**` rows whose pull request has merged, whatever the window, or have the stamp's flush drain them before it tags. Carry: #3394
