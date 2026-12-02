# R11-CARRY-TICK-OWED: design note (architect note, extended)

Base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (origin/main at dispatch; no predecessor, `after` is empty, so code read at this SHA only). Size L.

## 1. Owning seam

`tools/audit/seat/orchestrator_tick.py` owns every level line here; one carry each has another single owner, and no carry needs two:

| carry | owner | callers that change |
|---|---|---|
| 0 orphan class order | tick `orphans` | none; reuses `open_driver.default_class` |
| 1 REVIEW RETURNED | tick `verdict_levels` | `owed_unactioned.py` (key list), `beat_jobs.py` (reads the line) |
| 2 MERGE-READY carried | tick `verdict_levels` | `owed_unactioned.py` key regex, `beat_jobs.py` |
| 3, 4 discharge census | tick self-test census | none |
| 5 UNBLOCKED / UNDISPATCHED | tick `plan`, `undispatched` | none |
| 6 gate sweep state | tick `one_pr` | none; `merge_train.classify_at` stays the one deferral reading |
| 7 probe-refused class | `cloud_relay.sh` (writes the reason) | tick `relay_owed` (ranks) |
| 8 record search | tick `unrecorded` | none |
| 9 hotfix definition | `roster_lib.is_hotfix` | 7 caller files, behaviour unchanged at base (section 5) |
| 10 fire-stamp grammar | `owed_watch.fired` | `sweep_gantt.py`, `verdict_audit.py` |

`tests/seam_map.json` scopes coordinator methods only and names none of these files. The roster's `files` lacks `owed_watch.py`, `sweep_gantt.py`, `verdict_audit.py`, `beat_jobs.py` and `open_driver.py`; the fixer adds them.

## 2. Shape, per carry (re-measured at base)

**C0 reproduces.** `orphans` sorts `stranded` by the held flag only, then slices to `CAP_ORPHANS`. Change: one stable sort key `(held, default_class(topic, group, critical, outside, hotfix))` before the slice, topic and group mapped as `open_driver.py` maps them for its own `order` (reuse that mapping, add none). Held stays last; within a class, bus order holds.

**C1 reproduces.** `_dispatched` keeps `(pr, head)` and drops the nonce that the record's fourth column carries (`bus.sh` writes `<pr> <head> <reviewer> <nonce> <utc> <model>`). Change: parse the record once into rows; `_dispatched` keeps its set return for `ledger.review_owed`; a sibling map gives the newest nonce per `(pr, head)`. Only once the stall condition holds, one `git ls-remote origin refs/heads/probe/rev-<N>-<nonce[:8]>` (the ref `cloud_dispatch.py` pushes and `cloud_relay.sh` reads). Present: print `REVIEW RETURNED: #N <head8> probe <sha8> <m>m`, unflagged, m the dispatch-ref age already read (no second read); absent or another nonce: `REVIEW STALLED` unchanged. A failed read is UNREADABLE, never RETURNED.

**C2 reproduces.** MERGE-READY requires the verdict's head to equal the PR head. Change: a merge verdict at an older head that `ledger.git_recarry` (the train's carry predicate, already the CARRY arm of `ledger.review_owed`) carries to the head levels as if at the head, printing `MERGE-READY: #N <head8> carried from <verdict8>`; the same for APPROVAL-OWED and UNLEVELLED. Memoise the predicate per `(prior, head, pr)` so `review_owed` does not run it twice. `owed_unactioned.key_of` keys the carried form on `(#N, head8)`.

**C3, C4 reproduce.** The census in the tick self-test still holds nine kinds as debt (enumerator in section 5). C3's NOISE list is not in the tree (the wake filter script is session-local; `git grep -n NOISE` finds no level list), so its acceptance is defined by C4: each debt kind gets an arm in which the repair having run removes the line on the next pass, and the census ends with the debt set empty. Arms: REVIEW OWED (verdict at head), RECORD-OWED (delivery row present), DISPATCH and OWNER FLAG (PR opened for the topic), MERGE-READY (PR gone from the open list), BLOCKED-UNFIXED (handoff tip after the verdict), APPROVAL-OWED and UNLEVELLED (state moves to CLEAN/APPROVED: MERGE-READY instead), REVIEW STALLED (verdict at head; and C1's probe ref). A NOISE level outside `owed_unactioned.FAMILY` is out of this census; the fixer states the s14 list in `## Figures` if the orchestrator supplies it, else `unread`.

**C5 reproduces in part.** UNDISPATCHED already covers `not-started`, but gets a gate-open time only from a merged `start after #N` carry; a not-started group whose `after` groups are all done gets none and is skipped. UNBLOCKED reads no seat ref. Change: (a) `undispatched` takes, for a not-started group with every `after` group cleared, the newest after-group `resume.commit` time as `opened`; (b) UNBLOCKED reads the same pass-memoised seat listing (`_seats`, one `ls-remote`) and prints nothing for a group with a seat ref; (c) a group printing UNDISPATCHED prints no UNBLOCKED (one line per group, the one with the age). A not-started group with no `after` and no carry has no gate time: UNBLOCKED alone, by design.

**C6: the split exists; the flag does not.** `one_pr` already prints the deferral case (`gate race`, from `classify_at`'s WAIT) apart from the real one (NOT REVIEWABLE). `classify_at` reads a settled gate red as RED on the premise that the sweep re-ran it; nothing reads the sweep's state (`git grep -n disabled_manually -- tools .github` prints nothing). Change: only when a NOT REVIEWABLE's red set is inside `GATE_CONTEXTS`, one `GET actions/workflows/gate-sweep.yml` per pass (memoised); state not `active`: a flagged `GATE SWEEP DISABLED: gate-sweep.yml <state> since <updated_at> -- deferrals are never re-run` once, and that PR's line reads `NOT REVIEWABLE (gate-only, sweep disabled) at <head8>: re-run the gate, not its fixer`. Measured now: state `active` (updated 2026-11-30), so this is a guard with zero calls on a pass with no gate-only red. No FAIL-line read: the tick keeps one reading of a required conclusion (`_classify_reading`'s barrier).

**C7 reproduces.** `cloud_relay.sh` writes `OWED <utc> probe-refused <ref> <sha> <reason>` with a free reason; the tick prints it flat. Change: the writer, which owns the reason vocabulary, prefixes the reason with a class word (`carry_audit:`, `relayed:`, `no-ev:`, `other:`) from its own refusal branches; the tick ranks probe-refused lines through `_owed_rank` (PR from `rev-<N>`, critical path first). The ledger keeps the reason as the tail column, so no parse changes; the fixer proves that with `ledger.py`'s self-test.

**C8 reproduces, worse.** `unrecorded` still sends `q=<sha40> repo:<repo> type:comment` without `is:issue`. Measured on c0dd3f3f2d05 (merge of #3956): that query is HTTP 422 now; `is:issue type:comment` returns 0; `is:issue in:comments` returns 1. So at base the line is UNREADABLE on every pass. Change: `is:issue in:comments`; the self-test stub answers only that exact query string (the current stub answers any GET search with a chosen count). STATE's `run ... state_docs.py --push` line is not printed when only HANDOVER is behind (state_docs cannot write it).

**C9 reproduces in code.** `roster_lib.is_hotfix` still returns true for kind `bug`. Change: the flag or a HOTFIX name only; `open_driver.default_class`'s docstring drops the kind clause.

**C10 reproduces.** `sweep_gantt.recent_fired` and `verdict_audit.recent_lines` each parse the stamp with their own regex; neither imports `owed_watch`. Change: `owed_watch` exposes the line-level parse that `fired` already does (fired delegates to it); both callers use it and keep their 12 h windows. Precondition the fixer measures first: `verdict_audit`'s regex also accepts `- ` and `FIRED ` prefixes; if it reads a file other than the fire ledger, it is not this grammar, and C10 is dismissed for that caller with the line shapes as the number.

## 3. Invariants kept

One API read added per pass at most (C6, conditional); C1 adds one git read per stalled PR only. Every owed-family line keeps a key in `owed_unactioned.key_of`. `_classify_reading` stays the only reader of a required conclusion. No class vocabulary beside `open_driver.default_class`.

## 4. Alternatives (each lost on the code)

- C1 via the relay's HELD-PENDING-CI log: a second state source for one fact the probe ref already holds; the ref is what the relay itself reads.
- C2 via the bus `carried` record (the CARRIED line): it holds only bus.sh's automatic carries, a subset of what `git_recarry` accepts, so a train-carried verdict would still miss MERGE-READY.
- C6 via the RCA's job-log FAIL-line read: a second reading of required conclusions beside `classify_at`, about 25 calls on first sight; the sweep-state read covers the only case `classify_at` misreads.
- C7 classified in the tick by matching reason text: a second copy of the relay's refusal vocabulary.
- C5 by retiring UNBLOCKED: it is the only line for a group with no gate time.

## 5. Sibling sites and figures (enumerators)

- `git grep -n 'search/issues' -- tools ':!*.md'`: only `unrecorded` queries GitHub; the other hits are argv fixtures in `corpus_mirror.py` and `gh_calls.py`.
- `git grep -n 'is_hotfix(' -- tools dev/audit/harnesses ':!tools/pr/gate_priority.py'`: every caller; at base `wave-r11-groups.json` has zero groups of kind `bug` (`python3 -c` over its `groups`), so no caller's output moves. `tools/pr/gate_priority.py` has its own branch-based function, out of scope.
- `git grep -n -e 'REVIEW STALLED' -e 'MERGE-READY' -- tools`: consumers are `owed_unactioned.py`, `beat_jobs.py` (and its fixtures) and the instrument docs; each reads the new forms.
- `git grep -n probe-refused -- tools`: writer `cloud_relay.sh`, kind in `ledger.py`.
- Debt kinds: the `debt` set in the tick's census arm; the fixer prints its size before and after.

## 6. Evidence plan

Every arm lands in the tick self-test (`orchestrator_tick.py --self-test`), except C7 (`cloud_relay.sh` self-test plus a tick arm), C9 (`roster_lib.py` self-test) and C10 (both callers' self-tests). Per arm: failing first at base, null control, mutant.

| carry | fails at base | null control | mutant |
|---|---|---|---|
| 0 | 70 orphans, one hotfix at position 60: inside the 20 | no hotfix/outside/critical topic: bus order unchanged | drop the class key |
| 1 | the #3479 shape (dispatch 95 min, probe ref at the nonce): REVIEW RETURNED, no STALLED | no ref: STALLED; ref at another nonce: STALLED | skip the probe read |
| 2 | verdict at an older head that recarries, CLEAN: carried MERGE-READY | a verdict that does not recarry: none | predicate forced false |
| 3/4 | census: debt set non-empty | each arm's line present before its repair | drop any one arm's discharge |
| 5 | not-started, after done, no seat: UNDISPATCHED; seat ref present: no UNBLOCKED | after open: neither | skip the seat read in UNBLOCKED |
| 6 | gate-only red, state `disabled_manually`: flag and reworded line | state `active`: today's NOT REVIEWABLE, no call made on a pass with no gate-only red | ignore the state |
| 7 | #3327 and #3330 refusals: classed, critical-path first | one plain refusal: order by PR | drop the rank |
| 8 | stub answers only the pinned query: recorded merge reads recorded | the old query string reads UNREADABLE | restore `type:comment` |
| 9 | kind `bug`, no flag, plain name: not a hotfix | `hotfix: true` and a HOTFIX name: still hotfix | restore the kind clause |
| 10 | a stamp shape `owed_watch` accepts and the local regex rejected (or the reverse): both agree | same file through both: same rows | revert one caller to its regex |

No golden fixture moves; neither claim file is touched.

## 7. Hot files and serial position

No `after` edge. Deferred groups sharing files (enumerated over `wave-r11-groups.json` `files`): R11-INTAKE-R10-RESIDUE and R11-CARRY-MERGE-TRAIN touch `orchestrator_tick.py`; R11-CARRY-FOLD-ARM and R11-CARRY-RELAY-P12 touch `cloud_relay.sh`. Whichever lands first, this branch rebases and re-runs steps 2-8. No pinned grader in a restoring job is added; no p1/p2 split. Carries received: the ten in the brief. Carries owed onward: none.

## Notes for the fixer

- `open_driver.default_class` names hotfix topics by the round-pinned prefix `r10-hotfix-`; a round-11 hotfix topic reaches class 0 only through its group, so C0's arm must map topic to group, and a fixture with an `r11-hotfix-` topic and no group pins what happens. Carry: R11-CARRY-TICK-OWED
- `tests/structure.py` before and after: the tick is large and several metrics sit at zero headroom; pay by extracting the census arms or the record-row parse, never a raise without the owner. Carry: R11-CARRY-TICK-OWED
- C8's 422 is a live red on every pass at base; it may merit landing first as its own part if the rest runs long. Carry: R11-CARRY-TICK-OWED
