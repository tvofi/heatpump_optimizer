Fix review: merge 06b41ffbb37e9d6f70649ea49dd13dced30893ae
pending-ci: gate

Round 1. Document B, `dev/audit/rca/R12-learned-setting-faults.md`, on #4926 to #4930. All five causes reproduce, each has a state with evidence, and each has a countermeasure or a refusal with numbers. The notes below do not hold it up.

## Findings

- Note: refusal-count: #4930's refusal of a rule on choosing test values rests on "one instance". The record on the released heat defects (f915b047) names the same fault, a check that is green because it shares the code's assumption, for three more defects. The count should be taken again across both. That record should carry the question.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: cost-margin: the census pays by 39 against 25 minutes per 30 days, and the induced work is named but not priced, as the policy asks. The margin is thin: the break-even is 0.08 against an estimated 0.125 per 30 days. The outcome does not hang on it, because P2 is barriered and owes a barrier, and the cost test only picks its form. One sentence saying so would make the answer firm.
  Carry: R12-OWNER-LEARNED-EDITS
- Note: census-scope: the class rule sees only the four planted learners. The record says so under "Limits" and lists what was not searched. The group that builds the census must keep that list, and the check on how many settings it reached.
  Carry: R12-OWNER-LEARNED-EDITS
- Note: nominal-cop: the fourth fault, an edited nominal COP that keeps the learned correction, reproduces: 3.5 gives a COP of 3.321 at 0 °C and 4.025 gives 3.819. The record found no issue for it, so the group's row must, or it is lost.
  Carry: R12-OWNER-LEARNED-EDITS
- Note: heat-loss-decision: the record rightly warns that the reset #4927 proposes was measured and rejected before (116.4 against 27.1, dev/archive/backlog.md). The roster's row for the group already says to keep that law.
  Carry: R12-OWNER-LEARNED-EDITS
- Note: issue-sections: none of the five issues carries the short Root cause section that defect-root-cause.md asks for, with the state, the numbers and the path of this file. It can be posted once this file is on main.
  Carry: R12-CLASS-CLOSE-PRODUCT

## Checked and confirmed

- The script at the release ab7f45c2 and at main 659aa761 prints the record's lines: 40 settings reached, 10 readings learned, 8 edits that do not land, in both houses. With the rule in front of the loader, 0. Notice rows wrong: two of five, and one with the hot-water run saying nothing. It takes 0.8 to 1.1 s.
- Read apart from that script's own summary, at main: a stored tank rate of 0.3 stays 0.3 after an edit to 0.9 at 0, 1 and 300 samples; the edited heat loss reads 0.300, 0.281, 0.258 and 0.195 at 0, 10, 25 and 300 samples; a window corrected from 10 to 6 m² reads 3.6 m². These use the record's own store and load helpers. No finder's harness is named in the issues.
- States: (c) for #4926, #4927, #4929 and #4930 and (a) for #4928 fit the evidence. The hot-water check is there at 26 °C, and #4196's matrix tests the label only. fixer.md's class step is dated 2026-09-22, after the repair of #86.
- Numbers: 559 merges in the 30 days before the record, #3640 open for 5 h 13 min, #86 for 58 h.
- Countermeasure: it is red on both trees, green under the rule, and has a precondition against being green for the wrong reason. The green end of the radiator row is stated as owed by the repair.
- tests/layout.py and tests/md_tables.mjs pass, and the head merges with main without a conflict. No product file changes.

## The body

- The refused version (`handoff-wip/rca-r12-learned-setting-faults-body`) passes against `handoff/audit-r12-roster` (b7e3bc2c): 4 findings, 4 routed, 0 bad destinations. Against main's roster all 4 are refused.
- The later version (`handoff-body/rca-r12-learned-setting-faults`) passes against both, but only because its four carries are written as `dismissed`. None of them is dismissed, they are open work. With plain group names in their place it passes against the round 12 roster, 4 of 4. Use that form when the pull request is opened against that roster.
- The red history was not read in this box.

## Across both records: is one process fault named twice?

Yes, two are.

1. **P2's registry sees only facts somebody entered.** Named in A under F2 ("why this step heats" is not among the registered facts) and in B under #4926 and #4927 ("this fact was never entered"). B should carry the countermeasure: its census takes the settings from the options pages, so a new setting needs no entry. A's F2 needs nothing more, because its fix deletes the second owner. A should point to B's record.
2. **A check that agrees with the code's own assumption, so it was green and could not go red.** Named in A for all three defects (F1's "59 minutes ago ... is frozen" pins the defect; no combi check has a plant other than the model) and in B under #4930 (a hot-water run tested at 26 °C, where the notice cannot be raised in any mode). A should carry it, since it is A's opening finding. B refuses a rule on choosing test values because there is "one instance". Read with A that count is not one, so the refusal needs its number taken again. This does not say a rule would pay.

Not the same fault, though alike: F3's error bound was argued for the tap and never for the rooms, inside the design. #4929's limit was right for floors, and a later text sent radiator houses to it.
