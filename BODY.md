HOTFIX for main's red `governance / instrument-self-tests` (job 146459265575 in run 47768259139, job 146463085946 in scheduled run 47769736977, both at 9cd3b1e4).

Cause: D5's ledger seat s6 went over its cap. At 3deb75ef (the last green main head) s6 held 4494 of `ledger.max_units` 4500 `text_ledger.py` D5 units. #4117 (R11-TOOLCHAIN-FRESHNESS, merged as 9cd3b1e4) changed comment lines in five s6 files (`tools/audit/seat/toolchain.py` 14 -> 18, `toolchain_selftest.py` 13 -> 17, `remerge_main_selftest.py` 10 -> 12, `train.sh` 39 -> 40, `pr_args.sh` 279 -> 278). That took s6 to 4504, so `tools/audit/check_scopes.py` now refuses the live scopes (`over ledger.max_units 4500: s6 holds 4504 units`). Two steps of the job run that live check:
- `owner_only_channel.py`'s `SCOPES null` arm
- four live-scope arms of `check_scopes.py --self-test`: `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in .claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default invocation exits 0 on the live scopes`

The `FAIL D1`/`FAIL D2` lines in the log are the self-test's planted fixtures, which are refused as intended. They are not the red.

So #4117 is the culprit, confirmed by measurement: D5 is `ok` at 3deb75ef and `FAIL` at 9cd3b1e4 and 7a0615c5. The red does not depend on the CI environment. A plain detached checkout of 9cd3b1e4 reproduces it here with no extra refs fetched. The brief's report of a passing local run does not match this tree.

Fix: D5's ledger `_rule` says a seat that grows past the cap "is re-cut here, never sampled". `dev/audit/config/scopes.json` moves `tools/audit/{archscore,round4}/**` (444 units) from s6 to s8, the tooling seat with the most headroom. This follows a20ca56b, d65faa19 and 7df39f34. No cap moves. At the head, s6 goes 4504 -> 4060 and s8 goes 3297 -> 3741. Every other seat is unchanged.

The `precheck runs on with no strace: self-test rc 1 ... FileNotFoundError: 'bash'` line in the same job is not related. It is printed by the `selftest_scope_mutants.sh --self-test` step, where every mutant is expected to exit rc 1, and that step passed. It does not read `scopes.json`.

## Head

2c22955e7d5cc6e1002172f552b07a70e518933d, on origin/main 7a0615c593c0398ae16c68a32314ece1196a5b63 (2026-12-07). The two self-test runs started at an earlier commit of the same tree (`git rev-parse HEAD^{tree}` identical; only the commit message was amended).

## Mutation proof

`mutant_run.py --list` draws no site from a JSON diff, so each mutant below was applied by hand to `dev/audit/config/scopes.json` at the head. Each was checked with `python3 -I tools/audit/check_scopes.py --repo .`:
- M1, the fix reverted (main's file): `FAIL D5 ... s6:270f/0loc/4504u`, `over ledger.max_units 4500: s6 holds 4504 units`, rc=1
- M2, the glob dropped from s8 only, so it falls to `rest`: `FAIL D5 ... s9:224f/0loc/4579u`, `over ledger.max_units 4500: s9 holds 4579 units`, rc=1
- M3, the glob kept in s6 as well: `over ledger.max_units 4500: s6 holds 4504 units`, `owned twice ('tools/audit/archscore/__init__.py', 'M1', None) by ['s6', 's8']`, rc=1

Before the fix, at 9cd3b1e4 in a clean detached worktree:
- `python3 -I dev/audit/harnesses/owner_only_channel.py` printed `RESULT arms=48 failed=1`, `OWNER-ONLY CHANNEL BROKEN: SCOPES null ...`, rc=1
- `python3 -I tools/audit/check_scopes.py --self-test --repo .` printed `SELF-TEST FAILED`, rc=1

These match CI's failing lines.

## Null control

The unmutated head:
- `python3 -I tools/audit/check_scopes.py --repo .` prints `ok D5 ... s6:117f/0loc/4060u ... s8:184f/0loc/3741u` and `ok coverage ... unclassified=0`, rc=0
- `python3 -I dev/audit/harnesses/owner_only_channel.py` prints `OWNER-ONLY CHANNEL HELD`, rc=0
- `python3 -I tools/audit/check_scopes.py --self-test --repo .` prints `SELF-TEST passed (every perturbed scope refused)`, rc=0

At 3deb75ef with main's own `scopes.json`, D5 is `ok` (s6 4494u). The check therefore passed before #4117 and refuses only the growth.

## Figures

none

## Red checks

- `governance / instrument-self-tests`: red on main at 9cd3b1e4 and 7a0615c5, caused by #4117 taking D5 seat s6 to 4504 units, over the 4500 cap. This head repairs it.

  A cheaper detector exists: `python3 -I tools/audit/check_scopes.py --repo .` runs in under a minute. #4117's own PR run did not reach it because the job is gated by the measured closures, and a comment-only change to `tools/audit/seat/*` is not in `check_scopes.py`'s closure, even though the check sums units over those files. a20ca56b recorded the same miss for s8 on 2026-12-01, so this is the second instance of the class. The countermeasure is carried to the self-test scope seam; see Forward-carry.

## Forward-carry

- Finding: the D5 ledger cap (`dev/audit/config/scopes.json` `D5.ledger`) is read by a check whose gate closure does not include the files it measures. A comment-only PR under any D5 universe glob can redden `governance / instrument-self-tests` on main without running it. Measured: #4117's diff reddens it (above), and a20ca56b's message records the same for s8. The seam that selects which instrument-self-tests steps a diff runs is `tools/ci/selftest_scope.py`. Carry: dismissed: no live roster group owns tools/ci/selftest_scope.py (R11-SELFTEST-SCOPE-P3 is done), so the root-cause seat defect-root-cause.md requires is the orchestrator's to dispatch

## Friction

- seat-output: cost: the step ref `handoff-wip/r11-hotfix-main-isd-9cd3b1e4` was force-pushed twice, to rewrite this seat's own single unreviewed commit message. Carry: dismissed: own unreviewed step ref, no reader affected

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
