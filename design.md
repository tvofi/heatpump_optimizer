# R11-CARRY-TICK-OWED: design note, round 2 (architect note, extended)

Base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (no predecessor; `after` is empty). Size L. Answers design-verdict/R11-CARRY-TICK-OWED c9370baf (revise 11742e30), points 1-3, below; every line number is at the base.

## 0. L5 decision for orchestrator_tick.py (verdict point 2)

**Adopted, not superseded:** design/R11-PRE-STANDING-SCRIPTS 375ce7ff3f design.md:85, "no new arm, ever; it shrinks by extraction". For this group that means: no level is added to the tick; each carry lands in the module that already owns its decision (`ledger.py`, `owed_watch.py`, `open_driver.py`, `cloud_relay.sh`, `roster_lib.py`), and the tick keeps only the reads it already makes and the printing. Measure: `wc -l tools/audit/seat/orchestrator_tick.py` at part (c)'s head is below its value at part (c)'s base (6140 at this base). Correction to round 1: neither `tests/structure.py` (its PACKAGE_DIR, :259) nor `tools/audit/archscore/` reads `tools/`, so the tick had no structural headroom to spend; `wc -l` is the only size measure, and the decision supplies the direction. C6 is decided by section 0 too: see C6.

## 1. Owning seam, per carry

| carry | owner after this group | the tick's part |
|---|---|---|
| 0 orphan order | `open_driver.order` (:148, over `default_class` :127) | calls it in place of its own sort (orchestrator_tick.py:2690) |
| 1 REVIEW RETURNED | `ledger.py`, beside `review_owed` | moves the stall decision out of `verdict_levels` (:778-785); passes a probe-ref reader |
| 2 carried MERGE-READY | `ledger.py`; predicate `ledger.app_approve_carries` (:778-784) | moves the MERGE-READY/APPROVAL-OWED/UNLEVELLED/BLOCKED-UNFIXED decision (:788-808) out; memoises `_carries` (:1127-1133) |
| 3, 4 discharge census | `ledger.py` self-test (all nine debt kinds are then decided there) | the census at :5933 reads ledger's arms; its `debt` literal is deleted |
| 5 UNDISPATCHED / UNBLOCKED | `owed_watch.py` (owns "a seat is on it", `seat_on` :99) | `undispatched` (:1710-1743) moves out; `plan` asks the same function |
| 6 gate sweep flag | none: dismissed (below) | none |
| 7 probe-refused class, rank | `cloud_relay.sh` writes the class; `ledger.py` orders the level rows | `relay_owed` (:1208) prints in ledger's order, ranked by its existing `_owed_rank` (:953) |
| 8 record search | tick `unrecorded` (:2383), a one-token fix to an existing arm | query string at :2403 |
| 9 hotfix definition | `roster_lib.is_hotfix` | none |
| 10 fire-stamp grammar | `owed_watch.fired` (:74) | none |

## 2. Shape (re-measured at base)

**C1, C2 (verdict point 1).** One pure function in `ledger.py` decides a PR's verdict level from: the PR row, its read-back verdict first lines, the dispatch set, the stall age reader, a probe-ref reader, the handoff-newer reader and `carries`. `carries` is the train's predicate: `app_approve.sh --carry` through `ledger.app_approve_carries`, which the tick already wraps as `_carries` and passes to `review_owed` as its `carries` arm (ledger.py:706). The tick memoises `_carries` per `(verdict, head)` for the pass and hands the same callable to both, so one owner decides a carry and no pair is fetched or run twice. `git_recarry` (ledger.py:718-748) stays only the P90 CARRY-line arm of `review_owed`; it is not read for MERGE-READY. Newest verdict `merge` at an older head that `carries` accepts levels as if at the head: `MERGE-READY: #N <head8> carried from <verdict8>`, likewise APPROVAL-OWED and UNLEVELLED; `owed_unactioned.key_of` (:86) keys the carried form on `(#N, head8)`. C1: once the stall condition holds, the probe reader runs one `git ls-remote origin refs/heads/probe/rev-<N>-<nonce8>` (nonce: the dispatch record's fourth column, the newest row per `(pr, head)`); present prints `REVIEW RETURNED: #N <head8> probe <sha8> <m>m`, unflagged and outside `owed_unactioned.FAMILY` (:56); absent, or a ref at another nonce, keeps REVIEW STALLED; a failed read is UNREADABLE.

**C3, C4.** C3's NOISE list is not in the tree: `git grep -c -e wake_filtered -e NOISE -- tools dev/governance` prints nothing at base, so its acceptance is C4's. After C1/C2 the nine debt kinds (census, orchestrator_tick.py:5933-5934) are all decided in `ledger.py` (`review_owed`, `record_owed`, `escalate`, the new verdict function); each gets a repair-discharges arm in ledger's self-test (REVIEW OWED: verdict at head; RECORD-OWED: PR gone; DISPATCH, OWNER FLAG: PR opened for the topic; MERGE-READY: PR gone; BLOCKED-UNFIXED: handoff tip after the verdict; APPROVAL-OWED, UNLEVELLED: state CLEAN; REVIEW STALLED: verdict at head, and C1's probe ref). The tick census imports that arm table; its debt set ends empty.

**C5 reproduces in part.** `undispatched` sets a gate-open time for a `not-started` group only from a merged `start after #N` carry (:1730-1735); a not-started group whose `after` groups are all cleared gets none and prints only UNBLOCKED, which reads no seat ref (:1701-1702). Moved to `owed_watch.py` as one function over (groups, seat listing, commit-time reader, merge-time reader, now): a not-started group with every `after` cleared takes the newest after-group `resume.commit` time; a group with a seat ref prints neither line; a group printing UNDISPATCHED prints no UNBLOCKED. The tick passes its pass-memoised `_seats` listing (one `ls-remote`).

**C6: split built at base; flag dismissed.** `one_pr` already prints a `classify_at` WAIT as `gate race`, apart from a real NOT REVIEWABLE. The flag would be a new tick level, refused by section 0, and no existing owner reads a workflow's state (`git grep -n 'actions/workflows/[a-z{$]' -- tools` finds only run listings and `ci_probe.py`'s probe-workflow writes). Number: `gh api repos/tvofi/heatpump_optimizer/actions/workflows/gate-sweep.yml --jq .state` reads `active` (updated 2026-11-30). Dismissed under section 0; it reopens only as a beat row with an owner, never as a tick arm.

**C7 reproduces.** The writer's reason is free text at its four refusal branches (cloud_relay.sh:372, :398, :436, :446). The writer prefixes it with its branch's class word; `ledger.py` gains the row order (class, then the caller's rank), and the tick passes `_owed_rank` keyed by the PR in `rev-<N>`. The reason stays the tail column, so `ledger`'s parse is unchanged (its self-test proves it).

**C8 reproduces.** Re-measured: `q=<sha> repo:tvofi/heatpump_optimizer type:comment` is HTTP 422 ("Query must include 'is:issue'"); `is:issue in:comments` returns 1 on main's newest recorded merge. So `unrecorded` is UNREADABLE every pass. Fix the query; the stub at :3116-3121 answers only the pinned string.

**C9 reproduces in code** (roster_lib.py:984-992): flag or HOTFIX name only; `open_driver.default_class`'s docstring drops the kind clause.

**C10 reproduces.** `sweep_gantt.recent_fired` and `verdict_audit.recent_lines` parse the stamp with their own regexes. `owed_watch` exposes the line parse `fired` uses; both callers call it and keep their 12 h windows. Precondition measured first: if `verdict_audit` reads a file other than the fire ledger, C10 is dismissed for that caller with the line shapes as the number.

## 3. Invariants

One carry predicate (`app_approve.sh --carry`), run at most once per `(verdict, head)` per pass. No tick level added; the tick's `wc -l` falls. One git read per stalled PR (C1); zero added API reads. Every FAMILY line keeps a `key_of` key. No class vocabulary beside `open_driver.default_class`.

## 4. Alternatives (each lost on the code)

- C2 on `git_recarry` (round 1): it requires every merge's second parent on main (ledger.py:741-743), so it refuses the re-cut merge of the branch's own previous head that `app_approve.sh --carry` carries (app_approve.sh:1830-1843, #2876's shape): MERGE-READY would miss verdicts the train merges.
- C2 on the bus `carried` record (the CARRIED line): it holds only bus.sh's automatic carries, a subset of what `app_approve.sh --carry` accepts, so a train-carried verdict still misses MERGE-READY.
- Levels kept in the tick, patched in place: refused by section 0, and it leaves two homes for the carry decision.
- C1 via the relay's HELD-PENDING-CI log: a second source for the fact the probe ref holds.
- C7 classed in the tick by reason text: a second copy of the relay's vocabulary.

## 5. Sibling sites (enumerators)

- `git grep -n -e 'REVIEW STALLED' -e 'MERGE-READY' -- tools`: `owed_unactioned.py`, `beat_jobs.py` and its fixtures, the instrument docs.
- `git grep -n 'is_hotfix(' -- tools dev/audit/harnesses ':!tools/pr/gate_priority.py'`: every caller; zero groups of kind `bug` in `wave-r11-groups.json`, so no output moves.
- `git grep -n probe-refused -- tools`: writer `cloud_relay.sh`, kind in `ledger.py`:109.
- `git grep -n 'search/issues' -- tools ':!*.md'`: only `unrecorded` queries.

## 6. Parts and evidence (verdict point 3)

Ordering of the parts against R11-INTAKE-R10-RESIDUE and R11-CARRY-MERGE-TRAIN: decision: orchestrator. Within the group: (a) first, (b) and (c) independent.

**(a) C8, C9: `orchestrator_tick.py` (query and stub only), `roster_lib.py`, `open_driver.py` (docstring).** C8: fails at base, stub answers only `is:issue in:comments`: a recorded merge reads recorded; null: the old string reads UNREADABLE; mutant: restore `type:comment`. C9 (`roster_lib.py` self-test): kind `bug`, no flag, plain name is not a hotfix; null: `hotfix: true` and a HOTFIX name stay hotfix; mutant: restore the kind clause.

**(b) C10: `owed_watch.py`, `sweep_gantt.py`, `verdict_audit.py`; no tick line.** Failing first: a stamp shape `owed_watch` accepts and a local regex rejects (or the reverse) agrees through both callers; null: one file read through both gives the same rows; mutant: revert one caller to its regex.

**(c) C0-C5, C7 under section 0: `orchestrator_tick.py`, `ledger.py`, `owed_watch.py`, `open_driver.py`, `cloud_relay.sh`, `owed_unactioned.py`, `beat_jobs.py`.** Arms in the owner's self-test:

| carry | file | fails at base | null control | mutant |
|---|---|---|---|---|
| 0 | tick | 70 orphans, one hotfix at 60: inside the 20 | no hotfix/outside/critical topic: bus order unchanged | drop the `order` call |
| 1 | ledger | #3479 shape (dispatch 95 min, probe ref at the nonce): REVIEW RETURNED, no STALLED | no ref: STALLED; ref at another nonce: STALLED | skip the probe read |
| 2 | ledger, real `app_approve_carries` in a throwaway repo | #2876 re-cut shape, CLEAN: carried MERGE-READY | a shape `app_approve.sh --carry` refuses (a hand-resolved conflict merge): none; `git_recarry` refuses the #2876 shape, recorded as the arm's label | swap the predicate for `git_recarry` |
| 2 | tick | `_carries` runs once per `(verdict, head)` with `review_owed` and the level both asking | a second head: a second run | drop the memo |
| 3/4 | ledger, tick census | census debt set non-empty | each arm's line present before its repair | drop any one discharge |
| 5 | owed_watch | not-started, after done, no seat: UNDISPATCHED, no UNBLOCKED; seat ref: neither | an `after` open: neither | skip the seat read |
| 7 | cloud_relay.sh, ledger | #3327 and #3330 refusals: classed, critical path first | one refusal: order unchanged | drop the rank |
| size | tick | `wc -l` at head below base | (a) and (b) leave it within their own lines | not applicable |

No golden fixture moves; neither claim file is touched. New tracked files: none.

## 7. Hot files, serial position, carries

No `after` edge. R11-INTAKE-R10-RESIDUE and R11-CARRY-MERGE-TRAIN touch `orchestrator_tick.py`; R11-CARRY-FOLD-ARM and R11-CARRY-RELAY-P12 touch `cloud_relay.sh`: whichever lands first, the later part rebases and re-runs steps 2-8. The roster's `files` lacks `owed_watch.py`, `sweep_gantt.py`, `verdict_audit.py`, `beat_jobs.py` and `open_driver.py`; the fixer adds them. No pinned grader in a restoring job is added. Carries received: the eleven in the brief (0-10). Owed onward: none.

## Notes for the fixer

- `open_driver.default_class` names hotfix topics by the prefix `r10-hotfix-`; a round-11 hotfix topic reaches class 0 only through its group, so C0 maps topic to group by `open_driver.resolve`, and a fixture with an `r11-hotfix-` topic and no group pins what happens. Carry: R11-CARRY-TICK-OWED
- `_carries` fetches before each run (orchestrator_tick.py:1130); the memo must key on the pair, not the PR, since `review_owed` asks with the last verdict and the level with the newest merge verdict. Carry: R11-CARRY-TICK-OWED
- C8 is a live UNREADABLE on every pass at base; part (a) lands first. Carry: R11-CARRY-TICK-OWED
