R12-EVAL-RULE-YIELD (card E12-N-RULE-YIELD, ADR-R12-025): `python3 -I tools/audit/fold_ledger.py yield` now counts a rule's class instances on both sides of the rule's date, and every rule names the class it bars or records why it bars none.

The reader landed with #3683. Two gaps kept it from answering the card:

- **Dates.** The ledger was created after round 8 was judged, so every instance of rounds 1 to 8 carried the ledger's own date and every linked rule read `before 0`. `_round_baselines` in `dev/audit/config/bugclasses.json` records the commit each of those rounds was judged at, and `yield` dates their instances by it. A `non_round_instances` row leading with a pull request (`#N`) or a release tag is dated by that merge or tag.
- **Links.** Three of twelve rules named a class. Five more do now: `brief-citations.md` I5, `claim-files.md` N-stamp-claim-conflict, `delivery-status-tracking.md` R9-ROW-STALE, `gate-scoping.md` I2, `ratchet-budgets.md` N-structure-blind. The other four carry their reason in `_unlinked_rules` and print `unread`, never 0.

`check`, which the wave-script lane runs, refuses a rule file with neither a class nor a reason, a rule with both, and a baseline that is no full SHA of a round the ledger holds. A pull request that adds a rule file therefore also edits the register.

**The date is an upper bound.** An instance was in the tree at its baseline, so the merge that introduced it is no later. `after` can count a defect older than its rule; `before` never counts one the rule failed to bar. The date of the exact introducing merge is not derived: an instance string holds a finding id, not a line to blame.

**Alternatives.** A stored date on each instance lost: it changes the `R<n> <id>` grammar for every reader and carries a value git derives. The merge that landed each round's register lost: rounds 3 and 4 landed after rules that postdate their baselines, and round 5 has no such single merge. Linking the four `unread` rules to the nearest class lost: the count would score a rule on defects it does not bar.

Product setups (no hot water, one zone, several zones, combi tank, separate tanks, hybrid): no cell differs, no file under `custom_components/` changes.

D14-s2-04, the group's carry, is not built here. `tools/audit/classes/n_uncleared_issue.py` reads neither annotated constants nor `module.CONST` on main, and #4870 (R12-CLASS-R11-RESIDUE) already edits those two functions to read both. The round-12 register files the id under N-vocabulary-drift while the finding names N-uncleared-issue, so its routing to this group looks wrong.

Decision 0018's rule row still says the register records no instance date. It is policy and outside this group's files, so it is left for the owner.

## Head

`b444edbd487a833cc1b829d101f7088e91e2f3f0` (base `733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0`)

`tools/pr/prepr.sh` run scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log skips the code-keyed steps and closures):

`PRE-PR: b444edbd487a833cc1b829d101f7088e91e2f3f0 000000000000000000 rc=0 elapsed=62s`

## Mutation proof

The arms were written first. Against the base reader, `python3 -I tools/audit/fold_ledger.py --self-test` printed `FAIL` for the 16 new or changed arms of the baseline and rule-record work, and stopped on the missing function for the pull-request and tag arm.

`python3 tools/audit/seat/mutant_run.py --probe --diff 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0...HEAD --mutant 'tools/audit/fold_ledger.py:511 LINE_REVERT' --cmd 'python3 -I tools/audit/fold_ledger.py --self-test'` at `b444edbd487a833cc1b829d101f7088e91e2f3f0`:

PROOF tools/audit/fold_ledger.py:511 LINE_REVERT: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit

Every mutant `mutant_run.py --list` draws on a production line of the diff was applied and run against the self-test, with 16 edited by hand (each new pattern's anchor and bound, the first-parent walk, the tag ref, the baseline lookup, each guard of the rule records). One survives: `LEADING_PR` without its `^`, which is equivalent, since `match` anchors at the start.

## Null control

- A round with no recorded baseline keeps the ledger's date (self-test arm).
- A rule no class names prints `unread`, never 0. The four such rows are in the `yield` output below.
- `check` prints the same 86 classes and 1227 instances at the base and at the head.
- An issue number, a side branch's subject, a revert's subject, a longer number and a branch named like a tag each leave a row `undated` (self-test arm).

## Figures

- `python3 -I tools/audit/fold_ledger.py yield` -> base: 3 linked rules, each `before 0`, 63 undated; head: 8 linked, 13 undated, 387 dated by a round baseline
- `python3 -I tools/audit/fold_ledger.py yield` -> head, per rule: brief-citations before 23 after 120; ci-autofix 1 / 11; claim-files 0 / 4; defect-root-cause 3 / 65; delivery-status-tracking 0 / 3; finding-propagation 2 / 20; gate-scoping 1 / 11; ratchet-budgets 2 / 19
- `python3 -I tools/audit/fold_ledger.py yield --instances` -> the 13 undated rows: 5 lead with an issue number, 8 with no number, tag or SHA
- `python3 -I tools/audit/fold_ledger.py check` -> 0 violations
- `python3 -I tools/audit/fold_ledger.py --self-test` -> every arm `ok`
- `node tools/policy/check-wave-script.mjs` -> 0 failed
- `node tools/policy/agreement.mjs` -> AGREEMENT ok
- `python3 tests/closure.py select --diff 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0` -> MODE: SCOPED, 0 scripts run

## Red checks

none

## Forward-carry

n/a: the one carry not built here is already built in #4870, and the roster the carry audit reads holds no round-12 group to route it to.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
