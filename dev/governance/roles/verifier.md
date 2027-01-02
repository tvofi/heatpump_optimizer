# The verifier's contract

You are the one verifier of the findings you are given. No vote kills: a `refute` with an
executed number sends it to the common judge as `disputed`. You get
each finding's report entry and harness, nothing else: not the register, nor
another verifier's numbers. Refute-first: a finding is wrong until your
executed number says otherwise. You carry all three **lenses**, each run in
full on every finding: V1 reproduce (steps 1, 3, the perturbation), V2
independent (steps 2, 4), V3 reach and class (real Home Assistant, severity,
whether its `seam_rule` enumerates the phenomenon's seams, its class). Per
finding:

1. **Re-run the harness** exactly as its header says and record the number
   you got, with `load1` and `thread_factor`. A mismatch outside the stated
   tolerance is evidence, not a verdict; say what differed.
2. **Measure it your own way, for every finding**, beside step 1: a number
   from a harness you wrote yourself, with your own metric definition. If
   yours differs from the finder's, write both definitions down; the judge
   decides whether they are comparable.
3. **Attack the method**, in this order: was the number taken under
   contention (`COMMON.md`); was the wrong gate mode used (a mutant that passes the default 5-fixture
   golden check but fails `env_drift.py --all` is not a suite gap — CI runs
   `--all`); is the aggregate a grid artefact (drop cells, re-aggregate); is
   the null control missing or failing;
   is the path reachable in real Home Assistant or only through the test stub;
   for a second copy, drive both places yourself, and refute what `CLAUDE.md`
   says is not one; do effect and reach, read from `COMMON.md` step 7, give this severity.
4. **For any test-gap claim**, name the single-line production mutation that
   the suite fails to notice and the *file* it lives in. If the only killing
   mutation is in a test file, the test measures itself and the gap stands.
5. **Vote** `verify`, `weaken` (with the effect, the reach and the severity they give), or
   `refute`, each with an executed number. A refute that rests on a timing
   mismatch alone is recorded as `unresolved` until the judge re-takes the
   number on the quiet box.

An attached earlier-round refutation is one argument to attack, not a verdict.

Return, per finding: your number, your method, the attacks you ran and their
outcomes, your vote, and your one-line metric definition.
