R11-CHURN-GUARD, built to the approved design (design/r11-churn-guard at f47e3a54cc, `Design review: approve f47e3a54cc` at design-verdict/r11-churn-guard 98c279f1) and the orchestrator's ruling on its section 8 (files gain owed_unactioned.py, governance.yml, selftest_closures.json; lose cloud_relay.sh and tests/closure.py). Process state (a), defect-root-cause.md: no instrument counted repetitions, so a pull request looping on main absorbs, review blocks or stale merge verdicts drew one owed line per step and never one line for the loop.

- **`tools/audit/seat/churn_guard.py`** (new, the one owner of the rules, the score, the cause class, emission and the action). `scan` reads one open-pull-request list (REST, paged), one `git fetch` of `refs/pull/<n>/head`, each existing `verdict/<n>` (from one `ls-remote`, so a missing verdict ref never fails the batch) and main into `refs/churn/`, each in-window main merge's failed check-runs (cached by sha once every run completed), `merge_train.py owed-reds`, and the round roster and `critical-path.json` through `roster_lib`. No host path: the overlay's plan file and the cp-hot-hold constant are gone. The thresholds are the calibrated ones, unchanged: B72 3, B24 2 of one class, H72 15 at `PUSH_GAP_S` 600, RR 3 (owed `tests / ` or `governance / ` reds less `tests / mutation` and `gate`, matrix legs prefix-matched, or a sha a blocked verdict names), LV 6 h; nothing older than the pull request or after `now` counts. Score `30 cp + 10 cp-dependents + 3 others + 2 held`, cp being `dispatch_rank <= RANK_TOP`; held excludes any hot file `git check-attr merge` gives a driver.
- **Emission.** Every flagged pull request's line is printed `LEVEL ...` (the owed set); a transition line is printed when its key (head8 and the five counts) is new or changed, or its 6 h reminder bucket grows, and `ep=<k>` grows per unflagged-to-flagged episode, so every events line is unique against `beat_jobs.event`'s whole-history dedupe (n1). A failed read is one `churn: UNREADABLE` line, rc 2, no memory written; `owed-reds` rc 2 is one (n2).
- **The action.** On a CHURN-CP line whose newest verdict is `merge <live head40>`, with no open `train-stop` and a live train: `train.sh add <n> <head40> --repo O/R --state-dir <live> --front --only --checkout <checkout>` (n9), once per pair that returned rc 0; a failed precondition or an add that did not return 0 is the tail `front-owed train-stop|ledger-unreadable|no-live-train|add-rc<k>` (n8). The relay hold is not written: a CHURN-CP MAIN-ABSORB line carries `hold-owed` and cloud_relay.sh's writer rule is unchanged (design section 3).
- **`merge_train.py`.** The sweep's stop read moves unchanged into `open_train_stops()`; the sweep and the guard call it. The sweep's three stop pins pass unedited, plus one check of the function.
- **Board wiring.** `beat_jobs.py` row `churn [900]` and its `beatd.jobs.json` row (env `GH_TOKEN`, timeout 300): `LEVEL` lines are the row's level, each `CHURN`, `CHURN-CP`, `CHURN-CLEAR`, `CHURN-ACT` line goes to `events.txt`, a non-zero rc writes only the UNREADABLE line. `owed_check` passes `--churn <digest/jobs/churn>` to `owed_unactioned.py`, which keys each line `churn:#<n>` on `<head8>.ep<k>`, matched exactly (never by prefix, so `ep=1` cannot cover `ep=12`), acknowledged by `DISPOSED CHURN <UTC> #<n> <head8> ep=<k> [ttl=<h>] <action>`.
- **Lane and classification.** `churn_guard.py --self-test` joins governance.yml's `gantt-and-verdict-audit` step; that step's entry in `tools/ci/selftest_closures.json` is re-recorded (`python3 -I tools/ci/selftest_scope.py record --step gantt-and-verdict-audit`), and only that entry is kept from the record (it also re-folded the `beatd` entry's globs, read sets unchanged, which this diff leaves as main has them). The new files sit under the `tools/audit/seat/` INERT prefix; `tests/entities.py` lists the seat directory, so `tests/closures.json` records the two new scripts among its inert reads (`python3 tools/pr/ci_predict.py --apply-inert`, which then printed `no closures, fast, governance or instrument red predicted`).

Alternatives (design section 4, each lost on the code): a push count from the activity API (no replay from the frozen fixture, one read per pull request per pass); an arm in `owed_watch.cp_owed` (its watched set is CP and outside groups only); `owed_unactioned` reading `events.txt` (an append-only stream keeps a cleared pull request owed); the guard writing the relay hold (the hold file has no writer field, and a held handoff is not applied); `add --auto` or a direct `merge_train.py add` (`--auto` starts a train over the ready set when none is live); the stop read copied into the guard (a copy drifts from the sweep's rule).

## Head

`74ebf8ee78ab08dd070283e76d18406696549ca8`, on merge base `3f27f27d600a4427b574d282377658979ecb700f` (`git merge-tree --write-tree origin/main HEAD` clean at 2026-12-06T10:48Z, so not merged; the PR's branch tip dea5081f is a merge of 9d9a76cd, tree-identical to it).

Delta for re-review from `9d9a76cd957bdb291a514b1ebb0d9cb88a2926e8` (`git diff --stat 9d9a76cd 74ebf8ee` names one file, `tools/ci/shards.py`, 2 insertions): `governance / instrument-self-tests` failed at dea5081f (run 47597402719, job 145918317435) on `shards.py --self-test`'s census `FAIL #3902: every file naming the fast job is routed in READERS ... got (['tools/audit/seat/churn_guard_selftest.py', 'tools/audit/seat/fixtures/churn_3907/world.json'], [])`. Both new files name `tests / fast (3.14, K/4)` only as planted self-test inputs or recorded check-run data; they are routed `fixture`. `churn_guard.py` itself reads the red set through `merge_train.py owed-reds` and prefix-matches matrix legs (`red_hit`), so it names no job. `python3 -I tools/ci/shards.py --self-test` now prints `shards self-test: 28 checks, 0 failed`; before the edit, `28 checks, 1 failed`. Every other figure below was taken at d64c2a818f/cffb9535/9d9a76cd, whose `tools/audit/seat/` tree is this head's.

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 3f27f27d60...HEAD --mutant 'tools/audit/seat/owed_unactioned.py:182 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/owed_unactioned.py --self-test'`: `PROOF tools/audit/seat/owed_unactioned.py:182 LINE_REVERT: killed by tools/audit/seat/owed_unactioned.py, which the diff changed; green on the head and on an inert edit`.
- `python3 tools/audit/seat/mutant_run.py --probe --diff 3f27f27d60...HEAD --mutant 'tools/audit/seat/beat_jobs.py:204 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants'`: `PROOF tools/audit/seat/beat_jobs.py:204 LINE_REVERT: killed by tools/audit/seat/beat_jobs.py, which the diff changed; green on the head and on an inert edit`.
- `churn_guard_selftest.py`'s MUTANTS table plants one edit per decided site and requires the named case to fail; all 26 are killed (`churn_guard self-test: 94 checks, 0 failed` at the head: 68 cases, 26 mutants): each `>=` threshold (B72, B24, H72, RR), B24's one class and its 24 h floor, the push gap, the red-set filter, the red-hit term, the matrix-leg boundary, the `lo` floor, events after `now`, LV's age and head, the emission key, the `ep` increment, the reminder, the all-or-nothing UNREADABLE return, the `owed-reds` rc check, the `merge=` exclusion, preconditions (b), (c) and (d), `--only` in the argv, the add rc check (n8) and the attempted pair. beat_jobs_selftest.py adds four killed mutants (the churn level filter, its rc check, its events write, owed-check's `--churn`).
- The diff arm, `python3 tools/audit/seat/mutant_run.py --diff 3f27f27d60...HEAD --path tools/audit/seat/churn_guard.py --max-mutants 40 --report-only --cmd 'python3 -I tools/audit/seat/churn_guard.py --self-test'`: at afe3b57416 6 SURVIVED, at 879baf31bf 3; each got a killing check (a commit stamped exactly now is the head; a main merge and a push exactly at the window floor count; the newest of two merge verdicts whatever the list order; a bot commit stamped at the verdict is no move after it; a verdict stamped exactly now is the newest), the `return False` tail removed by writing `red_hit` as one `any(...)`, and the two last ones hand-mutated at the head, each red on its new case (`FAIL boundary: a push exactly at the window floor counts toward H72`, `FAIL boundary: a merge verdict stamped exactly now is the newest verdict at the head`).

## Unpinned sites

- `tools/audit/seat/churn_guard.py`, the `sys.path.insert(0, str(SEAT))` line, CONST_SWAP to `insert(1, ...)`: SURVIVED, hand-run at the head (`94 checks, 0 failed`). Equivalent: the seat directory is searched for `roster_lib` and `merge_train` from either position, and no other entry on the path carries those names. Disposition: an equivalent mutant, no check can kill it.

## Null control

- The non-looping pull request (blocks of different classes, 14 pushes, 2 remerge-reds, a 3 h merge verdict off head) is silent; three blocks of three classes in 24 h are no B24; two blocks of one class 25 h ago are none; a 5 h merge verdict off head is no LV; a shared hot file under `merge=ledgermerge` holds nobody; the same three main merges with a green gate flag nothing (all `churn_guard.py --self-test`).
- Replay perturbation: #3907's frozen merges with every failed list emptied and its blocked verdicts dropped lose RR.
- Clean control: #4106 frozen at 2026-12-05T19:55Z (0 blocks, H72 4, RR 1) is silent under `replay`.
- The unmodified tree has no detector: `git grep -c 'CHURN' 3f27f27d60 -- tools/audit/seat/beat_jobs.py tools/audit/seat/owed_unactioned.py` prints nothing, and `git cat-file -e 3f27f27d60:tools/audit/seat/churn_guard.py` fails.

## Figures

- `python3 -I tools/audit/seat/churn_guard.py --self-test` at the head: `churn_guard self-test: 94 checks, 0 failed` (68 cases, 26 mutants).
- `python3 -I tools/audit/seat/beat_jobs.py --self-test`: `beat_jobs self-test: 296 checks, 0 failed`.
- `python3 -I tools/audit/seat/owed_unactioned.py --self-test`: `owed_unactioned self-test: 71 checks, 0 failed`.
- `python3 -I tools/audit/seat/merge_train.py --self-test`: `merge_train self-test: 925 checks, 0 failed`.
- `python3 -I tools/audit/seat/churn_guard.py replay --fixture tools/audit/seat/fixtures/churn_3907 --now 2026-12-04T21:00:00Z`: `LEVEL CHURN-CP #3907 9a1622a9 ep=1 score=45 MAIN-ABSORB RR,LV B72=1 B24=0 H72=13 RR=3 LV=909299b6` (design section 5: LV 909299b6, RR 3, cp 1). The fixture is #3907's first-parent commits of 9f9a4990 off main at that time (8a3ed5e2), verdict/3907 at 7ef6ab50 truncated to it, and check-run conclusions completed by it; each pull request's `_frozen` names the refs.
- Live detector (defect-root-cause.md), `HPO_STATE_DIR=<empty scratch> python3 -I tools/audit/seat/churn_guard.py scan --repo tvofi/heatpump_optimizer --checkout . --memory <scratch> --now <T>` over the 20 open pull requests, roster `handoff/audit-r11-roster` at 820b42f332:
  - at `--now 2026-12-05T19:55:00Z` and again at `2026-12-05T20:52:00Z`: flagged exactly #3907 (RR, CHURN-CP, score 45), #4067 (B72, RR, LV, score 8 = 3 x 2 dependents + 2 x 1 held on `optimizer.py`) and #4099 (B24 mutation-vacuous x2); every other open pull request silent, #4097, #4104, #4106 and #4108 among them: the calibration's flagged and unflagged sets (design section 5), reproduced.
  - at 2026-12-05T23:34Z (no `--now`): the same three plus #4104 (B24 mutation-vacuous x2, CHURN-CP score 49). Why it differs: verdict/4104's second `mutation-vacuous` block was posted at 2026-12-05T22:55:47Z, after both calibration times (`git log --format='%cI %s' <verdict/4104>`). #4067's H72 reads 16 there (the gap-sensitive count design section 5 names, crossed by later pushes). A second pass with the same memory printed only `LEVEL` lines: no transition was re-emitted.
  - No train was touched: the scratch `HPO_STATE_DIR` holds no live train, so no add could run.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (it reads no `tools/`; no metric moves).
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `161 self-testing, 161 wired, 0 unwired`; `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused`; `python3 -I tests/throwaway_git.py --check`: `0 ... site(s) refused`.
- `tests/closure.py select --diff 3f27f27d60`: `MODE: FULL` (`tools/ci/selftest_closures.json changes the gate itself`), a gate file CI runs, not reproduced here. `PYTHONPATH=tests/hastub python3 tests/entities.py` (merge_train.py is on INERT_EXCEPT): `ALL 2896 ENTITY CHECKS PASSED`, `every tracked file is either measured or deliberately classified` among them.
- `python3 vacuous_probe.py --repo . --head HEAD --base 3f27f27d60 --body BODY.md` (proto/vacuous-probe, the round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

Reds at `dea5081f3e330cfa66444c46df9bc41b614280a2`:

- `governance / instrument-self-tests`: this branch's own defect, two new files naming the fast job unrouted in `tools/ci/shards.py` READERS, repaired in 74ebf8ee (## Head). The cheaper detector already exists and ran nowhere before CI: `python3 -I tools/ci/shards.py --self-test` (under a second) catches it, and was not run locally before the push. Not in the owed-reds set (`merge_train.py owed-reds`), so recorded only.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
