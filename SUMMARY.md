STATUS: PARTIAL

# D6 verifier, lens 2 of 3 (V2 independent: verifier.md steps 2 and 4)

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktrees).
Input: `r12pre/find/D6-k1` (23), `-k2` (37), `-k3` (9) = 69 findings.

Per finding: the finder's harness, its perturbation and its null control were re-run (readings quoted in `verdicts.jsonl`), then an independent check, with its own metric definition, was written and run against the deciding code or data. Step 4 (a production mutation the suite misses) was recorded only where a finding is a test-gap claim.

## Counts
- verdicts written: 60 / 69
- confirm: 60, refute: 0, void: 0
- security/privacy findings dropped: 0
- not yet verdicted: D6-k1-15, D6-k1-16, D6-k2-6, D6-k2-7, D6-k2-8, D6-k2-9, D6-k2-10, D6-k2-11, D6-k2-12

## Confirms with a part that did not hold (see `parts`)
- `D6-k1-1`
- `D6-k1-4`
- `D6-k1-7`
- `D6-k1-8`
- `D6-k1-18`
- `D6-k2-4`
- `D6-k2-5`
- `D6-k2-15`
- `D6-k2-26`
- `D6-k3-3`
- `D6-k3-4`

Load: the box has 4 cores and ran up to 8 sub-seats in parallel; each verdict carries its own `load1`. None of these findings is timing-based.
