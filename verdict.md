Fix review: merge 0f46a254c5cdd7ec261420255df9d6511efdb7ab

bus-nonce: 0e84b28b5f334a9d2de6fb080d7e3fbb
pending-ci: gate

Round 1 (first review; no `--reviewed-head`).

## Evidence

- RESULT head: measured at 0f46a254c5cdd7ec261420255df9d6511efdb7ab, the head the body and the dispatch name (ev/HEAD.txt).
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` prints nothing, so the contract is current.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 with tree 3b9bd7062716948fb05c0c7376e7cd2554b78703, so there is no conflict (ev/merge_tree.txt).
- RESULT scope: 10 files under dev/audit/config, dev/audit/rca and dev/programme/delivery. Nothing touches custom_components/, tests/, .github/, a claim file, VERSION, the manifest or RELEASE_NOTES.md (steps 4, 5).
- RESULT mutation (step 1): the diff writes no production line, so no mutant applies, and the body says n/a. The committed scripts are the record's evidence instruments. The RCA seat built them; they are not the finder's harness, and that is disclosed in the record (step 9).
- RESULT fold_status re-run: `fold_status.py` at the baseline 92d38ecb64 and at fa284cd457, against D3-FOLD.json from e8aefbb452, reproduces both committed .out files byte for byte: inventory 7768/8245, unpinned 2165/1392, FOLD unpinned 398/301, killed_by guard_pins 61 and features 23, ambiguous 3/9, not-generated 7 (ev/fold_status_*.rerun).
- RESULT drain_replay.out arithmetic: the per-run columns sum to 55 shards, 325 killed, 569 lives, 16 split, 1 timed out, 3488 not run and 11951 min. That gives 911 driven and 13.1 min per driven site; 569/911 = 0.625. Derived figures check out: 1392 x 13.1/60 = 304 h; 8245 x 13.1/60 = 1800 h; 1456/11 = 132 min a night; 0.57 to 0.625 x 1392 = 793 to 870. The first night is 18 killed of 45 driven, the last 26 of 74. The 16 split anchors equal the split column.
- RESULT 77/147 cut: the FOLD first-printed counts are cumulative over runs. They reach 77 after run 44432094532, whose head committed 2026-11-18T22:04Z, before the 2026-11-19T08:30Z cut; the next head is 2026-11-19T17:16Z. They reach 147 after run 45731557683 (head 2026-11-25T21:38Z), before the judge a826f55f8c, committed 2026-11-26T08:59Z; the next head is 2026-11-26T23:35Z. The 163 total matches. Runs are dated by their head commits, a lower bound on creation time, because no run-listing API was used.
- RESULT other figures: the index lists 14 runs (one with 3 shards, 13 with 4). `git log --grep='ci: record nightly kills' --since=2026-10-04 origin/main` counts 71. `fold_ledger.py check` at the head reports 0 violations, and bugclasses.json parses.
- NOT RE-DERIVED (step 8): DISTINCT 437, REPEAT 111, FLIP 1, the 762 distinct driven sites, the 163 overlap itself, and the PIN NOT REPRODUCED counts (2, 2, 2, 6). These need the 55 shard logs, which are not in the tree. This seat's `gh` is search-only, so I read the replay's logic and did not run it. 569 − 437 = 132 > 111 is consistent with the code, because same-night duplicate identities count as distinct and not as repeats.
- RESULT CI: I polled `merge_train.py classify 0f46a254 --pr 3952` from 20:10Z to 20:41Z (ev/classify.log), and every run printed `WAIT 0f46a254c5cdd7ec261420255df9d6511efdb7ab pending: gate red: none`. The verdict is returned with pending-ci, and the relay posts it only once this head is green.
- Red checks: none on the head at review; owed-reds set is tests / mutation, tests / typing, validate / validate-hacs.

## Findings

- Note: null-control: non-blocking. the record's section 5 null arm ("record cleared before every night: 0 skips, 0 flips") cannot be anything but 0, by construction of `replay(..., clear_each_night=True)`. `seen` is emptied before each night and only grows after it, so the arm separates nothing in the data. The countermeasure group's offline fixture demonstration, which the record already says that group owes, has to supply a null control that could have failed. Carry: dismissed: no live group receives it. #3755's owner R11-SEAM-tests takes no carry, and R11-RCA-CLASS-I1 is this PR's own group. Proposal P-R11-RCA-CLASS-I1 has no roster group until round-end triage, which rules on the proposal and its demonstration
- Note: figure-key: non-blocking. drain_replay.py matches a fold row to a drain identity by (file basename, old text, operator family), with no mutant text. fold_status.py also keys on the mutant text. Two operators of one family on one line, or two files sharing a basename, can therefore count as one hit, so 163 and its 147/77 cuts are upper bounds under that key, not exact. The cost test's lower bound (77 box-hours) inherits this. Re-key on the operator when the countermeasure group rebuilds the replay. Carry: dismissed: paperwork on a frozen record that changes no conclusion, since the cost test holds at 0 box-hours of the finder term; no live group receives it (see the item above)

## Friction

none
