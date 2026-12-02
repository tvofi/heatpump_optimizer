Fix review: merge 8f0227deef19a5d3d6bfb96d0f4b501040b70ece

bus-nonce: fa10b209df17af05c66604c722b096e3

Round: delta review (owner ruling, later rounds review the delta only) from the reviewed head e9977fa8baa7863387076139b29b58f12a2636d4 (verdict/3998 9b940ee556, blocked) to 8f0227deef19a5d3d6bfb96d0f4b501040b70ece. The branch-own commits in the delta are 176188c356 (round 2: the card change and the service change), 5b534f8fd8 (a closures row), 4f4bc0a23f (the bot's closures re-record) and ac98b5263d (tests/card_browser.mjs only). The rest is merges of origin/main, and a remerge-diff shows no hand resolution in them. The tree at 8f0227de equals the tree at 42915ff814.

## Prior findings

- Resolved, block (card unscoped on a null entry id). `BoostStrip.press` now returns `this._refused(channel, L("boost.no_entry"))` when `configEntryId` is null, and every call carries `entry_id: entryId`. The all-entries arm cannot be reached from the card. `tests/card.mjs` drives a rejecting `callWS` and a registry entry with `config_entry_id: null`, each for a pill and for +1 h and Stop, and asserts that no call is made, that "starting" is cleared and that the row shows the refusal text. Reviewer mutants (`ev/rev_mutants.txt`): C4, which restores the round-1 spread, reddens all four of those checks. C5, which drops the guard, also reddens all four. C2, the unscoped call, reddens the two scoped-call checks.
- Resolved, note (`_boost_minutes` given nan or inf). `timedelta` errors (`ValueError`, `OverflowError`) are caught and refused with the translated `boost_invalid_duration` before any write. `tests/boost_duration.py` drives nan, inf, -inf and 1e300 for both `duration` and `extend`. Reviewer mutant M15 reddens that check.

## Evidence

- RESULT re-taken at 8f0227deef19a5d3d6bfb96d0f4b501040b70ece: `tests/boost_duration.py` gives `ALL 49 BOOST DURATION CHECKS PASSED` (`ev/boost_duration.txt`). `tests/plan_view.py && node tests/card.mjs` gives `ALL CARD CHECKS PASSED` (`ev/card.txt`). card.mjs needed `NODE_OPTIONS=--max-old-space-size=6144`: at the default heap on this machine it aborts out of memory after its last health check, the same local condition the body records.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 8f0227de` rc 0. origin/main 4a08b5f060 is an ancestor of the head.
- RESULT tests/card_browser.mjs (ac98b5263d): only the `boost_starting` cell gets a `callWS` registry. The new `boost_no_entry` cell has none and renders the refusal row. `tests / browser` is green at the head.
- RESULT CI at the head (`ev/checks.txt`): every required lane is success except `gate`. `gate` job 143375270087 prints exactly one line, `FAIL budget-raise-gate / budget-raise-gate: failure (this run)` (`ev/gate_log2.txt`). The earlier gate run 143328775073 failed on "run(s) still being judged" and is superseded. budget-raise-gate refuses with `no decisive review by tvofi`: there are two RAISE lines in `tests/ci_budgets.json` (`script_runs_per_push` 60 -> 62, `script_runs_full_case_pr` 72 -> 74). These count the new `tests/boost_duration.py`. The body's `## Raise justification` records three payments tried and `Architecture score: dS +0.0000 NULL`, under mandate 6893738184. That red waits on the owner's or the mandate's review, not on code. `tests / nightly-status` is red and is not required.

Note: body: `## Head` calls 42915ff814 "the authored code head". 42915ff814 is "Merge origin/main into PR branch (v10.1.15 stamp)", and the authored code head is ac98b5263d. Paperwork only.
Carry: dismissed: evidence, not a finding
