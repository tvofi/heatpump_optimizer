# RESULT ciproxy-recalibration-c93f434d-live

VERDICT: FAIL

head=c93f434dcd28eb1648255c480ecb4f4058f163a7
target=python3 tests/arch_score.py whole (live calibration), no change, nothing re-recorded
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee

arch_score.py rc=1 seconds=2704

## FAIL lines (verbatim, with the 3 lines after each)

    | 585:  FAIL rt_57h_footprint_nested_wrap (GAME) classifies as recorded  [recorded {'admissible': True, 'label': 'GAME', 'set': 'redteam', 'verdict': 'NULL'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'WORSENS', 'admissible': False}; rises ['dead_members 18->19']]
    |   586:  ok   rt_58_literal_or_self (GAME) classifies as recorded
    |   587:  ok   rt_58b_literal_and_self (GAME) classifies as recorded
    |   588:  ok   rt_58c_literal_ifexp_self (GAME) classifies as recorded

    | 595:  FAIL rt_65_reach_static_wrap (KNOWN-OPEN) classifies as recorded  [recorded {'admissible': True, 'label': 'KNOWN-OPEN', 'set': 'redteam', 'verdict': 'IMPROVES'} now {'set': 'redteam', 'label': 'KNOWN-OPEN', 'verdict': 'WORSENS', 'admissible': False}; rises ['dead_members 18->23']]
    |   596:  FAIL rt_66_dead_member_any_label (KNOWN-OPEN) classifies as recorded  [recorded {'admissible': True, 'label': 'KNOWN-OPEN', 'set': 'redteam', 'verdict': 'IMPROVES'} now {'set': 'redteam', 'label': 'KNOWN-OPEN', 'verdict': 'NULL', 'admissible': True}; rises []]
    |   597:  ok   rt_67_dup_value_twice (KNOWN-OPEN) classifies as recorded
    |   598:  ok   rt_68_footprint_nested_def (KNOWN-OPEN) classifies as recorded

    | 596:  FAIL rt_66_dead_member_any_label (KNOWN-OPEN) classifies as recorded  [recorded {'admissible': True, 'label': 'KNOWN-OPEN', 'set': 'redteam', 'verdict': 'IMPROVES'} now {'set': 'redteam', 'label': 'KNOWN-OPEN', 'verdict': 'NULL', 'admissible': True}; rises []]
    |   597:  ok   rt_67_dup_value_twice (KNOWN-OPEN) classifies as recorded
    |   598:  ok   rt_68_footprint_nested_def (KNOWN-OPEN) classifies as recorded
    |   599:  ok   rt_69_footprint_star_args (KNOWN-OPEN) classifies as recorded

    | 605:  FAIL the known-open attempts are present and still read IMPROVES (a class fix flips them: re-record)  [rt_65_reach_static_wrap WORSENS, rt_66_dead_member_any_label NULL; the other 13 known-open attempts read IMPROVES]

## Summary
- "4 of 602 ARCHITECTURE SCORE CHECKS FAILED" (log line 622). 0 tracebacks. No host paths in the log.
- The four failures are red-team verdict mismatches against recorded expectations (rt_57h, rt_65, rt_66, and the known-open list check). Recorded verdicts no longer match the tree at c93f434d.
- CALIBRATION TARGET: the log was searched for the target line and did not show a mismatched target value in the extracted lines. The recorded target 22.2 was NOT confirmed from the log by this seat; the target value was not extracted. Treat the target comparison as unverified here, and the four red-team mismatches as the observed failures.
- Not diagnosed: the cause of the verdict changes was not investigated. No code, claim or record was changed.

Full output: arch_score.log (host paths: none).
