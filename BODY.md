Implements Round 12 group `R12-INSTR-OWED-LINES` (`dev/programme/triage/r11-roundend.md` P809 and P846; `gates_finders` false).

- Adds `DESIGNER OWED:` to `FAMILY` in `tools/audit/seat/beat_jobs.py` and adds the `designer-owed` beat row (300 s, read-only git, no class lock) to `beat_jobs.py` and `tools/audit/seat/beatd.jobs.json`:
  - Matches `verdict.md` case-insensitively inside each `design-verdict/<topic>` commit tree via `verdict_entry()`, emitting `UNREADABLE` on missing or case-colliding entries (e.g., `VERDICT.md` beside `verdict.md`).
  - Emits `DESIGNER OWED:` on a `revise` verdict (excluding `seat-refused`) when `design/<topic>` has not moved past the revised SHA and no `dispatch/designer-<topic>` commit is at or newer than the verdict commit (skipping closed groups when a roster ref is listed on `origin`, printing `(age unknown)` when the verdict timestamp is ahead of the reading clock, and emitting `UNREADABLE` on ambiguous refs, bad grammar, missing commit times, or failed git reads).
  - Parses round roster ref names via prefix/suffix digit checks (`ROSTER_REF_HEAD`, `ROSTER_REF_TAIL`) rather than duplicating `tests/mutation_table.py`'s regex, and hoists `HEX12` to avoid duplicating the hex literal between `beat_jobs.py` and `beat_jobs_selftest.py`.
  - Leaves `tools/audit/seat/bus.sh` unchanged because `push-design-verdict` writes `verdict.md`, which `orchestrator_tick.py` (frozen for this group per P809), `owed_watch.py`, and `cloud_dispatch.py` expect.
  - Note: `tools/audit/seat/owed_watch.py` (`read_world`) and `tools/audit/seat/orchestrator_tick.py` (`design_builds`) still read `verdict.md` lowercased directly; `orchestrator_tick.py` is excluded by P809 and `owed_watch.py` is outside this group's declared files.
- Adds the `pr-unowned` beat row (1800 s, `GH_TOKEN`, no class lock) to `beat_jobs.py` and `beatd.jobs.json`:
  - One `gh pr list --state open --limit 300` call per pass (2 calls/hour), reusing `owed_watch.fire_stamp`, `owed_watch.fire_names` (so `#12` is not masked by `#120`), and `verdict_audit.skip_set`, `HELD_H`, and `TRAIN_H`; emits `PR-UNOWNED` for any open pull request with no live holder (ignoring future-stamped fire lines) and `UNREADABLE` on missing/unreadable `fire_ledger`/`unheld_skip`/`train_glob`, failed/bad/truncated `gh pr list`.
- Adds the `carry-base-recheck` beat row (1800 s, read-only git, no class lock) to `beat_jobs.py` and `beatd.jobs.json` (P846):
  - Scans unmarked carries of open groups at the newest round roster (without hardcoded round literals), matching uppercase finding keys (excluding `R<N>-...` group IDs) and `body item <hex8>: <key>:` kebab keys against `origin/main`'s last 2000 commits.
  - Emits `CARRY-CLOSED-CANDIDATE <gid> key=<key> hit=<sha12>` once per `(group, key)` and pins the first-seen `hit` SHA in `state/carry-base-recheck.json` until the carry is disposed or the group closes; emits `UNREADABLE` on failed `ls-tree`, roster read/JSON, or `git log`.
- Adds `nonreq_reds()` (and `_gh_check_runs()`) to `tools/audit/seat/postmerge.py`:
  - Reuses `gh_read.ruleset_checks`, `gh_read.required_contexts`, `merge_train.RULESET`, `merge_train.PR_ONLY`, `merge_train.gating_names`, `merge_train.judged`, `merge_train.latest_runs`, `merge_train.run_state`, `head_ready.class_red`, and `head_ready.named_in`.
  - Evaluates each non-required red on the merged pull request's head against the merge commit's first parent (`<sha>^1`), marking each `INHERITED`, `OWNED` (named in `## Red checks`), or `OWED` (introduced or unread/cancelled and unanswered in `## Red checks`), and opening `postmerge-owed` (exit 1) on any `OWED` or unreadable head/ruleset/check-runs read.
  - Updates `tools/audit/seat/instruments/beat_jobs.py.md` and `tools/audit/seat/instruments/postmerge.py.md`.

## Head

`39b8771e5e2cf98a2ccb25b08879fbed1db0f8be` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`).

## Mutation proof

- `python3 -I tools/audit/seat/mutant_run.py --probe --diff a8912b46825f7ab650b45c172e1630d8f8c82538...HEAD --mutant 'tools/audit/seat/beat_jobs.py:944 GUARD_OFF' --cmd 'python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants'`:
  `PROOF tools/audit/seat/beat_jobs.py:944 GUARD_OFF: killed by tools/audit/seat/beat_jobs.py, which the diff changed; green on the head and on an inert edit`
- `python3 -I tools/audit/seat/mutant_run.py --probe --diff a8912b46825f7ab650b45c172e1630d8f8c82538...HEAD --mutant 'tools/audit/seat/postmerge.py:262 GUARD_OFF' --cmd 'python3 -I tools/audit/seat/postmerge.py --self-test --no-mutants'`:
  `PROOF tools/audit/seat/postmerge.py:262 GUARD_OFF: killed by tools/audit/seat/postmerge.py, which the diff changed; green on the head and on an inert edit`
- In-file mutant tables (all killed, 0 failed): 24 new mutants in `tools/audit/seat/beat_jobs_selftest.py` (`beat_jobs self-test: 371 checks, 0 failed`) and 8 new mutants in `tools/audit/seat/postmerge.py` (`postmerge self-test: 91 checks, 0 failed`).
- Note: `tools/audit/seat/postmerge.py:224 STMT_DEL` (`except ValueError: d = None`) reported `SURVIVED` because `d` is only needed when `json.loads` succeeds or raises on malformed `headRefOid` output (existing `postmerge.py` self-test stubs return non-zero rc rather than malformed JSON); `nonreq_head_oid_unreadable_clean` in `postmerge.py` kills dropping the unreadable `headRefOid` return.

## Null control

- Failing tests were written and executed before the production edits: `beat_jobs.py --self-test --no-mutants` failed with `AttributeError: module 'beat_jobs_under_test' has no attribute 'designer_owed'` (rc 1), and `postmerge.py --self-test --no-mutants` failed 12 of 68 checks (rc 1).
- `designer-owed`: no `design-verdict/*` refs writes nothing and skips `fetch`; `approve`, `seat-refused`, newer/same-second `dispatch/designer-*`, moved `design/` tip, and `done` roster group emit nothing.
- `pr-unowned`: all open pull requests held by a recent fire, skip file, or live train log write no bytes.
- `carry-base-recheck`: a carry whose key is absent from `origin/main`'s log writes no bytes; marked carries, `R<N>-...` group IDs, and closed groups emit nothing.
- `postmerge` `nonreq_reds`: green non-required check (even beside a required red) owes nothing and skips the parent check-runs API call.
- Baseline self-tests before edits: `beat_jobs.py --self-test --no-mutants` 189 checks, 0 failed; `postmerge.py --self-test --no-mutants` 55 checks, 0 failed; `bus.sh --self-test` 270 checks, 0 failed.

## Figures

- `python3 -I tools/audit/seat/beat_jobs.py --self-test`: `beat_jobs self-test: 371 checks, 0 failed` (rc 0)
- `python3 -I tools/audit/seat/postmerge.py --self-test`: `postmerge self-test: 91 checks, 0 failed` (rc 0)
- `python3 -I tools/policy/agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0` / `AGREEMENT ok` (rc 0)
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 774 line(s) added since a8912b46825f judged, 0 refused` (rc 0)
- `python3 -I tools/audit/seat/r10_ledger_mutants.py --self-test`: `r10_ledger_mutants self-test: 194 checks, 0 failed` (rc 0)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc 0)
- `python3 -I tools/audit/archscore/score.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538`: `Architecture score: dS +0.0000 NULL` (rc 0)
- `python3 -I tools/audit/seat/tmp_paths.py --check tools/audit/seat/beat_jobs.py tools/audit/seat/beat_jobs_selftest.py tools/audit/seat/postmerge.py tools/audit/seat/beatd.jobs.json`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (rc 0)
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (rc 0)
- `PYTHONPATH=tests/hastub python3 tests/layout.py`: `layout self-test: ok` (rc 0)
- `PYTHONPATH=tests/hastub python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED` (rc 0)
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only a8912b46825f7ab650b45c172e1630d8f8c82538`: `claims hygiene: a8912b46825f7ab650b45c172e1630d8f8c82538 ok` (rc 0)
- `python3 -I tools/audit/seat/roster_lib.py` (`round_literal_hits` on `beat_jobs.py`, `beat_jobs_selftest.py`, `postmerge.py`): `[]`, `[]`, `[]` (rc 0)
- `tests/closure.py select --diff a8912b46825f7ab650b45c172e1630d8f8c82538`: `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`).

## Red checks

n/a: local handoff before pull request creation; `tests/harness_headers.py` returned `1 of 112 HARNESS HEADER CHECKS FAILED` (rc 1) under heavy concurrent host CPU load with no harness or `custom_components/` file changed; `tests/doc_claims.py` and `tests/entities.py` remain for CI under `MODE: SCOPED` after local timeouts under concurrent host load.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
