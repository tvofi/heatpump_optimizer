Fix review: blocked fcc82e023d7a9c2d1dcb7313f6e47c72653dde74 pending: the records marked owed below

Nothing in the code holds this verdict. It waits for the records marked owed.

What is judged. Batch C's joined head. Each member keeps its own verdict at the head that was joined: modes-F f4464397, nzone-physics 8a9f83ef, m1-input-boundary f07477bf, money-settlement 4a90d7e9, dhw-legs a83ac260, learners-sysid-F 4549481e, m2 part 1 837d6856, nzone-learner part 1 5da34abd, cycle-lifecycle 99b7ade1. The joins up to 18316ac139aae34ba22847e37cf577de8c60dd02 have a verdict of their own. Read here as new: everything after it, and the whole joined tree by the checks below.

After 18316ac1.
- Nine joins with batch B, none with a hand resolution in code. Batch B's own changes have batch B's verdict.
- Small commits, no production line in any. The learner class check now sees a store into a mapping a learner keeps, which is what part 1 of the zone learner does; the census lists the loader it had missed. Two modules enter two closures, one module enters the module map. The experiment-interval checks move from features_actuation.py to features_model.py: compared line by line, no check is lost or changed, only imports and headers differ. Two audit scopes are split anew; the scope check passes.

The five reds seen at 18316ac1 are gone in the cloud: the class check, the module map, the harness headers and the closures of finite_boundary.py, structure.py and typing_ruler.py; the test import that failed was repaired.

Checked on the whole tree at 2566b9b875c265c57adfe1d76c4a1964a90e7d49.
- 28037 uses of production names in 962 test, harness and tool files, against the modules as they load. The tests miss none. Batch C breaks one name used by three audit harnesses, noted below.
- 10168 ledger rows against the code: ten name a line that is gone, and batch B's ledger commit deletes exactly those ten.
- The architecture table of tests/ci_ratchet.py: 24 of 25 rows within their limit. coordinator_private_reach reads 6 against 2, from batch B; repaired in batch B at 139858e66b6d99e83b0952e17694190f6b140898, where it reads 2.
- In the cloud at that head: features.py, doc_claims.py, config_flow_steps.py, typing_ruler.py, env_drift.py, structure.py, class_ratchet.py and harness_headers.py pass. entities.py fails 3 of 3337: the two above, by a stale mark and that row, and the unpinned total, 1088 against 779, which the pins of this batch are to bring down.

From 2566b9b8 to this head. Batch B's later heads are joined, up to 459a8346896673f7eb0c73476d1fce1da76ff1b0: each join adds exactly batch B's own delta, with no hand resolution. Two ledger rows of batch B go, because this batch rewrote their line. Then tests only: an interval pays the price known at capture, with a control without one; four money lines and the gaps in an options page's text get a check that fails by name. Two checks moved from features_cycle.py to features_plan.py unchanged. No product line but batch B's has changed. Of 10350 ledger rows none names a line that is gone; the stale mark and the coordinator_private_reach row above are cured. The last commit is batch B's own one-line change of the lease check's example script, the same line as at ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89.

The record that answers each check. "Merged" is with main dc1c212439389e7d4ab7e29e49026b847fb2b64c; every record is a branch under ciproxy/.

| check | record | result |
|---|---|---|
| structure, class_ratchet, policy_lint, briefs, closure no-copies (part a) | batchc-2d960d09-p-a, merged | exit 0 each |
| tests/stress.py (part a) | batchc-2d960d09-p-a, merged | 4 of 136 red, named below |
| tests/features.py (part c) | batchc-2d960d09-p-features | exit 0 |
| ten scripts (part d), tests/layout.py run directly | batchc-2d960d09-p-d, merged | exit 0 each |
| shard 6 (part h) | batchc-2d960d09-p-h, merged | exit 0 |
| coverage and its ratchet | batchc-2d960d09-coverage | exit 0 each, read below |
| nightly-ha, both versions | batchc-2d960d09-nightly-r3 | read below |
| type check, doc_claims, env_drift, harness_headers, config_flow_steps | batchc-2566b9b8-rest | exit 0 each; to be run again where a file they read has changed |
| tests/entities.py (part b) | owed | owed |
| instrument self-tests (parts e, i) | owed | owed |
| closures (part f) | owed | owed |
| shard 5 (part g) | owed | owed |
| mutation table | owed | owed |

The coverage record says FAIL while its measurement and ratchet exit 0; I read its logs. Two scripts were red under the coverage tracer, which the step does not judge. golden.py compares solver figures strictly, where this batch claims its drift and env_drift.py is the check. entities.py has 5 of 3340 red: four checks of the reach tracer, which count one process more than they started, and the pin total, 894 against 779. The four are checks of one tracer run under another, and the plain run of entities.py at 2566b9b8 had none of them; the plain run at the pins' head decides.

nightly-ha at this head merged with main, in a cloud box, whole logs published (ciproxy/batchc-2d960d09-nightly-r3) and read by me where red.
- Stable 2026.12.3: all 67 checks pass, the outage checks, the blocking control and the traceback count among them.
- Floor 2025.6.0: 64 of 67. hb:positive_control and run:exit_status fail in every such box, whose stack sampler is not allowed to look. The third, log:no_worker_exit, came in one of two runs: "Slab estimate learning simulation failed: process worker exited rc=None: write to closed file", as one Home Assistant instance ended. By the code, the stop closes the solve worker's pipe while a learner's replay is about to use it. The solve is told that a stop is no fault (solve_gate.WORKER_STOPPING); the replays in coordinator.py are not, so they warn. The same lines are at main dc1c212439389e7d4ab7e29e49026b847fb2b64c, so this batch neither brings it nor makes it worse, and what a user sees is one warning in the log at a stop. Carry: R12-CLASS-CLOSE-PRODUCT

tests/stress.py, four reds, the same as in batch B and at ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0: three count 14 of 20 families against 15, because the batches plan six families differently from main, and one is a time budget, the two winter rows at 269 and 258 times their reference against 207 and 212, inside the spread batch B's own runs showed. It was not run a second time alone.

The pins. fcc82e023d7a9c2d1dcb7313f6e47c72653dde74 adds 150 rows to tests/mutation_ledger and changes nothing else. I checked each row against the code: its line is there, its name agrees with its anchor, and its reason records one script going from green to red, eight of them stopped at the first red check. Of all 10500 rows none names a line that is gone. The kills were measured by another seat at 5ea352d5243b89cec7eb167b090b9b2e8453c80e, whose product code this head shares; I did not repeat them. By tests/closures.json only tests/entities.py reads the ledger, so every record made at 2d960d090165f03f968d9f9980b2b1939ec28733 carries but that script's and the mutation table's, and the closure check is made at this head.

Not run by me: any whole test script, tests/stress.py, the coverage step and the gate.

Notes.
- Three audit harnesses still read the learners' trust region or the loss rejection from the coordinator (r10_dead_rate_limit.py, r10_trust_relative_bundle.py, r11_no_indoor_learners.py). Carry: R12-NZONE-LEARNER
