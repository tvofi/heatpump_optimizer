# D13 verification, round 12, late seats s1 to s3

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`, re-checked at main `d92805c868dc0cd558f0b95c643a9781fc9f41a7`. 14 findings: 11 verify, 3 weaken, 0 refute. Every finder number and every perturbation reproduced exactly.

| id | vote | severity | finder | mine | at main | kind | owner file |
|---|---|---|---|---|---|---|---|
| D13-s1-01 | verify | medium | 158 | 158 printed against 18 true (163 against 18 before the window cut) | yes | process | tools/audit/seat/flow_metrics.py |
| D13-s1-02 | verify | medium | 23 | 23 of 118 (23 of the 33 uncovered code merges) | yes | process | tools/policy/policy_lint.mjs |
| D13-s1-03 | weaken | low | 443 | 443 untyped of 670, but all 443 are in one lane; the class that mixes an exempt lane with code is `ci`, 40 absorb and 23 other | yes | process | tools/policy/policy_lint.mjs |
| D13-s1-04 | verify | low | 85 | 85 (record 51 of 60, absorb 31 of 40, dependabot 3 of 9) | yes | process | dev/governance/roles/fix-review.md |
| D13-s2-01 | verify | medium | 20 | 19 of 115 by cause, 0.165 [0.108, 0.244]; 20 of 115, 0.174 [0.115, 0.253], by check and step | partly | gate | tools/audit/seat/head_ready.py; tools/audit/seat/merge_train.py (introduced) |
| D13-s2-02 | weaken | low (was medium) | 72 | 72 of 421, 0.171 [0.138, 0.210], in 44 words; 25 say the code is wrong, 17 on a strict reading | yes | process | .claude/workflows/web-fix-wave.js |
| D13-s2-03 | verify | low | 11 | 11 of 18 role contracts; also 4 of 19 dimension briefs (D15, D16, D17, DX0) | yes | gate | tools/policy/policy_lint.mjs |
| D13-s2-04 | verify | low | 16 | 16 of 62, 0.258 [0.166, 0.379] | yes | process | tools/policy/policy_lint.mjs |
| D13-s3-01 | weaken | low (was medium) | 0 | 0 of 119 merges | yes | process | tools/audit/round4/D11/d11lib.py; dev/audit/rounds/round4/D11/dora_keys.py |
| D13-s3-02 | verify | medium | 0.608 | 302 of 497, 0.608 [0.564, 0.650] | yes | process | dev/audit/rounds/round4/D11/dora_keys.py |
| D13-s3-03 | verify | medium | 0.797 | record clears 0 of 497; nightly-status alone reds 285 of 396 failing heads; head-keyed 0.797 to 0.223 | yes | process | dev/governance/config/cfr_exclusions.json |
| D13-s3-04 | verify | low | 24 | 24 of 497; rate 0.276 to 0.227 | yes | process | dev/audit/rounds/round4/D11/dora_keys.py |
| D13-s3-05 | verify | medium | 0.184 | 0.184 (10767 of 58494 s a merge, n=179); at the merged head alone 0.386 (14565 of 37699 s, n=497) | yes | process | tools/audit/round4/D11/d11lib.py; tools/audit/round4/D11/governance_cost.py |
| D13-s3-06 | verify | low | 0.23 | 0.230 to 0.249; arch-score 281 s a merge | yes | process | tools/audit/round4/D11/governance_cost.py |

## What differed

- **D13-s1-02**: `quote their verdict` holds for 20; 3 quote a verdict of an earlier head. 70% of the merges the instrument shows as code merged without a verdict do quote one.
- **D13-s1-03**: Restate: four title classes hold more than one lane. Low stays, but the claim should rest on the four mixed classes, above all `ci`, and not on 443.
- **D13-s2-01**: Number 19, not 20. No delay is shown, only rounds. Bounded cost: one extra review round each.
- **D13-s2-02**: No merge, gate or count goes wrong; a reader must sort 44 rows by hand. CLAUDE.md does not list this file as policy, but the taught list binds reviewers, so the owner may treat an edit as one.
- **D13-s3-01**: 0 of 119 merges, not 0 of 128. A stale default whose zero population is printed beside the rate.
- **D13-s1-01**: my 163 against the 158 is five pairs judged before the counter's window opens; nothing else differs.
- **D13-s3-05**: the instrument's own metric is the merged head only. There it reads 0.386 of the seconds; 0.184 is against the whole bill. The governance share it exists to give is nearly right (0.294 against 0.261).

## Limits

- The bases, populations and lanes are the same as the finders' because the brief fixes them; the readers, the diff and duration rules are mine, except s2-03 and s2-04, which must call the production functions.
- Raw captures were checked on samples, not in full. Heads replaced by a force-push appear in neither.
- s1-01's 3 pairs with missing objects stay unresolved.
- s2-01's cause split rests on the verdicts' own text; I re-ran none of the failing jobs.
- That no finding duplicates another is from reading the code each perturbation touches.

## Policy

s1-04 needs a policy text (`fix-review.md`). s2-04 needs one only if D13.md is changed instead of the printout. s3-03 changes a list the owner decides. The rest are tool changes.

Harnesses are in `harnesses/`, their output in `runs/`.
