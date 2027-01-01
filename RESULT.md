Fix done: a964df2d153638fca9dc2f7cb45d54bae4320966

R13-SEVERITY-TEXT, code on refs/heads/handoff-wip/r13-severity-text at that head, one commit on 5841b72fa8, base 4989674191b5. BODY.md and TITLE.txt beside this file. Answers the round-1 review on probe/pre-t-review-r13-severity-text (046c053b41).

Blocking items:
1. judge.md preamble. Added: "Scripted re-runs are your measurement; the verdicts are yours." Paid there: "below it the fix reviewer is the check", "Then,", "real" before load1, "the" before finders, "marker" after `Carry:`.
2. COMMON.md non-findings. "A harness-gap lead goes here." is now "A disproved lead that was a harness gap goes here, gap named." Paid there: "Your box is shared:".
3. D4.md step 1. "a sentence's limit where raised" is now "a limit a sentence names, in a house that raises it" (the level RCA-R13-2 lists: "a limit in a sentence, in a house where something raises it"; it is an input level of the finder's universe, so the text does not call it a severity level). "report" is "report directory" again. Paid there: "Say so in the report." under "Limits to state", whose heading carries the duty.

The severity definition (COMMON.md step 7) is not touched. No cap raised.

Notes:
- "obligations stay": true after items 1 and 2; the body names them.
- Forward-carry: the body now names R13-AUDIT-UNIVERSE, whose entry on handoff/audit-r13-roster holds the carry and its control.
- Decision 0012's pointer: not touched; Carry: R13-POLICY-standin, in the body.
- Uncrossed levels outside every enumerator: not touched; Carry: R13-AUDIT-UNIVERSE, in the body.

Checks at this head: policy_lint 0 errors in 58 policy files; --budgets COMMON 1715/1715, judge 468/469, D4 678/678; rules_sync --check ok; brief_lint rc=0; PR body contract 0 errors (red history not read, no token); probe_once.py definitions=1 stale=0 missing=0. No test suite, prepr, structure.py or archscore run on this head.

No pull request, no comment, no push to plan/r13 or the roster.
