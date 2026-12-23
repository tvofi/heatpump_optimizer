Fix review: merge 1b20c91bcd978a9eee929cf208cd6443942482a3

bus-nonce: 608c0a0d7847306f11f56f57ddb91be0
pending-ci: gate

## Summary

First round, full review. The change does what card E12-ROUND-METRICS asks: the baseline read is host-independent, and the producer fetches every job listing of the window, concluded main push runs first. The harness is the PR's self-test plus this reviewer's own mutants and live listing; the card names no finder's harness file.

## Evidence

- RESULT mutation proof: this reviewer's `ev/reviewer_mutants.py` ran 24 edits and the base code through the self-test's own mutant entry point. The inert edit survived. The base code fails 12 named cases, one per new behaviour. Restoring the 400 cap, dropping the sort, the retry, either exception family, the split, or the exit 1, and reverting BASELINE_ERE at line 330, are each killed by the case named for them. An earlier run of this harness killed its inert edit (a copy without tests/ and .git) and was discarded.
- RESULT built-in mutants: `round_metrics.py --self-test` is ok with mutants, 62 killed, 66 cases at this head.
- RESULT live listing (`ev/live_listing.log`): over six days the API reported total_count 1180. The unsplit query returned 1000, and `_list_runs` returned 1180 unique runs with no note. Control: a one-day window under the cap (374) made one query and no split.
- RESULT figures re-derived: grep count 1154; round_baselines(11) resolves 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 and round 99 is empty (in this shallow clone the commit had to be fetched first). The scorecard, token_ledger (32 passed), loop_ledger and tmp_paths checks read as the body states, and the structure ratchet passes.
- Not re-derived: the zero count on Apple git (this host runs git 2.43.0 on Linux; the self-test pins the pattern text instead), the body's `mutant_run.py` runs, and its prepr, ci_predict, ref_privacy and closure-select lines. The arch-score figure is taken from CI's green arch-score.
- Class read: the body names no enumeration rule. The card states two separate defects of one file, not several seams of one. A sweep of `git grep -E` callers in tools and tests (`ev/checks.log`) returned no other caller whose inline pattern holds a Python-only escape, and the two callers with a named pattern hold none either.
- Exit 1 on a partial ledger makes beat_jobs.py skip that day's scorecard report. At base a failed listing already did so through a traceback; only the over-cap case is new, and the digest now names it. Listings cached before a stop are kept, so the next pass resumes.
- Merge: `git merge-tree --write-tree origin/main` is clean; main has not moved the touched files, their readers or the role contracts since the merge base. VERSION, manifest, notes and claim files are untouched.
- CI: `classify --pr 4868` prints `RED 1b20c91bcd978a9eee929cf208cd6443942482a3 pending: none red: gate`. The newest gate run was cancelled at 08:49Z in the owner's queue drain. An earlier gate run at this head concluded failure at 08:36Z with `FAIL run(s) [51255718348] at this head are still being judged; their gate decides`, and that run is one the drain cancelled. No lane at this head concluded a failure of its own; governance / instrument-self-tests, tests / mutation and arch-score are green.
- The stand-in result refs/heads/ciproxy/4868-1b20c91b is `VERDICT: STOPPED`, 30 of 57 planned self-test steps run, all rc=0. It is not a PASS, so nothing here stands in for the gate.
- Note: root-cause-unanswered: the body's Red checks section reads none while `gate` is not green at this head; the cause is the cancellation above.

## Findings

- The self-test does not pin the query parameters: dropping `status: completed` from either listing query, or `filter: all` from the job query, survives. Both are present at this head and the live listing matched total_count with them. Carry: dismissed: correct at this head and two of the three lines predate the PR; a test gap, not a defect
- A rate limit arriving after an earlier per-run failure in the same pass is untested: replacing the return with a break, or dropping the failed count from the note, survives. Carry: dismissed: the code at this head returns at once and counts both; the mutant costs at most one extra pass over the failed runs
- Three more reviewer mutants survive as equivalent: discarding the first query's rows (the split re-reads the whole range), flooring a whole-second timestamp, and dropping the is_dir guard. Carry: dismissed: no behaviour differs on real input
