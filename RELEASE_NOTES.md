## v10.1.13

**Patch stamp: 14 merges since v10.1.12 (`git log --first-parent --merges --format=%h v10.1.12..HEAD | wc -l`): actuator writes now happen on one step tick and are checked against each entity's grid, range and availability, live inputs are aged and expired where they are read, the current hour is planned at the live outdoor reading, and the rest is evidence harnesses, test pins and tooling.**

### Action needed

Nothing asks you to act.

### #3897 One step tick, grid- and delivery-checked actuator writes (R11-SEAM-actuation-writes)

The step tick runs on every install and re-cuts the action at each plan step. A value is written only on the entity's grid and inside its range; a write to an entity with no state, or reading `unavailable`, is neither sent nor recorded. A frequency write refused by its rate limit is retried at the first minute it is allowed.

### #3930 Age and expiry of live inputs (R11-SEAM-inputs-freshness)

Every coordinator read, the PV meter and the humidity read included, now applies the watchdog switch and age scale. The current weather reads the forecast row covering now instead of the first row, and a fetched reply with no such row counts as a failed fetch. A flag latched yesterday no longer excuses a COP sample today, and a quiet pushed flag is no longer listed as stale. The current hour is planned at the live outdoor reading. An ECL110 state that is a JSON boolean is refused.

### Evidence, tests and tooling

- #3995 hot-water candidate stage: the design's evidence harnesses for outside pull request #3529 by @Bankaifan, with thanks; no production change.
- #3977, #3992 pin the solver seam's mutation survivors.
- #3986 case-select gain census harness.
- #3991 lands the D3 wave-2 verify result.
- #3967 fixes the Nightly HA-floor probes on main; #3989 renames a test helper that collided with a production name.
- #3983, #3985, #3990 absorb main's measured self-test reads; #3979 records delivery rows.
- #3963 bumps four GitHub Actions.

## v10.1.12

**Patch stamp: 8 merges since v10.1.11 (`git log --first-parent --merges --format=%h v10.1.11..HEAD | wc -l`): hot-water plans no longer ship runs under the pump's floor on installs that can duty-cycle, a persisting save failure is logged once per outage, `set_away` refuses an unreadable return time, the two-zone space plan can no longer be worse than the plan without the half-price continuation, and the rest is tooling and test pins.**

### Action needed

Nothing asks you to act. A `set_away` call whose return time neither clears it nor parses is now refused with the error `away_invalid_return_time` instead of being accepted.

### #3805 Hot-water runs honest to the pump's floor (R11-OUTSIDE-HONEST-DHW-RUNS)

Group B of outside pull request #3529 by @Bankaifan, with thanks. On an install that can duty-cycle and has a start priced, the hot-water planner could ship levels under the pump's floor, because its linear program has no start term and no lower level. On a solve that plans runs, the planner now commits its finished plan only if every charge runs at the floor or above and the planner's own start rule accepts it; otherwise the uncommitted plan ships as before. A solve that plans no runs is unchanged.

### #3960 Two-zone continuation never ships a worse plan (R11-CARRY-D0-CONTINUATION)

In the two-zone space solve, the half-price continuation replaced the multi-start's first plain start, so where the half-price basin was the worse one the plan shipped was worse than the one reached without it. The refined start now joins the starts beside the plain one, and the better of the two ships. Cost is one more solve per two-zone space plan; single-zone solves are unchanged.

### #3845 How a failure is reported (R11-SEAM-cycle-reporting)

A save that keeps failing is logged as one error when the outage starts and once more when it resolves, with the 18 persist handlers going through one wrapper. An update-cycle failure is held the same way. A broad handler that swallowed an exception now leaves a record. `set_away` refuses an unparseable return time. A target or comfort-weight change publishes a new context, which the held early cut-off reads at each reading. The quality scale in the manifest stays gold; its strict-typing row is `todo` because `threadpoolctl` ships no type information.

### Tooling and tests

- #3981 codeql: the Python push analysis ignores `tests/features.py`, the file its extraction stalls on.
- #3982 rca: record of why the 165-minute CodeQL cap did not hold.
- #3972 selftest_closures: the self-test scope table is re-recorded by a CI job and merged on that job's guard.
- #3980 case_select: an entry is one recording of one text, with a fail-safe on its commit (part A, P3).
- #3976 test: D3 judge retake evidence; no production or test file changes.

