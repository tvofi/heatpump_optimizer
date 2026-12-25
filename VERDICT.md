Fix review: merge ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89

bus-nonce: 4025064ffeb3e63c322b25b7ba4ee4cc

The gate is not waited for: it cannot turn green before the merge, because policy-docs step 12 stays red until this pull request lands. The cloud record ciproxy/4918-ba761dca answers it, and every red in it is named below. Six checks were still running on GitHub at this head at 01:04Z on 2026-12-25; what answers each:
- tests / closures: a full recording, the closure check over every script and no-copies, all exit 0, at this head merged with main (cloud).
- tests / fast (3.14, 1/4): tests/entities.py passes whole at this head merged with main (cloud). It was the only script of that shard to fail at 459a8346896673f7eb0c73476d1fce1da76ff1b0; I read that job's log.
- tests / coverage, tests / arch-instrument and governance / instrument-self-tests: green on GitHub at 459a8346, one line of tests/entities.py away.
- tests / mutation: 524 unpinned sites against 536 at the base, at 459a8346 (cloud); no product line has changed since.
Green on GitHub at this head already: the other three fast shards, typing, replay, and nightly-ha on both Home Assistant versions.

tests/entities.py passes whole at this head merged with main dc1c212439389e7d4ab7e29e49026b847fb2b64c, in the cloud: exit 0. tests/class_ratchet.py, tests/doc_claims.py and tests/harness_headers.py pass on the same merged tree.

Reds seen and accepted, each with its cause.
- tests/stress.py, in the cloud at d7753c6b, same product code: two winter rows over their time budgets, one more in one of two runs, and three coverage counts at 14 of 20 families against 15, because the batch plans six families differently from its base.
- governance / policy-docs, step 12: it runs main's copy of the checker, which gets the census for two rows from this pull request.
- tests / nightly-status: it reports a failed nightly run of main.
- tests / replay at 459a8346, not a required check, and green at this head: loop_cpu_ratio 0.2539 against 0.2503 on a runner twice as fast as the one that passed; no product line differs between the two. It does not show that the batch adds no loop work; that needs batch and base on one runner. Carry: R12-LEDGERED-SURVIVORS

The change since 459a8346896673f7eb0c73476d1fce1da76ff1b0 is one line of tests/entities.py. The lease check's example of a script that takes seconds is now tests/open_meteo.py, recorded at 0.3 s, in place of tests/structure.py, which the closure commit cf0348b4 records at 145.1 s against the limit of 69 s in tests/gate_lock.py. That recording had turned the check red at 459a8346. The line is right: the check is about what the classifier answers for a short script, not about tests/structure.py, and its expected answers are unchanged. tests/run.sh runs tests/open_meteo.py, so the name is a real one. gate_lock.needs_lease answers none for it and slot for tests/structure.py at this head (run by me).

I had asked for the old figure, 57.0, back instead. That was the wrong cure: the long time is real, reported as 129 s at this batch and 34 s at main on GitHub's runner, and it belongs in the recording.

What carries from 459a8346. By tests/closures.json, four scripts read tests/entities.py: entities, class_ratchet, doc_claims and harness_headers. all four ran again at this head; every other result carries, and so does the reading of the product, of which no line differs.

tests/harness_headers.py at 459a8346 passed in one cloud box and was red in another: one harness used 249.7 s of processor time against 240 s. It is a limit on time in a shared box. Carry: dismissed: the same head passed in the other box, and no line of the harness's inputs differs

tests/structure.py takes nearly four times as long as at main, from the counters #4858 adds. It costs the gate about a minute and a half and changes no result. Carry: dismissed: test time only, and the instrument freeze of this round leaves it for the round's end

What follows is the text for 459a8346, kept for the rest of the reading.


This verdict carries from 663c82dd84f4ed1196b5969c27a4129339192082, whose text follows. No product line has changed since; what has is read here.

The nightly check of a price outage. GitHub's nightly-ha was red at 663c82dd: after the feed failed, every entity stayed available. The product is right: this batch refuses a price answer that does not cover now and keeps the last good prices (#4489), and the check tried to use those prices up with exactly such an answer. I had approved the change without seeing that the check relied on the old behaviour. The check now keeps the source broken and moves Home Assistant's clock past the prices' end; the ended curve has a check of its own. The same walk runs in tests/entities.py over the real price fetch, with a bridge that never ends as its control: that one is red on the four checks that matter.

A first version, f2d49502, imported unittest, which puts Home Assistant's blocking-call detector in test mode. I passed it on reading; the nightly's own control caught it. d7753c6b71e2365f233a0b8056a31c061f4afcef removes the import. Loading the driver in Home Assistant 2026.12.0 leaves the detector in test mode at f2d49502 only, not at 663c82dd or d7753c6b (run by me).

nightly-ha at d7753c6b, in a cloud box without the real image, both logs read by me.
- Floor 2025.6.0: every outage check and the blocking control pass, no traceback counted. Red: hb:positive_control, whose stack sampler returns nothing in that box and worked on GitHub at 663c82dd, and run:exit_status, which repeats it.
- Stable 2026.12.3: 66 of 67. Red: log:no_integration_traceback, six counted. The log prints only the first: the camera component missing the library libturbojpeg. Home Assistant logs that once a start; the driver starts it three times and reads two streams of each, which makes six, so none is left for this integration. That is a count, not a reading of all six; the box kept no more. GitHub's own stable run at cf0348b4, on the real image and with the same product code, counts none; its one traceback at 663c82dd was the test's own stack sampler. From cf0348b4 to this head the traceback check itself is unchanged, only a comment beside it.

One ledger row is added, climate.py hvac_action GUARD_OFF, and its line is in the code; of 10419 rows none names a line that is gone. This head joins the closure commit cf0348b4, which adds tests/profiles.py to one closure; the tree is the one git's own merge gives.

In the cloud at 139858e6, with the same product code: tests/coverage_ratchet.py passes and tests/entities.py passes whole, 3332 checks. At d7753c6b tests/entities.py passes whole again in the cloud, with the new outage checks. It also reads tests/closures.json, where this head has one entry more.

Text for 663c82dd:

This verdict replaces the one at b216e48cea4a6371237eb8243a5f9df2f101d011, which I gave without measuring the table tests/ci_budgets.json. tests/ci_ratchet.py refused that head: coordinator_private_reach 6 against 2, from the payment's five direct reads of the coordinator's mode.

The repair, 139858e66b6d99e83b0952e17694190f6b140898. One function, entity.live_mode, reads the mode; climate.py and switch.py call it in place of the five reads, and nothing else changes. What the entities show is the same value from the same place.

The committed tables at that head. tests/ci_ratchet.py's architecture table: all 25 rows within their limit, measured by me, coordinator_private_reach at 2. The typing table's source checks pass, run by me. No tests/*_budgets.json is changed by the repair. In the cloud at the same head the type check with mypy, features_surface.py, features_inputs.py and cycle_lane.py pass. tests/comment_ratchet.py passes at 663c82dd, run by me; the cloud's published record does not hold its result. tests/structure.py and tests/class_ratchet.py pass there by the author's report; tests/structure.py did not finish on this machine in the time I gave it.

The two commits after the repair change tests/mutation_ledger only: one stale row goes, and entity.live_mode and switch.is_on get theirs, both killed by the type check. Their lines are in the code, and of all 10418 rows none names a line that is gone. Seven older rows of functions the repair touched are being measured again.

Carried from 37ae88a3abb304c3f3e25c144e370250000911cf: the commit b216e48c after it changes only tests/mutation_ledger. 192 rows are added, and I checked each of them: its line is in the code at b216e48c, its name agrees with its anchor, and its reason records one script going from green to red. Ten rows are deleted, and none of their lines exists any more. The kills themselves were measured by others at c40a9ce5, bb543f49 and 37ae88a3, not by me.

Carried from 2731b30fa2cfa257534b17c7ff5612a196b32486: the commits since then pay two structure budgets in five files. entity.py loses the property _live_mode, and climate.py and switch.py read the coordinator's mode directly, which the repair above changes again. I ran both entities with the live mode and the published mode set against each other: they follow the live one, as before. In config_flow.py a form helper is shortened with the same fields. tests/structure_budgets.json moves down only: inherited_excess_loc 891 to 811, module_excess_loc 21169 to 21160. tests/structure.py passes at 37ae88a3 in the cloud (811 of a cap of 825, 21160 of 21160). The rest of this text was written for 2731b30fa2cfa257534b17c7ff5612a196b32486 and still holds.

What is judged. Batch B's joined head. Its members keep their own verdicts at the heads that were joined; config-validation's stands at 0c5a4ee2, and the two later commits, one test fixture's price series and one structure record, were read here. Read here as new: the joins, the solver repair (8c52bad3), the small test commits c243a2f8, 273576b6 and bb543f49, the merge of main at c40a9ce5, 2731b30f and the payment.

The solver repair.
- Cause, measured: seven descents run on a price without the start cost and only the lowest was handed to the stage that counts starts. #4659's peak sum changed which one came first, and batch B lost up to 1.07 kr to main in cells with a cycling cost. Started only from main's plan it stayed there; with that plan added it still shipped the dearer one (ev/ANSWER.md).
- After the repair, 22 cells against main 4230235a (ev/REPAIRED.md): cheaper in 21 at main's peak sum, dearer in 1 by 0.009 kr, mean -0.50; cheaper in 22 of 22 at batch B's, mean -0.60. No cell is dearer than batch B before it. Evaluations over all cells are 10.1 % below main's; winter/tariff+cycle alone is 26.8 % above on this machine; the cloud's figure stands below.
- Null control: the 8 cells without a cycling cost give batch B's price and evaluations unchanged. An install that cannot duty-cycle prices a start without a cycling cost, so it is reached: three cells, all cheaper than main, one 0.20 kr dearer than batch B before the repair.
- The cells were run on 87e5981c. Ten of them were repeated on c40a9ce5, and plans, prices, evaluations and starts are the same bit for bit. No line of the solver differs between c40a9ce5 and this head.
- Fourteen faults planted in the repair: thirteen fail a check of the repair by name (ev/faults.txt). One passes the repair's own checks: only the lowest end's projection stays a candidate, the other ends' are left out. Their run plans are still scored, so the loss is one candidate per end and never a wrong price.

Found and repaired. The multi-start returns one more field, and test stand-ins without it broke where a start costs. tests/features_plan.py stopped with an error. In tests/features.py the control solve of two checks failed inside and shipped a raw guess, 9230 where it had been 53.75, and both checks stayed green (ev/control-arm.txt). At this head the stand-ins carry the field, the solve must not report a failure, and the control's price is bounded. Two more stand-ins the author found are read and right: one took a table of ends for a plan, and one counted calls that now run once per end.

The merge of main. tests/structure.py keeps every function of both sides, none doubled. A package older than the counting rules takes a missing seam from the branch's map; a unit neither map names still fails; where both name it, the older map holds. Read; run in the cloud, not by me.

Not run by me: any whole test script but tests/comment_ratchet.py, tests/stress.py and the gate. In the cloud at 2731b30f, whose solver this head shares: tests/features.py passes whole, as dispatch reports. tests/stress.py fails 4 of 136 checks. Three are coverage checks, 14 of 20 scenario families where 15 are needed, because this batch plans six of them anew; they clear by themselves from the push after the one that lands this batch. The fourth is cost: winter/tariff+cycle 255 against 207 and winter/tariff+pv+cycle 268 against 212, with 2618 evaluations against main's 1800. The coordinator accepted that figure, and a follow-up in batch D is to cure it; main's stress job stays red until then. light_new/winter, 65 against 55, has an unchanged plan and looks like the machine or an old record: 1.015 times main over 44 unchanged scenarios.

Notes.
- Named checks are still wanted for config_flow.py async_step_reauth_confirm 0591842e, settings_index.py refused_fields 559948e7 and config_flow.py async_show_form BOOLOP a19377ba: only the type check finds them. The reason of repairs.py 18acf7e6 must name the unused import; boost.py 78bb1ce3 moves to killed_by; climate.py hvac_action gets its row. Carry: R12-LEDGERED-SURVIVORS
- A named check that every end's projection is a candidate, not the lowest one's alone (optimizer.py _best_runs). Carry: R12-LEDGERED-SURVIVORS
- Processor time for winter/tariff+cycle on a loaded machine: main 6.80 and 6.72 s, repaired 10.37 and 11.04 s, for 26.8 % more evaluations; 45 % more on the cloud's Linux. Carry: dismissed: the coordinator accepted it, the cure is ordered in batch D
- r11_honest_starts_runs_mutants.json holds 17 entries whose old text the code no longer has, 2 of them by this repair; no test reads them against the code. Carry: R12-LEDGERED-SURVIVORS
- The body names the installs that cannot duty-cycle, and says the 20.5 C cell is repaired. Carry: dismissed: body text, sent to the author with the figures
