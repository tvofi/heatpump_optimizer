# R13-GATE: one record, one gate, second version (R13-GATE-one-door, -test-box, -writer-reviewer)

Read at `origin/main` dfbf802919299ce411797f86236c64797bddbb83. No predecessor. Nothing here merges before v12.0.0 is tagged. It replaces the first version (0ac72c6c018)
and answers its review (01a00d444173) in Appendix C. A is the record, B the replays, D what goes, E the evidence plan, F three rules in full, G the alternatives. Programs marked (new) do not exist yet.

## 1. Owner and shape

`tools/ci/` owns the decision; every other tool calls it. No file under `custom_components/` changes: the architecture score is the same at both ends, and no D12 row is owed.

| program | it answers | callers |
|---|---|---|
| `tools/ci/owed.py` (new) | which commands stand under each `tests` check for a head against a base | the box service, `record.py` |
| `tools/ci/record.py` (new) | is the record at this head valid now (Appendix A) | the service, `gate.py`, the give-way step |
| `tools/ci/sessions.py` (new) | who wrote each own commit, who reviews this head, may they | the push tools, the dispatchers, `bus.sh`, `gate.py` |

All three run as the base's copy, like every grader.

## 2. The rule: an addition to `gate.gate()`

**A record can stand in for the eight required `tests / *` checks and for nothing else.** Every other unit (`codeql`, `governance`, `hassfest`, `validate`, `arch-score`, `budget-raise-gate`,
`pr-contract`) runs at GitHub. None of the eight reads the pull request's body, reviews or labels. The recorded solver values, compared inside `tests / fast` today, first move to a unit of their own,
`recorded-values` (new).

`gate.gate()` chooses its source per unit as today: title, base, workset, shards, `busy()`. Without a record not one answer changes. With a valid record, three additions:

1. **Where no run at the head is a source for `tests`,** each of its names is read by itself, newest attempt first, back to the last attempt that ended by itself.
   - Red, timed out, skipped, still running, or a shard missing from the listing: refuse. The record is not asked.
   - Cancelled after its tests began: refuse, "run it again".
   - Never tested since (no runner, cancelled in checkout or setup, or the run never reached the unit): the record must hold that name, green.
2. **A re-run gate of a run that gave way.** If its prelude was cancelled, kind, pull request, units and shards come from the event, not from the prelude's empty outputs.
3. **Its own cancelled units** are passed over, as another run's are today, but only for a source whose jobs started after this run was created. A dismissed approval therefore never falls back to an older green.

Records are read for pull requests only, never for `push` or `merge_group`. A failed read is a refusal. The rule is written out as a patch of `gate.py` and `prelude.py` (`spike/rule.patch`): their 361 self-tests pass unchanged.

## 3. A waiting run gives way

1. The service signs the record and dispatches `ci.yml` with `pr`, `base` and `record`. The run has a new kind, `record`, in `run-name`, `derive`, `workset` and `waits_on`.
2. `workset("record")` is every unit except `tests`. No job is stood down as success, so the run cannot vouch for a test it did not run, with or without a record. Its prelude leaves out a code unit that is already
   green here; `arch-score`, `budget-raise-gate` and `pr-contract` always run again. Like a code run it never waits in its prelude. At most 14 jobs, about 45 runner minutes by median; `env-matrix` is 18 of them.
3. The `cancel-superseded` job, whose `if:` today admits only the two pull-request events (`ci.yml:187`), also runs for this kind, with one step: `cancel_superseded.py give-way` (new arm). The old arm and its rule
   "never a run at the same head" (line 31) stay for all other runs. It cancels the waiting run only
   under the four conditions of Appendix F; otherwise it cancels nothing and names the reason. A job cancelled while testing is re-run here, and `busy()` defers until it ends.
4. The record run's `gate` judges. When that run completes, `sweep.py` re-runs each gate that is not green, as it does today, and those gates find the same record.

```
service          ci.yml, kind record              waiting run A          sweep.py
  sign record
  dispatch ----> give-way: four conditions -----> cancelled (gate too)
                 every unit but tests
                 gate: PASS (record) ----------------------------------> re-run A's gate
                                                  gate: PASS (record)
```

`prelude`, `cancel-superseded`, `gate` and the sweep take `runs-on` from one repository variable, `ubuntu-latest` when unset. question for the owner: gate runner host.
The other units still wait for hosted runners, and cancelling A gives up its place in that queue. The shadow measures that wait.

## 4. Test box

- **Owed.** `owed.py` maps each of the eight names to commands; `tests / fast` uses `closure.select` on the three-dot diff. A diff reaching `custom_components/` always adds `tests/stress.py`, `tests/features_plan.py` and
  `tests/features_model.py`. A failed read owes everything.
- **End mark.** A script's last line is `HPO-END {"script":…,"checks":n,"failed":m}`, from `Results.close` in `tests/harness.py` or one shared call. No mark as the last non-blank line reads `crashed`, whatever the
  return code, and no list of names waives it. The pull request derives which scripts need the call.
- **Who signs.** The box service only. A record made by anyone else is refused. question for the owner: record signing key.
- **A new head gets a new record.** Nothing carries.
- What the service needs from any host, and the later step for a cloud seat's record: Appendix A. question for the owner: box service host.

## 5. Writer is not reviewer

One ref, `ledger/sessions`, one file per row; a session is written as a short hash. question for the owner: ledger write access.

- `writers/<commit>.json`: commit, session, parent session, tool, time. **`body_push.sh` writes them.** It runs in the fixer's session and already refuses unless the local head is the tip of `handoff/<topic>`. Tools that make commits
  themselves write their own rows: `merge_main_bot.py`, `batch_build.py`, `selftest_absorb.py` and the autofix jobs (`bot:<job>`). An admitted outside author or dependabot is `gh:<login>`.
- `app_push.sh` and `push.sh`, called by `open_pr.sh` and `update_pr.sh`, add only `relayed/<commit>-<session>.json`. It is never read as a writer. A writer row that exists is never replaced. One push with commits of two sessions: Appendix F.
- `reviewers/<head>-<nonce>.json`: written by the dispatcher; a cloud seat adds its session when it starts. `bus.sh confirm` refuses a verdict whose nonce has no row.

Own commits are those not on main, less merges that `git merge-tree` reproduces exactly. **Refuse** if a writer row is missing, or if the reviewer or any parent of the reviewer wrote an own commit.

**The switch.** Rows are written first. Then `sessions.py freeze` lists, in the tracked file `tools/ci/writers_before.json` (new), every own commit then on an open pull request that has no row, and the same pull request turns refusal
on. A listed commit reads `writer unknown, before the switch` and is reported, not refused. Any other missing row refuses. Once main has the file, a self-test refuses a line the base's copy lacks. The file goes when its last pull request closes.

## 6. Order

Each step adds programs and self-tests in one pull request and wires them in the next, because CI runs the base's copy of a grader.

1. **The smallest trial.** On main: kind `record`, `give-way`, the rule, and `gate` printing `SHADOW` lines that decide nothing. The line gives both answers, with a full record assumed and with none, so no signature is needed;
   `record=trial` lets `give-way` act without a record on a draft pull request only, and goes with step 4.
   One draft pull request changes one document and is never merged. Its run is cancelled while its prelude waits, the record run follows, the sweep re-runs the gate. It passes if attempt 2 gives a runner to `gate` alone, the log shows pull request
   and kind from the event, and `SHADOW` reads green with the record and red without. If it fails, section 3 is redesigned before anything else lands.
2. **test-box:** end mark, `owed.py`, `record.py`, the service, `recorded-values`. `SHADOW` now reads real records.
3. **writer-reviewer:** rows, dispatch refusal, then the switch. It precedes the door, so no record is accepted at a head whose reviewer is unchecked.
4. **one-door:** `gate` accepts records after 20 merges in shadow with every difference explained; the old way goes in the last pull request (Appendix D). Both ways are open between those two. question for the owner: both doors open.
   Afterwards a full hosted queue still holds the units of section 3. question for the owner: full queue afterwards.

## Appendix A. The record

Ref `record/<pr>/<head, 40 hex>`: `RECORD.json`, `RECORD.sig`, `logs/`. JSON with sorted keys, no spaces, UTF-8, one final newline; the signature is over those bytes.

```
schema  1
pr      5026
head    40 hex
base    40 hex, the main commit tested against
tree    40 hex, git merge-tree --write-tree <base> <head>
env     {python, node, requirements}        requirements: sha256 of the pin file
owed    {program, names: {<required tests name>: [<script>, ...]}}        program: blob id of tools/ci/owed.py at base
rows    [{script, command: [argv], rc, end: {mark: bool, checks, failed}, log: "logs/...", sha256}]
```

| check | valid only if |
|---|---|
| V1 | schema is 1; every field present, none unknown |
| V2 | the signature verifies |
| V3 | pull request and head are this one, exactly |
| V4 | `base` is on main and not older than the head's merge base with main |
| V5 | `tree` recomputes, and rows ran on it |
| V6 | `owed.program` and each listed name's scripts equal what `owed.py` at `base` computes; no name outside `tests` |
| V7 | one row per owed script, no more and no fewer |
| V8 | each log's hash matches, its last non-blank line is the mark, the counts agree with it; `env` equals what `base` pins |

A name is green only if every row under it has `rc` 0, a mark and `failed` 0. A name for which `owed.py` computes no script (a lane the diff does not reach) is green with an empty list. The record holds no verdict word: the reader computes it.
Main moving on does not void a record, as it does not void a green check today. Gone since the first version, because no check read them: `origin`, `draw`, `owed.green`, `owed.mode`, `start`, `seconds`, `machine` and four version fields.

- **What the service needs from any host:** Linux x86-64 with the pinned Python and Node, `strace` (closures) and Chromium (browser); outbound HTTPS to GitHub and the package indexes; a fresh work tree per record; tests that run
  apart from the service itself; long runs (at GitHub one closures recording took 61 minutes by median and 113 at most; the whole set was not timed on a box); a restart that resumes the queue.


**Later, a cloud seat's record (not in this version):** (1) `schema` 2 adds `origin` and `draw`; a reader of schema 1 refuses it as an unknown schema. (2) The seat pushes an unsigned draft in the same rows and logs. (3) The service
fixes the draft's commit, then runs every script the draft would replace. (4) It compares return code, mark and counts row by row, and signs only if all are equal. (5) `gate.py` does not change; only `record.py` learns the new schema.

## Appendix B. Replays

`spike/attack2.py` (output `spike/attack2.out`, DIFF 0) runs today's `gate.gate()` and the patched one over the same runs. Each row becomes a self-test case. "Record" is a full, green record.

| case | today | new, with a record |
|---|---|---|
| 0a every name green / 0b one red | pass / refuse | pass / refuse |
| 1 a shard never listed | refuse | refuse: a shard ABSENT |
| 2 older run red in 2/3, newer 4/4 green | pass | pass |
| 3 older green, newer attempt timed out | refuse | refuse |
| 4 older green, newer run still running that job | refuse | refuse: still being judged |
| 5 green approval check, approval dismissed, that review run cancelled waiting; its own gate | refuse | refuse; pass only once a record run read the reviews afterwards (5b); refuse if it read them before (5c) |
| 6 every green judged another base | refuse | refuse |
| 7 older green, newer red with cancelled siblings | refuse | refuse |
| 8, 9 a required job skipped, alone or over an older green | refuse | refuse |
| 10 only a record run, its `tests` jobs listed as success, no record / with one | not possible | refuse / refuse |
| 11 A cancelled while its prelude waits: the record run's gate / A's own gate | refuse | pass / pass |
| 12 A cancelled after its prelude, matrix never expanded: both gates | refuse | pass / pass |
| 13 as 12: no record; one lacking a name; one red in a name | refuse | refuse, three times |
| 14 A was not cancelled | refuse | refuse |
| 15 a unit outside `tests` red in the record run; 15b a record that names such a unit | refuse | refuse; refuse |
| 16 cancelled in checkout, a later step failed by the cancel | refuse | pass |
| 17, 18, 19 cancelled in the suite; failed before the cancel; a runner but no steps listed | refuse | refuse: run it again |
| 20, 21 red, then cancelled unstarted, in the same run or a newer one | refuse | refuse: failure |
| 22 red, re-run green, a newer run cancelled unstarted | refuse | pass |

For 11 to 22 "today" is the patched gate without a record. Its self-tests and all 76 real runs answer as today's code does, but today's code has no kind `record`, so it cannot be run on them.

**Control.** `spike/mutants.py` removes each of 12 parts of the rule in turn; every removal turns at least one case wrong (`spike/mutants.out`, survivors 0).

**Real heads** (`spike/runs.json.gz`: 26 heads, 76 runs, 4026 jobs, with title, event, creation time, attempts, runner and steps):

- Without a record, each run's gate answers as today, with the same reasons: 0 of 76 differ. With a record no green turns red: 0 of 76.
- The five heads that must be refused, as published, with a full record assumed: all refused.
- The same five with a green record run added:

| pull request | answer | reason |
|---|---|---|
| #5013 | pass | nothing was red and nothing required was cancelled while testing. `tests / mutation` is case 16 |
| #5022, #5024, #4994 | refuse | a `fast` shard ended red |
| #5026 | refuse | `fast`, `mutation` and `closures` were cancelled while testing: run them again |

#5013's real record is refused all the same: it holds a head and the word PASS, and V1 needs every field.

**Not replayed.** The reviewer rule: no writer of the ten pull requests of the first version is recorded on origin, so its fixture still needs ten rows from the dispatcher's ledger. The checks V1 to V8, `owed.py` and `give-way` are text only.
The real chain on GitHub is shown by step 1 of section 6, not by these replays.

## Appendix C. The review's nine points

| point | what changed, and where |
|---|---|
| 1 rule reads green where today refuses | Replaced: `gate.gate()`'s choice stays, the record is asked only where no source is left (section 2). The six sequences are cases 1, 2, 3, 4, 6 and 9; all now answer as today |
| 2 a record run with nothing tested | A record run never lists a `tests` job, and `workset("record")` never names the unit (section 3, step 2). Cases 10 and 10b |
| 3 checks that read live state | `arch-score` is no longer replaceable, like every unit outside `tests`; the three body units always run again; an older green is no source for an event that came after it. Cases 5, 5b, 5c. Limit: 14 jobs, not 13, because `wave-script` and `env-matrix` run too |
| 4 the cancel's own echo | A failed step counts only before the first cancelled one. Case 16, and #5013's real run |
| 5 no runner can be read | It is read: 95 of 132 cancelled required jobs had no runner. Cancelled while testing is run again. Cases 17 to 19, and #5026's real run |
| 6 the rows name the pusher | `body_push.sh` writes the writer; the opening tools write only `relayed` rows; a row is never replaced; two sessions in one push are settled (section 5). Not replayed: no writer data on origin |
| 7 the first day | The frozen list `tools/ci/writers_before.json` (section 5). Rows start before the list is made, so it has no gap |
| 8 three facts missing | All three are in sections 2 and 3: the job's `if:` and the same-head rule; the four values from the event (cases 11, 12, 12c); the base's programs. The base's programs are looked for at the merge base (Appendix F), equal to the restored base in 14 of 14 runs; the title's merge commit was newer in 4 |
| 9 what goes is incomplete | Appendix D, from a search of the whole tree, with six files the review did not name |

The review's notes: V4 has the lower bound; the hosted wait is measured in the shadow; titles, steps and runners are captured; the end-mark count is derived in the pull request.

## Appendix D. What goes

With one-door, in its last pull request:

- `tools/audit/seat/agy_cloud_admin_merge.py`, its page under `tools/audit/seat/instruments/`, its line in `tools/audit/seat/INSTRUMENTS.md` (167), its step in `.github/workflows/governance.yml` (1551), its entries in `tests/closures.json`
  and `tools/ci/selftest_closures.json`, and the mention in `tools/policy/budget_raise_gate.py` (630);
- `tools/audit/seat/head_ready.py`: `parse_ci_receipt`, `ReceiptResult` and the `ciproxy_*` facts, with their tests;
- `tools/audit/seat/merge_train.py`: `_ciproxy_key_path`, `_verify_ciproxy_sig`, `_eval_ciproxy_commit`, `_probe_ciproxy`, the waivers in `_build_readiness_facts`, `--ciproxy-lane` in `readiness`, `admit`, `admit_add` and the parser, their tests, and its page (234 to 238);
- `tools/audit/seat/review_carry.py`: `_ciproxy_extra` and the `ciproxy` modes of `classify`, with their tests;
- `tools/audit/seat/agy_cloud_dispatch.py`: the text telling seats to write `CI-RECEIPT.md` (85 to 108), and the ref in `expected_return_refs` (173) and its test;
- `tools/audit/seat/ledger.py`: `review_level`'s branch (819 to 836) and its tests (from 1405); `tools/audit/seat/bus.sh`: lines 246 and 270 and the test at 2837; `tools/audit/seat/owner_only.py`: line 89;
- `dev/governance/roles/standing-merge.md`: the admin-merge sentence (policy: the owner approves).

With test-box: `SUMMARY_LINE` and `ended_before_summary` in `tests/run.sh` (353 to 355, call at 932), together with the three that lift them: `tests/entities.py` (21171 to 21194), `tools/policy/agreement.mjs` (616, 617) and
`tools/audit/seat/merge_train.py` (9485 to 9488).

Kept as evidence: the old `ciproxy/*` and `probe/ci-*` refs and the dated harnesses under `dev/audit/`. The last pull request proves by one search over tracked files outside `dev/audit/`, `dev/programme/` and `RELEASE_NOTES.md` that no program names them.

## Appendix E. Evidence plan

| file | failing test first | null control | mutation target |
|---|---|---|---|
| `tools/ci/gate.py --self-test` | the cases of Appendix B with a record | the 76 captured runs without one: same answer, same reasons | the 12 parts in `spike/mutants.py` |
| `tools/ci/record.py --self-test` | one case per field removed, one per check V1 to V8 | the whole record passes | each check |
| `tools/ci/owed.py --self-test` | a production diff owes the three scripts; a failed read owes everything | a docs-only diff owes none of them | the fallback |
| `tools/ci/sessions.py --self-test` | the relay is not the writer; a missing row; a parent that wrote; two sessions in one push; a line added to the frozen list | the relaying dispatcher's own reviewer passes; a listed commit is reported | the parent walk, the missing row |
| `tools/pr/cancel_superseded.py` self-test | each give-way condition false: nothing cancelled | all true: one run cancelled; the old arm unchanged | each condition |
| `tools/ci/sweep_selftest.py` | a cancelled gate is re-run after a green record run | an unfinished run is left alone | none: no code changes there |
| `tests/run.sh` | killed before its mark with return code 0 reads `crashed` | a failing script with a mark reads `failed` | the last-line rule |

No golden and no claim file moves. Hot files, in serial order: `tools/ci/gate.py`, `tools/ci/prelude.py`, `.github/workflows/ci.yml`, `tools/pr/cancel_superseded.py`; `tests/run.sh`, `tests/harness.py`, `.github/workflows/tests.yml`; `tools/pr/app_push.sh`,
`tools/audit/seat/body_push.sh`, `tools/audit/seat/bus.sh`; `tools/audit/seat/merge_train.py`. The restore steps in `ci.yml` must also take `tests/closure.py` and its recorded closures from the base.

## Appendix F. Three rules in full

**Began testing** is read from the job's steps up to the first cancelled one. Only `Set up job`, `actions/checkout` and `actions/setup-*` count as setup; any other name counts as testing. A step that fails after the
first cancelled step is an effect of the cancel. Of 132 cancelled required `tests` jobs at the 26 heads, 95 had no runner, 14 stopped in setup and 23 were testing.

**Give way.** The new step cancels an unfinished run only if all four hold:

- same head, pull request and base, and created before the record run;
- the record is valid and no required name here has ended red;
- none of the run's `tests` jobs is in progress;
- the merge base of head and main holds `tools/ci/record.py`. A re-run gate uses the programs of its event's base (`ci.yml:375`), and an older one would stay red. The run title's merge commit is no substitute:
  in 4 of 14 runs it was newer than the base restored; the merge base was that base in all 14.

A job cancelled while testing is re-run with `actions/jobs/<id>/rerun`.

**One push with commits of two sessions:** one row per commit. A commit made in this checkout (`git reflog`) names this session. Any other own commit must already have a row, or the push stops and asks for the earlier session's name.

## Appendix G. Alternatives refused

- **The record judges per name, instead of today's choice** (first version). Six of the review's sequences then differ from today, five of them green where today refuses.
- **The record run stands down replaceable jobs.** They report success, and today's path reads that as tested. It would save about 20 runner minutes (`env-matrix`, `wave-script`).
- **The service posts its own `gate` check.** Two producers of one required name; `tests/entities.py` pins `ci.yml` to hold no `checks: write`.
- **`gate` waits for the record.** It would hold a runner, which `gate.py` removed (R10-GATE-DEFER).
