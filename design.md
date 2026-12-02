# R11-INSTR-head-readiness: one readiness table, nine instruments, one ruling owed

Revision 2, answering `Design review: revise 66f82b3b89` (design-verdict/R11-INSTR-head-readiness at 0b1f3fe894): point 1 in F5, part E, section 4 and the restated invariant; point 2 in section 4's one line per site; point 3 in the carry 4 no-copies row and evidence row D; its notes r1-r6 are corrected in the text where they named an error and carried under "Notes for the fixer". Nothing the verdict checked as holding moves.

Base 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 (origin/main); `git diff --stat 95e30c6d40 5b5d86ff38 -- tools/audit/seat tools/pr` prints nothing, so every line number of revision 1 holds. No predecessor has a handoff head. Read as work in progress: handoff-wip/r11-carry-merge-train b7a0ad712f, handoff-wip/r11-carry-machinery-check 26dc8bf513 (no design ref), handoff-wip/r11-carry-tick-owed 3c5d08ac3d; as approved designs: design/R11-CARRY-MERGE-TRAIN f94315c18c and design/R11-CARRY-TICK-OWED 780a64c4a8. Their seams are decided and none is the classification below. The group is on no roster copy: the brief is the dispatch payload's. **Size XL: five parts, five pull requests** (A, then B, C, D, E), over nine instruments.

## Figures

| id | figure | literal | enumerator |
|---|---|---|---|
| F1 | call sites that run `classify` and read its exit code their own way | 6, in 5 files | `git grep -n -o '[A-Z_]*CLASSIFY:-' -- tools/audit/seat` prints the five shell sites; review_packet.py:216 is the sixth |
| F2 | environment hooks replacing that command | 5: the brief's three, plus `HPO_MERGE_CLASSIFY` and `CI_WATCH_CLASSIFY` | `git grep -o -h '[A-Z_]*CLASSIFY:-' -- tools/audit/seat \| sort -u` prints four; review_packet.py:213 reads the fifth |
| F3 | owner rulings dated 2026-11-29 in dev/programme/RULINGS.md | 0 | `grep -c 2026-11-29 dev/programme/RULINGS.md` |
| F4 | carry 0's flow-board and ledger counts | not re-measured: the flow board, the seat ledger and every prototype live under the orchestrator host's state directory, unset in a cloud seat | the fixer's step 1, `tools/audit/seat/flow_metrics.py` on that host |
| F5 | in-process `classify_at` call sites outside self-tests | 5: merge_train.py:744, :3017, :4701; orchestrator_tick.py:1282; proof_watch.py:250 | `git grep -n 'classify_at(' -- tools/audit/seat`, less the definition (:2422) and the self-test lines |

## 1. Each carry at base

| carry | at base | disposition |
|---|---|---|
| 0, inherited red refuses a merge verdict | open: bus.sh `post_verdict` (:597-602) refuses on `classify` rc 1 whatever main carries; `classify_cmd` (merge_train.py:737) reads only the head's runs. No per-context comparison with main exists; `Train.main_green` (:4532) reads main's runs for the train alone. dev/audit/rca/R11-CIRED-INHERITED.md section 2 records the same for `dispatch` | part A; section 3's ruling |
| 1, reviewer minted on an unready head | open: `dispatch` (:805-814) waits on `CHEAP_CHECKS` only (bus.sh:206 "and no other check") and mints at WAIT; `dispatch_handoff` (:933) and any hand-fired reviewer run no `classify` | part B |
| 1, hot-file check reads every verdict unboarded in a cloud seat | open: `train_boarded` (review_packet.py:879) returns the empty set when `HPO_BUS_TRAIN_STATE` is unset; `gather` adds an advisory (:812) and `hot_file_refusals` (:303) still refuses | part C |
| 2, confirm and the carried head | `carry_head` (bus.sh:565) already grades the live carried head (#3936); residue is carry 0's case | part A |
| 2, signed and never posted | open: `confirm_locked` (:1008) signs onto verdict/<pr> before `post_verdict`; a refusal at :600 or :602 leaves the signed commit with only a `BUS refused` line, and no line names the state | part B |
| 2, self-caused non-required red | open: merge_pr.sh:528 prints the names with no class or owner | parts A, D |
| 2, gate sweep re-runs a newer review-event gate | `refresh`, tools/ci/gate.py | Carry: dismissed: design/R11-CARRY-MERGE-TRAIN part C owns it |
| 3, three classifiers | F1, F2: six call sites, five hooks. bus `post_verdict` proceeds on rc 0, 3, 4; bus `dispatch` proceeds on 0, 4 and on 3 by its own pending read; cloud_relay.sh:288 holds on 3 and on 1; review_packet.py `build` (:707-724) pairs its own `gate_digest` with `required_reading`; merge_pr.sh:526-540 asks `classify` only when GitHub's merge state is not UNSTABLE, CLEAN or HAS_HOOKS | parts A, B, C, D |
| 4, packet on a non-commit id | reproduces without a traceback, as a whole-packet refusal: `review_packet.is_ancestor('R11-CARRY-3', 'HEAD')` raises `Unavailable` ("Not a valid object name"), caught in `main` as `review_packet: UNAVAILABLE` rc 3; reached from `unlanded_carries` (:366) and `roster_carry_reader` (:381) | part C |
| 4, pre-flight does not fetch the head | open: queue_pre_flight.py `entry` (:111) runs `git merge-base origin/main <head>` (:147) with no fetch, so an absent object reads `PARK files`; `Train.admit` fetches first (merge_train.py:4242) | part D |
| 4, train add's verdict argument | `add` refuses with "<verdict> is owed" (:12079); the positional is declared optional (:11977), so usage does not say it | part D, one usage line |
| 4, no-copies at merge | no instrument grades a merge tree: `git grep -n 'no-copies' -- tools/audit/seat/merge_train.py tools/audit/seat/merge_pr.sh tools/audit/seat/queue_pre_flight.py` prints nothing. The runners are tools/pr/prepr.sh step 6c (:4873-4887, through `copies_line`, :1152-1156), which grades the branch checkout it is run in before a push, and .github/workflows/tests.yml:2393, which grades whatever tree that job checks out for the pull-request event. train.sh:28 and :512 are comments | part D, measure first (evidence row D no-copies) |
| 4, merge_pr.sh proceeds then exits 1 | reproduces by reading: :528 prints `OPTIONAL-RED, proceeding (mergeState=UNSTABLE)` and :545 exits 1 on any state but CLEAN or HAS_HOOKS | part D |

## 2. The shape

**Owning seam.** `tests/seam_map.json` maps coordinator methods only, so ownership is by file. One owner of the decision: a new pure module in tools/audit/seat/ (working name head_ready; no I/O, no import of merge_train.py). `tools/audit/seat/merge_train.py` keeps the reads (`_check_runs`, `classify_at` as the deferral-aware reader of one head's required contexts, `required`, `introduced`, `approval_owed`, `policy_refusal`'s merge state), gathers them in one method and calls the module. bus.sh, cloud_relay.sh, review_packet.py, queue_pre_flight.py, merge_pr.sh and ci-watch.sh call `classify`; orchestrator_tick.py and proof_watch.py call that one method in-process. No part needs two owners.

**A. The predicate** (owner: the new module). Two pure functions.
- Class each concluded red context at the head: **introduced** (not concluded red at main's tip, or a self-test step the diff's scope reaches, by `introduced_at`, :845, unchanged); **inherited** (the same context name is concluded red in the latest completed run at main's tip, and for a self-test step the scope does not reach it); **unread** (the head's or main's reading is absent, cancelled or unreadable, by MACHINERY-CHECK's unread helper once merged). Inherited is claimed per context name only; a head that adds a failure inside a context main also fails reads inherited, which is why the row below also demands the name in the body's `## Red checks` (`unanswered_reds`, review_packet.py:562).
- Decide, from facts {asked head, live head, draft, merge state, runs classed as above, required and judged sets, approval owed} and a stage in {review, verdict, train, merge}: **ready**; **pending** with the context names it waits on; **not ready** with one named cause from {moved, conflict, draft, red-introduced, red-inherited, unread}. The decision is one table in the module, one row per condition, one column per stage:

| condition | review | verdict | train | merge |
|---|---|---|---|---|
| live head is not the asked head | not ready: moved | carried head judged, else moved | moved | moved |
| merge state DIRTY | not ready: conflict | conflict | conflict | conflict |
| required context introduced red | not ready | not ready | not ready | not ready |
| required context inherited red, named in the body | **R: not ready** | **R: not ready** | not ready | not ready |
| required context unread | not ready: unread | unread | unread | unread |
| judged required context not concluded | pending | ready (as today, rc 3 posts) | pending | pending |
| red only on budget raise's owed approval | ready, noted | ready, noted | pending: approval | pending: approval |
| non-required red, any class | ready, named with class | ready, named | ready | ready, named; UNSTABLE admitted |

Row **R** is section 3's ruling: either answer changes those two cells and nothing else. The review column's pending row replaces bus.sh's `CHEAP_CHECKS` wait (carry 1's premint prototype); it is one cell, so the cheap set can return by one edit if the after-measure does not pay.
- `classify` keeps its words and exit codes (GREEN 0, RED 1, REFUSE 2, WAIT 3, APPROVAL-OWED 4), which ci-watch.sh, the MERGE-TRAIN part D recorder and every stub read; it gains a stage option and appends `cause:` and `reds: <name>=<class>` to its line. Without the option it answers the train column minus the main read, byte-identical to today. `classify_cmd` (:737) prints what the one gathering method returns; that method takes facts a caller already holds (runs, the pull-request row, the required list), so an in-process caller makes no second read.
- One hook, read where `classify` starts, replaces all five of F2 and `HPO_BUS_PENDING` (bus.sh:222): a caller that sets none cannot be the one site that misses it (the relay's loop, P-R11-RELAY-CLASSIFY-ENV).

```
bus dispatch | bus post | relay | packet | pre-flight | merge_pr.sh        tick one_pr, levels | proof_watch
      \____ merge_train.py classify <head> --pr N, stage ____/                \__ in-process __/
                      \____________ one Train method: gathers facts ____________/
        facts: head runs (classify_at), main-tip runs, ruleset, PR (live head, draft, merge state)
                 -> module: class reds -> table[condition][stage] -> word, cause, waits-on, reds
```

**B. Bus** (tools/audit/seat/bus.sh calls). `dispatch` and `dispatch_handoff` (with a pull request) ask stage review: pending prints `bus: PENDING <head> waits on: <names>`, mints no nonce, exits with its own code so the dispatch loop retries; not ready names the cause. `pending_checks`, `CHEAP_CHECKS` and `HPO_BUS_PENDING` go. `post_verdict` asks stage verdict at `carry_head`'s head. `confirm` ends on a read-back through `merge_train.py posted-verdict` (`bus_posted`, :4932): a signed tip of verdict/<pr> that the read-back does not find prints `BUS signed-not-posted <pr> <commit> <cause>`, never `posted`; the cause is the refusing line of `post_verdict` (red :600-602, already posted :580, unsigned :583, replay :608).

**C. Packet** (tools/audit/seat/review_packet.py calls). `build` reads the stage-review answer in place of `gate_digest`'s state paired with `required_reading`; `gate_digest` stays as the listing. A hand-fired reviewer, which never passes the bus, meets pending or not ready as the packet's first refusal. An id that `review_carry.resolve_commit` (review_carry.py:90, `git rev-parse --verify --quiet <rev>^{commit}`) does not resolve is that carry's own line, `unlanded: <id> is not a commit`; a roster ancestor that is not an object is an unread advisory. With the train state unset, the boarded fact is unread: an advisory, no `hot_file_refusals` line.

**D. Train, pre-flight, merge_pr.sh.** The owner's three `classify_at` readers take the word from the stage-train answer: `classify_cmd` (:744), `pre_approval_refusal` (:3017) and `rejoin` (:4701); `Train.admit` (:4223) and `policy_refusal` (:3549) take red and wait from it. The head fetch at :4242, whose return value is unchecked today, becomes one checked method that queue_pre_flight.py `entry` calls before :147. merge_pr.sh replaces :520-545 with one stage-merge call and prints the answer's line: proceed on ready (UNSTABLE admitted exactly when every red is non-required), wait on pending, exit 1 on not ready with the cause.

**E. In-process readers** (tools/audit/seat/orchestrator_tick.py and tools/audit/seat/proof_watch.py call). Built on the merged heads of MERGE-TRAIN part B and TICK-OWED, under TICK-OWED section 0 (no new arm; the tick shrinks by extraction).
- Tick, review stage. `_classify_reading` (:1271-1284) and `_approval_owed` (:1246-1263) each build a `Train` and re-read; both bodies become one call of the gathering method at stage review, with the runs `one_pr` already read (:1289) and the list row, memoised per (pull request, head) for the pass as `_red` is. The answer picks among the lines `one_pr` prints today, adding none: pending on approval prints RAISE APPROVAL OWED (:1331), pending on a gate context prints `gate race` (:1335, the split TICK-OWED C6 keeps), not ready prints NOT REVIEWABLE with the cause appended (:1340). `_classify_red` (:1265) reads the answer's reds, so MERGE-TRAIN part B's label (`RED:` names only the lanes it keeps, a deferred gate red reads RUN) and the red-unowned bucket (:1095) follow unedited; part B's failing test and null control are part E's regression pair. GREEN and WAIT at :1353-1357 read the same answer. `judge` over every lane stays the board's listing.
- Tick, merge stage. The level at :791-802 moves to a pure function in ledger.py under TICK-OWED C1/C2; its caller passes the stage-merge word where it passes the merge state today, so MERGE-READY prints exactly when merge_pr.sh would proceed. A carried verdict (C2) is asked at the live head; `_carries` still owns the carry. The draft, BEHIND, UNKNOWN, APPROVAL-OWED and UNLEVELLED arms read GitHub's review decision and stay.
- proof_watch.py `required_state` (:247-251) returns the stage-merge answer's reds and waits-on in place of its own `classify_at` over its own `check_runs` (:219); `wait_green` (:370-375) aborts on not ready with the cause and polls on pending, as today.

**Invariants.** An introduced required red is not ready at every stage. Unread is never ready. Outside merge_train.py no caller derives red or pending from check runs to decide a stage: it calls `classify` or the gathering method, and section 4 names every remaining reader as a listing. Contract text does not change (fix-review.md, standing-dispatch.md name card C8 only as "refuses at a red").

**Alternatives, and why each lost.**
- Keep the table inside `classify_cmd`. Lost: merge_train.py is past its third change of the round, and the stage column would add a parameter to five `Train` methods; a pure module is testable without a fake `gh`, where the existing self-test needs one per case (`run` closures, :5249).
- A new command-line instrument that reads GitHub itself. Lost: a second owner of the ruleset read and the ETag cache (`gh_read.ruleset_checks`), which `Train.required` (:4214) owns; two readers of the required set is the defect.
- Inherited by commit ancestry (red at the merge base). Lost: main's red is fixed or appears after the branch point, so the merge base misreads both directions; the verdict at stake is about main's tip.
- Each caller keeps its hook, sharing a stub. Lost: the relay's failure was an unset variable in one loop's environment, which sharing a file does not reach.
- The tick imports the module and builds its facts itself. Lost: a second gatherer of the ruleset, approval and main-tip reads, which is F5's defect moved one file; and a new import arm in a file TICK-OWED section 0 only lets shrink.

## 3. Ruling owed (owner; the build does not wait)

Does a required context that is red at the head, also red at main's tip, and named in the body let (a) a review dispatch and (b) a merge verdict stand at that head? Today both refuse (row R). The brief cites a ruling of 2026-11-29 that a named unrelated red blocks neither; F3: the rulings file carries no entry of that date, so the note treats it as unrecorded. Counts, carry 0 (the first carry), not re-measured (F4): 11 of 15 first-pass blocks in the window ending 2026-12-01T15:40Z named a red, conflicting or moved head; on 2026-12-02 one inherited red (machinery-target) refused every non-production merge verdict until main moved. The orchestrator's decision on the verdict's routed point: row R stays at today's cells pending the ruling. Recorded answer: one cell each in row R, the ruling quoted in the pull-request body and added to the rulings file by the orchestrator.

## 4. Sibling sites

- `classify` readers and hooks: F1's and F2's commands; each is covered (ci-watch.sh keeps its call, loses its hook).
- In-process readers: F5's command. merge_train.py:744, :3017, :4701 are part D; orchestrator_tick.py:1282 and proof_watch.py:250 are part E.
- Own check-run readers outside merge_train.py: `git grep -n 'check-runs' -- tools/audit/seat/*.sh tools/audit/seat/*.py`, one line per non-test site:
  - bus.sh:223 (`pending_checks`) and merge_pr.sh:520-521: converted, parts B and D.
  - orchestrator_tick.py:408 and proof_watch.py:221: kept as the fact read handed to the gathering method, part E.
  - bus.sh:741 (`autofix_inflight`, read at :868-871): kept. It asks whether a job that pushes a bot commit is in flight, so the head is about to move; the table has no such row and no carry names one.
  - body_patch.sh:136: kept, the lister. Its failure names are the body's `## Red checks` source, which row R's "named in the body" reads through `unanswered_reds`; it classes nothing.
  - review_packet.py:277: kept, `gate_digest`'s listing (part C).
  - ci-watch.sh:321: kept, a watch's alert list for its own heads; it mints, posts and merges nothing, and its red gate is re-read through `classify` (`gate_deferred`).
  - failure_logs.sh:125: kept, lists failed runs to fetch their logs.
  - codeql-triage-poll.sh:20: kept, a one-off poll pinned to a literal head (:18).
  - ci_predict_replay.sh:35: kept, replays merged pull requests' conclusions for the predictor's score.
  - corpus_mirror.py:653 and orchestrator_tick.py:2043, :2139: kept, annotation and suite mirrors that read no conclusion for a decision.
  - record_row.py:856 (`failed_required`, `not_green`, with its own ruleset read): out of scope, named. It is `--automerge-check` for the record pull request, run by nightly.yml's beat over the job token with no `gh`; that pull request passes no review, verdict or train stage, so the table has no column for it. Carry: R11-INSTR-head-readiness (item s1): a fifth column if the after-measure shows a record merge refused on an inherited red.
  - ancestry_calls.sh, ci_pause.py, gh_read.py: no reader (a stub counter, a callback handed `wait_ci`'s runs, the page reader's self-test).
- Merge-state readers: `git grep -n -E 'mergeStateStatus|"mergeable"' -- tools/audit/seat tools/pr`:
  - merge_pr.sh:526 and :544: converted, part D. orchestrator_tick.py:791: converted, part E.
  - orchestrator_tick.py:933 with :1093 (`_bucket`'s dirty debt) and :1375-1385 (the BLOCKED flag, the DIRTY repair listing): kept. Each prints the list row's one fact (:611) with the debt's owner, derives no red or pending, and the module's conflict row reads the same fact.
  - update_pr.sh:86: kept, decides a repair (merge main into the head) beside its own merge-tree proof; pr_args.sh:1466 and :1516 are its stubs.
  - proof_watch.py:212, read at :383: kept, the abort on GitHub's own field just before the approval; stricter than the table (UNKNOWN aborts), and no carry names it.
  - record_row.py:744, selftest_absorb.py:335, tools/pr/merge_main_bot.py:239: out of scope, the CI beats' guards over bot pull requests, as record_row.py:856.
- Head fetches: `git grep -n '"fetch", "-q", "origin"' -- tools/audit/seat`; orchestrator_tick.py:1252 goes with `_approval_owed`'s body.
- Self-test stubs printing the old lines: `git grep -n 'pending: none red: none' -- tools/audit/seat` (cloud_dispatch.py:1165 included), and the tick's `classify_at` stubs (orchestrator_tick.py:4420-4432, :4491-4506, :4622-4629), which stub the gathering method instead.

## 5. Evidence by part

| part | failing test first | null control | mutant target |
|---|---|---|---|
| A table | module self-test: a required context red at head and at main's tip, named, stage verdict, with row R flipped in a copy of the table: reads ready; today no such class exists | the same context red only at the head: not ready under both values of row R | the main-tip comparison; the named test |
| A unread | main's runs unreadable: not ready: unread | readable and green at main: introduced | the unread branch |
| B dispatch | stub answering pending: today a nonce is minted at WAIT | introduced red: REPAIR-OWED before and after | the mint guard |
| B confirm | poster stub failing after the signature: today no line names it | poster succeeding: `BUS posted` | the read-back |
| C packet | `landed` citation of `R11-CARRY-3`: today whole packet UNAVAILABLE rc 3 | a real unlanded commit still refuses that carry | the commit test |
| D pre-flight | a head absent locally, present at origin: today `PARK files` | a head absent at origin still parks | the fetch |
| D merge_pr.sh | UNSTABLE with one non-required red: today prints proceeding, exits 1 | one required introduced red: exit 1 before and after | the UNSTABLE admission |
| D no-copies | measure, in the train's self-test repo: two branches, each clean under `tests/closure.py no-copies` alone (one adds a production symbol, the other a test defining that name), composed by the train. Reproduces if the batch lands with no refusal: then the composed tree's proof runs that command once, beside `structure_reaches` (:4353) | the same pair with the test importing the symbol lands | the added call. Carry: dismissed, with the measured line, if `strict_update` (:4207) reads true and the tests.yml step is required for the pair's scope, since each head then carried main when CI graded it |
| E tick | `one_pr` over a required red also red at main's tip and named, with row R's review cell flipped in a copy of the table: today NOT REVIEWABLE, the tick never reads the table | the same red only at the head: NOT REVIEWABLE under both values; MERGE-TRAIN part B's pair unchanged | the memoised call; the cause suffix |
| E level | merge verdict at head, merge state UNSTABLE, stage-merge answer not ready (required context unread): today MERGE-READY | answer ready: MERGE-READY before and after | the word passed to the level |
| E proof_watch | the E tick fixture at stage merge: today REQUIRED RED under the flipped cell | introduced red aborts under both values | `required_state`'s return |
| E size | `wc -l tools/audit/seat/orchestrator_tick.py` at head below its merge base | not applicable | not applicable |

Before and after, same window length, from the review refs and the train's state: first-pass fix-review yield and the share of blocks naming a red, conflicting or moved head (F4's enumerator). No golden fixture moves. No finder harness: the carries are triage filings; the prototypes named in the brief are the evidence and are unreadable from a cloud seat.

## 6. Hot files and serial position

Orchestrator's order (dispatch payload): this group lands after R11-CARRY-MERGE-TRAIN part B and R11-CARRY-TICK-OWED, both of which edit orchestrator_tick.py; part E rebases onto their merged heads and re-runs steps 2-8. Also after R11-CARRY-MERGE-TRAIN part A (it edits `policy_refusal`'s `wait` handling in `land`, which part D reads) and R11-CARRY-MACHINERY-CHECK (its unread helper and review_packet.py `build` edits, which parts A and C read); before R11-CARRY-TOOLCHAIN if it is not yet dispatched, else after it; cloud_relay.sh after R11-CARRY-TICK-OWED part (c). Order within the group: A (new module, the gathering method, `classify`'s option; nothing else changes behaviour), then B, C, D, E as separate pull requests in any order, each with A's null control. Hot files: merge_train.py (A, D), bus.sh (B), review_packet.py (C), orchestrator_tick.py and ledger.py (E). The new file is classified in `tests/closure.py` (`INERT_EXCEPT` if a gate script reads it), indexed in tools/audit/seat/INSTRUMENTS.md with its entry under tools/audit/seat/instruments/, and its self-test wired in .github/workflows/governance.yml, which `selftest_wiring.py` checks. Re-validation: re-read all three predecessors' merged diffs at dispatch; MACHINERY-CHECK has no approved design, so its unread helper's name and signature are read there, not here.

## Notes for the fixer

- Net lines in merge_train.py and bus.sh must fall: the round's triage rules a redesign, so `classify_cmd`'s decision body and bus.sh's pending read move out, they are not wrapped. Carry: R11-INSTR-head-readiness (item n1)
- main's tip runs are one more `_check_runs` read per `classify` with a stage; read them only when the head has a required red, so a green head costs no extra call. Carry: R11-INSTR-head-readiness (item n2)
- F3: carry 0 quotes a ruling the tree does not carry. Do not build row R's other value before the owner's answer is in the rulings file. Carry: R11-INSTR-head-readiness (item n3)
- dev/audit/rca/R11-CIRED-INHERITED.md records that dispatch read `WAIT ... pending: gate` through that episode: confirm the review column's pending row would have waited there, not minted, as a replay case. Carry: R11-INSTR-head-readiness (item n4)
- `Train.required` reaches `gh_read.ruleset_checks` through `_checks_rule` (:4205); the gathering method reads the required list through it and nowhere else. Carry: R11-INSTR-head-readiness (item r2)
- `Train.introduced` (:2325) scopes by `git merge-base origin/main <head>` (:2343) while the inherited class reads main's tip: the module's self-test pins a context red at the merge base and green at main's tip (introduced), and the reverse (inherited). Carry: R11-INSTR-head-readiness (item r3)
- bus.sh `dispatch` at rc 3 dies only when a `CHEAP_CHECKS` name is pending (:808-814): the stage-review pending row replaces that test whole, not beside it. Carry: R11-INSTR-head-readiness (item r4)
- The single hook is read inside `classify`, so each caller's self-test starts a Python process per stubbed call: measure bus.sh's and cloud_relay.sh's self-test wall time before and after, and state both in the body. Carry: R11-INSTR-head-readiness (item r5)
- The tick's call budget (orchestrator_tick.py:94) must not rise: the main-tip runs are read once per pass and only when some head carries a required red; count `gh` calls in the conditional-read self-test (:6023-6027) before and after. Carry: R11-INSTR-head-readiness (item e1)
- TICK-OWED memoises `_carries` per (verdict, head); part E's memo keys on (pull request, head) and the two must not share a dict. Carry: R11-INSTR-head-readiness (item e2)
