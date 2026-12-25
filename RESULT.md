head=2d960d090165f03f968d9f9980b2b1939ec28733
target=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=g
run.sh rc=0 seconds=2302
VERDICT: PASS

Notes:
- Tested head is the merge commit 33131b3 (head 2d960d09 with main dc1c212 merged in); merged-tree is that merge's tree.
- Command: HPO_FAST_SHARD=5/6 ./tests/run.sh with the brief's exports, GATE_SCOPE=auto. Log: logs/partg-run.log.gz (host paths replaced).
- MODE: SCOPED -- 43 script(s) run, 1 scoped out. SHARD: 5/6. run.sh reports 15 TEST SCRIPT(S) PASSED; 0 SCOPED OUT AND NOT RUN.
- Run ran tests/layout.py anyway (run_always). No ModuleNotFoundError. tests/run.sh was run without PYTHONPATH, as the brief specifies.
- Scratch variable slip: the driver script used an undefined variable for its log path, so the log and W5P_WORK landed outside the repo. Exit code and content are unaffected.
- The 7 FAIL lines below are negative-control output of the a16 debug-collect judge; run.sh still exits 0 and reports all 15 scripts passed. Not individually re-verified beyond that.

FAIL lines (line numbers in partg-run.log) with 3 lines after each:
    |   FAIL a16:debug_inline  [the download 1556B against the 40000B cap; 0 row(s) inline]
    |   FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13619B]
    |   FAIL a16:debug_inline  [TypeError('not serializable')]
    |   FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download -1B]
    |
    |   FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13619B]
    |   FAIL a16:debug_inline  [TypeError('not serializable')]
    |   FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download -1B]
    |   ok   the nightly A16 judge passes a whole bundle and a summary past the cap, and fails each swapped, and a bundle its serializer refuses
    |
    |   FAIL a16:debug_inline  [TypeError('not serializable')]
    |   FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download -1B]
    |   ok   the nightly A16 judge passes a whole bundle and a summary past the cap, and fails each swapped, and a bundle its serializer refuses
    |   FAIL a16:debug_inline  [the download 13619B against the 100B cap; 1 row(s) inline]
    |
    |   FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download -1B]
    |   ok   the nightly A16 judge passes a whole bundle and a summary past the cap, and fails each swapped, and a bundle its serializer refuses
    |   FAIL a16:debug_inline  [the download 13619B against the 100B cap; 1 row(s) inline]
    |   FAIL a16:debug_capped  [bundle 269312B against the 100B cap; the download 1556B]
    |
    |   FAIL a16:debug_inline  [the download 13619B against the 100B cap; 1 row(s) inline]
    |   FAIL a16:debug_capped  [bundle 269312B against the 100B cap; the download 1556B]
    |   ok   the nightly A16 judge fails a bundle carried whole whose download is over the cap
    |   ok   a16:debug_inline  [the download 13619B against the 40000B cap; 1 row(s) inline]
    |
    |   FAIL a16:debug_capped  [bundle 269312B against the 100B cap; the download 1556B]
    |   ok   the nightly A16 judge fails a bundle carried whole whose download is over the cap
    |   ok   a16:debug_inline  [the download 13619B against the 40000B cap; 1 row(s) inline]
    |   FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download 1533B]
    |
    |   FAIL a16:debug_capped  [bundle 269312B against the 40000B cap; the download 1533B]
    |   ok   the nightly A16 judge fails a download over the cap that does not say it is a summary
    |   ok   the nightly lane demands both A16 checks by name
    |   ok   A16's download writer returns the bytes of HA's 2025.2.0 writer, whose body is a payload with no len()
    |

Last 40 lines of log:
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | ALL 119 HARNESS HEADER CHECKS PASSED
    | 
    | ########## wall clock ##########
    |        1s  python3 tests/env_drift.py --claims-only dc1c212439389e7d4ab7e29e49026b847fb2b64c
    |        2s  python3 tests/boost_duration.py
    |      452s  python3 tests/doc_claims.py
    |       52s  python3 tests/config_flow_steps.py
    |        1s  python3 tests/solar_alignment.py
    |       15s  python3 tests/guard_pins.py
    |        3s  python3 tests/debug_collect.py
    |      182s  python3 tests/finite_boundary.py
    |       26s  python3 tests/layout.py
    |        5s  python3 tests/deployment_shape.py
    |      385s  python3 tests/env_drift.py --all dc1c212439389e7d4ab7e29e49026b847fb2b64c
    |     1616s  python3 tests/arch_score.py
    |       96s  python3 tests/arch_score_head.py
    |       96s  python3 tests/backtest.py
    |      205s  python3 tests/harness_headers.py
    |     2302s  TOTAL (3 lane(s))
    | 
    | ########## NOT RUN: scoped out of this gate ##########
    |   (nothing -- every script ran)
    |   tests/layout.py          ran anyway -- run_always, so no scope skips it
    | 
    |   Each line above is a claim that no file changed by this branch is in
    |   that script's MEASURED closure (tests/closures.json, recorded by
    |   tests/derive_closures.sh from real instrumented runs). The claim is
    |   re-checked in full: every push to main touching production runs this
    |   suite unscoped, so a closure that is wrong turns main red at that push.
    |   Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
    | 
    | 15 TEST SCRIPT(S) PASSED; 0 SCOPED OUT AND NOT RUN
    | (see the NOT RUN block above -- this is not a full gate)
    | run.sh rc=0
    | seconds=2302
