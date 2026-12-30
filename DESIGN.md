# R13-GATE, third version: four steps, each approved and built alone

Read at `origin/main` dfbf802919299ce411797f86236c64797bddbb83. No predecessor. Nothing merges before v12.0.0 is tagged. It replaces 9b571ad7d2 and answers its review (f8c5af01d3) in Appendix D.
`tools/ci/` owns the decision and every other tool calls it. Nothing under `custom_components/` changes, so the architecture score is the same at both ends and no D12 row is owed. "(new)" marks a program that does not exist yet.

| step | group | needs | may be approved |
|---|---|---|---|
| 1 | R13-GATE-writer-reviewer | nothing | now |
| 2 | the smallest trial (first pull request of R13-GATE-one-door) | nothing from step 1 | now |
| 3 | one timed full set | a machine, no merge | now |
| 4 | R13-GATE-one-door with R13-GATE-test-box | steps 1 and 2, and a time from step 3 that earns it | only then |

# Part one: steps 1 to 3

## 1. Writer is not reviewer

**What it would have stopped.** Seven merges of the replay list had no valid verdict, because the session that made the last commit also wrote the verdict: #4967, #4962, #4958, #5017, #5019, #5016, #5021.

| where the rows are asked | refused, of the seven |
|---|---|
| only in `gate` (second version, until its last merge) | **0**: none of them waited for `gate` |
| at the merge call as well (this version) | **7** |

No `gate` was green before the merge at any of the 14 replayed merges (`spike/doors.out`). A rule that lives only in `gate` therefore stops nothing while another way is open. Of the other seven, three pass the rows as stated and four on the assumption
that another session wrote them; step 1 also closes the way they took. Who wrote is not on origin: the "7" rests on the job texts, not on a recorded writer.

**Rows.** `tools/ci/sessions.py` (new) reads one ref, `ledger/sessions`, one file per row. A session is written as a short hash. question for the owner: ledger write access.

- `seats/<session>.json`: the parent and the topics given to it. **Only the dispatcher writes it**, when it starts a seat. Its own row has the parent `root`. This is the dispatcher's list. The builder first settles how it learns a cloud seat's session.
- `writers/<commit>.json`: topic and session. Written by `sessions.py record`, called from `tools/audit/seat/body_push.sh` (the fixer's own return) and `tools/pr/app_push.sh`. It writes a row only for a commit made in this checkout
  (`git reflog`), stops the push if another own commit has none, and never replaces a row. A seat that only relays a commit is therefore never its writer. Jobs that commit write `bot:<job>` before they push.
- The review's topic comes from the dispatch that `bus.sh` already records with its nonce. **The reviewer's session is looked up in the dispatcher's list under that topic**, never taken from the verdict.

**The rule** (`sessions.py ask`, modelled in `spike/sessions_model.py`). Own commits are those not on main, less merges that `git merge-tree` reproduces exactly. Refuse if:

1. an own commit has no writer row, or its session is not on the list for that topic;
2. a parent of the writer or of the reviewer is not recorded, at any level up to `root`;
3. the reviewer wrote an own commit, or is above or below a writer in the line of parents. So a dispatcher that resolves a merge by hand cannot have its own seat review it: it gives the resolution to a seat;
4. at the merge, no review stands. Pull requests made only of bot commits owe none, as today.

A verdict that carries to a new head (`tools/audit/seat/review_carry.py`) keeps its reviewer. For an outside author or dependabot, the pull request's author is the writer. A failed read refuses.

**The limit:** the rows stop mistakes and forgotten hand-overs, not a seat that signs with the name of another session listed for the same topic.

**Who asks.** `gate.gate()` on every pull-request run: the writers always, the reviewer once an approval stands (an approval already starts a new run). `Train.land` in `tools/audit/seat/merge_train.py`, directly before its merge call (4562);
today it reads no verdict there. And `run_admin_merge` in `tools/audit/seat/agy_cloud_admin_merge.py`, before its merge call (372), for as long as that file exists. All other merging jobs depend on `gate`.

**Pull requests, in order:**

1. `sessions.py` and its self-test, the rows, the dispatcher's list. Nothing refuses.
2. **The switch.** All three callers refuse from the same merge. It adds `tools/ci/writers_before.json` (new): the own commits without a row then on open pull requests. A listed commit is reported, not refused. The list only shrinks (self-test) and goes
   when its last pull request closes.
3. **The old way goes** (Appendix C). `dev/governance/roles/standing-merge.md` (14 to 17) already ends it at the round 13 cutover; the sentence goes with it, and the owner approves.

## What stands in until step 4

Only GitHub's own `gate` lets a merge through. A stand-in run on another machine may inform: its result is a ref that a person reads, and no program lets a merge pass on it. It never replaces a check. On the days of the replays that would have cost: the 14 merges went in
2 minutes (29 December, eight) and 12 minutes (30 December, six) after their run began, by median. 21 healthy heads needed 97 minutes to a green `gate` by median and 308 at the 90th percentile. So each merge would have come about 95 and 85 minutes later, at the slow
end about 5 hours. If each had to wait for the one before, that is 12 hours on the 29th and 8 on the 30th; side by side, about an hour and a half each day. #5022 and #4994 had a red check and #5024 got one 28 seconds after it was merged: these needed a repair first. The queue
was not the cause: on those two days a job started 2 minutes after its run by median, 6 at the 90th percentile. question for the owner: merges by hand.

## 2. The smallest trial

It answers one question: after a waiting run is cancelled, does its re-run `gate` judge correctly from the event alone? One pull request brings the kind `record` (Appendix B, step 2) and the rule of step 4, which only prints two `SHADOW` lines: the answer with a full record
assumed, and with none. No record, no signature, no give-way program, no flag.

Then one draft pull request changes one document and is never merged. Its run is cancelled by hand while the prelude waits, `ci.yml` is dispatched as `record`, and the sweep re-runs the cancelled `gate`. **Passed** if attempt 2 gives a runner to `gate` alone, its log shows pull request and
kind from the event, and `SHADOW` reads green with the record and red without. If it fails, step 4 is redesigned; nothing that decides has changed.

## 3. One timed full set

One head whose diff reaches all eight `tests` checks, run once from a clean tree on the machine meant for the box. Recorded: minutes per script, and the whole set from start to end. Expected from GitHub's medians: 160 minutes one after another, and never under the 61 of `closures`.
**Step 4 is built only if the set takes under 90 minutes.** Otherwise it would come no sooner than GitHub's own 97, and the paragraph above stays the rule. question for the owner: box service host.

# Part two: step 4, one door with the test box

**The rule** is that of the second version, unchanged: `gate.gate()` chooses its source as today, and a signed record is asked only for a name of the eight `tests / *` checks that was never tested at this head. Red, timed out, skipped, still running or cancelled while testing refuses as
today. Replayed again at today's main: `spike/attack2.out` identical, 0 differences. The rule is in Appendix B, the record's format in Appendix A.

**Repairs from the review:**

1. **Base branch.** The record names the branch it was tested against. It counts only if that is the pull request's base now and `base` lies on it.
2. **An empty list** of scripts counts only if today's own scoping (`prelude.stand_down`, `closure.select`) also says the diff does not reach that check. Otherwise refuse. A self-test ties every `run:` step of the eight jobs in
   `.github/workflows/tests.yml` to a command of `owed.py` or to a named list of set-up steps, so a new step cannot be forgotten.
3. **Numbered records.** `record/<pr>/<head>/<n>`, from 1, created and never replaced. The newest counts, a missing number refuses, and `gate` prints how many red ones came before it. Green after red passes, as a re-run does today, but the trace stays.
4. **Cost.** A record run is 15 jobs and about 87 runner minutes, not 14 and 45: `governance / instrument-self-tests` belongs to it (42 minutes by median). It takes about 160 minutes off GitHub's queue and puts them on the box.
5. **After a red record** the service dispatches nothing, so the waiting GitHub run is not cancelled. The seat that owns the pull request repairs from the record's log and does not wait for a bot. If GitHub's run gets there first, the three autofix jobs work
   as today. `dev/governance/rules/ci-autofix.md` gets that sentence (the owner approves).
   `replay`, `setup-outcomes` and `nightly-ha` run in the `tests` unit but are none of the eight. The box does not run them. `.github/workflows/nightly.yml` runs all three, so a fault there is found up to a day later.

**Order.**

1. The end mark, `owed.py`, `record.py`, the service, and `recorded-values` (new), a unit of its own for the solver values compared inside `tests / fast` today. `SHADOW` now reads real records and prints the age of their base.
2. `gate` accepts records after 20 merges in shadow with every difference explained.

The old way went in step 1, so there is no time with two ways and none with neither: GitHub's normal run is always there. A pull request whose merge base is older than `record.py` uses it, or merges main first. question for the owner: gate runner host.
question for the owner: record signing key. question for the owner: full queue afterwards.

**What goes** against the second version: the `relayed` rows, `owed.program`, `record=trial`, and the later step for a cloud seat's record. The question about two open doors is answered by step 1.

## Appendix A. The record (step 4)

Ref `record/<pr>/<head, 40 hex>/<n>`: `RECORD.json`, `RECORD.sig`, `logs/`. JSON with sorted keys, no spaces, UTF-8, one final newline; the signature is over those bytes.

```
schema  1
pr      5026
head    40 hex
branch  main                     the base branch it was tested against
base    40 hex, the commit of that branch
tree    40 hex, git merge-tree --write-tree <base> <head>
env     {python, node, requirements}        requirements: sha256 of the pin file
owed    {<required tests name>: [<script>, ...]}
rows    [{script, command: [argv], rc, end: {mark: bool, checks, failed}, log: "logs/...", sha256}]
```

| check | valid only if |
|---|---|
| V1 | schema is 1; every field present, none unknown |
| V2 | the signature verifies; `record.py` and what it verifies with come from the base's copy |
| V3 | pull request and head are this one, exactly |
| V4 | `branch` is the pull request's base branch now; `base` is on it and not older than the head's merge base with it |
| V5 | `tree` recomputes. That the rows ran on it rests on the signer |
| V6 | each listed name's scripts equal what `owed.py` at `base` computes; no name outside the eight; an empty list only where today's scoping stands the check down |
| V7 | one row per owed script, no more and no fewer |
| V8 | each log's hash matches, its last non-blank line is the mark, the counts agree with it; `env` equals what `base` pins |
| V9 | the numbers at this head run from 1 without a gap, and this is the highest |

A name is green only if every row under it has `rc` 0, a mark and `failed` 0. The record holds no verdict word. Main moving on does not void it, as it does not void a green check today.

- **Owed.** `owed.py` maps the eight names to commands; `tests / fast` uses `closure.select` on the three-dot diff. A diff reaching `custom_components/` always adds `tests/stress.py`, `tests/features_plan.py` and `tests/features_model.py`. A failed read owes everything.
- **End mark.** A script's last line is `HPO-END {"script":…,"checks":n,"failed":m}`, from `Results.close` in `tests/harness.py` or one shared call. Without it the script reads `crashed`, whatever the return code, and no list waives it.
- **Who signs.** The box service only. A new head gets a new record.
- **What the service needs from any host:** Linux x86-64 with the pinned Python and Node, `strace` and Chromium; outbound HTTPS to GitHub and the package indexes; a fresh work tree per record; tests that run apart from the service; long runs; a restart that resumes the queue.

## Appendix B. The rule and the give-way (steps 2 and 4)

**Rule** (`spike/rule.patch` on `gate.py` and `prelude.py`):

1. Where no run at the head is a source for `tests`, each of its names is read by itself, newest attempt first, back to the last that ended by itself. Red, timed out, skipped, still running, or a shard missing: refuse, the record is not asked. Cancelled after its tests began:
   refuse, "run it again". Never tested since: the record must hold that name, green.
2. A re-run gate whose prelude was cancelled takes kind, pull request, units and shards from the event.
3. Its own cancelled units are passed over, but only for a source whose jobs started after this run was created. A dismissed approval never falls back to an older green.

Records are read for pull requests only. **Began testing** is read from the job's steps up to the first cancelled one: only `Set up job`, `actions/checkout` and `actions/setup-*` count as set-up. A step that fails after the first cancelled one is an effect of the cancel.

**Give way** (step 4 only):

1. The service signs a green record and dispatches `ci.yml` with `pr`, `base` and `record`.
2. The run has the kind `record` in `run-name` (`ci.yml` 22 to 33 and its copy in `tools/ci/sweep_selftest.py`, 211), `derive`, `workset` and `waits_on`. `workset("record")` is every unit except `tests`; none is stood down as a success. It leaves out a code
   unit already green here; `arch-score`, `budget-raise-gate` and `pr-contract` always run again.
3. `cancel-superseded` (`ci.yml` 187, today for the two pull-request events only) also runs for this kind, with `cancel_superseded.py give-way` (new arm). It cancels an unfinished run only if all four hold: same head, pull request and base, and created earlier; the record is valid and no required name
   is red; none of its `tests` jobs is in progress; the merge base of head and base holds `record.py`. Otherwise it cancels nothing and says why.
4. The run's `gate` judges; `sweep.py` then re-runs the cancelled run's gate, which finds the same record.

```
service          ci.yml, kind record              waiting run A          sweep.py
  sign record
  dispatch ----> give-way: four conditions -----> cancelled (gate too)
                 every unit but tests
                 gate: PASS (record) ----------------------------------> re-run A's gate
                                                  gate: PASS (record)
```

## Appendix C. What goes

**With step 1, third pull request:**

- `tools/audit/seat/agy_cloud_admin_merge.py`, its page under `tools/audit/seat/instruments/`, its line in `tools/audit/seat/INSTRUMENTS.md` (167), its step in `.github/workflows/governance.yml` (1551), its entries in `tests/closures.json` and `tools/ci/selftest_closures.json`,
  the mention in `tools/policy/budget_raise_gate.py` (630), and the sentence in `dev/governance/roles/standing-merge.md`;
- `tools/audit/seat/head_ready.py`: `parse_ci_receipt`, `ReceiptResult`, the `ciproxy_*` facts and the pass at 380, with their tests;
- `tools/audit/seat/merge_train.py`: `_ciproxy_key_path`, `_verify_ciproxy_sig`, `_eval_ciproxy_commit`, `_probe_ciproxy`, the waivers in `_build_readiness_facts`, `--ciproxy-lane` everywhere, their tests, and its page (234 to 238);
- `tools/audit/seat/review_carry.py`: `_ciproxy_extra` and the `ciproxy` modes of `classify`, with their tests;
- `tools/audit/seat/agy_cloud_dispatch.py`: the text on `CI-RECEIPT.md` (85 to 108) and the ref in `expected_return_refs` (173), with its test;
- `tools/audit/seat/ledger.py`: `review_level`'s branch (819 to 836) and its tests (from 1405); `tools/audit/seat/bus.sh`: 246, 270 and the test at 2837; `tools/audit/seat/owner_only.py`: 89.

One search over tracked files outside `dev/audit/`, `dev/programme/` and `RELEASE_NOTES.md` proves that no program names them. The old refs and the dated harnesses stay as evidence.

**With step 4:** `SUMMARY_LINE` and `ended_before_summary` in `tests/run.sh` (353 to 355, call at 932), with the three that lift them: `tests/entities.py` (21171 to 21194), `tools/policy/agreement.mjs` (616, 617) and `tools/audit/seat/merge_train.py` (9485 to 9488).

## Appendix D. The review's points

| point | what changed, and where |
|---|---|
| 1 another base branch | field `branch`, V4. S2a refuses (`spike/record_model.out`) |
| 2 empty list | V6 asks today's scoping too; self-test over the `run:` steps. S5 refuses |
| 3 red replaced by green | numbered, created only, V9. S4b as a replacement is refused; as number 2 it passes and prints "1 red before" |
| 4 cost | 15 jobs, 87 minutes, re-read with the review's own program; the timed set is step 3 |
| 5 what goes with the unit | part two, repair 5 |
| 6 the limit | one sentence in step 1; sessions come from the dispatcher's list; a missing parent refuses |
| order of landing | the old way closes first, so no time with two ways |
| question 2, #5013 | its replay shows the rule's answer, not that the change was healthy: no full set ever ran on it |
| question 7 | all four are gone |

## Appendix E. Replays and controls

**Rows** (`spike/sessions_model.out`), 14 merges. The reviewer is the one the verdict names; the writer is the job texts' statement.

| pull request | reviewer | rows | `gate` green before |
|---|---|---|---|
| #4967, #4962, #4958, #5017, #5016 | 9759c17b | refuse: wrote and reviewed | no |
| #5019 | b0615071 | refuse: wrote and reviewed | no |
| #5021 | 468ce5c4 | refuse: wrote and reviewed | no |
| #5023, #5026 | 2fef287d | pass: another writer | no |
| #5027 | 2526e0bd | pass: another writer | no |
| #5013, #5022, #5024, #4994 | b0615071, 2fef287d, 2fef287d, a9abfc2c | pass if another session wrote it; that is assumed | no |

With origin's data alone all 14 are refused, as a missing row. 20 cases, 0 wrong; each of 8 parts of the rule removed in turn turns at least one case wrong (`spike/sessions_mutants.out`).

**Record** (`spike/record_model.out`): 12 cases, 0 wrong; each of 5 parts removed turns one wrong (`spike/record_mutants.out`).

**Rule:** all cases of the second version stay self-test cases (`spike/attack2.out`: 0 to 22 with their sub-cases, the 76 real runs, the five published records), as do the review's S1a to S6, with S2a, S4b and S5 now answered as above. `spike/mutants.out`: 12 parts, 0 survivors.

**Cost:** `spike/standin_cost.out` (14 merges), `spike/wait.out` (21 green heads of 26). The 90th percentile rests on 21 heads, and 30 December has one green head.

## Appendix F. Evidence plan

| step | file | failing test first | null control | mutation target |
|---|---|---|---|---|
| 1 | `tools/ci/sessions.py --self-test` | the 20 cases; the 14 merges with rows | a relayed commit; a listed old commit is reported | the 8 parts |
| 1 | self-tests of `gate.py`, `merge_train.py`, `agy_cloud_admin_merge.py` | each refuses when `ask` refuses, with every other fact green | `ask` passes: same answer and reasons as today | the call itself, in each |
| 1 | self-tests of `body_push.sh`, `app_push.sh` | a commit from elsewhere without a row stops the push | a relayed commit with a row passes, row untouched | the reflog test |
| 2 | `gate.py --self-test`, `tools/ci/sweep_selftest.py` | the cases of the second version, read from `SHADOW` | the 76 real runs: the deciding answer is today's | the 12 parts |
| 4 | `tools/ci/record.py --self-test` | one case per field and per check V1 to V9; S2a, S4b, S5 | the whole record passes | each check |
| 4 | `tools/ci/owed.py --self-test` | a production diff owes the three scripts; a `run:` step tied to nothing; a failed read owes everything | a docs-only diff owes none | the fallback |
| 4 | `tools/pr/cancel_superseded.py` | each condition false: nothing cancelled; a red record: nothing dispatched | all true: one run cancelled | each condition |
| 4 | `tests/run.sh` | killed before its mark with return code 0 reads `crashed` | a failing script with a mark reads `failed` | the last-line rule |

No golden and no claim file moves. New tracked files are classified in `tests/closure.py`. Hot files, in serial order. Step 1: `tools/audit/seat/body_push.sh`, `tools/pr/app_push.sh`, `tools/ci/gate.py`, `tools/audit/seat/merge_train.py`. Step 2: `tools/ci/gate.py`, `tools/ci/prelude.py`,
`.github/workflows/ci.yml`. Step 4: those, then `tools/pr/cancel_superseded.py`, `tests/run.sh`, `tests/harness.py`, `.github/workflows/tests.yml`. Steps 1 and 2 both touch `gate.py`: whichever merges second rebases.

## Appendix G. Alternatives refused

- **Rows asked only in `gate`.** Refuses 0 of the seven while the old way is open.
- **The session reported by the seat.** A second name would pass; on the list it is unknown and refuses.
- **The record judges per name, instead of today's choice.** Five sequences go green where today refuses (first review).
- **The box also runs `replay`, `setup-outcomes` and `nightly-ha`.** About 40 more minutes for jobs that no merge waits for, on a set that must stay under 90.
- **The service posts its own `gate`, or `gate` waits for the record.** Two producers of one required name; a held runner.
