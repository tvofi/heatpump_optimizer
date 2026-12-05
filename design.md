# R11-CHURN-GUARD: design note (architect note, extended)

Base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 = origin/main; no predecessor (`after` empty), so the code is read at the base. Roster at `handoff/audit-r11-roster` 6fb985dd. Size L. No production code; no `custom_components/**` or `www/**` path is reached, so no D12 matrix is owed (round note).

## 1. Owning seam

Owner: a new `tools/audit/seat/churn_guard.py` (seam `instruments`). It alone decides the five rules, the score, the cause class, emission and the one action. Callers only: `beat_jobs.py` (a `churn` row, as `cp_owed` at beat_jobs.py:662 calls owed_watch.py), `owed_unactioned.py` (reads the level file and the disposition; it already owns owed-line keying, `key_of` :86). No second owner: `merge_train.py`, `cloud_relay.sh` and `ci_priority.py` are called or read, never edited.

## 2. Shape

`churn_guard.py scan --repo O/R --checkout DIR --memory FILE [--roster-ref REF] [--train-state DIR] [--now ISO]`; `replay --fixture DIR --now ISO`; `--self-test`. Exit 0 with lines, 2 with exactly one `churn: UNREADABLE <what>` line and nothing else.

Reads, per pass: one `pulls?state=open` (number, created_at, head, branch, draft); one `git fetch` of `refs/pull/<n>/head` and `refs/heads/verdict/<n>` **one refspec each** (a fetch naming a missing verdict ref fails the batch: measured, 11 of the 15 open PRs have none); `check-runs` per main-merge push in the window, cached in the memory by sha once every run is completed; the roster and `critical-path.json` at the roster ref through `roster_lib` (`group_for_branch`/`group_for_pr`, `critical_path_read`, `dispatch_rank`). No host path: the plan file and the cp-hot-hold constant are gone; CP floor is `dispatch_rank <= RANK_TOP`, which is exactly `gate_priority.derived_priority >= 1` (gate_priority.py:136) and already includes the critical-path set, so "or on the plan's critical path" adds no second source.

Rules, window `lo = max(created_at, now-72h)` (nothing older than the PR), events after `now` ignored (replay):
- B72: blocked verdicts on `verdict/<n>` (`Fix review: blocked <head40> <class>:` in the commit subject, fix-review.md:7) with commit time >= lo, count >= 3.
- B24: same, `max(lo, now-24h)`, one class >= 2.
- H72: first-parent commits of the head not on main, committer time >= lo, clustered by gap `PUSH_GAP_S = 600`; >= 15.
- RR: first-parent merges whose second parent is on origin/main, in the window, whose failed check-runs include a name in `merge_train.py owed-reds` that starts `tests / ` or `governance / `, less `tests / mutation` (the pin-autofix job) and `gate` (the edit-kind gate, outside both prefixes anyway), prefix-matched so `tests / fast (3.14, 2/4)` counts; or whose sha a blocked verdict names. >= 3. The red set is read from `owed_reds`, never copied.
- LV: the newest merge verdict with time >= lo names a head that is not the live head and is >= 6 h old.

Score: `30*cp + 10*cp_dependents + 3*other_dependents + 2*held`. Dependents: open roster groups (stage not `done`) whose `after` names the group; a closeout group is plain. Held: open PRs whose group's `hot_files` share a basename with this group's, less any file `.gitattributes` gives a `merge=` driver (read by `git check-attr merge`, never a list). Cause class, first match: RR -> MAIN-ABSORB; LV whose first head move after the verdict is a `github-actions[bot]` commit -> AUTOFIX-RACE; B72/B24 -> REVIEW-BLOCK; else HEAD-CHURN.

Lines, score descending, then PR number:
`CHURN-CP #<n> <head8> score=<s> <CAUSE> <rules> B72=<k> B24=<k>[:<class>] H72=<k> RR=<k> LV=<verdict8|-> [remind=<k>]` (CHURN for cp=0); `CHURN-CLEAR #<n> <head8>` once, when a flagged PR closes or drops below every threshold. Emission (memory `{pr: [key, first_t]}`, key = head8 + the five counts): a line is printed when its key is new or changed; otherwise only when `remind = (now-first_t) // REMIND_S` grows, `REMIND_S = 6 h` (the LV age), so `beat_jobs.event`'s whole-history dedupe (beat_jobs.py:339) keeps each reminder unique. An UNREADABLE pass writes no memory.

Board wiring. Row `churn [900]` (the overlay's 15 min) in `ROWS` (beat_jobs.py:195) and `beatd.jobs.json` (argv shape of `cp-owed`, `env_pass: [GH_TOKEN]`, timeout 300). Overlay keys `repo`, `train_state`. It writes the current flagged set as the row's level (`write_job`, digest/jobs/churn) and each printed line as an `event` to `events.txt`, the wake's stream; a non-zero rc writes only the UNREADABLE line, as `cp_owed` does (:668-670). **Correction to the brief:** `owed_unactioned.py` reads only the tick board (`--tick`); no line of it reads `events.txt`, and no `DISPOSED` grammar exists (`git grep -n DISPOSED -- tools/audit/seat` finds only postmerge.py's carry form). So it gains `--churn <digest/jobs/churn>`: each CHURN/CHURN-CP line keys `churn:#<n>`, id `<head8>`, counted per sweep as board lines are, and a disposition `DISPOSED CHURN <utc> #<n> <head8> [ttl=<h>] <action>` is parsed by the ACK path into the same (key, id, ttl, reason). It reads the level file, not `events.txt`: an append-only stream would keep a cleared PR owed.

```
beatd --900s--> beat_jobs.churn --> churn_guard scan --(gh, git fetch, roster_lib)--> lines
   lines --> digest/jobs/churn (level) --> owed_unactioned --churn  <-- DISPOSED CHURN acks
   lines --> events.txt (wake)          CHURN-CP & merge@live head & not held --> train.sh add --front
```

## 3. Actions (brief item 4)

| action | precondition | idempotence | lift | record |
|---|---|---|---|---|
| `merge_train.py add <n> <verdict40> --front` (state `--train-state`) | CHURN-CP; newest verdict on `verdict/<n>` is `merge <live head40>`; `already_held` false for `<n>` | the train's own ALREADY rule (merge_train.py:226-229); the memory records `(n, head40)` tried, never retried at that pair after a refusal | none: the train drops the entry on merge or refusal | train log line, plus event `CHURN-ACT #<n> front <head8> rc=<rc> <train's first line>` |
| relay hold (`cloud-handoff-hold`) | not automated | n/a | n/a | the CHURN-CP line's tail `hold-owed`; the orchestrator decides |
| ci_priority `cp-hotfix` | none: `tier()` (ci_priority.py:115-119) is cp-hotfix for the same set as `dispatch_rank <= RANK_TOP` | a self-test check asserts the two predicates agree on the fixture roster | n/a | none |

Hold kept as an owed line, writer rule unchanged (cloud_relay.sh:114-115), for two code reasons: the hold file is plain PR numbers with no writer field, so a guard lift cannot tell its hold from the orchestrator's on the same PR; and a held PR's handoff is not applied (cloud_relay.sh:749-751), so a REVIEW-BLOCK PR's repair would wait up to the 72 h window. `cloud_relay.sh` leaves this group's `files`.

## 4. Alternatives (each lost on the code)

- Push count from the activity API (`repos/O/R/activity?ref=refs/heads/<b>`, exact pushes): cannot replay from the frozen first-parent fixture the brief names, and costs one read per PR per pass. Kept as the gap's calibration: #4067 has 12 pushes there against 14 counted at 600 s, 16 at 300 s.
- An arm in `owed_watch.cp_owed`: its watched set is CP and outside groups only (owed_watch.py:13-17) and its arms are per-step graces; the guard reads every open PR and counts.
- `owed_unactioned` reading `events.txt`: above.
- The guard writing the relay hold: above.

## 5. Calibration, re-measured at this base (spike `measure.py`, not committed)

Flagged at 2026-12-05T19:55Z: #4099 B24 (mutation-vacuous x2), #4067 B72 RR LV, #3907 RR: three PRs, the overlay's three first-pass lines. Unflagged: #4097 (B72=2, classes differ), #4104 (H72=8, RR=1), #4106, #4108 (RR=1), and the rest. At 20:52Z the same sets. Gap sensitivity: #4067's H72 is the only count that crosses a threshold (16 at <= 300 s, 14 at 600 s); `PUSH_GAP_S` is 600 so the calibrated set holds. Scores (roster 6fb985dd): #3907 cp=1 (outside), 5 plain dependents incl. R11-CLOSEOUT-CLEANUP, no hot files: 45; #4067 3x2 + 2x(open PRs sharing `optimizer.py`); #4099 0. Clean control: #4106 (0 blocks, H72=4, RR=1). #3907 replay: frozen at 2026-12-04T21:00Z (verdict/3907 at 7ef6ab50 truncated to that time, first-parent commits of 9f9a4990, check-run conclusions with `completed_at` <= T): LV (909299b6) and RR=3, cp=1 -> CHURN-CP MAIN-ABSORB.

## 6. Sibling sites (enumerators)

- `python3 -I tools/audit/seat/beat_jobs.py` ROWS and `beatd.jobs.json` jobs: the self-test pins row set equality, so both move together.
- `git grep -n 'refs/heads/verdict/' -- tools/audit/seat ':!*.md'`: verdict readers; the guard parses the subject, not VERDICT.md, as owed_watch reads first lines.
- `git grep -n 'cloud-handoff-hold' -- tools`: writers stay the orchestrator.
- `git grep -n 'owed_reds' -- tools/audit/seat`: the guard is a new reader.

## 7. Evidence, by file (fixer.md steps 2-4)

`churn_guard.py --self-test`, hermetic (throwaway repo, stubbed gh): failing first, each rule at threshold fires and at threshold-1 does not; null set: blocks of three different classes in 24 h (no B24), 14 pushes, 2 remerge-reds, a 5 h merge verdict off head, a shared file under `merge=ledgermerge` (held 0); perturbation: the same merges with green checks flag nothing; a blocked verdict older than `created_at` counts nothing; UNREADABLE (one refspec missing, gh rc 1) prints one line and no CHURN; emission: unchanged key silent, changed head re-emits, reminder bucket re-emits, drop prints one CHURN-CLEAR; action: verdict at head and not held -> one `add --front`, held -> none, second pass -> none; owed_unactioned keys every emitted line. `replay` on fixture `tools/audit/seat/fixtures/churn_3907/` frozen at T. `beat_jobs_selftest.py`: churn row lines reach the digest and events, UNREADABLE alone. `owed_unactioned.py --self-test`: `churn:#N` key, DISPOSED covers one head8, a new head re-raises. Mutation targets: each `>=` threshold, the `lo` floor, the red-set filter, the `merge=` exclusion, the emission key, the all-or-nothing UNREADABLE return, the action's two preconditions. Live: the scan before and after reproduces section 5's sets or names each difference. Run `vacuous_probe.py` before handoff (round note).

## 8. Classification, hot files, carries

New files `churn_guard.py`, `instruments/churn_guard.py.md`, `fixtures/churn_3907/*` sit under the `tools/audit/seat/` INERT prefix (tests/closure.py); nothing under `tests/` reads them (owed_unactioned parses the lines, it does not open churn_guard.py), so no INERT_EXCEPT line. Self-test lane: join the `gantt-and-verdict-audit` step (governance.yml:1605), with its `tools/ci/selftest_closures.json` entry. Edited: `beat_jobs.py`, `beat_jobs_selftest.py`, `beatd.jobs.json`, `owed_unactioned.py`, `INSTRUMENTS.md`, `instruments/beat_jobs.py.md`, `instruments/owed_unactioned.py.md`, `.github/workflows/governance.yml`, `tools/ci/selftest_closures.json`. Hot: `beat_jobs.py`, `beatd.jobs.json`, `governance.yml`. Roster `files` gains `owed_unactioned.py`, `governance.yml`, `selftest_closures.json` and loses `cloud_relay.sh`, `tests/closure.py`: decision: orchestrator. Structure budgets: `tests/structure.py` reads no `tools/`, so no metric moves. Carries owed: none. Exposed for the CP-first dispatch overlay: the CHURN-CP lines of `digest/jobs/churn`.
