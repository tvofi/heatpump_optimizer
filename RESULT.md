Fix done: 8f403f067946546f05120d521fa65a422a21c96e

Branch `handoff-wip/r13-write-door`, merge base 4989674191b5. Main has since moved by one data file, `tools/ci/selftest_closures.json`; the merge is clean.

Decision asked: the change can open as a pull request after v12.0.1.

## Met
D1-s3-03, D10-s1-01, D16-s1-75, -76, -77, D16-s2-02, -75, -76 and D16-s3-78, with the figures before and after in BODY.md. D16-s1-06 for the valve.

## Not met
- D16-s1-06 for a circulation pump (#5237): a pump that kept the command and then reads off, without ever reading unavailable, is not told again. The finder's number stays 180 of 180 minutes. It reads the same as somebody switching it off.
- #3800: three named sites are behind the door; the class stays open at 17 flagged seams, 19 before.
- The plan names two pull requests; this is one.
- Limits 1 to 10 in BODY.md. Limits 5, 8 and 10 are carried to R13-SEAM-HOLD-LEDGER.

## Checks, and the commit each ran on
The commits after e36625c888 change one sentence of `docs/how-it-works.md` (a278a0e0cd) and add the 157 ledger files (8f403f0679). No code differs.

| check | commit | result |
|---|---|---|
| scoped gate, 41 scripts run, 4 scoped out | e36625c888 | 40 passed; `tests/stress.py` failed two cost ratios while the pin run shared the four cores |
| `tests/stress.py`, alone on the box | e36625c888 | 139 of 139 |
| `tests/doc_claims.py` | a278a0e0cd | 493 of 493 |
| `tests/entities.py` | the head | 3534 of 3534 |
| pins, `--pin-killed` with `tests/features_actuation.py`, run here and not taken from the lead's servers | e36625c888 | 157 pinned, 0 left |
| `mutation_table.py --scope changed --max 0` | the head | passed, 0 unpinned |
| `prepr.sh` with BODY.md, `PREPR_SKIP_CODE` and `PREPR_SKIP_CLOSURES` set | the head | rc 0; the code-keyed and closure steps were skipped, as the brief asks |
| finders' harnesses, null control, proof, score | e36625c888 | as in BODY.md; null control moved 0 of 432 houses |

The lead's servers run the same suite and pins at a278a0e0cd (`probe/pre-t-srv-write-door`). Nothing had landed there when this was written, so that result is not read.

The history of red checks was not read: this box cannot.

Both live reviews have no blocking finding open at e36625c888.

No budget is raised; three fall.
