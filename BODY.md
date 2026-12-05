Parts C and D of the approved design of R11-INSTR-head-readiness (design/R11-INSTR-head-readiness at 63adc2d194, approved by design-verdict/R11-INSTR-head-readiness; parts A #4027 and B #4068 merged), and the classify hooks made one (design section 2 A). Part E (the tick and proof_watch.py) is not built here; it is routed under `## Forward-carry`.

- **C, packet.** `review_packet.py` asks `merge_train.py classify <head> --pr N --stage review` at every head (before: only when the gate digest held a required red) and renders a pending or not-ready answer as the packet's **first refusal** (`stage_refusal`): a hand-fired reviewer, which never passes the bus, now meets the same answer `bus.sh dispatch` mints on. A landed-carry citation whose id is no commit (`review_carry.resolve_commit`'s test) is that carry's own `carry-landed: unlanded: <id> is not a commit` line; a roster ref that is no object is an unread advisory; with `HPO_BUS_TRAIN_STATE` unset the boarded fact is unread (`train_boarded` returns None) and a shared hot file is an advisory, not a refusal read off an empty train — in `gather` and in `handoff` alike.
- **D.** `Train.fetch_head` (checked: by sha, then `refs/pull/<pr>/head`, then `cat-file -e`) replaces `Train.admit`'s unchecked fetch and runs in `queue_pre_flight.py`'s `entry` before its merge-base read. `merge_pr.sh` replaces its own check-run red read, its mergeState switch and its classify-on-BLOCKED loop with one `classify --stage merge`: ready proceeds and GitHub's UNSTABLE is admitted (every red then non-required, named with its class on the `READY:` line), pending polls, anything else prints `NOT READY: <line>` and exits 1. `merge_train.py add`'s usage line names `<verdict>`.
- **Hooks.** `HPO_CLASSIFY`, read at the top of `merge_train.py` before its imports, execs the named command for `classify` with the caller's argv; `HPO_BUS_CLASSIFY`, `HPO_RELAY_CLASSIFY`, `HPO_MERGE_CLASSIFY`, `CI_WATCH_CLASSIFY` and `HPO_PACKET_CLASSIFY` are gone, so no caller's own environment can be the one that misses an overlay (P-R11-RELAY-CLASSIFY-ENV). `cloud_dispatch.py` and `dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh` set the new name.

Alternatives. (1) Keep a per-caller hook under one shared name: lost, the relay's failure was the variable unset in one loop's environment, which one name read in five places still reaches. (2) Read the hook after `merge_train.py`'s imports: lost, a stubbed call then pays the module's load as well as its compile (measured below). (3) A separate tiny classify wrapper the callers run: lost, a second entry point beside `merge_train.py classify`, which every caller and the instruments guide already name. (4) In `merge_pr.sh`, keep the mergeState switch and add UNSTABLE to the final check only: lost, the script would still decide red from its own check-run read beside the train's, which is design section 2's defect.

**Repair (instrument-self-tests).** At 9d1d3bc2cf the `C packet domain` check's wait set held `tests / fast (3.14) gate`, so `tools/ci/shards.py`'s #3902 READERS census (`census()`, a `git grep -l -F 'fast (3.14'` over tools/, tests/, .github/) read review_packet.py as an unrouted reader of the fast job. The file reads no fast-job name: the fixture is any job name with spaces and parentheses, now `tests / lint (3.14) gate`. Alternative lost: a READERS entry (`fixture`) keyed on the file would silence any later real fast-job read added to review_packet.py (fixer.md step 14), so the route changes and no entry is added.

## Head

626da36f25985e17a54f40e7ef7e201bef21c2bd, on merge base d9347be5be62e27ec7a0629dad9342f6696afc30 (origin/main at 2d6151ee67, 2026-12-05 11:18 UTC, `git merge-tree --write-tree origin/main HEAD` clean, so not merged). The repair's figures below were taken at this head; the rest of this body's figures name the SHA each was taken at (798e158f86 or earlier), whose delta to this head is 9d1d3bc2cf's merge of main and the one fixture line.

## Mutation proof

- Repair, by hand (the line is not one `mutant_run.py --list --diff 9d1d3bc2cf...HEAD` draws as `LINE_REVERT`; it lists only `review_packet.py:1761 STMT_DEL`): review_packet.py at 9d1d3bc2cf restored over the head, `python3 -I tools/ci/shards.py --self-test` prints `FAIL #3902: every file naming the fast job is routed in READERS, and every READERS file names it: got (['tools/audit/seat/review_packet.py'], []), want ([], [])` and `shards self-test: 28 checks, 1 failed`; restored, `28 checks, 0 failed`.

Each fix's revert, applied to the head and run against the named self-test (a scratch driver applying one exact edit, running, restoring; every one KILLED):

- `tools/audit/seat/review_packet.py:317 LINE_REVERT` (ci_facts asks classify only on a required red): `PROOF tools/audit/seat/review_packet.py:317 LINE_REVERT: killed by tools/audit/seat/review_packet.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --in-place --probe`; the packet self-test needs a git checkout at the base already, `tool()` reads `repo()`, so the copy mode reads VACUOUS).
- review_packet.py `if not commit(sha):` → `if False:` — FAIL `C carry: a landed citation at an id that is not a commit`.
- review_packet.py `refusals = ([staged] if staged else []) + refusals` → `refusals = refusals` — the C packet check raises (no head-ready refusal).
- review_packet.py `if boarded is not None:` → `if True:` — FAIL `C hot-file`.
- review_packet.py `train_boarded`'s unset `return None` → `return set()` — FAIL `C wiring`.
- review_packet.py `"--stage", "review"` dropped — FAIL `P345` (argv pin).
- review_packet.py `if why.startswith(CLASSIFY_UNREAD):` → `if False:` — FAIL `C packet null`.
- queue_pre_flight.py `self.t.fetch_head(pr, h)` → `pass` — FAIL `D pre-flight: a head absent from this clone and present at origin is fetched first and passes`.
- merge_train.py `fetch_head`'s `if code or ... cat-file ...` → `if False:` — FAIL `D pre-flight null: a head absent at origin too still parks`.
- merge_pr.sh `CLEAN|HAS_HOOKS|UNSTABLE` → `CLEAN|HAS_HOOKS` — FAIL `UNSTABLE with every red non-required merges (not clean)`.
- merge_pr.sh `--stage merge` dropped — FAIL `the merge stage is asked once, at the head, with --stage merge`.
- merge_train.py `Train.admit`'s `self.fetch_head(pr, h)` reverted to the unchecked fetch — FAIL `R11-INSTR-head-readiness part D: Train.admit and queue_pre_flight.py's entry fetch the head through the one checked Train.fetch_head` (survived prepr's diff mutants; the wiring check was added for it). `fetch_head`'s first-fetch return guard off (prepr's GUARD_OFF survivor) — FAIL `D pre-flight: a head origin serves only under refs/pull/<pr>/head`. cloud_dispatch.py's `env["HPO_CLASSIFY"]` reverted — its self-test goes red.
- merge_pr.sh `[ "$crc" = 0 ] || {...}` → `[ "$crc" = 1 ] && {...}` — FAIL `an unreadable stage (REFUSE rc 2) and an owed approval (rc 4) refuse NOT READY` (this mutant SURVIVED the first cut; the check was added for it).
- merge_train.py the `HPO_CLASSIFY` exec guard → `if False:` — ci-watch.sh FAIL `W13` (its stub is then never reached).

## Null control

- Repair: the unmodified head 9d1d3bc2cf reads `shards self-test: 28 checks, 1 failed` locally, as CI's job 145640639645 did; at 626da36f25 `28 checks, 0 failed`, the census returning `([], [])` over the whole tree. The domain check keeps its shape at the head: `C packet domain: every (answer, cause, reds, waits) of the stage suffix, 144 lines, names with spaces included` ok, `review_packet self-test: 147 checks, 0 failed`.

Each new check has its null beside it, green at the head: a real commit cited beside the non-commit one is read on, and a commit off a readable roster ref still refuses; a read train that does not board a shared hot file still refuses; a ready answer and a suffix-less read add no head-ready refusal; a head absent at origin too still parks; UNSTABLE with a required introduced red, and a ready answer beside GitHub's BLOCKED, still exit 1. The unmodified tree, run at 659e9bd5d7: `unlanded_carries([(3, "deadbee0")], ..., lambda s: is_ancestor(s, "HEAD"))` raises `Unavailable: git merge-base --is-ancestor deadbee0 HEAD: fatal: Not a valid object name deadbee0` (the packet's rc 3); at the head `landed_reading` of the same returns `['carry-landed: unlanded: deadbee0 is not a commit (carry 3 is cited as landed at it)']`.

## Figures

- Repair, at 626da36f25: `python3 -I tools/ci/shards.py --self-test` 28 checks 0 failed (the census over every file under tools/, tests/, .github/ naming `fast (3.14`: none unrouted, none stale); `python3 -I tools/audit/seat/review_packet.py --self-test` 147 checks 0 failed; `python3 tests/structure.py` STRUCTURE RATCHET PASSED; `python3 tests/closure.py select --diff d9347be5be --workdir <d>` prints `MODE: FULL` (reason: tools/ci/selftest_closures.json changes the gate itself), left to CI.

- Self-tests at 508fc97301 (its delta to the head is the `-I` flag on bus.sh's two classify calls and review_packet.py's one; `bash tools/audit/seat/bus.sh --self-test` 261/0 and the packet's 147/0 re-run at 798e158f86): `python3 -I tools/audit/seat/review_packet.py --self-test` 147 checks 0 failed; `bash tools/audit/seat/merge_pr.sh --self-test` 54/0; `python3 tools/audit/seat/queue_pre_flight.py --self-test` 60/0; `python3 -I tools/audit/seat/merge_train.py --self-test` 889/0; `bash tools/audit/seat/bus.sh --self-test` 261/0; `bash tools/audit/seat/cloud_relay.sh --self-test` 549/0; `bash tools/audit/seat/ci-watch.sh --self-test` 18/0; `python3 tools/audit/seat/cloud_dispatch.py --self-test` 212/0 (the last four at f8d5729214, whose delta to the head touches none of those four files nor a file they run).
- F2, the per-caller classify hooks: `git grep -o -h '[A-Z_]*CLASSIFY:-' <rev> -- tools/audit/seat | sort -u` prints 4 names at the base (CI_WATCH, HPO_BUS, HPO_MERGE, HPO_RELAY) and 0 at the head; `git grep -c HPO_PACKET_CLASSIFY <rev> -- tools/audit/seat/review_packet.py` 6 at the base, 0 at the head. The one reader: `git grep -n 'os.environ.get("HPO_CLASSIFY")' HEAD -- tools/audit/seat` prints merge_train.py's guard and the packet self-test's save, nothing else.
- Stage-suffix domain (step 8): the packet self-test's `C packet domain` check generates 144 lines (3 answers x 8 causes x 3 red sets x 2 wait sets, names with spaces) and asserts each refuses exactly when not ready; its null is the 48 ready lines answering None.
- Hook start cost: `python3 -I tools/audit/seat/merge_train.py --help` 0.28-0.30 s warm against 0.01 s for `python3 -I -c pass`; a stubbed `classify` through the guard 0.225 s (the module's compile, which reading before the imports does not avoid).
- Self-test wall time, design note r5, sequential on this host, base 659e9bd5d7 then head (`date` around each run): `bash tools/audit/seat/bus.sh --self-test` 108.1 s base, 137.8 s head (+29.7 s, its stubbed classify calls each now starting an interpreter on merge_train.py); `bash tools/audit/seat/cloud_relay.sh --self-test` 207.3 s base, 206.5 s head (its stub is called a few times only). `tests/entities.py` ran beside the base bus run, so the bus delta is an upper-bound reading of one pair, not a mean.
- Scope: `python3 tests/closure.py select --diff 659e9bd5d7 --workdir <d>` prints `MODE: SCOPED -- 2 script(s) run, 36 scoped out`; `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` ALL 449 checks PASSED; `PYTHONPATH=tests/hastub python3 tests/entities.py` ALL 2896 ENTITY CHECKS PASSED.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Self-test scope: `ci_predict.py` (in `tools/pr/prepr.sh`) drew `review-packet: files misses tools/audit/seat/review_carry.py`, repaired by `python3 tools/ci/selftest_scope.py record --step review-packet`; and `verdict-bus` and `review-packet: dirs misses tests/hastub`, because bus.sh and review_packet.py now really start merge_train.py and did so without `-I`, so CI's PYTHONPATH reached the stub tree: repaired by `-I` (the other three callers already pass it), not by recording the read. The `carry-check-and-the` and `merge-train` `tests/hastub` misses are drawn at the merge base too, main's to absorb.

## Unpinned sites

`prepr.sh`'s diff mutants at 798e158f86 (MUTANT_CMD the packet self-test, in place) report 17 survivors. Five sit in files that self-test does not run and are killed by their own file's check (Mutation proof above): cloud_dispatch.py's `HPO_CLASSIFY` line (LINE_REVERT, STMT_DEL: `python3 tools/audit/seat/cloud_dispatch.py --self-test` rc 1), `Train.admit`'s fetch (LINE_REVERT, CALL_DEL: `python3 -I tools/audit/seat/merge_train.py --self-test` rc 1, the part D wiring check) and `fetch_head`'s first-fetch guard (GUARD_OFF: `python3 tools/audit/seat/queue_pre_flight.py --self-test` rc 1). The other twelve:
- review_packet.py self-test scaffolding: the stub's environment save and restore (`saved = os.environ.get("HPO_CLASSIFY")`, its pop and its restore) and the four L3 `ci_facts(..., classify=asked)` calls with the `CONST_SWAP` of one's pull-request number: reverting them changes what the self-test isolates, not what the packet does (the L3 counts are keyed per pull request and read no classify answer). Disposition: self-test fixture lines, no production behaviour.
- review_packet.py `hot_prs`'s return annotation: a type annotation, no behaviour. Disposition: annotation.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 659e9bd5d7`: `Architecture score: dS +0.0000 NULL`.

## Red checks

- governance / instrument-self-tests (step `ci-shards`, `tools/ci/shards.py --self-test`), red at 9d1d3bc2cf, introduced by this pull request's `C packet domain` fixture; repaired at 626da36f25 (above). Cheaper detector: the same self-test, about one second locally, which `governance.yml` scopes by `tools/**` and so selects on this diff; prepr.sh's step 6d STEP REPLAY is the local path that runs a keyed step, bounded by `HPO_STEP_REPLAY_BUDGET_S`. Root cause and process state are a separate seat's (defect-root-cause.md, What is owed 2); not this repair's to assert.

## Forward-carry

- Carry 0 (row R and the flow board): re-measured, `grep -c 2026-11-29 dev/programme/RULINGS.md` prints 0 at the base, so the ruling the carry quotes is still unrecorded and row R's two cells stay as today (design section 3, note n3). The flow board's before and after are not measurable from this seat: they live in the orchestrator host's `$HPO_STATE_DIR`, unset here (design F4). Both are the owner's ruling and the orchestrator host's measurement. Carry: R11-INSTR-head-readiness-P3
- Carry 1: the hand-fired reviewer now meets the review stage (part C, above) and the hot-file read is unread, not unboarded, in a cloud seat; dispatch and mint through the predicate are part B (#4068). Carry: dismissed: closed in this pull request
- Carry 2: confirm's signed-not-posted state and the carried live head are part B (#4068, `posted-verdict` read-back); the gate sweep re-running a newer review-event gate is design/R11-CARRY-MERGE-TRAIN part C's. Carry: dismissed: owned by design/R11-CARRY-MERGE-TRAIN part C per the approved design's section 1. A non-required red is named with its class on merge_pr.sh's `READY:` line; naming its owner is not derived by head_ready. Carry: R11-CARRY-MERGE-TRAIN-P3
- Carry 3: one hook (Figures, F2). Carry: dismissed: closed in this pull request
- Carry 4: non-commit carry id and an unreadable roster ancestor (part C), the pre-flight fetch, `add`'s usage line and merge_pr.sh's proceed-then-exit-1 (part D) are closed here; merge_pr.sh's exit at UNSTABLE re-measured at the base by reading: `OPTIONAL-RED, proceeding` then `[ "$st" = CLEAN ] || [ "$st" = HAS_HOOKS ] || { echo "not clean"; exit 1; }`. The no-copies check at merge was not measured here (the design's evidence row D: a composed pair in the train's self-test repo, merge_train.py). Carry: R11-CARRY-MERGE-TRAIN-P3
- Part D's other half, the three in-process `classify_at` readers of merge_train.py (`classify_cmd`'s legacy word, `pre_approval_refusal`, `rejoin`) and `Train.admit`/`policy_refusal` taking red and wait from the stage-train answer, is not built here: merge_train.py is R11-CARRY-MERGE-TRAIN-P3's next file. Carry: R11-CARRY-MERGE-TRAIN-P3
- Part E (orchestrator_tick.py's review and merge readers, proof_watch.py's `required_state`), a split part the approved plan names, is not built here: neither file is in this group's roster files, so it is landed as the brief carry of the new group R11-INSTR-head-readiness-P4 on handoff/audit-r11-roster at cfe7478860. Carry: R11-INSTR-head-readiness-P4

## Friction

- step-ref: stale: refs/heads/handoff-wip/r11-instr-head-readiness-p3 held the previous round's BLOCKED.md (8402101dde) on 798e158f86, not an ancestor of the repair, so the fast-forward-only step push was refused and the repair went straight to handoff/ (a fast-forward from 798e158f86); the step ref is deleted after this body lands. Carry: dismissed: the deletion this handoff already performs clears it
- frugal-inline-guard: cost: the session's inline-read guard refuses the sixth search or read per prompt, so each self-test harness was read through a locator subagent before editing. Carry: dismissed: a harness setting outside this repository

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

