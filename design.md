# R11-CARRY-MERGE-TRAIN: five parts, two rulings owed, five carries dismissed

Revision 3, answering `Design review: revise f9e1b19c87` (design-verdict/R11-CARRY-MERGE-TRAIN at 09bdb07e7f): its point 1 in the carry 10 row, part E, section 4's cancel line and evidence row E2; its notes r2 and r3 carried under "Notes for the fixer". Revision 2 answered `Design review: revise 143e8b3033` (306837b721) points 1-4; nothing it settled moves. Same base as revision 2, so the figures are unchanged.

Base 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 (origin/main); no predecessor (`after` is empty), so no handoff head. Source group R11-PRE-PARALLEL-PIPELINE merged as #3675 (ce382be705); its approved design is design/R11-PRE-PARALLEL-PIPELINE at a21ad55901, its harness at tag `archive/design-wip/r11-pre-parallel-pipeline` (24a515dfa505). Every figure below is re-measured at this base; harnesses are named per row and are committed with the fixer's evidence under dev/audit/harnesses/, not here.

## Figures

| id | figure | literal | enumerator |
|---|---|---|---|
| M1 | PR merges v10.0.0..base; routed serial by the train's admission; serial for the budget class alone; of those, only `tests/structure_budgets.json` with no cap up | 301; 179; 17; 9 (#3970 #3883 #3863 #3838 #3877 #3737 #3662 #3685 #3593) | harness budget_share.py `<repo> v10.0.0 6aee1e5b92`: per first-parent PR merge, `merge_fastpath.file_class` over the PR's own diff, graders from the workflows at the first parent, measured empty, as `Train.admit` calls it |
| M2 | ci.yml runs, newest 1000 created 2026-11-15..12-02 (API cap: the window opens 2026-11-28T15:50Z): per event runs / re-run / extra attempts | pull_request 738/343/686; pull_request_review 135/49/98; workflow_dispatch 44/11/30; push 83/3/3 | `gh api repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs?created=2026-11-15..2026-12-02` pages 1-10, grouped by `event`, `run_attempt` |
| M3 | median wall minutes, first-attempt successful ci.yml pull_request runs 2026-11-28..12-02 | 58.0 over 13 runs | harness ci_pr_minutes.sh |

## 1. Each carry at base

| carry | at base | disposition |
|---|---|---|
| 0, chain-vs-train benchmark | reader built in d198277611: `merge_throughput.py` `merge_wait_bench`, `render_bench`, `BENCH_MIN_PRS`, `BENCH_MARGIN`, the `--bench-green` file; no recorder; its null arm is a fixture only | part D |
| 9, recorder of GREEN instants | absent: no writer of the `{pr: iso}` file in the tree | part D |
| 1, gate readers | (i) open: `orchestrator_tick.py` `judge` (:464-470) labels by `run_state`; `one_pr` filters `self._red` through `_classify_red` but prints the unfiltered local `red` as `RED:<lanes>` (:1355). (ii) and (iii) fixed in a9ff592964: `gate_busy` returns None on an unread listing, `blind_sites` refuses the direct spellings at self-test time (governance.yml:1475) | (i) part B; (ii), (iii) Carry: dismissed: fixed at base a9ff592964 |
| 2, `refresh` re-runs a covering green gate | open: `gate.py` `refresh` (:380-410) re-runs every completed green gate job at the head bar its own run and `ATTEMPT_CAP`; no event-time test | part C |
| 3, structure-budget-only batching | open: `Train.admit` :4244 calls `file_class(f, graders)` with nothing measured, so every budgets file routes serial. M1: 9 of 179 serial entries were serial for this alone; at M3's 58 min per serial CI pass, at most 8.7 h of serial landing over the window, against a standing cost of nil (the proof's structure.py arm exists) | part A, built |
| 4, carry 6 (ii) hold at workflow re-runs | `ci_pause.py` `hold` (:177) reads the roster's tiers; the Actions sites are gate.py:401, tests.yml:2793, :3050, :3338, merge-main.yml:201 | ruling owed, section 3 |
| 5a, PC-1113-11 draft | fixed in 6c4c5addcf: `undraft` (:1683) runs in `land` before the merge | Carry: dismissed: fixed at base 6c4c5addcf |
| 5b, PC-1113-16 second train | open: `queue_lock` (:1463) flocks the state dir's queue.lock; train.sh's pidfile is per state dir. bus.sh's `train_add` returns while `HPO_BUS_TRAIN_STATE` is unset (:647) and always passes `--state-dir` (:655), so it cannot reach a default; `merge_train.py`'s own `--state-dir` default (:11949, `$HPO_STATE_DIR/merge_train`) and `sweep`'s (:12006) can, the path the second train took | part A |
| 5c, queued re-run read GREEN; red gate final beside an in-flight run | fixed: `run_state` reads a queued attempt pending; `classify` refuses a FINAL read outside `FINAL_READERS` and a red is re-read against `gate_busy` | Carry: dismissed: fixed at base a9ff592964 |
| 5d, `land` spends attempts on a pending required context | open: `Train.policy_refusal` (:3549-3587) already reads a pending or unreported required context as `wait`, and `land` answers it with `continue` (:3511), spending one of `merge_tries` 8 (:1979) per 30 s sleep (:3474); the train_guard.sh workaround's case | part A |
| 5e, stuck-attempt gate (#3492) | `latest_runs` (:403) keeps the newest `started_at` per name, the gate the worst suite; no fixture pins a failed attempt beside a newer green in one suite | part A, fixture first; Carry: dismissed: no recurrence enumerable in the tree if the fixture reads green |
| 6, harness on the design ref | durable at tag 24a515dfa505 | Carry: dismissed: the tag carries it |
| 7, `REQUIRED` and the machinery tuple | `MACHINERY_JOBS` now at gate.py:330; part C edits neither | Carry: dismissed: part C edits no required name |
| 8, pre-approval precondition | built in d198277611: `pre_approval_refusal` (:3000-3014) refuses when main is not inside and `strict_update` is not False | Carry: dismissed: built at base d198277611 |
| 10, `@tvofi` cancels; enabling `priority_cancel` | `priority_cancel` false (dev/audit/config/ci_priority.json:10). In-tree cancellers (section 4's command): `cancel_superseded.py` `run` (ci.yml:220, Actions token), `main` (main-cancel.yml:46), `sweep` (beat_jobs.py:628, the operator's `gh`, so `@tvofi`), ci_pause.py:128 (the operator's `gh`; it records each pause already), and ci_probe.py:229 `do_cancel` (the `cancel <run-id>` subcommand, :338-339; the operator's `gh`, so `@tvofi`; any run id, no owner check on a cancel). ci_probe already records every write: `write` (:171-186) calls `record` (:163-169), which appends `<iso> cancel <run id> ok` on rc 0, `FAILED rc=<n>` on a refused POST (a 409 makes `gh api` exit non-zero) and `dry-run` on a dry run, to the `--log` file it refuses to run without (:135-136). GitHub's run object names who triggered a run (`actor`, `triggering_actor`), never who cancelled it, so the sender cannot be read back from the API; it must be written at the cancel | part E's measure, then a ruling, section 3 |

## 2. The parts

Owning seams: `tests/seam_map.json` maps coordinator methods only, so ownership is by file. Each part has one owner; none needs two.

**A. Train routing and waits** (owner `tools/audit/seat/merge_train.py`; `tools/audit/seat/train.sh` and `tools/audit/seat/bus.sh` call it).
- Budget arm: `file_class` already takes the set it needs (`measured`, merge_fastpath.py:60,70: a budgets file whose closure unit is measured is no budget), and `Train.admit`'s call at :4244 passes none. `admit` passes `measured` = {`closure.unit_of("tests/structure_budgets.json")`} (reads `tests/structure_budgets.json` at base) exactly when `raise_hold` reads no raise for the head and `structure_reaches` (:4353) selects structure.py for the batch proof; otherwise the empty set, as today. No second budget classification exists in `admit`; `merge_fastpath.py` (code-owned) does not change. Every other budgets file, any raise, the bot tip and the other three classes stay serial.
- One train per repository: a lock keyed on the repo slug in a repo-scoped directory beside the default state dir, holding the live train's state dir; `train.sh` refuses a second live train for the repo whatever its state dir; `add --auto` and `sweep` with no explicit state dir read the live one from it. The pidfile per state dir stays.
- Pending context in `land`: the condition is `policy_refusal`'s `wait`, the one reader of a pending required context at a refusal; no second reading is built. Only what `land` does with it changes: a `wait` refusal does not spend an attempt (`k` is not advanced), and the waits it adds are bounded by `wait_ci`'s cap, then Stop as today with the last `policy_refusal` reason. A refusal that is not `wait` spends an attempt as today.

```
bus.sh add --auto --> merge_train add --> repo lock? --live--> that state dir's queue.lock
train.sh start ----> repo lock held by a live pid --> refuse ("train live under <dir>")
```

**B. Tick label** (owner `tools/audit/seat/orchestrator_tick.py`). `one_pr`'s `RED:` (:1354) names only the lanes `_classify_red` keeps; a gate red `classify` defers reads `RUN`. design/R11-INTAKE-R10-RESIDUE (af8f7048ad) names this file only in its `files` (its design.md :34, :68) and has no part on `one_pr` or `judge` (`git show af8f7048ad:design.md | grep -n 'one_pr\|judge'` prints nothing); that group is deferred with no PR, so no ordering is owed.

**E. Cancel sender** (owner `tools/pr/cancel_superseded.py`, outside the roster's `files`: the orchestrator adds it on dispatch). Carry 10's before-measure. Each of `run`, `main` and `sweep` prints one `CANCEL <run id> <head sha> <subcommand>` line per cancel it posts, after the POST and only on HTTP 202, at both POSTs: `post_cancel` (:216) and `priority_step`'s direct POST (:312). ci_pause.py and ci_probe.py already record their own (section 1, carry 10), so neither changes and E keeps one owner. The after-window measure is the evidence harness `cancel_senders.py` (dev/audit/harnesses/, not production): the window's ci.yml runs with conclusion `cancelled` at a head live at cancel time, less the run ids named by the `CANCEL` lines, ci_pause's record and the `ok` lines of ci_probe's `cancel` records (a `FAILED` or `dry-run` record subtracts nothing); what is left has no in-tree sender. It takes each record file as an argument and prints the files and line counts it read, so an omitted ci_probe `--log` is visible in the output rather than read as "no sender". The orchestrator's beat digest keeps `sweep`'s lines; `run`'s and `main`'s are in their Actions logs (`gh run view --log`); ci_probe's are wherever its operator's `--log` put them, which the run's operator supplies.

**C. Refresh** (owner `tools/ci/gate.py`, code-owned: `@tvofi` reviews). `refresh` re-runs a green gate only when its job started before the triggering event's instant, read from the event payload `refresh` already receives through its context; `ci.yml`:229 changes only if the payload does not carry it. Build only if the fixer's step-1 count of re-runs `refresh` posted at a gate that already started after its event is above zero in M2's window; else Carry: dismissed with that count.

**D. Shadow benchmark** (owner `tools/audit/merge_throughput.py` for the bench; `merge_train.py` for the recorder, since it owns `classify`). The recorder is a `merge_train.py` subcommand that replays `classify` over a PR's check-run history at its merged head (all attempts) and writes the earliest instant it reads GREEN, as the `--bench-green` file. It is path-neutral (chains and train read the same history) and retroactive, so no live recorder runs. The bench gains the brief's forced-serial null arm: only the train's serial-routed entries in the window (a `#<pr> serial: <classes>` line in the train log, written at `admit`'s :4246), split against themselves by PR parity and labelled one `chain`, one `train`; the decision rule must read retired. A planted 30 % chain gain over the same entries is its positive control and must read proposal. Run once over round 11's window on the host that holds the train log; fewer than `BENCH_MIN_PRS` chain merges there applies the rule's own "otherwise": the chains are retired.

**Alternatives, and why each lost.**
- A budget: a structure-budget exception inside `merge_fastpath.file_class` itself. Lost: `file_class` does not read heads or the proof, so it would need `raise_hold`'s git reads, coupling a code-owned pure classifier to the train's state; `measured` already carries the decision in.
- A pending: raise `merge_tries`. Lost: it also lengthens every non-`wait` refusal's blind retries, which `policy_refusal` exists to park.
- A lock: flock `queue.lock` in a shared state dir. Lost: two trains with two state dirs never share a file, so a per-state-dir lock cannot see them.
- E: read the canceller from the API. Lost: no run or job field names who cancelled.
- E: a `CANCEL` line in ci_probe's `do_cancel` too. Lost: a second owner for part E, and a second record of a write `record` already logs with its result; the line would need a GET for the head sha that `do_cancel` does not make.
- D: a live recorder in each lander. Lost: the chains are session-local under C9 and cannot be edited by a tracked change; replaying `classify` over check-run history reads both paths the same way.

## 3. Rulings owed (no build waits on them)

- **Carry 4, owner.** Recommended answer: the hold does not reach the Actions sites; they re-run a PR's own head after its own event, read no roster, and `hold` needs the tiers. The fixer records the ruling verbatim in the PR body.
- **Carry 10, owner.** `priority_cancel` stays false until part E's after-window names the sender; the P267 pause lands at that seat's cancel path only if the sender is in-tree.

## 4. Sibling sites

- Gate readers: `git grep -n 'run_state(' -- tools/audit/seat/`; each call outside `latest_runs`, `classify` and `judge` is covered or named.
- Train state dir: `git grep -n 'queue.lock\|train.pid\|HPO_BUS_TRAIN_STATE\|state-dir' -- tools/audit/seat/`.
- Re-run posts: `git grep -n 'rerun\|gh workflow run' -- tools/ci .github/workflows`; only gate.py:401 is in part C's scope; the dispatches after a bot commit are carry 4's.
- Merge loops: `git grep -n 'merge attempt' -- tools/audit/seat/`.
- Cancel posts: `git grep -n 'cancel_superseded\|/cancel' -- tools .github/workflows`; part E covers `cancel_superseded.py`'s three subcommands at its two POSTs; ci_pause.py:128 and ci_probe.py:229 record already and the harness reads both records; the rest (ci.yml:204, governance.yml:699, ci_pause.py and ci_probe.py self-test asserts, merge_train.py:1751 and :5583, ci_supersede.sh, instruments/ and sweep_template.md) are self-tests, comments and docs.
- `file_class` callers: `git grep -n 'file_class(' -- tools`; only `admit`'s gains `measured`.

## 5. Evidence by part

| part | failing test first | null control | mutant target |
|---|---|---|---|
| A budget | admit a fixture PR changing only structure_budgets.json down: today `serial: budget` | the same with one cap up stays serial; a planted pair (a lowered cap beside another entry's growth past it) reddens the combined proof and drops to serial | the unit passed as `measured` with a raise present |
| A lock | two state dirs, one live train: second start refused | one train, two runs in sequence: accepted | the lock's key (state dir in place of repo) |
| A pending | `merge_tries` 2, a fake `policy_refusal` returning `wait=True` for three polls, then a merge: today Stop after 2 attempts | a non-`wait` refusal still spends attempts and parks | the `wait` branch's attempt accounting |
| A stuck | `latest_runs` over one suite with attempt 3 failed and attempt 4 green: reads green | the order reversed reads red | none unless it fails |
| B | a deferred gate red: `one_pr` prints `RED:gate` | a gate red `classify` keeps prints RED | the filter |
| C | gate job started after the review event: today re-run posted | started before: re-run still posted | the time comparison |
| D | the recorder over a fixture history returns the instant its last required context went green | a history still pending returns none; the serial-routed entries split by parity read retired, a planted 30 % chain gain over them reads proposal | the earliest-instant selection; the serial filter (all entries in place of serial-routed) |
| E1 | a fake API answering 202 to `run`'s cancel, and to `priority_step`'s: today no `CANCEL` line | a 409 answer prints none | the status test on the line, at each POST |
| E2 (harness) | `cancel_senders.py` over three fixture cancelled runs and records naming them: one `CANCEL` line, one ci_pause record, one ci_probe `<iso> cancel <id> ok` line: prints none left | the ci_probe record reading `FAILED rc=1` (its 409) or `dry-run`, or its log not passed: that run is left, and the input list shows the missing file | the `ok` filter on ci_probe lines |

## 6. Hot files and serial position

Hot: `tools/audit/seat/merge_train.py` (A, D). R11-CARRY-TOOLCHAIN is after this group and shares it and `train.sh`. Order A, B, D, E, C; C is code-owned and holds nothing; E ships before carry 10's after-window opens. Each part runs `python3 tools/audit/machinery_ratchet.py --check` before its handoff.

## Notes for the fixer

- M2 does not attribute re-runs to `refresh`: separate them by `triggering_actor` as `sweep.py` does before part C's count. Carry: R11-CARRY-MERGE-TRAIN (item n2)
- Part A's budget arm: `structure_reaches(tree, touched)` (merge_train.py:4353) grades a merge tree, which `admit` (:4244) does not yet hold for a batch not composed; state which tree `admit` passes (the head's merge with base), and the planted-pair row then shows the combined proof still drops a lowered-cap-beside-growth pair to serial. Carry: R11-CARRY-MERGE-TRAIN (item r2)
- Part E: `priority_step`'s cancel (cancel_superseded.py:312) is reached only through `sweep --priority` (:393, :409) and posts directly, not through `post_cancel` (:216); the `CANCEL` line goes at both POSTs. Carry: R11-CARRY-MERGE-TRAIN (item r3)
- Part D reads the train log only where it lives; the chains stay session-local under ruling C9 and are never tracked. Carry: R11-CARRY-MERGE-TRAIN (item n3)
