Fix review: merge 88e8d1c68d9c5a8356f05e98c8becc7960b81d5e

bus-nonce: ba4a6d356ae59f7fc02eb2ef8770df94
pending-ci: gate

## Review scope

This is a later round over the reviewed head 76746dc12f2a1d9b114e79d6491fced9455dad2e, with scope `delta`. The delta is five merge commits and no authored commit: 9bcac193d, ad003b011, 650362e09, 2be426714 and 88e8d1c68. `review_carry.py 76746dc1 88e8d1c6` prints `FRESH-REVIEW`, because 650362e09 is not the automatic merge of its parents. So I reviewed the conflict resolutions in 9bcac193d and 650362e09 (`git show --remerge-diff`). Nothing under `custom_components/**` or `www/**` is in the PR's own diff, so the review is not widened. No D12 matrix is owed, and no kernel run applies.

## Findings

- Residual: none. The previous verdict at 76746dc1 was `merge` and had no open finding. The resolutions in this delta only drop register rows and triage files that main itself deleted. Carry: dismissed: nothing left to hand on

- Note: main-red: `governance / instrument-self-tests` is red at this head in the two steps above, and classify marks them INTRODUCED. They fail in the same lines on main at the merge base 44bcd60824. The orchestrator's comms NOTE names this as main's known red (D5 seat s10 ledger units), not C8 for this PR, so the PR owes no change. It goes green once #4209 lands and main is merged. Carry: #4209

## Evidence

- RESULT own diff: I compared `git diff <merge-base> <head>` at 76746dc1 (base 11409a606b) with the same diff at 88e8d1c6 (base 44bcd60824). Seven files are identical in every +/- line: `.github/workflows/nightly.yml`, `dev/programme/delivery/4130.md`, `tests/closure.py`, `tests/closures.json`, `tests/entities.py`, `tests/mutation_table.py` and `tools/audit/enumerate.py`. The file list differs only by two triage files that main deleted: `manual_plan.py/build_override.CMP_BOUND.bc7e64fc` and `sensor.py/_gap_energy_rate.CMP_BOUND.6c88eaac`.
- RESULT resolutions (`ev/merge-resolution-check.txt`): `tests/mutation_survivors.json` goes from 262 rows at 76746dc1 to 238 at the head. 24 rows are removed (sensor.py 18, topology.py 5, manual_plan.py 1) and none is added.
  - All 24 removed rows are absent on main 44bcd60824.
  - Each removed row has a ledger record at the head. 22 have a `killed_by` record matched by stem. For the other two I checked by hand: `sensor.py <module> GUARD_OFF e1433e05` has `killed_by/sensor.py/@module.GUARD_OFF.e1433e05.json`, and `topology.py _window_peak GUARD_OFF e2ff8077` has main's `survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json`.
  - All 238 rows kept are byte-equal to the reviewed head's rows.
  - The body's account of the 650362e09 resolution matches: 18 sensor.py rows, main's deletion kept.
- RESULT register vs main: the head and main 44bcd60824 have the same key set, 238 rows each. 0 rows differ in any field other than `owner`. 238 rows change `owner`, all from unowned on main, and 0 of them differ from `mutation_table.suggest_owner(anchor, None)`.
- RESULT routing, measured with `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --routing --today 2026-12-10`:
  - At the head it prints `238 open, 238 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0 (`ev/routing-head.txt`).
  - Null control: the same command with main's `tests/mutation_survivors.json` in place prints `238 open, 0 routed, 238 unrouted (238 past 3 d)`, rc 1 (`ev/routing-nullctl-mainrows.txt`).
  - The body's 650362e092 figure (`238 open, 238 routed, 0 unrouted, 66 gap`) is re-derived. The body's 256/262/231 figures sit in its preserved earlier-head sections and were not re-derived at this head.
- RESULT mutation proof: the PR's test and instrument code is unchanged since 76746dc1, where the previous reviewer re-ran 31 hand mutants: 31 KILLED, NULL SURVIVED. The delta adds no production line. `vacuous_probe.py --head 88e8d1c6 --base 44bcd60824` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main 88e8d1c6` exits rc 0 (`ev/merge-tree.txt`). origin/main is 44bcd60824, the head's merge base.
- RESULT untouched: no change to VERSION, the manifest, RELEASE_NOTES, any golden fixture, any claim file or any `*_budgets.json` in the PR's own diff.
- RESULT role contract: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT packet: `review_packet.py` refused `head-ready` and `required-red` only because classify could not be read over GraphQL (403). The PR head read over REST is 88e8d1c6.
- RESULT CI: `merge_train.py classify 88e8d1c6 --pr 4130` waited from 00:46Z (`WAIT ... pending: gate red: none`) to 01:02Z, then printed `RED 88e8d1c68d9c5a8356f05e98c8becc7960b81d5e pending: gate red: none introduced: 2` (`ev/classify.txt`). The two INTRODUCED steps are both `governance / instrument-self-tests` (job 148793103626): "Show a planted owner-only canary reaching no public path of the audit pipeline" and "Show the self-tests outside tools/audit/seat/ refusing their own fixtures". Both fail identically on main 44bcd60824, the PR's merge base, in check run 148764349723 (`ev/instrument-self-tests.log`, `ev/main-instrument-self-tests.log`). On both, `owner_only_channel.py` prints `FAIL SCOPES null: the planned shape ... passes check_scopes`, and `archscore/gate.py --self-test` prints `SELF-TEST FAILED`, with the live-D5/D6 cap arms false. The PR's own diff touches neither `scopes.json`, `owner_only_channel.py` nor `tools/audit/archscore/`. `instrument-self-tests` is not in the `owed-reds` set. `gate` was still pending when this verdict was written.
- RESULT seat comms: the orchestrator's NOTE says `governance / instrument-self-tests` is red on main (D5 seat s10 ledger units). That is main's known red, fixed by hotfix #4209, and is not answered in this PR. `tests / nightly-status` is red, but it is not in the `owed-reds` set, so it owes no answer.
