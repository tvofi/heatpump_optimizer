Fix review: merge 8cf09735323a09c7da96f2a68b0f292031561e25

bus-nonce: 0836ccfc246f77934a6681e8f20bba18

## Summary

Round 1 (first review, full scope). The diff is one JSON value: `tests/features_frozen_budgets.json` `lines` 104695 -> 105273, plus the delivery row `dev/programme/delivery/3946.md`. The new value is exactly `tests/features.py`'s line count at the head and at current origin/main 6050fc1ffa (105273 at both). `spans` and `seam_pins` are byte-identical to the base. A fresh `features_freeze.py --record` at the head reproduces the committed manifest with no diff, so it was not hand-edited. The raise records lines that were already on main (#3925, #3934, #3883). The diff adds none to `tests/features.py`.

## Evidence

- RESULT freeze-head: `python3 dev/audit/harnesses/features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze_checks.txt).
- RESULT mutation M1: `lines` 105273 -> 105272 prints `lines: tests/features.py has 105273 lines, above the 105272 ... records` / `FEATURES FREEZE: REFUSED (1 refusal(s))`. The manifest's only moved number is tight to the measured file, so it is earned by the measurement, not by a loose instrument (step 14).
- RESULT null control: main's manifest (104695, from a59a1b0d9a) on the head tree prints `FEATURES FREEZE: REFUSED (1 refusal(s))`, which is the refusal main's `tests / fast` red printed.
- RESULT re-record: `features_freeze.py --record` at the head leaves `git diff --stat` empty.
- RESULT merged with current origin/main 6050fc1ffa (a local merge in a detached worktree): `FEATURES FREEZE: HOLDS (0 refusal(s))`. `git merge-tree --write-tree origin/main <head>` rc=0, tree d99030a6a0 (ev/merge_tree.txt).
- The body's figures re-derived with `git show <ref>:tests/features.py | wc -l`: #3940 head a30b4c9bb1 = 104695; 98541868ad = 104825 (+130); ac9045c223 = 104990 (+180/-15, net 165); a59a1b0d9a = 104990; b0a4ae22de = 105273 (+291/-8, net 283); head = 105273 (ev/figures.txt).
- The three-dot diff touches neither VERSION, the manifest version, RELEASE_NOTES.md nor `custom_components/` (0 diff lines). The roles diff against main is empty, so this contract is current.
- Raise payments: I judged all three. Moving the 295 (now 578) recorded lines into seam scripts would split existing spans' tests and need a new closure, a ci_budgets raise and ledger re-keys, which is larger than this raise. Netting the lines out would delete working tests. A revert would remove a sound freeze. I found no payment that improves the code at hotfix size: the lines this records are on main already, and the raise undoes no ratchet the freeze ever enforced on them. `budget-raise-gate / budget-raise-gate` is success at the head (job 141163267740).
- Steps 2/3/6/9: there is no finder harness. The finding is main's own red `tests / fast` check (job 141046932402), and the freeze check is that check's instrument, run above at both ends. The class is one seam: the only freeze manifest is `features_frozen_budgets.json` `lines`, and the `spans` condition did not fire.
- Not re-derived: `tests/entities.py` cannot run in this container (`ModuleNotFoundError: homeassistant`, ev/entities_merged.txt). I cite CI's `tests / fast (3.14, 1/3|2/3|3/3)` success at this head (jobs 141162873981, 141162874152, 141162873739). I also cite `Architecture score: dS +0.0000` from the body, from CI's `arch-score / arch-score` success (job 141162872720), and did not re-run it.
- CI at this head: `merge_train.py classify` prints `RED 8cf09735323a09c7da96f2a68b0f292031561e25 pending: none red: gate` (ev/classify2.txt, ev/classify3.txt, 00:06 UTC). The only red required context is `gate` from run 46192610774 (job 141163267748, event `pull_request_review`). That run's two gate runs from `pull_request` events, 46192548339 (job 141162874146) and 46192549674 (job 141162490740), are success at this head. Every test, governance, codeql, hassfest, validate, pr-contract, arch-score and budget-raise-gate job at this head is success. `tests / nightly-status` is red but is not in the owed-reds set, so it is not answered here.

## Red checks

- `gate` (job 141163267748; it is in `merge_train.py owed-reds`, ev/owed_reds.txt). It prints `FAIL tests: no run at this head judged base 'main'`. That run's prelude, on the `pull_request_review` event, planned `FAST_SHARDS ["1/4","2/4","3/4","4/4"]`. The head's tests run 46192548339 ran `fast (3.14, 1/3..3/3)`. So `tools/ci/gate.py` (line 252) finds no source run carrying the 4-shard job names it requires. This is the review-event gate fault already recorded on #3948's merge comment as proposals P-gate-shard-mismatch and P-review-event-gate-no-base-run. The fault is in CI machinery and is independent of this diff. The cheapest detector is the gate itself; no cheaper detector exists before the handoff (root-cause-unrecorded on this PR, recorded under those proposals).

## Findings

- The required `gate` goes red on `pull_request_review` events, because the review-event prelude plans a different fast-shard count from the head's `pull_request` run, and `gate.py` requires its own run's shard names from the source run. A merge of this PR needs the same handling #3948 got. Carry: dismissed: already carried as proposals P-gate-shard-mismatch and P-review-event-gate-no-base-run (#3948 merge comment); an instrument fault outside this diff

## Notes

Note: stale-body: `## Red checks` names `tests / fast (3.14, 1/4)` for main's red at a59a1b0d9a. That was the shard plan then, and it is not a defect of this head.
