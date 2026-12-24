CI-reading and shell instruments of `R12-GOV-ci-hazards` (approved shape: ADR-R12-016): each documented refusal gets a self-test row that drives it, plus a null row. Every finding was re-verified live at `733cc7fc7f` before it was fixed.

| issue | finding | what changed |
|---|---|---|
| #4579 | D14-k2-E1 | `record_row.py --automerge-check` reads a failed `gate` through `merge_train.gate_busy` and `gate_rerunning` over the head's `ci.yml` runs. A deferred red is `pending:` (exit 3) under `--hold` and `--require-green`; `nightly.yml`'s hold leaves the open record pull request alone on 0 or 3 and rebuilds on a refusal. |
| #4553 | D14-k1-9 | `app_push.sh --recarry` grades the merged tree before anything is minted: `tests/structure.py`, and `prepr.sh --self-test` when `prepr.sh --selftest-owed` (a new read-only mode over the existing `selftest_owed`) says the diff owes it. A red grade refuses; an undecidable one runs the full prepr. `merge_train.py` then names the red tree and its command instead of asking for a re-run. |
| #4582 | D14-k2-E5 | `ci_probe.py cancel` reads the run first and refuses a head branch outside `ci-probe/`, another repository's run, and a run that does not read back. |
| #4580 | D14-k2-E2 | `shell_hazard.py` gains `home-shim` (a planted `HOME=` with no `PATH=` before a command that is not resolved to a python-free one) and `sed-inplace` (`sed -i` without an attached suffix). |
| #4581 | D14-k2-E3 | `shell_hazard.py --check --all` judges every tracked `tools/**/*.sh` line for the host-dependent rules, in prepr step 3f8 and in the `bare-array-expansion` step of `governance.yml`; the sites it named are repaired, or marked with the reason they are sound. |
| #4551 | D14-k1-7 | `text_ledger.py`: a self-test arm that checks the reported line over 33 spellings of a string meeting a newline. The scanner's own count is main's (#4870); this pull request changes no line of it. |
| #4575 | D14-k2-D3 | `agreement.mjs` discovery reads Python patterns by AST (constants, names, every `re` function, aliases, concatenation) and JS `RegExp` strings; 16 newly visible shared grammars are registered, each with its readers. |
| #4758 | roll-up | both members (#4580, #4581) are closed here. |

Closes #4551
Closes #4553
Closes #4575
Closes #4579
Closes #4580
Closes #4581
Closes #4582
Closes #4758

No file under `custom_components/` or `www/` is touched, so every supported setup (no DHW, one zone, several zones, combi tank, separate tanks, hybrid) behaves as on main; there is no cell that differs. No version, release-notes, claim or budget file is touched.

Alternatives not taken: folding the merged-tree grade into `recarry_verdict` (a red merge would then fall back to prepr rather than refuse); copying the deferral rule into `record_row.py` (a second reader of one concept); widening the discovery regex (it cannot follow a name). `early-pipe` stays on added lines: it names 127 sites whole-tree and depends on input size, not on the host.

Known limits: `home-shim` does not follow a bare `HOME=x` statement, or later statements after `export HOME=`. An owed recarry pays the whole `prepr.sh --self-test`.

`governance.yml` and `tests/entities.py` are also edited by pull request 4841; the hunks do not overlap and nothing of it is repeated here.

## Head

`0bab94530b2166e47b26fddbd50b9c57f5d8b262`: `6dd7579000d7acb58a0baf7a5bf847a242408d69` plus one commit in `tools/audit/text_ledger.py`. That merge kept both main's repair of the line count in `scan_c_like` (#4870) and this branch's own, so those newlines counted twice. The commit removes this branch's counting lines and keeps main's, with both sides' self-test arms. Against main the file now differs by the added arm only. `origin/main` was still `d46b45d398` at the push, so there was nothing further to merge.

Re-run at this head: the figures marked "at the repair head" below. The mutants of the other files and the other harness readings are carried from the heads named here, not re-taken.

`PRE-PR: 0bab94530b2166e47b26fddbd50b9c57f5d8b262 000000000000000000 rc=0 elapsed=141s` (scoped: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log lists the code-keyed steps as skipped)

The heads before it:

`6dd7579000d7acb58a0baf7a5bf847a242408d69` merges the authored code head `a9eca8bb69fcea22e4d3f1f6fced4df83a1069cc` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`a9eca8bb69fcea22e4d3f1f6fced4df83a1069cc`: the reviewed merge head `bc300ffae0c8e399e64c20774898a86a2f6d74d0` with `origin/main` at `0bd38e01a5251f362eaae2743c6cb3df727f6787` merged in. This merge had no conflict. The one conflict with main, in `tools/policy/agreement.mjs`, was resolved in `bc300ffa` by keeping both sides' `SHARED_GRAMMARS` entries: the #4575 entries and main's stamp-subject entry.

Of this pull request's files, only `tests/entities.py` and `tools/ci/selftest_closures.json` differ from `bc300ffa`, both by main's own changes. The zero-context changed lines against main are the same as those of `bc300ffa` against its main parent.

Re-run at `a9eca8bb69`: the figures marked with it, and the two entry mutants. Every other proof and harness reading was taken at `c2534f72f0f66c4debba682949499114ab298f82` on `origin/main` `733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0` and is carried, not re-taken.

`PRE-PR: a9eca8bb69fcea22e4d3f1f6fced4df83a1069cc 000000000000000000 rc=0 elapsed=135s` (scoped: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log lists the code-keyed steps as skipped, so no receipt is written)

## Mutation proof

Each mutant is one edit of the named predicate in a scratch clone, judged by that file's own `--self-test`; an unedited copy (the null mutant) survives in each run.

- `record_row.py`: gate guard off, `gate_busy` dropped, `gate_rerunning` dropped, always busy, line not `pending:`, refusal dropped beside a pending line: 6 of 6 KILLED. `mutant_run.py --list` lines 865 to 876: 8 of 8 KILLED.
- `ci_probe.py`: namespace check dropped, home-repository check dropped, unread run accepted, run read before the budget check: 4 of 4 KILLED. `--list` lines 147 to 245: 16 of 16 KILLED (two after arms were added for the memo and the push's budget check).
- `text_ledger.py`, at the repair head, each edit made by hand in a copy and judged by `--self-test`: escaped newline uncounted (2 arms red), string-ending newline uncounted (2 red), newline inside a multi-line string uncounted (1 red), the end-of-text bound dropped (IndexError), the double count restored (2 red): 5 of 5 KILLED; the unedited copy survives.
- `app_push.sh`: owed inverted, the refusal dropped, undecidable read as not owed, the mode guard dropped, an unreadable diff ignored: 5 of 5 KILLED.
- `merge_train.py`: the red-tree predicate inverted: KILLED (2 arms).
- `agreement.mjs`: `split` unread, `subn` unread, names unread, `+` unread, alias unread, `pattern=` unread, an unparsed file skipped, `RegExp` strings unread, comments read, key canonicalisation off, a rebound name read: 11 of 11 KILLED (the last after its null arm was added).
- `agreement.mjs` table, at `a9eca8bb69`: main's stamp-subject entry deleted, and the #4575 `SUMMARY_LINE=.*` entry deleted, one at a time: 2 of 2 KILLED (`agreement_py.py --run` reports `unregistered=1` for each; unedited it reports 0).
- `shell_hazard.py`: 121 of 121 KILLED, after arms were added for 62 first-pass survivors.

The new arms over the old code: `ci_probe` 6 red, `text_ledger` 1 red, `record_row` hold and require-green arms red (exit 1 where 3 is wanted), `app_push` 11 red, `agreement` 16 of 252 probes red, `shell_hazard` red on every new rule.

## Null control

The finders' harnesses at `733cc7fc7f`, then at the head:

- `record_row_defer.py`: `blind_refusals=2` at both ends. It rebuilds the exit code from `failed_required` and `not_green` and never calls `automerge_check`, which is where the fix sits, so it cannot move. The same three fixtures through `automerge_check` give exit 1, 1, 1 before and 3, 3, 1 after; the third is the settled red, which still refuses. The `deferred gate` arms of the self-test hold this.
- `N-postreview-merge-red/detect.py`: `seams=7 instances=1`, then `seams=7 instances=0`. Its verdict comes from reading the source for a grade; the driven evidence is the recarry arms of `app_push.sh --self-test`.
- `probe_cancel_scope.py`: `live_head_cancels=2 of 2`, then `0 of 2`. Its `probe_cancels` null reads 1, then 0, because its faked run carries no `head_repository` and an unattributed run is refused; the self-test's null cancels a `ci-probe/` run that carries one.
- `shell_hazard_reach.sh`: `instances_refused=2 of 3`, then `3 of 3`; `null_refused=0 of 2` at both; `baseline_live_wc_compare=5`, then `0`.
- `host_wc_line.sh`: `pad_false=2 of 2`, then `0 of 2`; `gnu_false=0 of 2` at both. Its two `bus.sh` line numbers were moved to the lines the compares sit on now.
- `N-instrument-locator/detect.py`: `seams=3 instances=2`, then `seams=4 instances=0`, and the same `seams=4 instances=0` at the repair head. It looks for uncounted newlines, so it cannot see a double count: at `6dd7579000` it reads `seams=5 instances=0`.
- the reviewer's `drive_scan.py` (`ev/drive_scan.py` on `origin/probe/rev-4887-d9b98848`), over the 6612 comment units of the tracked `.js`, `.mjs` and `.sh` files of `6dd7579000`: `mislocated 2937` with that head's scanner, `mislocated 0` with the repair head's. Its plain-string null reads line 2 of 2 with both.
- `i4_grammar_forms.py`: `escaped_baseline=5`, then 0 with its import of the removed `PY_RE` adapted. `i4_plant.sh` at main: literal copy 1, constant copy 0, `re.split` copy 0; at the head, from a tree holding one copy of the grammar, 1, 1, 1 and unplanted 0. Unadapted it reads 0 throughout at the head, since the grammar it plants is now registered.

## Figures

- harness sources: `git show origin/r12pre/find/D14-k2:findings.jsonl` (`harness_source` of each id) and `origin/r12pre/find/D14-k1:harnesses/`; sha1 `0c044c79` (record_row_defer.py), `127cb933` (N-postreview-merge-red), `95a82112` (probe_cancel_scope.py), `3086e201` (shell_hazard_reach.sh), `dcdcac72` (host_wc_line.sh), `1c924104` (N-instrument-locator), `6b8f28f0` (i4_grammar_forms.py), `976fa2cf` (i4_plant.sh)
- `ci_probe.py --self-test`: 64 checks, 0 failed
- `text_ledger.py --self-test` at the repair head: 23 checks, 0 failed (at `6dd7579000`: 23 checks, 2 failed); the newline arm covers 33 generated spellings
- `record_row.py --self-test`: all checks passed
- `app_push.sh --self-test`: 238 checks, 0 failed
- `merge_train.py --self-test`: 962 checks, 0 failed; 1 failed over the old text
- `agreement.mjs --self-test`: 253 of 253 probes held; `agreement_py.py --run` at `a9eca8bb69`: 914 files, 3183 grammars, 54 shared, 0 unregistered, 0 dead. The AST read takes 9.0 s on four cores (17.7 s under load), where the regular expression took 0.3 s
- `agreement_py.py --run`: `AGREEMENT ok`; `policy_lint.mjs`: 0 errors; `throwaway_git.py --check`: 0 refused
- `shell_hazard.py --self-test`: ok; generated corpora of 583 `HOME=`, 102 `sed` and 288 `wc` spellings
- class sweep N-host-platform-unrun: `shell_hazard.py --check --all` names 0 lines
- class sweep N-instrument-locator: its `detect.py` reads 0; class sweep N-postreview-merge-red: its `detect.py` reads 0
- class sweep N-livehead-operator-cancel: `cancel` in `ci_probe.py` was the one canceller without the rule the finding names; it now holds it
- none of the six classes has an entry in `class_ratchet.json`, so each closes on its member fixes and the sweeps above
- `bus.sh`, `pr_args.sh`, `app_approve.sh`, `body_push.sh`, `heartbeat.sh`, `seat_venv.sh` `--self-test`: 271, 307, 367, 76, 8 and 32 checks, 0 failed
- `selftest_scope.py static` at `a9eca8bb69`: 135 gated steps, 0 problems
- `tests/structure.py` at `a9eca8bb69`: passed, and passed on `origin/main` `0bd38e01a5` alone
- `inline_walk_line` (`prepr.sh` step 3f9): rc 0 at `a9eca8bb69` and rc 0 on `origin/main` `0bd38e01a5` alone
- `selftest_closures.json`: a three-way merge of its 948 keys against both parents gives 0 mismatches
- at `a9eca8bb69`, with the counts listed here: the `--self-test` of `ci_probe.py`, `text_ledger.py`, `record_row.py`, `app_push.sh`, `merge_train.py`, `agreement.mjs`, `shell_hazard.py`, `bus.sh`, `pr_args.sh`, `app_approve.sh`, `body_push.sh`, `heartbeat.sh` and `seat_venv.sh`; `policy_lint.mjs`; `shell_hazard.py --check --all`
- at the repair head: the `--self-test` of `agreement.mjs` (253 of 253), `bus.sh` (271 checks), `app_push.sh` (238), `app_approve.sh` (367), `body_push.sh` (76), `merge_train.py` (962), `ci_probe.py` (64), `heartbeat.sh` (8) and `seat_venv.sh` (32), each 0 failed; `record_row.py`, `shell_hazard.py` and `pr_args.sh` exit 0; `shell_hazard.py --check --all` names 0 lines; `policy_lint.mjs`, `tests/structure.py` and `tests/harness_headers.py` exit 0
- `tests/class_ratchet.py` at the repair head: `classes=23 controls_run=20 void=2 failed=0`, with `N-instrument-locator: mislocated=0 at its recorded 0`, its null control 0 and its planted instance 1
- `tests/entities.py` at the repair head: all 3292 checks passed
- `prepr.sh --self-test` at `a9eca8bb69`: rc 0
- `tests/entities.py` at `a9eca8bb69`: all 3292 checks passed
- `tests/harness_headers.py` at `a9eca8bb69`: all 112 checks passed
- scope: `tests/closure.py select` prints `MODE: FULL` because `nightly.yml` is a gate file; the full suite is left to CI

## Red checks

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- `gate`: red at the previous head `94646949ab`, and no check of this diff failed in it. In run 51377481173 (`CI edit`), jobs 158780460955, 158974603849 and 159070623131 hold one refusal, `FAIL prelude: cancelled`: that run's `prelude` was cancelled, so it tested nothing, and each re-run of `gate` alone repeats the refusal. Job 158780450884, the second attempt of run 51377480540 (`CI code`), holds the same refusal. Job 158846817506, the second attempt of run 51379902865 (`CI edit`), only waited for run 51377480540 (`are still being judged; their gate decides`). The third attempts of runs 51377480540 and 51379902865 ran at that same head and end with `gate` green. No commit repairs this, because nothing in the diff was wrong; the new head gets runs of its own. No cheaper detector exists: the red reports a cancelled run, not a defect a local check could find.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
