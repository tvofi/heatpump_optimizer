Fix review: merge ee57e0473de1bc1a87ea4b2bfc3dc1c20ada3341
pending-ci: gate

Round 3 of #4843, delta review: only `git diff 6f7652790259840bcea3311f67a7bfd1f61112f3 ee57e0473de1bc1a87ea4b2bfc3dc1c20ada3341`, five commits in a line with no merge of main among them. The last reviewed head is 6f765279, blocked in `probe/pre-4843-6f765279`. No cloud test has run on this head.

## The previous block is resolved

One item: a fit restored armed was seeded with the configured free heat, not the learned one. The previous reviewer's harness, unchanged, at both ends (`ev/gains_seed_both_ends.txt`; learned 0.9 kW, configured 0.3 kW):

- RESULT at 6f765279 the prior is 0.900 at the press and 0.300 after the restart. At this head it is 0.900 and 0.900, with the stores loaded together or one after the other.
- RESULT null, free-heat learner off: 0.300 throughout, at both ends.
- RESULT `ev/gains_effect.txt`, re-run at this head: on `heavy_old` with 0.9 kW of extra free heat, a fit on the learned prior adopts 0.95 and a fit on the configured prior adopts 0.86, over the 0.100 bar. A restored fit now carries the learned prior, so it is on the first of these. The script's `press` column is the learned prior and its `restored` column the configured one, as at the last head. It sets each prior itself, so it shows what the prior is worth, not that the restart keeps it.
- The assertion that verdict asked for is in `tests/features_model.py`: the prior after a restart, with the learner on and off, in both load orders.
- The restart-kind harness from round 2 gives the same seven answers at both ends (`ev/restart_kind_both_ends.txt`).

## The class

The class is a waiting fit left on an older plant than the one published. The repair does not patch the restart line. `_refresh_model_corrections` now re-seeds a waiting experiment each time it publishes the plant, and the thermal load calls it at its read.

- By call site: the experiment's step has one caller, `_run_system_identification`, reached only from `async_run_optimization`. The update cycle always runs the state refresh, which ends in that publish, before it solves. An exception before the publish also stops the solve. The solve's own re-run is the one path to the step without a new publish, and it follows one.
- RESULT my extra routes at both ends (`ev/attack.py`, `ev/attack_both_ends.txt`), with the accuracy load started first. At 6f765279 a single-zone and a two-zone fit both come back on 0.300 kW and an unscaled heat loss; at this head both come back as they were pressed. A stored probe and a stored sweep are unchanged. A thermal read that fails, and an empty thermal store, leave the fit armed on the configured house, and nothing hangs. Null, nothing pressed: idle at both ends.

## Findings

Note: stale-body: the body on `handoff-body/r12-fix-4843` still names 6f765279 as its head and has no section for this repair. Its "362 of 362" and its account of `_async_load_accuracy` seeding the fit a second time describe code this head removed. It needs this head, this repair's mutation proof and null control before the pull request moves.
Carry: dismissed: paperwork owed on this pull request

Note: reset-inside-a-cycle: a learner reset or snapshot restore that lands between a cycle's state refresh and its step, in the one cycle where the experiment starts, still starts it on the seed from before. This is from reading the code, not a run. Any other timing is caught by the next publish, and on main an armed fit never follows a reset at all.
Carry: dismissed: seconds-wide window, narrower than main

Note: class-ratchet-red: `tests/class_ratchet.py` reads N-stale-step-actuation 31 against 30 at this head, as at 6f765279, and exits 1. The topic the body waits on merged as #4873. In a local merge of this head with main f9d635d9 the script exits 0 with no class failed.
Carry: dismissed: cleared by merging current main

## Checked on the delta

- RESULT my mutants, 6 of 6 killed by `tests/features_model.py`, and an inert edit stays green (`ev/mutants.txt`): the publish at the thermal read dropped, the re-seed dropped, the press's wait for the thermal store dropped, a started experiment re-seeded, the stand-down dropped, the re-seed placed before the publish.
- RESULT at this head: `tests/features_model.py` 367, `tests/features_actuation.py` 212, `tests/finite_boundary.py` 140, `tests/structure.py`, `tests/comment_ratchet.py`, `tests/doc_claims.py` and the features freeze, all exit 0 (`ev/suites.txt`).
- RESULT in the local merge with main f9d635d9, which has no conflict: `tests/features_model.py` 373, `tests/structure.py` and `tests/class_ratchet.py`, all exit 0.
- The press now waits for the thermal read. That wait ends when the read succeeds or fails, and returns at once if no read has started.
- Budgets: `class_excess_loc`, `max_class_loc` and `module_excess_loc` each go down by one, and all three are below main's. Shortened docstrings pay for that: one line in the coordinator class, whose code lines are level, and `follow_plant` in `sysid.py`. The text cut from `arm` described a slab-speed refusal that #1329 had already replaced, so I count it as spent prose. No budget value is above either parent.
- The one stub the delta adds to `tests/features.py` replaces the publish on a test double with no sensors; the real publish is driven in `tests/features_model.py`.
- The delta touches no version file, golden, claim or policy file.
- `tests/entities.py` had not finished here after more than 25 minutes, so I have no result for it. Its 58 FAIL lines so far all carry the labels of the detectors' own planted cases and retries. The cloud test decides.
- Not run: `tests/features.py`, `tests/golden.py`, `tests/stress.py`, the mutation table and the gate; the cloud test decides those. The finder's #4456 harness is not in the tree. The two new ledger pins were read, and my mutants cover the same guard, but I did not re-drive the pins themselves.
