R11-CARRY-MERGE-TRAIN-P3: the merge train's residue (carries 0-5 of the brief), re-measured at merge base 659e9bd5d7. Built here, each with a failing self-test arm first, a mutant and a null control: TRAIN-WAIT-UNSTALE (P671), TRAIN-SKIP-RELEASES-WORKTREE (P655), the skipped-entry re-admission in `already_held` (P690, with S14-TRAIN-ADD-NO-CARRY-AFTER-SKIP), S14-TRAIN-BOT-PR-VOIDS-PROOF (P562), the `introduced` base (PR 3682 item 674dc389), the merge-time undefined-name detector (item dd8248c8, #3661), and TRAIN-ADD-START-TEXT (P646). The rest is dismissed with its reading at this base or forwarded under `## Forward-carry`.

The brief's carries, each with its disposition:
- Carry 0 (P267's bounded pause and the `@tvofi` cancel sender): the pause is already built and wired. The senders are enumerated under `## Figures`. Dismissed under `## Forward-carry`.
- Carry 1 (the BOT_HEAD count): the train-log seat's measurement, per the brief. Dismissed under `## Forward-carry`.
- Carry 2 (dd8248c8, the merge-time undefined-name detector): built.
- Carry 3 (the R10-TRAIN-RESIDUE-P2 instrument residue): re-measured item by item under `## Figures`. Built: P646, P655, P671, P690 and P562. Two items are forwarded.
- Carry 4 (r11-repair-3942's re-measure of the same items at ac9045c223): this base's reading of each item is under `## Figures`. The items it read open are built here. The one exception, rejoin-without-recarry for other skip classes, is carry 1's count.
- Carry 5 (PR 3682 item 674dc389, the `introduced` base): built.

One departure from P562's text, raised here. The carry says the sweep runs "below the policy_refusal reading ... and never on attempt 1". A policy refusal that is neither a wait nor a carriable approval parks with a Stop at the attempt that read it, which is attempt 1 when the first refusal parks. "Never on attempt 1" would then make the s44 sweep unreachable, yet the carry's own self-test requires that the s44 shape still sweeps. So the build is: a non-policy refusal sweeps from attempt 2 on; a policy refusal sweeps only below its reading, just before it parks, at any attempt; a wait or a carried approval sweeps nothing.

Design choices, with the alternatives each beat:
- P671: `unstale`'s re-run half is split out as `Train.rerun_stale`. `wait_ci` calls it at poll `STALE_POLL_FIRST` (3) and every `STALE_POLL_EVERY` (6) polls after, while a context it waits on is pending. `unstale` keeps that step and then its wait. Once-per-run-per-head is the Train's `stale_reran` map, so the land path does not post a re-run the wait already posted. The alternative, a recursive `unstale` from `wait_ci`, was refused by the triage because it nests one wait inside another.
- P655: `release_worktrees(pr)` reuses the run-end release rule: never forced, `released`/`NOT released`, dropped from `made_wts`. The alternative was update_pr.sh detaching the train's worktree. P655 rejected it as acting on another instrument's live state.
- P690: the skip records the head it stopped at in QUEUE_SEEN. That is a HeadRed's own head, else the entry's recarry head (`skipped_head`), else no head. `already_held` reads the live head (`Train.live_head`) only for a same-verdict skip that has a head recorded, and admits the entry only when that head has moved. `admit_add`'s existing carry rule (`app_approve.sh --carry`) then decides. No second carry rule was added.
- 674dc389: CI runs the head merged into the main tip at run creation. The run's display title carries `sha=<merge commit>` (ci.yml run-name), and that commit's first parent is the main commit. `Train.ci_merge` reads both. The scope diff runs against that main commit, and the step table is read at the merge. An unreadable run, or a run of the head itself, falls back to today's merge base and the head's table.
- dd8248c8: the detector is one more check in `Train.grade_tree`, the grade the train already runs on a merge tree no CI has read (`grade_merge`: an overlap car, or card 5's no-recarry merge). It inherits that grade's cache key and red handling (MainMoved, then recarry and CI). `undefined_globals` is stdlib `symtable`, so it adds no dependency such as ruff or pyflakes on the train host. `collision_names` reports only names undefined in the merge and in neither parent, so a module's pre-existing dynamic names cannot redden it. Scope: module-level names in .py files that both sides changed since their merge base. An attribute removed from another module (`mod.X`) is outside this read.

## Head

`516ab68c6924a1c47cecb9684a43907d0312e9dd`: one self-test commit on the reviewed head `14c1a0713f64da37cd68525c1dbd6a13e470028b`, whose merge base with main is `37086c73d85be71e3f64b801695be40ed9befa92` (the orchestrator's merge of main, e6d6c40939). origin/main is `9c5cb5692506b9885f595ba441d48199795ed6fa` at 2026-12-05T09:52:56Z (`date -u`), and `git merge-tree --write-tree origin/main HEAD` exits 0. The repair commit changes only `_introduced_self_test` and the P690 arms of `merge_train.py`'s self-test; no production line moved, so the build figures below taken at 95c1492d9f and 05e6703cf5 still describe the production code (`git diff 14c1a0713f 516ab68c69 -- tools/audit/seat/merge_train.py` is the 15 test lines alone).

Repair of round 1's `mutation-vacuous` block (verdict/4103). Each named survivor now has a check that fails under it:
- `ci_merge`'s `sha.group(1) == head` guard: the 674dc389 null arm's fake answered `git rev-parse` only for `{MC}^1`, so a run of the head itself fell back with or without the guard. The fake now answers any `<sha>^1` with the main commit, so only the guard produces the fall-back, and the arm also asserts that no `git rev-parse` ran.
- `seen_mark`'s `rec.pop("head", None)`: a direct check that a `seen_mark` carrying no head drops the record's earlier head, with a null arm that one carrying a head records it. The reviewer read the line as unreachable as a defect at this head; it is pinned rather than answered as equivalent, since a stale head on a re-skipped record would re-admit it through `already_held`'s P690 arm.
- `live_head`'s `is_sha` check: a direct check that a non-sha read (`HTTP 502: Server Error`) is None, with a null arm that a sha head is returned as read. `already_held` re-checks `is_sha`, so the mutant was equivalent end to end; `live_head`'s own docstring contract is what the check pins.

## Mutation proof

Round 2 (the repair), the verdict's three mutants as a spec (`$SCRATCH/spec.json`: one exact-string replacement each, the reviewer's ev/mut-*.txt texts):
- `python3 tools/audit/seat/mutant_run.py --probe --diff 37086c73d85be71e3f64b801695be40ed9befa92...HEAD --spec $SCRATCH/spec.json --cmd 'python3 tools/audit/seat/merge_train.py --self-test'` at 516ab68c69 prints `PROOF cimerge-headguard`, `PROOF seenmark-pophead` and `PROOF livehead-shacheck` (each "killed by tools/audit/seat/merge_train.py, which the diff changed; green on the head and on an inert edit"), rc 0.
- Before end, the same spec with `mutant_run.py --spec` at the reviewed head 14c1a0713f: `SURVIVED NULL`, `SURVIVED cimerge-headguard`, `SURVIVED seenmark-pophead`, `SURVIVED livehead-shacheck`, the verdict's reading.
- Each mutant by hand at 516ab68c69 (replace, full self-test): `923 checks, 1 failed`, the failing arm respectively `674dc389 null: a run of the head itself (sha= the head) falls back to the merge base ...`, `P690: a seen_mark carrying no head drops the record's earlier head ...` and `P690: Train.live_head is None when the head read is not a sha ...`.

Round 1, the build:
Each mutant is one string replacement in `merge_train.py` in a detached worktree of 95c1492d9f, followed by `python3 tools/audit/seat/merge_train.py --self-test` in that worktree (`$SCRATCH/ev/mut.sh`, which reads rc and the `N checks, M failed` line). Unmutated: `919 checks, 0 failed` at 95c1492d9f (888 at its base 659e9bd5d7; 923 at 516ab68c69). All eight were KILLED:
- P671 call: `if runs is not None and stale_poll(k) and any(` -> `if False and ...`. 2 failed: `P671: a required check-run queued over a completed run is re-run by the head wait at poll 3 ...` and `P671: a second stale pass ...`.
- P671 once-bound: `if m.group(1) not in done:` -> `if True:`. 2 failed: `K15 (b): two stale check-runs over one workflow run re-run that run once ...` and `P671: a second stale pass at the same head re-runs nothing ...`.
- P655: `self.release_worktrees(pr)` in `skip` -> `pass`. 1 failed: `P655: a skip releases the skipped entry's recarry worktree at the skip ...`.
- P690: `if is_sha(now or "") and now != rec["head"]:` -> `if False:`. 3 failed: the #3386 shape, the end-to-end `ADDED` and the `ADD REFUSED carry` arms.
- P562 attempt 1: `if swept or not self.bot_prs or k == 1:` -> without `or k == 1`. 2 failed: `P562: a refusal at attempt 1 ...` and `P191: a second refused attempt ...`.
- P562 parked sweep: `sweep(None)` before the park -> `pass`. 1 failed: `P562: a policy refusal that parks ... still sweeps ... (the s44 shape, P191)`.
- 674dc389: `got = self.ci_merge(runs, head)` -> `got = None`. 1 failed: `674dc389: a red on a step main added after the merge base is inherited ...`.
- dd8248c8 grade hook: `names = self.undefined_collisions(commit, base, head)` -> `names = []`. 1 failed: `dd8248c8: the merge-tree grade runs the detector and reads its finding red ...`.
- `tools/pr/prepr.sh` with `MUTANT_CMD="python3 tools/audit/seat/merge_train.py --self-test" MUTANT_MAX=8`, at 05e6703cf5, prints `no survivor among the diff's first 8 mutant(s)`. MUTANT_MAX is 8 and not the default 40 because each mutant runs the full self-test, about 3 minutes, and 40 in series is longer than this seat's background limit. The eight hand mutants above cover every build.
- train.sh: comment and refusal text only, so there is no behaviour to mutate. `bash tools/audit/seat/train.sh --self-test` prints `ok`.

## Null control

- P671: a check-run pending over a run still `in_progress` is not re-run, and the wait runs to its cap (0 posts). `stale_poll` fires at 3, 9 and 15 and at no other poll in the first 15.
- P655: a skip of an entry whose worktree the run did not make removes nothing.
- P690: the same skip with the head unchanged stays `ALREADY`. An unreadable live head holds. A record with no head holds, and the live head is not read (the arm raises if it is). A pending entry is still held.
- P562: with no record PR, or with one still pending, the three refused attempts run as before (the P191 nulls, unchanged). Without `--bot-prs` nothing is swept.
- 674dc389: an unreadable run, and a run whose `sha=` is the head itself, fall back to `git merge-base` and the head's table. The main-added step's red then counts, which is the base's behaviour. Since round 2 the fake answers `rev-parse <head>^1`, so the head-itself arm passes only through `ci_merge`'s guard (it asserts no `git rev-parse` ran).
- Round 2's `live_head` and `seen_mark` checks each carry the null arm named under `## Head`: a sha head read is returned, and a mark carrying a head records it.
- dd8248c8: the hotfix's text (the read through `owatch.`) is no collision. A name undefined in a parent is that parent's. Builtins, dunders, a function's `global` assignment, a later module assignment, an import, a def and a class are bound. A star import reads as none. The same grade over a merge text with no collision is green.

## Figures

- Self-test: `python3 tools/audit/seat/merge_train.py --self-test` prints `923 checks, 0 failed` at 516ab68c69, `919 checks, 0 failed` at 95c1492d9f and at 14c1a0713f (the verdict's ev/selftest-head.txt); the 4 added are round 2's checks. At the merge base it prints `888 checks, 0 failed`. `bash tools/audit/seat/train.sh --self-test` prints `train.sh self-test: ok (...)`.
- Gate scope at 516ab68c69: `python3 tests/closure.py select --diff 37086c73d8` reads `MODE: SCOPED -- 2 script(s) run, 37 scoped out` (`tests/doc_claims.py`, `tests/entities.py`). `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` prints `ALL 449 checks PASSED`. `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED`. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 37086c73d8` prints `Architecture score: dS +0.0000 NULL`.
- dd8248c8 on the real #3661 collision: `python3 dev/audit/harnesses/merge_collision_names.py pair 1f7c59ebc4 333aba9074`. 1f7c59ebc4 is main after #3651, which is the first parent of #3635's merge 31255c3289. 333aba9074 is #3635's head, the second parent. Git's merge tree cac8843768 is clean, and the command prints `tools/audit/seat/orchestrator_tick.py ['SEAT_WINDOW_MIN']` and `[]` for the other two .py files both sides changed. Null: the same three-way read with the hotfix head af7d2813's text as the merge prints `[]`.
- dd8248c8 false-positive corpus: `python3 dev/audit/harnesses/merge_collision_names.py corpus 60` reads main's last 60 first-parent merges and the 24 .py files that both sides of one of them changed. It prints `merges read: 60; .py files changed on both sides: 24; findings: 0`. Its rule: each merge commit is the merge, and its two parents are the sides. The pair figure above is the control showing the same read does detect.
- Carry 0, the cancel senders. Rule: `git grep -nE 'run", "cancel|run cancel|/cancel\b' -- tools .github ':!*.md'` at the base, less self-test rows. Every sender, with its disposition:
  - `ci_pause.py` `CiPause` (`actions/runs/<id>/cancel`): P267's bounded pause, built here. The train wires it at `wait_ci`'s `pause_poll`. It is bounded by `pause_queued_min`/`pause_gap_min` and posts under the train host's own token.
  - `ci_probe.py` `do_cancel`: the hand probe instrument. Every write is logged to its `--log`.
  - `tools/pr/cancel_superseded.py`: the superseded-run canceller (R10-CI-CONCURRENCY). It runs in a workflow as `github-actions[bot]`, so it is not a `@tvofi` sender.
  - ci.yml `concurrency.cancel-in-progress`: GitHub's own cancel of a superseded `synchronize` run. A `github-actions[bot]` sender is excluded.
  Which of these sent a given historical cancel is attributed only in the organisation audit log, which this seat cannot read.
- Carries 3 and 4, re-measured at 659e9bd5d7 (R10-TRAIN-RESIDUE-P2 carries 5, 7 to 15, 18, 19, 21 and 22, 0-based, `dev/programme/rosters/wave-r10-groups.json`). Rule: `jq -r '.groups[]|select(.group=="R10-TRAIN-RESIDUE-P2")|.carry|to_entries[]|select(.key|IN(5,7,8,9,10,11,12,13,14,15,18,19,21,22))|.key'`, which prints 14 indices, each with its disposition:
  - 5 (rejoin-without-recarry, the BOT_HEAD count): carry 1 below.
  - 7 (mergepr-defer): answered. Classify rc 3 is WAIT (r11-repair-3942).
  - 8, 10, 13 (fix 1), 15 (the stale gate red / superseded deferral): answered. `wait_ci` holds a red gate beside a green gate suite for `SWEEP_SETTLE_POLLS` while gate-sweep.yml re-runs the deferral (`_sweep_busy`, `settle`), and it waits on an unfinished deciding run (`gate_deferred_runs`).
  - 13 (fix 2, rollup overwrite): answered. `policy_refusal` reads the same-named rollup contexts together (its comment: "the same-named contexts are read together").
  - 9 (TRAIN-NO-RECARRY-AFTER-RED-FIX): open at this base. `merges_as_is` still decides from the grade hold, the ruleset, the merge tree and `bot_tip` only. Forwarded.
  - 11 and 22 (re-admission after a skip): built (P690).
  - 12 (BOT-PR-VOIDS-PROOF): built (P562).
  - 14 (failure_logs.sh, one page): open. Its read of the head's check-runs is still `check-runs?per_page=100` with no page loop. Forwarded.
  - 18 (TRAIN-ADD-START-TEXT): built. The header and the `--queue` refusal now match `Train.ready_batch` and `--only`.
  - 19 (TRAIN-SKIP-RELEASES-WORKTREE): built (P655).
  - 21 (TRAIN-WAIT-UNSTALE): built (P671).

## Red checks

none: at 14c1a0713f `merge_train.py classify 14c1a0713f64da37cd68525c1dbd6a13e470028b --pr 4103` printed `GREEN ... pending: none red: none` (the verdict's ev/classify.txt); no CI has run at 516ab68c69. The required set `python3 tools/audit/seat/merge_train.py owed-reds` prints includes `tests / mutation`, `tests / typing` and `validate / validate-hacs`.

## Forward-carry

- Carry 0, P267's pause and the cancel senders: the pause is built and wired (`ci_pause.py`, `Train.pause_poll`). Every in-tree cancel sender is enumerated under `## Figures`, each bounded or not posting as `@tvofi`. Carry: dismissed: every in-tree sender enumerated at 659e9bd5d7; a past cancel's sender is in the organisation audit log only
- Carry 1, the BOT_HEAD stop count: the brief assigns it to the seat holding the train logs, which this cloud seat is not. The arm it sizes is unchanged at this base (`Train.merges_as_is` still refuses a `bot_tip`). Carry: dismissed: owed by the train-log seat per the brief, not measurable here
- R10-TRAIN-RESIDUE-P2 carry 9 (TRAIN-NO-RECARRY-AFTER-RED-FIX, triage s6-batch141.md#P530), open at 659e9bd5d7: `merges_as_is` does not recarry a head whose only red required context is red at its merge base and green at current origin/main. Re-measure at your own base. The carry's own failing test (the PR 3329 shape), its null controls and its single mutant stand. Carry: R11-TOOLCHAIN-FRESHNESS
- R10-TRAIN-RESIDUE-P2 carry 14 (S14-FAILURE-LOGS-HIDES-OLDER-GATE, triage s6-batch159.md#P571), open at 659e9bd5d7: `tools/audit/seat/failure_logs.sh` reads one `check-runs?per_page=100` page with no pagination, so a red gate below page 1 is not listed. Re-measure at your own base. The carry's fake-gh two-page self-test and its null control stand. Carry: R11-INSTR-head-readiness-P3

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
