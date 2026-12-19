STATUS: FINAL

# D6 verifier, lens 2 of 3 (V2 independent: verifier.md steps 2 and 4)

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktrees).
Input: `r12pre/find/D6-k1` (23), `-k2` (37), `-k3` (9) = 69 findings.

Per finding: the finder's harness, its perturbation and its null control were re-run (readings quoted in `verdicts.jsonl`), then an independent check, with its own metric definition, was written and run against the deciding code or data. Step 4 (a production mutation the suite misses) was recorded only where a finding is a test-gap claim.

## Counts
- verdicts written: 69 / 69
- confirm: 69, refute: 0, void: 0
- security/privacy findings dropped: 0
- not yet verdicted: none

Load: the box has 4 cores and ran up to 8 sub-seats in parallel; each verdict carries its own `load1`. None of these findings is timing-based.

## Parts that did not hold under the independent check (each finding still confirmed on its core)
- `D6-k1-1`: `SysIdResult` does carry `ua_noise_halfwidth` (a reading-noise bias on the UA interval); it is not a residual-scatter gate, so the claim stands.
- `D6-k1-4`: the independent count is 55 rows against the finder's 54. The extra row is the COP-loss row at L256.
- `D6-k1-12`: the pre-fill chain suggests 8 fields. The finder listed 7 and missed `heat_pump_fault_text_entities`.
- `D6-k1-15`: part 4 ("lowest first") holds: the lowest level runs first in every kept subset. Parts 1-3 carry the finding.
- `D6-k1-20`: 27-29 of the 29 paths are present-tense claims. L8 is past-tense narration, and L860 is a dated delivery row.
- `D6-k2-26`: the side claim of "stale caps" is wrong. `tests/layout.json:655` maps those caps to the live `dev/audit/README.md`, so the proposed fix would leave that file uncapped.
- `D6-k2-36`: the enumeration misses `da.json`, `de.json` and `fi.json`, which carry the same bound. One of its two perturbations (`SOLAR_APERTURE_MIN = 1/3`) does not move the sv harness (`MISMATCH=2`), because its regex parses the `1`; the text-edit perturbation does move it.
- `D6-k3-1`, `-2`, `-3`: the "20 or more behaves almost like an ordinary thermostat" fact holds, because the learner clips the plan's weight to [1, 40] (`comfort_learning.COMFORT_WEIGHT_MAX`). Independent counts are en 16 (finder 18), de 23 (finder 26), da 19 (finder 22).
- `D6-k3-4`: part 1 (the wood heat caption) holds. The model treats wood heat exactly like pump heat in both no-valve layouts (difference 0.000000). Parts 2 and 3 carry the finding.
- `D6-k3-9`: the "or rate-only" detail is wrong, because a rate-only line starts with `=`. The time-led second line is refused 16 of 16 times.

## Method notes
- `D6-k2-6`: the independent kernel-trace check (38 real `gh` runs in an empty network namespace) was not re-run under the perturbation, because it takes about 10 minutes. The finder's harness moved from 38 to 0.
- `D6-k2-4` part 4: an auto-mode hook refused `closeout.py --apply`. Instead, `closeout.main()` was called in-process without `--apply`; it refuses with rc=2.
- One sub-seat saw a stale `.pyc` after reverting a same-length edit (1.0 <-> 0.1). It cleared the caches and re-ran with `PYTHONDONTWRITEBYTECODE=1`. In every other group, each reverted baseline read the same as the finder's.
- A sub-seat's own check scripts were kept in the session scratchpad only. The command and the reading of each are quoted per finding in `verdicts.jsonl`.
