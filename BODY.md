R11-INSTR-head-readiness part E (design 63adc2d194, section 2 E and section 5 rows "E tick", "E level", "E proof_watch", "E size"; Carry 0, item ac46115a from R11-INSTR-head-readiness-P3, which this pull request builds): the tick's review and merge readers and proof_watch's merge reader decide from head_ready's table over `Train.readiness_facts`, the one gathering, instead of each deriving red and pending from check runs.

- merge_train.py: `Train.readiness` splits into `readiness_facts` (the gathering, which now takes the caller's list `row`, a `main` reader and a `red_checks` reader) and `stage_answer(facts, stage)`; main's tip reading is `Train.main_reading`, which takes runs a caller already read. The gathering now fills `Facts.named`, which part A left empty: when a required red is inherited it reads the body (`Train.pr_body`, or the caller's reader) and asks head_ready.py's new pure `named_in`, the one owner of row R's "named in the body", so `classify --stage` and the tick name an inherited red alike. Row R's cells equal the inherited row's today, so no answer changes until the owner's ruling.
- orchestrator_tick.py: `_approval_owed` and `_classify_red` are deleted. `one_pr` gathers once per (pull request, head) per pass (`_readiness`, its memo `_ready`, apart from `_carries`' `_carry_memo`; design note e2) and reads the review answer: the RAISE APPROVAL OWED, gate race and NOT REVIEWABLE lines are picked by the pure `ledger.review_level`, NOT REVIEWABLE with `(cause: <cause>)` appended. GREEN and WAIT read the same answer. The verdict levels pass the merge stage's word per pull request to `ledger.verdict_levels`, so MERGE-READY prints only where that word is ready.
- proof_watch.py: `required_state(live)` returns the merge stage's answer through `Train.readiness`; `wait_green` aborts on not ready (`REQUIRED RED at <head>: <name>=<class> (cause: <cause>)`) and polls on pending.

Departures from the design, raised here:
- The gate race line keeps today's condition (every required red a gate context while a lane still runs) on a not-ready answer. A deferral red that `classify_at` reads as busy is pending in the gathering, so it prints no line, as today. The design placed the gate race on the pending answer; built that way, the P82 pair (gate red beside a running sibling) would lose its line.
- proof_watch passes the live head it read that poll and no merge state; its own `mergeable` read after the green stays the conflict guard (design section 4 keeps proof_watch.py's mergeable abort).
- `ledger.verdict_levels` reads a pull request the merge word does not name on its merge state alone. The tick names every pull request one_pr gathered; one whose check runs were unreadable is unsettled, and its MERGE-READY behaviour is today's.
- `_classify_reading` stays for main's tip and the throughput stall's listing: neither judges a pull request's stage.
- MAIN reuses the main-tip sha `run()` already read, and the gathering reads main's runs on that sha through the tick's conditional reader, so a full pass makes no extra read (design note e1).

## Head

`fcae99ce159c0442164be659391120c08ba301c3`, merge base 0f18cf249141b5fe7554bac6497b3bccc3cb2892 (origin/main at 7eec6bb935 at 2026-12-05T13:27Z). `git merge-tree --write-tree origin/main HEAD` and `git merge-tree --write-tree origin/handoff/r11-instr-head-readiness-p3 HEAD` both report no conflict.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<file:line> LINE_REVERT' --cmd 'python3 tools/audit/seat/<file> --self-test'`:

    PROOF tools/audit/seat/proof_watch.py:388 LINE_REVERT: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/orchestrator_tick.py:1322 LINE_REVERT: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/orchestrator_tick.py:1898 LINE_REVERT: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/ledger.py:833 LINE_REVERT: killed by tools/audit/seat/ledger.py, which the diff changed; green on the head and on an inert edit

The design's mutant targets, by hand (`--spec`, one spec per killing self-test, `--cmd 'python3 tools/audit/seat/<file> --self-test'`):

    PROOF tick-memo-guard: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit
    PROOF tick-review-stage: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit
    PROOF tick-merge-word: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit
    PROOF named: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit
    PROOF named: killed by tools/audit/seat/merge_train.py, which the diff changed; green on the head and on an inert edit
    PROOF named-in: killed by tools/audit/seat/head_ready.py, which the diff changed; green on the head and on an inert edit
    PROOF ledger-cause-suffix: killed by tools/audit/seat/ledger.py, which the diff changed; green on the head and on an inert edit
    PROOF ledger-merge-word: killed by tools/audit/seat/ledger.py, which the diff changed; green on the head and on an inert edit
    PROOF ledger-not-ready-gate: killed by tools/audit/seat/ledger.py, which the diff changed; green on the head and on an inert edit
    PROOF pw-stage: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit

- tick-memo-guard: `_readiness`'s `if key in memo: return memo[key]` deleted (the memoised call).
- tick-review-stage: one_pr's `stage_answer(got[0], "review")` asks "merge".
- tick-merge-word: the word passed to the level is "ready" for every pull request.
- named: `readiness_facts`' `named=frozenset(named),` becomes `named=frozenset(),`, probed once with each self-test as `--cmd`.
- named-in: `head_ready.named_in` returns every name, whatever the body says.
- ledger-cause-suffix: NOT REVIEWABLE loses `(cause: ...)`.
- ledger-merge-word: MERGE-READY's merge-word clause becomes `True` (`# mut:mergeword`).
- ledger-not-ready-gate: review_level prints NOT REVIEWABLE whatever the answer.
- pw-stage: `required_state` asks the verdict stage.

`(proof_watch) if ans.answer == "ready": break` mutated to `!= "pending"` is equivalent (not ready has already aborted above it) and is not counted.

## Null control

Control tree: base production with the head's self-tests, each file being the merge base's lines above `def self_test(` and the head's from it on (`python3` splice in a `git archive HEAD` copy). Results:

- orchestrator_tick.py: `423 checks` at head, 0 failed; the control fails 8. #79's inherited red prints NOT REVIEWABLE under both values of row R at base, since the tick never reads the table. #80's introduced red prints NOT REVIEWABLE at base and at head, failing at base only on the new cause suffix. The memo arm fails at base (no gathering), so do the UNSTABLE MERGE-READY arm (merge state alone) and the full-pass arm (MAIN re-reads main's sha: two reads a pass).
- proof_watch.py: `52 checks, 0 failed` at head; the control fails the four (g5) arms (no cause; the inherited red aborts under the admitting table) and stops at the stdin arm (`'Watcher' object has no attribute '_train_run'`).
- ledger.py: `133 checks, 0 failed` at head; the control stops at `NameError: name 'review_level' is not defined`.

Each reader's own null control, at head:
- tick review: #80, a red only at the head, is NOT REVIEWABLE `(cause: red-introduced)` under both values of row R; the carry 9 / P436 arms (MERGE-TRAIN part B's pair: a classify_at WAIT clears `_red` and raises no line, a RED read or an unread classify keeps and raises it) are unchanged and green.
- tick level: the same UNSTABLE head green prints MERGE-READY, at base and at head; ledger's own arm: a ready word, or no word for the pull request, prints MERGE-READY.
- proof_watch: an introduced red aborts under both tables, naming `gate=introduced (cause: red-introduced)`; arms (a1)-(g4) are unchanged and green.

## Figures

- Self-tests at head: `python3 tools/audit/seat/orchestrator_tick.py --self-test` 423 checks, 0 failed; `python3 -I tools/audit/seat/ledger.py --self-test` 133 checks, 0 failed; `python3 tools/audit/seat/proof_watch.py --self-test` 52 checks, 0 failed; `python3 tools/audit/seat/merge_train.py --self-test` 889 checks, 0 failed (its new part E arm: an inherited red the body's `## Red checks` names reads GREEN rc 0 under a copy of the table admitting row R at verdict; null: a body naming none stays RED rc 1); `python3 tools/audit/seat/head_ready.py --self-test` 13 checks, 0 failed (its new `named_in` arm, with a name only under another heading and a body with no `## Red checks` as nulls).
- E size (design section 5): `wc -l tools/audit/seat/orchestrator_tick.py` 6134 at the merge base, 6129 at head. The tick pays by extraction and deletion: `_approval_owed` and `_classify_red` deleted; the two Train router closures shared as `_train`; the review-line choice moved to the pure `ledger.review_level` with `GATE_CONTEXTS`; one gathering per head in one_pr, where three call sites read; the old P436 arm folded into the carry 9 arm, which drives the same stubs; the old carry 9 `_classify_red` bucket arm deleted, since the carry 9 one_pr arm pins the same `_red` value; seven `git.on` registrations in the self-test's `tick()` fixture deleted, each shadowed by an identical earlier one (`Stub`: first match wins).
- Other files, `wc -l` base -> head: merge_train.py 12687 -> 12726, ledger.py 1629 -> 1683, proof_watch.py 869 -> 924, head_ready.py 196 -> 208.
- `python3 tools/ci/selftest_scope.py record --step orchestrator-tick` and `--step proof-watcher` (prepr's ci predict named both steps UNDER-SCOPED): tools/ci/selftest_closures.json gains tools/audit/seat/head_ready.py for both, and tools/policy/fixtures/required-contexts.json for proof-watcher, recorded over the merge base's copy of the file (main has since changed it; `git merge-tree --write-tree origin/main HEAD` reports no conflict).
- `python3 tools/policy/agreement_py.py --restore`: `25 closure file(s), 25 covered by the wave-script restore list, 0 missing`. A first cut read the body through review_packet.py, which this lane refused for review_packet.py and unread.py; `named_in` in head_ready.py, already restored, replaced it.
- Design note e1 (the tick's reads do not rise): the null-control pass `t.run()` arm "part E (e1): one read of main's tip a pass, MAIN reusing run()'s" counts one `repos/o/r/commits/main` read; the part E one_pr arm counts main's runs read once on the pass's sha and #79's gathering fetch once across two one_pr calls. The conditional-read self-test (R10-GH-READ-RESIDUE-P3 item 1) runs no one_pr and is unchanged and green.
- Design note n2: main's tip is read only when the head carries a red (`readiness_facts`, `if reds or intro`, unchanged from part A).
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: FULL -- every test script runs, nothing is scoped out` (`reason: tools/ci/selftest_closures.json changes the gate itself`), which fixer.md step 5 leaves to CI. Before that file joined the diff (at 187726df93) the same command printed `MODE: SCOPED -- 2 script(s) run, 37 scoped out`, selecting tests/doc_claims.py and tests/entities.py; both passed there with `PYTHONPATH=tests/hastub`, as did run.sh's run_always scripts (`tests/env_drift.py --claims-only <merge base>`, `tests/closure.py selftest`, `tests/layout.py`, `tests/harness_headers.py`).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `tools/pr/prepr.sh`: its closures step ran in full at 187726df93 (`[2280s] scoped recordings are covered; left to CI: tests/harness_headers.py`); the run at this head is scoped (`PREPR_SKIP_CLOSURES=1`, fixer.md step 5).
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD`: `Architecture score: dS +0.0000 NULL`.
- Readers of the removed names: `git grep -n '_approval_owed\|_classify_red' -- tools tests` prints nothing at head.
- In-process `classify_at` readers outside merge_train.py (design F5's enumerator, `git grep -n 'classify_at(' -- tools/audit/seat ':!tools/audit/seat/merge_train.py'`): one line, orchestrator_tick.py `_classify_reading` (main's tip and the throughput stall listing, which judge no stage). At the merge base the same command also printed orchestrator_tick.py's `_classify_reading` body and proof_watch.py's `required_state`.

## Red checks

- `tests / closures` SELF-TEST READS UNDER-SCOPED `tests/entities.py`, predicted by `python3 tools/pr/ci_predict.py --base origin/main --only self-test-reads`: entities.py runs the tick's self-test, which imports tools/audit/seat/open_driver.py. It is inherited, not this diff's: the tick imports open_driver at module level at the merge base, and the same command over a base branch whose only change is a comment line in orchestrator_tick.py predicts the same line. The repair it names, `tests/derive_closures.sh --single tests/entities.py`, ran here (exit 0, 2354 s by its own [11:57:25] to [12:36:39] stamps, `tests/entities.py 629 files`) and left tests/closures.json unchanged, so the prediction stands. Answered by naming it (fixer.md step 5); closures-autofix owns the repair (ci-autofix.md), as R11-CARRY-TICK-OWED's body recorded for the same line. Cheaper detector: none beyond `ci_predict.py`, which named it before the push.

## Forward-carry

none

## Friction

- tools/pr/ci_predict.py: contradiction: its SELF-TEST READS arm's repair for `tests/entities.py` reading tools/audit/seat/open_driver.py (`tests/derive_closures.sh --single tests/entities.py`) records 629 files without open_driver.py, so the arm predicts the same red after its own repair and on any change to orchestrator_tick.py, base included (measured above). Carry: dismissed: closures-autofix owns this red on the pull request (ci-autofix.md), and the arm's rule is the instrument's own seam, not this group's

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
