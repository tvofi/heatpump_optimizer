Fix review: merge 99e3acfff975158c651b2865f49a0e15bc30b3c3

bus-nonce: 68916526048cc01d7d1c88e8f312f0f4

Round 1 (first review of #4117; no earlier verdict). Scope: full. Diff under tools/audit/seat, tools/ci/selftest_closures.json and dev/programme/delivery only; nothing under custom_components/ or www/, so the D12 matrix (owner order) reaches no axis and no kernel run is owed.

## Evidence

- RESULT classify: `merge_train.py classify 99e3acfff975158c651b2865f49a0e15bc30b3c3 --pr 4117` printed `GREEN 99e3acfff975158c651b2865f49a0e15bc30b3c3 pending: none red: none`, rc 0, twice about 30 minutes apart (ev/classify.txt). The review packet's head-ready refusal came from a GraphQL read this seat cannot make; classify over REST reads the head GREEN. The head is unchanged at the final REST read-back (ev/HEAD.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 99e3acfff975158c651b2865f49a0e15bc30b3c3` rc 0 at origin/main 004f30d3f5 and again at origin/main 3f27f27d60, no conflict (ev/merge-tree.txt).
- RESULT roles: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty; the contract read is current.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). No custom_components line changed, so the `tests / mutation` lane draws no mutant; the mutation proof below is the self-tests' own.
- RESULT self-tests at the head, re-run by this seat (ev/selftests-head.txt): toolchain.py 50 checks 0 failed; remerge_main_selftest.py 11 checks 0 failed; open_driver.py 114 checks 0 failed; train.sh ok; pr_args.sh 299 checks 0 failed; cloud_relay.sh 564 checks 0 failed. Each one matches the body's Figures; the body measured them at 466d22f48b, and the head adds only the delivery row.
- RESULT mutation proof, re-run in a separate worktree at the head with each file restored afterwards (ev/mutants.txt, ev/mutants-relay.txt, ev/mutants-prargs.txt):
  - mut:bound `n <= bound` -> `n < bound`: toolchain self-test rc 1, 4 failed, the same four rows the body names.
  - mut:toprel `:/{p}` -> `{p}`: rc 1, 1 failed (the subdirectory row, got (0, 2) want (2, 2)).
  - mut:relayfresh `if relay_fresh` -> `if true`: cloud_relay self-test rc 1, 4 failed (RELAY-STALE, the loop, the NOTICE row and the absent-ref row).
  - mut:trainfresh deleted: train.sh self-test rc 2 with `the checkout's freshness misjudged`. The stale launch and `add` run the child.
  - mut:stale (pr_args): the head's own mutant arm passes, and its main check (the line naming `STALE CHECKOUT ... behind toolchain/stable`) is the one that kills it. The deletion fails closed through the `could not judge` arm, as the body states.
  - Mutants this seat added: the toolchain NOTICE branch removed (toolchain rc 1, the HPO_ALLOW_STALE_TOOLS row); `--fetch` dropped from relay_fresh (cloud_relay rc 1, 4 failed); tools_level checked out at origin/main again (cloud_relay rc 1, 4 failed, including `the tools tree was moved ... to the promoted ref, never to main's newer tip`); `--fetch` dropped from pr_tools_fresh (pr_args rc 1, 145 failed, every launch refused fail-closed because the scratch clone never gets the ref). All killed.
- RESULT null controls: every row the body names ran green at the head in the self-test logs above: a checkout at the ref, a checkout at main ahead of the ref, main moving with no promotion (open_pr, remerge_main, relay, train), and a promotion only under docs/.
- RESULT figures re-derived at the head and at base 004f30d3f5: `git grep -l -- '--bound 0'` under tools/audit/seat names 6 files at the head and 0 at the base. `git grep -c 'rev-list --count HEAD..origin/main'` in pr_args.sh is 1 at the base and 0 at the head. `git grep -c relay_fresh` in cloud_relay.sh is 0 at the base and 3 at the head.
- RESULT precondition: `git ls-remote origin refs/heads/toolchain/stable` gives 004f30d3f5. The ref every launcher now reads exists on origin, so the merge does not turn every launch into the absent-ref refusal.
- RESULT selftest_closures.json: train-launcher `files` gains only tools/audit/seat/toolchain.py. beatd `probes` replaces 67 explicit paths with 4 `/**` globs. Every removed path is covered by a glob in the new list, so nothing is narrowed (checked by script: 0 uncovered). Neither step's run_sha changed.
- RESULT claims and version: VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched. No claim file is touched, and no fixture moves.
- RESULT class: the remaining origin/main counts under tools/ are beatd.py's self-restart onto origin/main (the restart filter; a beat at main is never behind the promoted ref, as the new docstring states) and orchestrator_tick.py's status lines (lines 1378, 1980 and 2285, which report and refuse no launch). The sites the design names but this diff does not build (merge_train.py's main mirror, merge_pr.sh, the prune guard) are carried in the body to R11-TOOLCHAIN-FRESHNESS.
- RESULT carry: the packet's carry_audit at the head reads 6 finding items, 6 routed, 0 unrouted, 0 bad destinations. The R11-TOOLCHAIN-FRESHNESS group resolves on origin/handoff/audit-r11-roster.
- RESULT red checks: classify reads none red. The owed-reds set (`merge_train.py owed-reds`) is not met, and the body's `## Red checks` is `none`.
- RESULT step 16: the new refusals (STALE CHECKOUT in the launchers, RELAY-STALE in the relay) are not actuator writes. Their release is a promotion reached by moving the checkout. A relay --loop retries on its next pass and never exits; the self-test row `a stale --loop never exits on it` covers this.

## Findings

- Note: stale-body: the body's Wording item names only the train-launcher closure re-record. The diff also rewrites beatd's `probes` in tools/ci/selftest_closures.json (67 paths folded into 4 globs, nothing narrowed) and repairs remerge_main_selftest.py. That self-test failed 4 of 10 checks at base 004f30d3f5 on this seat: its app_push stub read detachment, which remerge_main.sh's `checkout -B` already removed. The head replaces that read with a REFUSE_PUSH stub and passes 11 of 11. Both changes are sound; the body does not state them. Carry: dismissed: paperwork on a sound change, recorded here for the merge record
- Note: friction: this seat's review_packet.py render refused head-ready because its live-head read uses GitHub GraphQL, which cloud sessions cannot reach. merge_train.py classify read the same head over REST. Carry: dismissed: environment limit of the cloud seat, recorded for the orchestrator
