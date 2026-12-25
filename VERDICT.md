Fix review: merge 45ac0e077e73bd0add8dd58543e7636a575f5288

bus-nonce: 1823ab9856c0ab144ea44bb755c18e8b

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
| nightly-ha, stable and floor | GitHub, run 51732428910, at this head | both pass; earlier reds read below |
| nightly-ha's third container, stable 2026.12.3 | batchc-f212c4b1-hang-stable-1 and -2 | 12 rounds, no hang; read below |
| tests / replay, not a required check | GitHub job 159925744539 at this head | red, 1 of 232, read below |
| type check | batchc-2d960d09-typing | exit 0 |
| tests/env_drift.py, harness_headers.py, config_flow_steps.py | batchc-2566b9b8-rest | exit 0 each |
| instrument self-tests, odd steps (part e) | batchc-2d960d09m-p-e2, merged with 4c8394524d74a8aa1228baface554ea3921ca99e | exit 0 each |
| instrument self-tests, even steps (part i) | batchc-2d960d09m-p-i | exit 0 each; one lock check failed in one box and passed in the other |
| closures, whole (part f) | batchc-2d960d09m-p-f, merged | recording and check exit 0 |
| shard 5 (part g) | batchc-2d960d09-p-g2 | exit 0 |
| tests/entities.py | batchc-f212c4b1-entities | exit 0, 3340 checks; the FAIL lines in its log are printed by checks that prove a fault is seen, and each such check passes |
| tests/features_plan.py, _model, _cycle, _dhw | batchc-56c57cc7-features-plan, -model, -cycle, -light | exit 0; 459, 625, 31 and 60 checks |
| tests/features_surface.py, class_ratchet.py | batchc-45ac0e07-suites-b2, whose seat was stopped part way; also features_model, _cycle, arch_score_head and assistant | exit 0 each |
| tests/features.py, features_plan.py, _actuation, _dhw, _inputs, block_duty.py | batchc-f212c4b1-suites-a2 | exit 0 each |
| tests/config_flow_steps.py, typing_ruler.py, plan_view.py, card.mjs | batchc-45ac0e07-rest | exit 0 each |
| tests/structure.py, class_ratchet.py, doc_claims.py | batchc-45ac0e07-ratchets | exit 0 each |
| tests/env_drift.py, boost_drift_replay.py, boost_duration.py, cycle_lane.py, debug_collect.py, deployment_shape.py | batchc-45ac0e07-record14 | exit 0 each |
| mutation table | run by me at this head, against main 771c3df73733c612609bb6238f1ded5aebdfcc47 | exit 0: 474 unpinned against 524 |
| closures of the changed scripts | batchc-56c57cc7-closures, batchc-f212c4b1-suites-a2 | exit 0, none under-scoped |

The runs at 56c57cc7 are merged with main 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c, those at this head with 771c3df73733c612609bb6238f1ded5aebdfcc47. In features_plan's log three tracebacks stand; each is raised by a check on purpose, and the check passes.

The coverage record says FAIL while its measurement and ratchet exit 0; I read its logs. Two scripts were red under the coverage tracer, which the step does not judge. golden.py compares solver figures strictly, where this batch claims its drift and env_drift.py is the check. entities.py has 5 of 3340 red: four checks of the reach tracer, which count one process more than they started, and the pin total, 894 against 779. The four are checks of one tracer run under another, and the plain run of entities.py at 2566b9b8 had none of them; the plain run in the table is the one that counts.

nightly-ha at 2d960d09 merged with main, in a cloud box, whole logs published (ciproxy/batchc-2d960d09-nightly-r3) and read by me where red.
- Stable 2026.12.3: all 67 checks pass, the outage checks, the blocking control and the traceback count among them.
- Floor 2025.6.0: 64 of 67. hb:positive_control and run:exit_status fail in every such box, whose stack sampler is not allowed to look. The third, log:no_worker_exit, came in one of two runs: "Slab estimate learning simulation failed: process worker exited rc=None: write to closed file", as one Home Assistant instance ended. By the code, the stop closes the solve worker's pipe while a learner's replay is about to use it. The solve is told that a stop is no fault (solve_gate.WORKER_STOPPING); the replays in coordinator.py are not, so they warn. The same lines are at main dc1c212439389e7d4ab7e29e49026b847fb2b64c, so this batch neither brings it nor makes it worse, and what a user sees is one warning in the log at a stop. Carry: R12-CLASS-CLOSE-PRODUCT

nightly-ha (stable) on GitHub at f53f834f1dd2632ce455daafde838ee23ddaa481, run 51725806122: 1 of 67 red, log:no_integration_traceback. The fault is the test's own. The one traceback is the stall sampler's, a separate process that reads Home Assistant's stacks with CPython 3.14's unwinder; it ended rc=1 with "RuntimeError: Unhandled frame owner 89." The log scan reads the driver's output too, and counted that traceback as this package's because the stack printed next to it names heatpump_optimizer. tests/nightly_ha.py is the same file on main 771c3df7 and here. At f212c4b1, this head but for a docstring, the same check container ran 12 rounds on stable 2026.12.3 in two boxes and 6 on the floor 2025.6.0: no hang, and the sampler did not fail this way on stable.
At this head both nightly-ha jobs pass on GitHub.
The loop stalls in that log are the size main shows on the same runners: the longest was 293.6 ms in the changed save and 498.3 ms in the five saves, against 302.2 and 500.1 ms at ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89. The limit is 1000 ms.
Three of the 12 loop-gap readings under a reload in batchc-f212c4b1-hang-stable-1 are over that limit: 1014.8 and 1345.8 ms in the five saves, 1178.5 ms in the changed save. That box is slow, not the code: the same head in the other box stayed between 303.6 and 387.6 ms in all 12 readings, main 771c3df7 in a third box between 273.1 and 331.0 ms, and GitHub's runners show no difference between this batch and its base. The stall itself, Home Assistant adding the entry's entities in one go on a reload, is on main too. On a slow machine it can pass a second.
Carry: R12-CLASS-CLOSE-PRODUCT

tests / nightly-status on GitHub is red at this head for main's own last nightly: its job mutation-ledger-push failed. The check is not required, and this batch has no part in it.

tests / replay on GitHub is red on one kind of figure: loop_cpu_ratio, the event loop's processor time in a cycle against a reference. On install-away.json, budget 0.2503, the graded readings are 0.2751 at 62f74ff2, 0.2598 at f53f834f and 0.2535 at this head, 10, 4 and 1 per cent over. At 62f74ff2 synthetic-dhw-only.json was over too, 0.1891 against 0.1838, and not since. The replay itself ran to its end each time. The base ba761dca read 0.175, but on a slower class of runner (loop ruler 162 ms against 83 to 88 ms), and tests/replay.py itself records that this ratio follows the runner. So these jobs do not say whether batch C made the loop slower. A pair of both heads on one machine will; it had no result when this was written. The check is not required, and a small speed cost does not hold a merge by the owner's rule: it is measured beside the merge and repaired in a follow-up.
Carry: R12-CLASS-CLOSE-PRODUCT

tests/stress.py, four reds, the same as in batch B and at ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0: three count 14 of 20 families against 15, because the batches plan six families differently from main, and one is a time budget, winter/tariff+cycle and winter/tariff+pv+cycle at 269.2 and 258.4 times their reference against 207.3 and 212.0. This batch does not cause it. I counted the work of both at main 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c and at 62f74ff25777401fe9dcddffce4831c11936d8b3 on one machine: 2318 solver evaluations, 22 runs, 10498418 simulated steps and the objective 154.1722013, the same at both. The growth against the recorded budget came with batch B: the record counts 2618 evaluations against 1800 on main before it. The check may be red on main as well. Carry: R12-LEDGERED-SURVIVORS

From 2d960d090165f03f968d9f9980b2b1939ec28733 to 56c57cc7, all of it tests and ledger; no production line.
- 381 rows in tests/mutation_ledger. I checked each against the code: its line is there, its name agrees with its anchor, and its reason records one script going from green to red. No row of the whole ledger names a line that is gone. Other seats measured the kills; I did not repeat them. Six rows are triage. For the five that call a mutant equivalent I wrote the proof, measured beside a control that does differ, and another reviewer read them. The sixth, on duty_legs.py:43, is an accepted gap: the tool writes a mutant that is no Python. The value is held by a check that a doubled figure fails.
- New checks, each with values on both sides of its limit or branch and the wanted value written by hand. They first stood in tests/features_cycle.py. At 79676ccdc0c1c6ec6f6a15619e385ca2af0e18e9 tests/entities.py refused that: six sections had another home by the module rule in dev/audit/harnesses/features_freeze.py. They now stand first in tests/features_surface.py (four), features_plan.py and features_model.py, with their helpers in tests/plants.py. I compared the lines that left with the lines that came: the text of every check is the same. 51 rows name the new script; its author repeated each of those kills there.

What carries to this head. Between 2d960d09 and 56c57cc7 only tests/features_cycle.py, features_inputs.py, features_surface.py, features_plan.py, features_model.py, plants.py and the ledger differ. So a record made at 2d960d09 stands for every script that by tests/closures.json reads none of them. The scripts that read one ran again at 56c57cc7 or later. The closures were recorded whole at 2d960d09 and again at 56c57cc7 for the four scripts whose files changed. After 56c57cc7 one product file differs, scenario_offer.py, in one function that only the entry's setup reaches. The scripts that exercise it ran again. The others that hold the file in their closure only import the package. Of these, finite_boundary, guard_pins, golden, manual_plan, harness_headers, solar_alignment and wood_advisor ran at this head in batchc-45ac0e07-record14, exit 0 each. card_drift.mjs has not run at this head: that box started it without the plan file tests/plan_view.py writes first, and it stopped at once with that message. Of the card only its version line changed since 2d960d09, and tests/card.mjs passes here. On GitHub all four fast shards pass at this head; the instrument self-tests job was cancelled there, and parts e and i in the table stand for it.

From 56c57cc7 to this head.
- git's own clean merge of main 771c3df7, and two ledger rows dropped whose lines this batch removes. Outside the ledger it brings version numbers, release notes, claim headings and delivery records.
- The repair of what blocked f53f834f1dd2632ce455daafde838ee23ddaa481 (verdict at probe/pre-batch-c-f53f834f-local). GitHub's nightly-ha hung at 62f74ff2: a reload cancelled the scenario offer's search inside Home Assistant's integration lookup, and every later lookup then waited for good. The lookup is now shielded from the cancel. Main never had the fault: its reload does not cancel that search, and it ran 12 rounds clean where this batch hung in round 7.
- The new check in tests/features_surface.py passes, and fails in both its cases when I take the shield out. My own test, a reload inside the lookup, leaves 0 of 2 lookups waiting; before the repair 1 of 2.
- I looked for a second case among the work this batch's unload now cancels and found none: the MQTT subscription waits on nothing shared in Home Assistant 2025.6.0 or 2026.12.3.
- After f212c4b1e3232ecf17a121592b02887d7d8012c7 two lines of one docstring in tests/features_surface.py, shortened for doc_claims.py. Records made at f212c4b1 stand for this head, but for the two scripts that read comments. I ran tests/comment_ratchet.py, the arm that refused the longer sentence: it refuses f212c4b1 and passes here.

Not run by me: tests/entities.py, the feature scripts at this head, tests/stress.py, the closure recordings, the coverage step and the gate; the records above answer for them.

Notes.
- Three audit harnesses still read the learners' trust region or the loss rejection from the coordinator (r10_dead_rate_limit.py, r10_trust_relative_bundle.py, r11_no_indoor_learners.py). Carry: R12-NZONE-LEARNER
