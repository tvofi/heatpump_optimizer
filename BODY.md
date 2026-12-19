Round-11 round-end root-cause analysis of the eight open `[policy] recurring friction` issues, one record per family (loop card L8: machinery friction is counted by family and analysed once at round end). Root-cause seat, no production, test, instrument or policy file changed; every countermeasure is a proposal for the round-end triage (instrument freeze), and the policy one needs the owner's approving review.

Part of #3922
Part of #3656
Part of #3637
Part of #3313
Part of #3314
Part of #3961
Part of #3369
Part of #3706

Windows: A `v10.0.0..v10.4.10^1` (565 merged PRs, measured in a clone with `origin/main` pinned, because the `v10.4.10` stamp subject makes every earlier `--since` print no histogram) and B `v10.4.10..82fd691f54` (54 PRs); 54 release cycles, mean 15.2 h. Kill criterion (L7): `loop_ledger.py --dir dev/programme/rosters` reads round 11 `loop unread`, hotfix share 8%, weeks unread, so it is not met.

| family (record under `dev/audit/rca/`) | issues | state | countermeasure or refusal |
|---|---|---|---|
| red check at review (`R11-FRICTION-RED-AT-REVIEW.md`) | #3922, #3656, #3637 | (c): 65 of 114 blocks dispatched while the failing unit ran; 18 onto a concluded non-mutation red | proposed P-R11-FRICTION-REVIEW-EARLY-RED; P-R11-DISPATCH-UNIT-REDS carried; holding every dispatch for CI refused |
| class-open (`R11-FRICTION-CLASS-OPEN.md`) | #3313 | (c): site blocks 1.67 to 0.69 a day, axis blocks 3 to 32 after the D12 matrix policy | no new countermeasure; R11-RCA-CLASS-OPEN proposal A refused at round-end numbers; D12 proposals carried |
| mutation (`R11-FRICTION-MUTATION.md`) | #3314 | (c): 12.6 to 12.2 blocks per 100 merge verdicts across the 12-03 rules A/B and LINE_REVERT landing | proposed P-R11-FRICTION-MUTATION-RULE-C (prepr 7d); tools/ lane and operators not proposed |
| head-moved rework (`R11-FRICTION-HEAD-MOVED.md`) | #3961 | (c): 147 re-verifications, 107 after merges of main only, 29 of those blocked | proposed P-R11-FRICTION-CARRY-SHADOW (log only); file-disjointness carry refused |
| other (untaught) (`R11-FRICTION-UNTAUGHT.md`) | #3369 | (c), an instance of `N-vocabulary-drift`: `review_packet.py` writes `introduced-red`, untaught | proposed P-R11-FRICTION-VERDICT-VOCAB |
| fixer.md key (`R11-FRICTION-FIXER-MD.md`) | #3706 | (c): `ci-autofix.md` line 79 (2026-12-05) contradicts `fixer.md` step 2 on `--pin-killed`; 13 of 15 stopped runs after it | proposed to the owner P-R11-FRICTION-PIN-KILLED-CLAUSE (delete the clause); key split refused |

The eight issues stay with R11-GOV-CRON-FRICTION-REPAIRS, which closes or routes each against its key's figure. The six records are registered in `dev/audit/config/bugclasses.json` `_rca`; the red-at-review record is cited by class `R10-SELFTEST-RED-INTRODUCED` and the untaught record by class `N-vocabulary-drift`. Evidence and re-derivation scripts: `dev/audit/rca/r11-friction-families/`.

## Head

`16dc99437053e32342be8d713f2622d372544dc2` adds one repair commit to `5610ca0c97cf9339233c8108aedb17d6a0bd2e2d`. At `5610ca0c` the agreement lane (`governance / wave-script`, and through it `pr-contract` and `gate`; `ci_predict.py --self-test` in `governance / instrument-self-tests` runs the same lane over the tree) read two grammars written twice and unregistered: `bus-nonce:\s*([0-9a-f]{32})` in `red_timing.py` and `tools/audit/seat/review_strength.py`, and `^Fix review:` in `analyze.mjs` and `tools/policy/policy_lint.mjs`. The repair shares rather than registers: `red_timing.py` builds its nonce reader from `review_strength.NONCE_RE` with the `^` anchor removed (pattern and flags equal to the old literal, so `red-timing.txt` is what the script still prints), and `analyze.mjs` drops a `/^Fix review:/i` pretest that the anchored, case-sensitive wave grammar it applies next already implies. `node tools/policy/agreement.mjs --py-json` reads `unregistered=0`, `AGREEMENT ok`; `check-wave-script.mjs` reads `302 passed, 0 failed`.

`5610ca0c97cf9339233c8108aedb17d6a0bd2e2d` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4357.md`. The authored code head is `6cf55e91f7840bf64b98e5d91b7bf7a1f6cb7c19`.

`c65df9b18797729f207979664f31a97dde43f68f` merges origin/main `20d2f3a9e5` into the authored code head `6cf55e91f7840bf64b98e5d91b7bf7a1f6cb7c19` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`6cf55e91f7840bf64b98e5d91b7bf7a1f6cb7c19`, one commit on `origin/main` `82fd691f54742ebb498b9e79363e1ec14a6a2eda`; every number above was measured at `82fd691f54`.

## Mutation proof

n/a: six records, one register entry set and out-of-lane probes under `dev/audit/` (INERT); no production, test or gated instrument code changes. `python3 tools/audit/fold_ledger.py check` reads `0 violation(s)` with the six `_rca` entries, `196 rca entries`.

## Null control

Each record carries its own: the main-merge hypothesis against the base rate (65% of red-family blocked heads against 63% of 660 merge-verdict heads); the carry replay against today's `origin/main` (141 of 147 read CARRY only because every merged range is empty), replaced by a replay at the time of each re-verification. The tree's behaviour is unchanged.

## Figures

none

## Red checks

none

## Forward-carry

- P-R11-FRICTION-REVIEW-EARLY-RED, P-R11-DISPATCH-UNIT-REDS, P-R11-FRICTION-MUTATION-RULE-C, P-R11-FRICTION-CARRY-SHADOW and P-R11-FRICTION-VERDICT-VOCAB, each in section 6 of its `dev/audit/rca/R11-FRICTION-*.md` record. Carry: R11-ROUNDEND-PROPOSAL-TRIAGE
- P-R11-FRICTION-PIN-KILLED-CLAUSE (policy, `dev/governance/rules/ci-autofix.md` line 79), with the out-of-tree brief-template identity line, in `dev/audit/rca/R11-FRICTION-FIXER-MD.md` section 6. Carry: R11-ROUNDEND-PROPOSAL-TRIAGE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

