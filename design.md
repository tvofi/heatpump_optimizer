# R11-INSTR-head-readiness: one readiness table, six instruments, one ruling owed

Base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (origin/main). Predecessors R11-CARRY-MERGE-TRAIN and R11-CARRY-MACHINERY-CHECK have no handoff head; read as work in progress at handoff-wip/r11-carry-merge-train 71ab1a565d and handoff-wip/r11-carry-machinery-check 831903c6e9, and the approved design/R11-CARRY-MERGE-TRAIN f94315c18c. Their seams are decided and none is the classification below, so nothing stops this note; the fixer builds on their merged heads (section 6). This group is on neither roster copy read (main, handoff/audit-r11-roster 2f2765787a): the brief is the dispatch payload's.

## Figures

| id | figure | literal | enumerator |
|---|---|---|---|
| F1 | call sites that run `classify` and read its exit code their own way | 6, in 5 files | `git grep -n -o '[A-Z_]*CLASSIFY:-' -- tools/audit/seat` prints the five shell sites; review_packet.py:216 is the sixth |
| F2 | environment hooks replacing that command | 5: the brief's three, plus `HPO_MERGE_CLASSIFY` and `CI_WATCH_CLASSIFY` | `git grep -o -h '[A-Z_]*CLASSIFY:-' -- tools/audit/seat \| sort -u` prints four; review_packet.py:213 reads the fifth |
| F3 | owner rulings dated 2026-11-29 in dev/programme/RULINGS.md | 0 | `grep -c 2026-11-29 dev/programme/RULINGS.md` |
| F4 | carry 0's flow-board and ledger counts | not re-measured: the flow board, the seat ledger and every prototype live under the orchestrator host's state directory, unset in a cloud seat | the fixer's step 1, `tools/audit/seat/flow_metrics.py` on that host |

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
| 4, no-copies at merge | merge_train.py never runs it; train.sh:512 does, in its prepr step | part D, measure first: Carry: dismissed if train.sh's run grades the merge tree |
| 4, merge_pr.sh proceeds then exits 1 | reproduces by reading: :528 prints `OPTIONAL-RED, proceeding (mergeState=UNSTABLE)` and :545 exits 1 on any state but CLEAN or HAS_HOOKS | part D |

## 2. The shape

**Owning seam.** `tests/seam_map.json` maps coordinator methods only, so ownership is by file. One owner: a new pure module in tools/audit/seat/ (working name head_ready; no I/O, no import of merge_train.py). `tools/audit/seat/merge_train.py` keeps the reads (`_check_runs`, `required`, `introduced`, `approval_owed`, `policy_refusal`'s merge state) and only calls it; bus.sh, cloud_relay.sh, review_packet.py, queue_pre_flight.py, merge_pr.sh and ci-watch.sh only call `classify`. No part needs two owners.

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
- `classify` keeps its words and exit codes (GREEN 0, RED 1, REFUSE 2, WAIT 3, APPROVAL-OWED 4), which ci-watch.sh, the MERGE-TRAIN part D recorder and every stub read; it gains a stage option and appends `cause:` and `reds: <name>=<class>` to its line. Without the option it answers the train column minus the main read, byte-identical to today.
- One hook, read where `classify` starts, replaces all five of F2: a caller that sets none cannot be the one site that misses it (the relay's loop, P-R11-RELAY-CLASSIFY-ENV).

```
bus dispatch | bus post | relay | packet | pre-flight | admit | merge_pr.sh
      \________ merge_train.py classify <head> --pr N, stage ________/
                 reads: head runs, main-tip runs, ruleset, PR (live head, draft, merge state)
                 -> module: class reds -> table[condition][stage] -> word, cause, waits-on, reds
```

**B. Bus** (tools/audit/seat/bus.sh calls). `dispatch` and `dispatch_handoff` (with a pull request) ask stage review: pending prints `bus: PENDING <head> waits on: <names>`, mints no nonce, exits with its own code so the dispatch loop retries; not ready names the cause. `pending_checks`, `CHEAP_CHECKS` and their hook go. `post_verdict` asks stage verdict at `carry_head`'s head. `confirm` ends on a read-back through `merge_train.py posted-verdict` (`bus_posted`, :4932): a signed tip of verdict/<pr> that the read-back does not find prints `BUS signed-not-posted <pr> <commit> <cause>`, never `posted`.

**C. Packet** (tools/audit/seat/review_packet.py calls). `build` reads the stage-review answer in place of `gate_digest`'s state paired with `required_reading`; `gate_digest` stays as the listing. A hand-fired reviewer, which never passes the bus, meets pending or not ready as the packet's first refusal. An id that is not a commit (`git cat-file -e <id>^{commit}`, as `review_carry.resolve_commit` does) is that carry's own line, `unlanded: <id> is not a commit`; a roster ancestor that is not an object is an unread advisory. With the train state unset, the boarded fact is unread: an advisory, no `hot_file_refusals` line.

**D. Train, pre-flight, merge_pr.sh.** `Train.admit` (:4252) and `policy_refusal` (:3549) take red and wait from the stage-train answer; the head fetch at :4242 becomes one method that queue_pre_flight.py `entry` calls before :147. merge_pr.sh replaces :520-545 with one stage-merge call and prints the answer's line: proceed on ready (UNSTABLE admitted exactly when every red is non-required), wait on pending, exit 1 on not ready with the cause.

**Invariants.** An introduced required red is not ready at every stage. Unread is never ready. No caller re-derives red or pending from check runs. Contract text does not change (fix-review.md, standing-dispatch.md name card C8 only as "refuses at a red").

**Alternatives, and why each lost.**
- Keep the table inside `classify_cmd`. Lost: merge_train.py is past its third change of the round, and the stage column would add a parameter to five `Train` methods; a pure module is testable without a fake `gh`, where the existing self-test needs one per case (`run` closures, :5249).
- A new command-line instrument that reads GitHub itself. Lost: a second owner of the ruleset read and the ETag cache (`gh_read.ruleset_checks`), which `Train.required` (:4214) owns; two readers of the required set is the defect.
- Inherited by commit ancestry (red at the merge base). Lost: main's red is fixed or appears after the branch point, so the merge base misreads both directions; the verdict at stake is about main's tip.
- Each caller keeps its hook, sharing a stub. Lost: the relay's failure was an unset variable in one loop's environment, which sharing a file does not reach.

## 3. Ruling owed (owner; the build does not wait)

Does a required context that is red at the head, also red at main's tip, and named in the body let (a) a review dispatch and (b) a merge verdict stand at that head? Today both refuse (row R). The brief cites a ruling of 2026-11-29 that a named unrelated red blocks neither; F3: the rulings file carries no entry of that date, so the note treats it as unrecorded. Counts, carry 0 (the first carry), not re-measured (F4): 11 of 15 first-pass blocks in the window ending 2026-12-01T15:40Z named a red, conflicting or moved head; on 2026-12-02 one inherited red (machinery-target) refused every non-production merge verdict until main moved. Recorded answer: one cell each in row R, the ruling quoted in the pull-request body and added to the rulings file by the orchestrator.

## 4. Sibling sites

- `classify` readers and hooks: F1's and F2's commands; each is covered (ci-watch.sh keeps its call, loses its hook).
- Own check-run readers outside merge_train.py: `git grep -n 'check-runs' -- tools/audit/seat/*.sh tools/audit/seat/*.py`; bus.sh:221 and merge_pr.sh:520-521 go, review_packet.py:277 stays a listing; any other is named in the body or converted.
- Merge-state readers: `git grep -n 'mergeStateStatus' -- tools/audit/seat`.
- Head fetches: `git grep -n '"fetch", "-q", "origin"' -- tools/audit/seat`.
- Self-test stubs printing the old lines: `git grep -n 'pending: none red: none' -- tools/audit/seat` (cloud_dispatch.py:1165 included).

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

Before and after, same window length, from the review refs and the train's state: first-pass fix-review yield and the share of blocks naming a red, conflicting or moved head (F4's enumerator). No golden fixture moves. No finder harness: the carries are triage filings; the prototypes named in the brief are the evidence and are unreadable from a cloud seat.

## 6. Hot files and serial position

After R11-CARRY-MERGE-TRAIN (its part A edits `policy_refusal`'s `wait` handling in `land`, which part D here reads) and R11-CARRY-MACHINERY-CHECK (its unread helper and review_packet.py `build` edits, which parts A and C read); before R11-CARRY-TOOLCHAIN if it is not yet dispatched, else after it; cloud_relay.sh after R11-CARRY-TICK-OWED. Order: A (new module, `classify` option; nothing else changes behaviour), then B, C, D as separate pull requests, each with A's null control. The new file is classified in `tests/closure.py` (`INERT_EXCEPT` if a gate script reads it), indexed in tools/audit/seat/INSTRUMENTS.md with its entry under tools/audit/seat/instruments/, and its self-test wired in .github/workflows/governance.yml, which `selftest_wiring.py` checks. Re-validation: re-read both predecessors' merged diffs at dispatch.

## Notes for the fixer

- Net lines in merge_train.py and bus.sh must fall: the round's triage rules a redesign, so `classify_cmd`'s decision body and bus.sh's pending read move out, they are not wrapped. Carry: R11-INSTR-head-readiness (item n1)
- main's tip runs are one more `_check_runs` read per `classify` with a stage; read them only when the head has a required red, so a green head costs no extra call. Carry: R11-INSTR-head-readiness (item n2)
- F3: carry 0 quotes a ruling the tree does not carry. Do not build row R's other value before the owner's answer is in the rulings file. Carry: R11-INSTR-head-readiness (item n3)
- dev/audit/rca/R11-CIRED-INHERITED.md records that dispatch read `WAIT ... pending: gate` through that episode: confirm the review column's pending row would have waited there, not minted, as a replay case. Carry: R11-INSTR-head-readiness (item n4)
