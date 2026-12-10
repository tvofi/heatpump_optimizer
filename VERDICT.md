Fix review: blocked 565086d6329810d92f5a98017cc145d00aa6947b introduced-red: governance / instrument-self-tests steps 25 and 57 red at the head, classify --pr INTRODUCED

bus-nonce: 02cbfbfb288906d43f76c0aa2569717d

## Block

- `python3 tools/audit/seat/merge_train.py classify 565086d6329810d92f5a98017cc145d00aa6947b --pr 4217` exits 1 and prints `RED 565086d6… pending: gate red: none introduced: 2`, naming two INTRODUCED steps of `governance / instrument-self-tests` (job 148816128406, failure; ev/classify-final.txt):
  - step 25, "Show a planted owner-only canary reaching no public path of the audit pipeline": `dev/audit/harnesses/owner_only_channel.py` fails with `FAIL SCOPES null … passes check_scopes`, `RESULT arms=48 failed=1`.
  - step 57, "Show the self-tests outside tools/audit/seat/ refusing their own fixtures": `tools/audit/check_scopes.py --self-test --repo .` fails with `SELF-TEST FAILED`.
  
  Step 11 of `fix-review.md` and `defect-root-cause.md` make an INTRODUCED `instrument-self-tests` step a block, and C8 bars a merge verdict at a red head.
- Both reds reproduce byte-for-byte at merge base 44bcd608243a2333aecde2f6be61460c67f2bc58 (origin/main's tip) on this machine: ev/owner_only_channel-{base,head}.txt and ev/check_scopes-selftest-{base,head}.txt, rc=1 at both ends with the same failing arm. This prose-only diff, which touches no input those scripts read, does not cause them. They pre-exist on main, where the last push ran no `instrument-self-tests` to show them. When main's self-tests are repaired, this PR's head should come back green with no change to its own diff. This verdict holds only on the red: the review itself found nothing to block.

## Findings

- Pre-existing on main: `owner_only_channel.py`'s SCOPES null arm and `check_scopes.py --self-test` both fail at origin/main 44bcd608243a2333aecde2f6be61460c67f2bc58. This PR cannot repair them, and every PR whose scope selects these steps will read them as INTRODUCED. Carry: dismissed: main's instrument-self-tests lane is the orchestrator's to route; reproduced at the merge base, outside this PR's diff
- Note: body-accuracy: the body says the deleted framing sentence "You check that the numbers are real, not that the code looks right" is contradicted by step 15; step 15 judges architecture and does not contradict it. The payment still holds because step 8 ("A quoted number you cannot re-derive is not verified") and step 14 carry the rule, so this is a wording note and blocks nothing. Carry: dismissed: wording in the body only, and the payment is sound on step 8's carry


## Evidence

- Round 1 of review, full scope. Head 565086d6329810d92f5a98017cc145d00aa6947b; merge base 44bcd608243a2333aecde2f6be61460c67f2bc58 (still origin/main's merge base); the body's Head section names this head. `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the role contract used is current.
- Diff: prose only, in `dev/governance/roles/fixer.md` and `fix-review.md`, plus the delivery row `dev/programme/delivery/4217.md` (an existing pattern with 2184 rows on main). VERSION, the manifest and RELEASE_NOTES.md are untouched. No golden or claim file is touched, so step 4 does not apply.
- Step 1 (mutation): there are no production lines, so nothing can be reverted. The round's `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). The body's control is `role_pack.py render fixer`: the base render has 0 lines matching "D12 matrix check" and the head render has 1. The `fix-review` head render also has 1 (ev/rp-*.md).
- Figures: I re-ran `node tools/policy/policy_lint.mjs --budgets` at both ends (ev/budgets-{base,head}.txt). fixer.md goes from 312/5211 to 312/5192 tokens against caps 315/5216. fix-review.md goes from 132/2775 to 134/2775 against 140/2775. The corpus goes from 72318 to 72299 against 72706. Role fixer is 6269, record 7237 and policy 9996 at both ends. All match the body.
- Null control (step 3): I applied only the added sentences at the base, with no deletions. fixer.md then reads 5237 tokens against a cap of 5216, and fix-review.md 2814 against 2775 (ev/nullcontrol-base-plus-additions.txt). Each addition does need its payment.
- Step 14 (payments earned): each deleted sentence is carried somewhere that is always loaded or enforced at the head (ev/redundancy.txt):
  - claims-for: CLAUDE.md:42 and `env_drift.py`'s CLAIM_VERSION_MARKER.
  - mode line: CLAUDE.md:17, verbatim.
  - raise ownership: CLAUDE.md:27.
  - hpo-approver: CLAUDE.md:62, and `bus.sh` signs verdicts with the hpo-approver key (bus.sh:114, :608).
  - framing sentence: step 8.
  
  The other move of the same shape, deleting uncarried prose, would also lower the count, but this diff deletes only carried prose, so it is not metric-gamed. No budget file is touched.
- Step 6 (D12 / class): there is no `custom_components/` or `www/` diff, so no D12 axis is reached. The body states a one-seam policy change and names no harness, so there is no finder's harness to run (packet: "Finder's harness: none named").
- Step 10: the body's Forward-carry is none. carry_audit at the head reports 0 items.
- Step 13: `git merge-tree --write-tree origin/main <head>` exits 0, a clean merge.
- Observation, not carried (unverified, tool not identified): during setup a seat tool wrote `hpo-unread.json` holding `{}` under an untracked directory named `.git` + newline at the checkout root (01:36 UTC). I removed it unpushed. Carry: dismissed: one unverified occurrence; tool not identified
- CI at the head, read live from the check-runs API: `gate` is failure (01:34 UTC: `FAIL run(s) [48447426179] at this head are still being judged`). `tests / nightly-status` is failure but is outside the `merge_train.py owed-reds` set, so it is owed nothing. The other owed checks concluded success or were still running when classify printed RED. The body's `## Red checks: none` does not answer the INTRODUCED steps above.
- Step 12: the head re-read from `pulls/4217` before posting is still 565086d6329810d92f5a98017cc145d00aa6947b.
