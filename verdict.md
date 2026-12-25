Fix review: merge e6300cdf374c673ca632c0e1c419d9ae78100651
pending-ci: gate

Round 1. Reviewed: the branch's own diff over 95d258172f6954be06457e459bf3642b65434a26, four files, no production file, no version, notes, golden or claim file. It may join a batch, after #4922.

## The cause holds

- The finder's harness (`ev/real_ha.py` of `probe/pre-hotfix-1111-f2af59f1-local`), re-run by this seat in real Home Assistant 2026.12.3. Solves finished before the first published plan:

| case | v11.1.0 | this head |
|---|---|---|
| no request (null control) | 1 | 1 |
| one request | 2 | 1 |
| a request in every solve, capped at 12 | 12 | 1 |

- Both paths read in the code: at v11.1.0 the fuse advisor and the price tile are awaited inside `async_run_optimization`, and its `finally` awaits the method again for a request made during the solve. The plan was out only when the refresh returned.
- First releases re-derived with `git tag --contains`: v4.0.0 for f2d7a502c0 and 2e0d3d960d, v6.7.12 for 4be53607bc.
- State (c) is supported: on v11.1.0's production code with this head's driver, no `plan:*` check is red while three `pub:*` checks are. The four scheduled runs the analysis cites were not re-read here.
- Class search re-derived: between the end of the main solve and its publication the coordinator awaits `_run_system_identification` and `_record_quiet_comfort_period`, and nothing else. Both are named and disposed of in the analysis.

## Each check fails on the planted fault and passes on the head

`tests/nightly_ha.py` of this head, whole lane, one tree at a time, Home Assistant 2026.12.3 unless named. The two plants are this seat's own, not the author's.

| tree | quiet | exercised | before next | before extra | in time | solve to plan, s |
|---|---|---|---|---|---|---|
| this head | ok | ok | ok | ok | ok | 0.012, 0.013, 0.013 |
| this head, 2025.6.0 | ok | ok | ok | ok | ok | 0.013, 0.009, 0.014 |
| v11.1.0 production | ok | ok | FAIL | FAIL | FAIL | never, never, 0.020 |
| plant: a request solves again inside the refresh | ok | FAIL | FAIL | ok | FAIL | never, never, 0.015 |
| plant: the extra solves run before publication | ok | ok | ok | FAIL | FAIL | 10.313, 7.745, 0.012 |

- `pub:quiet` stays green on every tree, as a null control should; its own failure is shown by the event orders in `tests/entities.py`.
- `tests/entities.py`: all 3358 checks passed at this head. Thirteen mutants of the judge (`pub_holds`, `check_pub`) against its seven event orders: eleven killed, two survive (finding 1).
- `tests/class_ratchet.py`, `tests/structure.py` and `tests/harness_headers.py` passed, `policy_lint.mjs` reads 0 errors. `tests/doc_claims.py` passed.
- `log:no_integration_traceback` is red in this local runner on all four 2026.12.3 trees, v11.1.0 production included; what it names first is the heartbeat arm's stack dump. `hb:positive_control` is red on 2025.6.0 only. Neither is an A17 check. The image itself was not run.

## The cost test has numbers

Re-derived: 212 releases from v4.0.0 to v11.1.0, 58 tags in 30 days, 3 / 212 x 58 = 0.82; 102 s x 30 = 51 min; both arms took 44 s (2026.12.3) and 47 s (2025.6.0) here against the 51 s stated. The 33 minutes is quoted as such and stands in the message of dece0f7c42.

## No house details

The added lines hold no entity id, place, coordinate, address or machine path.

## Findings

1. Note: tests: two conditions of the judge are pinned by no event order: `len(calm) == 1` in `pub:quiet` (`>= 1` survives) and `len(holds) > PUB_REQUESTS` in `pub:exercised` (its removal survives). The second is what turns a run red whose last requested refresh never solved. Both work in the lane; two more event orders ("s1 r1 d1 p1 s2 r2 d2 p2 x0" expecting `pub:exercised`, and a quiet arm with two solves expecting `pub:quiet`) kill both when added (run here).
   Carry: dismissed: working conditions without a gate pin, no fault shown
2. Note: instrument: `tools/audit/seat/nightly_ha_local.sh` builds its environment with `python3.13`, and Home Assistant 2026.12.3 requires Python 3.14.2 or later, so from a clean box the command the analysis names stops at the install. This seat built the environment with 3.14 first, by the script's own steps, and the script then took it. The fault is older than this branch; the analysis's "Shown to detect" could say how its 2026.12.3 environment was made.
   Carry: dismissed: older than this diff and no open group owns the runner
3. Note: figure: "67 min, first to last commit of the hotfix" is the span to a13c656f1c. To 95d25817, the head this branch is joined with, it is 132 min, which makes the defect's side about 108 min against 51. The conclusion gets stronger; the analysis says "at least".
   Carry: dismissed: the stated figure is a lower bound and the conclusion holds
4. Note: scope: A17 times publication to the entities, not to the pump's write, which the cause also names. The order of the write is covered on the stub by the hotfix's checks in `tests/features_plan.py`; the Limits section does not say so.
   Carry: dismissed: covered by the stub checks of #4922

RESULT: merge, 0 blocking, 4 notes.
