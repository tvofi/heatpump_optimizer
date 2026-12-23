Fix review: blocked 2e6ed66cae3ba1454b24a7c5c595410ab3b34b73 harness: an async_cycle call with literal off=False, stale=False counts as the error retry and the stale release of every hold

bus-nonce: 4be3914ea3c949177d08eda38f3a384a

Round 2, scope delta over 4ec7b9e1455bfbbe80455de00f20d3bb37c37b67. The delta touches no custom_components/ file, so the scope is not widened. The three findings of round 1 are resolved as planted; one release trigger is still accepted without checking what it releases.

## Block

1. `tools/audit/operation_runner.py`, `discover_holds` (`triggers["async_cycle"]` and `cycles_when_stale`): any live reference to `off_restore.async_cycle` is taken as a retry after an error, a post-upgrade recovery and a stale-plan hand-back for every key. The call's `off` and `stale` arguments are never read. The live tree has two calls: `coordinator._apply_action` (passes `self._mode == MODE_OFF` and the stale flag), and `supply_hold.cycle_pass`, which passes the literals `off=False, stale=False, cooling=True`. By `off_restore.async_cycle`'s own body the second restores only the `cooling=True` keys, never a stale or an off one. It alone satisfies the runner, so the runner cannot see the live stale hand-back disappear.
   - On a temporary copy of the live tree at this head, replacing the coordinator's `off_restore.async_cycle(` call by an unrelated one leaves `run` at the same 12 `heat_curve` cells: no finding for `compressor_frequency`, `mixing_valve_target` or `circulation_space`, the stale-gated `stale=True` holds that call releases.
   - Passing the literal `False` as its `stale`, or as both `off` and `stale`: also 12, unchanged.
   - Control: removing both calls gives 44 (12 new `stale_unreleased_hold`, 10 `error_exit_no_retry`, 10 `post_upgrade_unreleased`). Removing only the cooling call: 12, correctly.
   - The runner at 4ec7b9e1455bfbbe80455de00f20d3bb37c37b67 has the same miss (20 in each case). `cycles_when_stale` is this round's code, and this is the class round 1 blocked on: a call that is not the release satisfies the release.
   - The self-test cannot see it: its "no async_cycle" plant removes the only call, and the clean plant's own cycle passes `off=False` while expecting the error retry to be covered.
   Fix: read the two arguments, for instance through `argument_values`. A call whose `stale` is constantly False is no stale release, and one whose `off` is constantly False is no retry of a failed off-restore. Plant a tree whose only cycle is the cooling one, and correct the clean plant. A two-condition sketch (`ev/fix-sketch.diff`) keeps the clean live tree at 12 and reads 44, 24 and 44 on the three misses, and 12 with only the cooling call removed. It is a feasibility check, was not run against the self-test, and is not a proposed patch.
   Carry: dismissed: blocking finding in this PR's own diff (tools/audit/operation_runner.py).

## Findings

- Note: unpinned-sites: the body reports 38 surviving drawn mutants (33 and 5) by category only, without naming the lines, so the claim that each is equivalent cannot be checked from the body. List them under `## Unpinned sites` in the next round. Carry: dismissed: paperwork on this PR's own body, answered in its next round.

## Evidence

Round 1 findings, re-tested at this head on copies of the live tree (`ev/live-probes-head.txt`):
- Removing `_register(SPACE, ...)` reports `circulation_space` as unregistered in 6 states. Removing the two `switch.release` calls, the `release_blind` call, or the coordinator's call to `async_release_switch` each reports `DisinfectionSwitch.turn_on`.
- Removing `async_unload`, `async_expire` or `async_mode_change` reports all ten arms. With both unload and expire removed and unrelated `Other().async_unload()` and `Other().async_expire()` calls planted, all ten are still reported (62 cells).
- Flipping `stale=True` off reports `circulation_space`, `compressor_frequency` and `mixing_valve_target`. Flipping `heat_curve` on clears its 12 cells.
- Flipping the supply hold off reports nothing. Traced (`ev/trace-async-cycle.txt`): `early_cutoff.on_room_event` still reaches `switch_supply` on a stale plan, which is the runner's stated rule.

Mutants (`ev/mutants0.txt`, `ev/mutants1.txt`, `ev/mutants2.txt`): the null survived in each run; the ten the body names, re-spelled by this reviewer since the body carries no spec file, and five of the reviewer's own were all KILLED by `product_reads.py --self-test`. The mutant that makes `cycles_when_stale` always true for a present call is killed; the block above is a call present with the wrong arguments, which no arm plants.

Figures re-derived at this head, all as the body states: self-test 563 arms; scan 34 sites, 49 call sites, 9 holds, 1 self-owned; `enumerate.py d16-writes` 49; seed ledger byte-identical, 204 records, 12 migrated rows; verify 34 sites; run gaps=12 (rc 1); legacy ledger refused (rc 2); selftest_wiring 174/174/0 and 0 index gaps; tmp_paths 0 refused; layout guard 0 refusals; structure ratchet passed; class_ratchet classes=14 controls_run=11 void=2 failed=0; ci_predict no red predicted.
`tests/doc_claims.py` passed locally (476 checks). `tests/entities.py` did not finish within a 100 s cap here (rc 124, no failure printed up to there); CI's own lanes at this head are the evidence for it.
Not re-derived: the 756 and 101 drawn-mutant counts and their survivors, and the `migrate --format tsv` read (`examined=2 moved=4 reached=1`).

The probe scripts, the trace and the mutant spec are this reviewer's own, in `ev/`.

Merge: `git merge-tree --write-tree origin/main 2e6ed66cae3ba1454b24a7c5c595410ab3b34b73` exits 0; LEDGER-MERGE resolved tests/closures.json.
CI: `classify` last printed `WAIT 2e6ed66cae3ba1454b24a7c5c595410ab3b34b73 pending: gate red: none`, while the check-runs API lists the newest `gate` run 158349676392 as success. This block does not depend on CI, so the verdict was returned without waiting for GREEN.

RESULT runner=operation sites=34 call_sites=49 cells=204 gaps=12
RESULT probe=no-coordinator-async_cycle head_gaps=12 clean_gaps=12 want=greater
