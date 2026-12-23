Fix review: merge 7befffc4e142e6b591edacee09330d0a9929ff1e

bus-nonce: 403d12be47ee6b4ffd921ce08b6b6ce4
pending-ci: gate

Second review round, on the delta c5a8801a..7befffc4: the closures limit 100 to 150, its floor check in tests/entities.py, and the wording of two workflow comments. The code change is sound and the first round's block is repaired at its cause. CI has not run at this head.

## Findings

- `tools/policy/field_coverage.mjs` still runs past the 5-minute follow-up trigger (370.6 s on job 158028547696). The body now names an owner group, but says the orchestrator has yet to add the item to that group's brief, so the task is owed after the merge. Carry: #3394

## Notes

- Note: figure: the body's local `tests/entities.py` run ended with one failure it could not explain (#2835's BASH_ENV check). The run was not repeated here; the CI run at the merged head settles it.

## Evidence

- RESULT CI state: `merge_train.py classify --pr 4840` exits 1, `RED pending: none red: gate`. Every check run at this head was skipped or cancelled between 09:01:35Z and 09:01:59Z, and both CI runs (51292891847, 51292891933) concluded cancelled at attempt 1. The two `gate` runs are cancelled, not failed. This matches the cancellation by the owner's queue order given in the dispatch note, so it is not taken as a block.
- RESULT no stand-in result exists: origin has no `ciproxy/4840-7befffc4*` ref, only 2200b5f6 and c5a8801a, which are other heads. Nothing from CI vouches for this head yet; the batch result has to.
- RESULT first-round block: `tests / closures` was cut at its own 100-minute limit. The head parses to 150, and the finding about its margin is settled by the same change. The raised limit is unexercised, since no closures job has run at this head.
- RESULT mutation proof of the new check, reviewer-built driver (ev/mut2.py) executing the tree's own two statements: 150, 149 and 112 pass; 100, 111, the limit absent, the limit at step level only, a quoted "150" and an expression all fail. Both names it reads are bound earlier in the file.
- RESULT mutation proof of the graders-head-copy pin, first round's driver re-run: head 3 of 3 pass; tests.yml back to 10 fails 2; `_PT_JOB_CANON` back to 10 fails 2.
- RESULT agreement.mjs reads unregistered=1 at 2200b5f6 and unregistered=0 at this head, as the body says. Seven other rows refused in both runs because this seat fed the tool a malformed Python-side file, so they are unread here.
- RESULT cited jobs re-derived from the Actions API: 157209464706 succeeded in 98.95 minutes; the six named closures jobs were each cancelled at 100.3 minutes; 158028547696 took 9m 47s.
- RESULT population only sampled: 97 concluded closures jobs from 240 CI runs of 2026-12-20 to 22, of which 50 successes of 20 minutes or more, median 50.0, slowest 98.95, 7 at 90 or more. That is consistent with the body's 122, 52.6 and 11 over a longer window, which were not re-derived in full.
- RESULT not verified: the projection of 105.0 to 111.3 minutes, on which the floor of 112 rests. The limit of 150 does not depend on its exact value.
- RESULT local checks at the head: tests/structure.py, tests/closure.py no-copies and tools/ci/gate.py --self-test (180 checks) exit 0.
- RESULT `git merge-tree --write-tree origin/main 7befffc4e142e6b591edacee09330d0a9929ff1e` exits 0 against main 6502411c.
- RESULT the diff touches no production file, golden, claim file, VERSION, notes heading or budget, so the drift, D12 and visual steps have no subject.
- RESULT comms: the inbox held one STOP saying the result is already on origin. That was true only of the first round (nonce 3c2939e9); this nonce's return ref did not exist, so the short remaining checks were finished and this verdict pushed. No heartbeat loop was started.
