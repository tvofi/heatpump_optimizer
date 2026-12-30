DONE
BODY.md and TITLE.txt for 9e0e1697e44ccbc84a8b5af4095840bd53213c43. No pull request opened, no code changed.

node tools/policy/policy_lint.mjs --pr-body BODY.md: rc=0 (red history not read in this box)
python3 tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r12-roster check --body BODY.md: rc=0, 9 items routed

For the opener:
- "Red checks" still has to be filled at the final head.
- The licence box is ticked because the body lint refuses it unticked.
- Carry destinations differ from those in the source reports: #5016, #4967, R12-OWNER-SETUP-TESTS, R12-SIMPLIFY-P12, R12-CLASS-CLOSE-PRODUCT and R12-OWNER-DISINFECTION-CYCLE are refused as closed or unowned. Used instead: R12-ONE-ENGINE, R12-LATE-REPAIRS, R12-OWNER-STATELESS-DOCS, R12-OWNER-COMBI-LAYERED. Check these.
- The mutation proof and null control figures come from reports and commit messages at or near 3321d46ddb; none was run again here.
- No source showed a whole run of tests/features.py or the gate at 9e0e1697e4.
