# R13-GATE: one record, one gate (design for R13-GATE-one-door, -test-box, -writer-reviewer)

Read at `origin/main` dfbf802919299ce411797f86236c64797bddbb83. No predecessor. Nothing here merges before v12.0.0 is tagged.
Appendix A is the record's exact format, Appendix B the replays. Programs marked (new) do not exist yet.

## 1. Owner and shape

`tools/ci/` owns the decision. Every other tool calls it and keeps no rule of its own. No file under `custom_components/` changes, so the
architecture score is the same at both ends and there is no D12 matrix row.

| program | it answers | callers |
|---|---|---|
| `tools/ci/owed.py` (new) | which required names, and which scripts under each, a head owes against a base | the box service, `gate.py` |
| `tools/ci/record.py` (new) | is this record valid for this head now (Appendix A), and does it carry | the service, `prelude.py`, `gate.py`, `sweep.py`, `merge_train.py` |
| `tools/ci/sessions.py` (new) | who wrote each own commit, who reviews this head, may they | the push tools, the dispatchers, `bus.sh`, `gate.py` |

`gate`, the box and the train read the base's copy of all three, so the box cannot compute one set of scripts and the gate another.

**The rule in `gate`, per required name.** The newest attempt at this head that ended by itself decides.
- success: green.
- failure: red. No record is asked, and a record beside it changes nothing.
- waiting, cancelled or timed out: a valid record must hold every script owed under that name. A cancelled job in which a step had already
  failed is red.
- no record, a missing field, an unread API page or a failed fetch: red.

With no record at the head, today's code path in `gate.gate()` runs unchanged. That is the null control. Records are read for pull requests only,
never for `push` or `merge_group`. The API gives `cancelled` with no cause, so "for lack of runners" cannot be tested; the rule covers every cancelled job.

**Never replaced:** codeql (three names), `hassfest / hassfest`, `validate / validate-hacs`, `governance / policy-docs`, `budget-raise-gate`,
`pr-contract`, and the recorded solver values. Those values are compared by `tests/env_drift.py` inside `tests / fast` today, so a record for `fast` would
replace them. They move to a required job of their own, `tests / recorded-values` (new).

## 2. A waiting run gives way

Today `gate` needs `pr-contract`, which needs every unit, and `gate.busy()` defers to any unfinished run at the head. A full GitHub therefore never
reaches a verdict. `pr-contract` had not run at any of the five heads whose records must be refused (Appendix B).

1. The service signs the record, then dispatches `ci.yml` at the head with the input `record=<commit>`. The run has a new kind, `record`.
2. Its prelude verifies the record. Its work is only the never-replaced names that are not green yet, and always `pr-contract`: at most twelve jobs with prelude, cancel step and
   gate, four when the rest is green. `governance` runs `policy-docs` alone. Its `stand_down` input idles only `env-matrix` today and needs `wave-script` too. A job stood
   down reports success, so `gate` counts a record run's jobs for the never-replaced names only.
3. The `cancel-superseded` job, which already holds the grant, cancels the waiting run at the same head only if all three hold: the record is valid, no
   required name has ended red, and no replaceable job is `in_progress`. Otherwise nothing is cancelled and the record run ends naming the reason. The service
   looks again every five minutes, so no runner is held while waiting.
4. The record run's `gate` judges. The cancelled run is finished, so `gate.busy()` no longer defers to it.
5. Cancelling a run cancels its `gate`, and that check stays on the head. When the record run is green, `sweep.py` re-runs the cancelled run's `gate` job, as it
   already does for any other gate that is not green. That gate finds the same record and turns green. One rule changes: with a valid record, the run's own
   cancelled `prelude` is no refusal, because `prelude.derive` reads the event and not the prelude.

Measured: in 12 past runs at six merged heads a cancelled `gate` later ended green in the same run. Not read: whether the gate alone or all failed jobs were re-run
there. The first shadow run measures that before anything depends on it.

```
service        ci.yml (kind record)            waiting run A        sweep.py
  sign record
  dispatch ----> prelude: record valid?
                 cancel step ------------------> cancelled (gate too)
                 policy-docs, codeql, ... pr-contract
                 gate: PASS ----------------------------------------> re-run A's gate
                                                 gate: PASS (same record)
```

**The small runner.** `prelude`, `cancel-superseded`, `gate` and the sweep take their `runs-on` from one repository variable, with `ubuntu-latest` when it is unset. They run only
the base's programs. A single machine under that label keeps the verdict moving while the hosted queue is full. The GitHub-only units still wait for
hosted runners; no design here removes that wait. question for the owner: gate runner host.

## 3. Test box

- **Owed.** `owed.py` maps each replaceable name to commands. For `tests / fast` it uses `closure.select` on the three-dot diff. A diff that reaches `custom_components/` always
  adds `tests/stress.py`, `tests/features_plan.py` and `tests/features_model.py`. Names green at this head are subtracted. If any read fails, everything is owed.
- **End mark.** A script's last line is `HPO-END {"script":…,"checks":n,"failed":m}`, printed by `Results.close` in `tests/harness.py` or by one shared call. Of the scripts named in
  `tests/run.sh`, 32 already end in `close` and 19 need the call. No mark as the last non-blank line means `crashed`, whatever the return code: a third result beside
  passed and failed, and no list of names can waive it. A third-party tool is owed only through the repository script that calls it.
- **Seats.** A cloud seat pushes an unsigned draft. The service fixes the draft's commit, then draws one owed script, runs it, compares return code, mark and counts, and signs only if they are
  equal. question for the owner: draws per record. question for the owner: record signing key.
- **Carry.** After the head moves the record stays valid only if `review_carry.py` says the own diff is unchanged and `closure.py affected`, over the files main changed since the
  record's base, names none of the record's scripts.

## 4. Writer is not reviewer

One ref, `ledger/sessions`, one file per row, so two pushes never edit the same file.
- `writers/<commit>.json`: commit, session, parent session, tool, time. Written by every tool that pushes to a pull-request branch: `app_push.sh`, `push.sh`, `merge_main_bot.py`, `batch_build.py`,
  `selftest_absorb.py` and the autofix jobs (session `bot:<job>`). An admitted outside author or dependabot is `gh:<login>`.
- `reviewers/<head>-<nonce>.json`: pull request, head, session, parent, nonce, time. Written by the dispatcher. A cloud seat's session is not known at dispatch, so that seat adds the row when it
  starts, and `bus.sh confirm` refuses a verdict whose nonce has no row.

Own commits are those not on main, less the merges that `git merge-tree` reproduces exactly. A merge with a hand-made resolution is writing. **Refuse** if a writer row is missing, or
if the reviewer, or any parent of the reviewer, wrote an own commit. Two seats started by one orchestrator that wrote nothing are independent. The dispatchers refuse first. `gate` checks writer rows on
every run, and the reviewer once a verdict stands at the head or carries to it; the review event already re-runs it. A main merge with an unchanged own diff keeps both rows.
question for the owner: ledger write access.

## 5. Order, and what is deleted

Each group has two pull requests. The first adds programs and self-tests, the second wires them, because CI runs the base's copy of a grader.

1. **test-box**: end mark, `owed.py`, `record.py`, the service, `tests / recorded-values`. `gate` prints `SHADOW` lines and decides nothing with them.
2. **writer-reviewer**: rows are written first, then dispatch refuses, then `gate` refuses. It precedes the door, so that no record is ever accepted at a head whose reviewer is unchecked.
3. **one-door**: the `record` kind, giving way, acceptance in `gate`. The old way goes in its last pull request, after the shadow agrees.

Shadow: beside the old way over the 20 merges in Appendix B; a difference is explained or fixed before the next step. Part 2 cannot look back, because no writer is recorded for those merges. It runs
over the dispatcher's own ledger if that names them, else over the next 20.

Deleted with one-door:
- `tools/audit/seat/agy_cloud_admin_merge.py`, its page `tools/audit/seat/instruments/agy_cloud_admin_merge.py.md` and its self-test step in `.github/workflows/governance.yml`;
- `parse_ci_receipt`, `ReceiptResult`, their constants and the `ciproxy_*` facts in `tools/audit/seat/head_ready.py`;
- `_verify_ciproxy_sig`, `_eval_ciproxy_commit`, `_probe_ciproxy`, the waivers in `_build_readiness_facts`, `--ciproxy-lane` and their tests in `tools/audit/seat/merge_train.py`;
- the `ciproxy` and `ciproxy-fail` modes of `tools/audit/seat/review_carry.py`; the admin-merge sentence in `dev/governance/roles/standing-merge.md` (policy: the owner approves).

Deleted with test-box: `SUMMARY_LINE` and `ended_before_summary` in `tests/run.sh`. Kept: old `ciproxy/*` and `probe/ci-*` refs and the dated harnesses, as evidence. No program reads those refs afterwards.

## 6. Alternatives refused

- **The service posts its own `gate` check.** Two producers of one required name, and `tests/entities.py` pins `ci.yml` to hold no `checks: write`.
- **`gate` waits for the record.** It holds a runner while waiting, which `gate.py` removed (R10-GATE-DEFER).
- **A wrapper prints the end mark.** It needs no edit in the 19 scripts, but it knows no counts and marks a guard's early exit as an end.
- **The record is read by the merge train only.** That is today's shape, with a second table that can disagree with `gate`.

## 7. Evidence plan

| file | failing test first | null control | mutation target |
|---|---|---|---|
| `tools/ci/gate.py --self-test` | the five record replays and one valid record | the 21 heads without a record: same verdict, same reasons | the red-before-record order; the never-replaced set |
| `tools/ci/record.py --self-test` | one case per field removed, one per check V1 to V9 | the whole record passes | each check |
| `tools/ci/owed.py --self-test` | a production diff owes the three scripts; a failed read owes everything | a docs-only diff owes none | the fallback |
| `tools/ci/sessions.py --self-test` | the seven reviewer replays, a missing row, a parent that wrote | the three passes; an automatic main merge | the parent walk; the missing row |
| `tools/ci/sweep_selftest.py` | a cancelled gate beside a green record run is re-run | an unfinished run with no record is left alone | the three give-way conditions |
| `tests/run.sh` | a script killed before its mark, with return code 0, reads `crashed` | a failing script with a mark reads `failed` | the last-line rule |

No golden and no claim file moves. Hot files, in serial order: `tests/run.sh`, `tests/harness.py`, `.github/workflows/tests.yml`; `tools/pr/app_push.sh`, `tools/audit/seat/bus.sh`; `tools/ci/gate.py`, `tools/ci/prelude.py`,
`.github/workflows/ci.yml`, `tools/ci/sweep.py`, `tools/audit/seat/merge_train.py`. The restore step in `ci.yml` must also take `tests/closure.py`, its recorded closures, `review_carry.py` and `tools/pr/app_approve.sh` from the base.

## Appendix A. The record

Ref `record/<pr>/<head, 40 hex>`: `RECORD.json`, `RECORD.sig`, `logs/`. JSON with sorted keys, no spaces, UTF-8, one final newline; the signature is over those bytes.

```
schema    1
pr        5026
head      40 hex
base      40 hex, the main commit tested against
tree      40 hex, git merge-tree --write-tree <base> <head>
origin    "box" | "seat"
machine   {id, cpu, cores, mem_mb, os}            id is an alias, never a host name
versions  {python, node, numpy, scipy, blas, git, requirements}      requirements: sha256 of the pin file
owed      {program, mode: "scoped"|"full", names: {<required name>: [<script>, ...]}, green: {<required name>: <run id>}}
                                                  program: blob id of tools/ci/owed.py at base
rows      [{script, command: [argv], rc, start: UTC, seconds, end: {mark: bool, checks, failed}, log: "logs/...", sha256}]
draw      null for "box"; for "seat" {draft: 40 hex, script, rc, checks, failed, log, sha256, equal: true}
```

Valid only if all hold: V1 every field present, none unknown; V2 the signature verifies; V3 pull request and head are this one, or the record carries (section 3); V4 `base` is an ancestor of main; V5 `tree` recomputes; V6 `owed` equals
what `owed.py` at `base` computes, and a name listed `green` is green now; V7 one row per owed script, no more and no fewer; V8 each log's hash matches, its last non-blank line is the mark, and the counts agree with it;
V9 a seat's draw is equal and its script is in `rows`. A valid record then stands in for a name only if every row under it has `rc` 0, a mark and `failed` 0. The record holds no verdict word: the reader computes it.

## Appendix B. Replays, one by one

Door rule, computed by `spike/replay.py` over the real check runs and the published records (`spike/replay.out`, 0 differences):

| pull request | answer | reason |
|---|---|---|
| #5013 | refuse | the record holds a head and the word PASS; 3 never-replaced names waiting |
| #5022 | refuse | `fast 3/4` and `arch-instrument` ended red; record incomplete |
| #5024 | refuse | `fast 1/4` ended red; record incomplete |
| #5026 | refuse | record incomplete; `pr-contract` waiting |
| #4994 | refuse | `fast 1/4` ended red; record incomplete |
| #4975 | pass | every required name is green at GitHub. Its record covers `instrument-self-tests`, which `gate` does not require. The 12 commands, re-run by the box in the new format, must also give a valid record |
| #5030 | pass | GitHub's checks only, no record |
| the 20 healthy merges | pass | #5030 #4952 #5015 #5010 #4989 #4984 #4981 #4972 #4976 #4977 #4971 #4965 #4968 #4973 #4974 #4959 #4969 #4947 #4954 #4957; healthy: the newest `gate` at the merged head is green |

Were the five records complete, all five would still be refused, by a red or by a waiting `pr-contract`.

Reviewer rule, tested alone. The reviewer is the one named in the verdict; **the writer is recorded nowhere on origin for any of the ten**:

| pull request | reviewer | answer |
|---|---|---|
| #4967, #4962, #4958, #5017, #5016 | 9759c17b | refuse: wrote it |
| #5019 | b0615071 | refuse: wrote it |
| #5021 | 468ce5c4 | refuse: wrote it |
| #5023, #5026 | 2fef287d | pass: another session wrote it |
| #5027 | 2526e0bd | pass: another session wrote it |

These answers are the brief's. On origin's data alone all ten are refused as `unknown writer`, so the fixture needs ten writer rows from the dispatcher's ledger, each with its source. Without them this replay proves only the missing-row case.
