Pre-assembled Tools Batch 4 on `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`) combining three merge-verdicted governance, stateless documentation, and tooling/harness branches with zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` edits:

1. `origin/handoff/r12-owner-round-playbook` (`75e91b6f67500465dd91a42e51df902e45547f5c`, merge verdict `cae8cb27774c`): makes `dev/audit/README.md` (`Running a round: the playbook` and `Round start`) stateless and enforces statelessness via `PLAYBOOK_STATELESS_RULES` in `tools/policy/brief_lint.mjs`.
2. `origin/handoff/r12-owner-stateless-docs` (`a3524eab85c2df956307d90e275df9ecd1d0ac08`, merge verdict `41e9936ce784`): rewrites `dev/programme/HANDOVER.md` statelessly, moves spent round-10/11 chronology and resolved items to `dev/archive/handover-spent-2026-12.md`, closes `dev/audit/intake/4239/TRIAGE.md`, and removes absent `docs/HANDOVER.md` from `.claude/hooks/stop-selfcheck.sh`.
3. `origin/handoff/r12-class-close-gov-p1` (`da9e22602b7c3ec6e6cbeb985b506d733ada5b56`, merge verdict `049b3c2cdc44`): `R12-CLASS-CLOSE-GOV` Part 1 carries across tooling/harnesses (`tools/audit/seat/review_packet.py`, `tools/audit/seat/content_guard.py`, `tools/audit/regret_oracle.py`, `tools/audit/classes/p11_write_record.py`, `tests/harness_headers.py`, `tests/structure.py`, `dev/audit/harnesses/r10_slot_floor_twins.py`, `dev/audit/harnesses/r12_refusal_reach.py`, `dev/audit/harnesses/r10_heat_meter.py`, `tools/audit/archscore/ABOUT.md`) and 14 policy/decision/dimension files plus `dev/audit/README.md`. The `dev/audit/README.md` merge keeps `R12-OWNER-ROUND-PLAYBOOK` stateless playbook sections while applying `R12-CLASS-CLOSE-GOV` P1 phase 5 fix (dropping retired `standing-roster.md` from the phase 5 contract cell).

Excluded from this batch:
- `origin/handoff/r12-gov-selftest-refusals` (`76bdc70197dc919e1489dde94bd73622c3a6bcfd`, merge verdict `45d19e2f13e6`): already an ancestor of merged PR `#4954` (`20fc724ee4`, originally `47dc4d687bfac64a198c6a2bcf8f760b76634591`).
- `origin/handoff/r12-text-card-and-comments-tests` (`9082a648a824056fe85ec1137d9201488145f425`, merge verdict `f76904e45149`): real content conflict with `#4954` in `tests/closure.py`, `tests/derive_closures.sh`, `tools/audit/classes/n_leaf_imports_solver.py`, and `tools/audit/classes/n_stale_step_actuation.py`.

## Head

`a24ac9edbf0b414bde5b54cfc8a3ce1a3b096608`

2-parent merge of `6b95db81702970fa3460db4727fcbf72d59e75e7` (itself the clean 2-parent merge of PR `#4955` live head `e01f282811dec197be5ee1788e5ccb76dd4eeec1` and `origin/main` `0e3e1740ef6ed58f5418322dc091dc8d2911876d`) and `origin/main` `b4890a49eadbfa4738840c4523cfe221709d0b93` (incorporating `#4947` at `9b4f4fb45d4dd7417371791391c03f9001b3b253`, `#4954` at `20fc724ee4`, `#4957` at `a833923514`, `#4960` at `4d5b96bb01`, `#4959` and `v11.3.2`, with zero conflicts and clean auto-merges across `dev/audit/harnesses/r10_heat_meter.py`, `tests/entities.py`, `tools/audit/regret_oracle.py`, `tools/audit/seat/review_packet.py`, and `tools/policy/brief_lint.mjs`). Prior head `e01f282811dec197be5ee1788e5ccb76dd4eeec1` restored `<nonce first 8>` in `dev/governance/roles/fix-review.md:8` (`cloud_relay self-test: 601 checks, 0 failed`), and `f2fb30c029eff6522b779172b90d5564506a1364` registered `D7.M9` and aligned the `#2227` cited-program live floor in `tests/entities.py`.

## Approval

Pending `@tvofi` approving review before merge under mandate `7995383668` (`dev/programme/RULINGS.md`) for policy/CODEOWNERS paths (`dev/governance/**`, `dev/audit/README.md`, `.claude/hooks/stop-selfcheck.sh`, `tools/policy/brief_lint.mjs`). Zero `policy_budgets.json` or `*_budgets.json` caps are raised, and zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, or `tests/golden/card_claimed_drift.txt` files are modified.

## Mutation proof

Each constituent branch (`75e91b6f67500465dd91a42e51df902e45547f5c`, `a3524eab85c2df956307d90e275df9ecd1d0ac08`, `da9e22602b7c3ec6e6cbeb985b506d733ada5b56`) carried its own merge-verdicted failing-first and mutant checks on its source review. Verified at merge heads `6b95db81702970fa3460db4727fcbf72d59e75e7` and `a24ac9edbf0b414bde5b54cfc8a3ce1a3b096608` (`b4890a49ea` adds `v11.3.2` + `#4959` without touching any policy, governance, or structure-budget file):
- `python3 tests/structure.py`: exit 0 at `6b95db817029` (`STRUCTURE RATCHET PASSED`, 115 counting rules hold, 25/25 metrics at or under `tests/structure_budgets.json`)
- `python3 tests/closure.py no-copies`: exit 0 at `6b95db817029` (`closure: no test file defines a symbol production also defines`)
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at `a24ac9edbf0b`: 3398/3401 passed (3 environment-only failures: `state_docs.py --self-test` refused synthetic `NEXT-SESSION-PROMPT.md` on the build host's local account name; `covtrust` arm failed without venv `PATH` and re-ran cleanly as `trusted=true` with venv `PATH`; `release.yml` ZIP build arm requires the `zip` binary absent on the build host).
- `node tools/policy/rules_sync.mjs --check`: exit 0 at `6b95db817029` (`RULES-SYNC ok: every generated rule is the generated form of its source`)
- `node tools/policy/brief_lint.mjs`: exit 0 at `6b95db817029` (`TOTAL: 0 error(s) across 43 file(s)`, `FIXTURE ok`, `COUNTS ok`, `CARRY ok`, `PLAYBOOK ok`)
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 at `6b95db817029` (`always-loaded: ~3581 tokens, cap 3349 +band 500 = 3849`; `corpus: ~70496 tokens, cap 71488 +band 500 = 71988`)
- `node tools/policy/check-wave-script.mjs`: exit 0 at `6b95db817029` (`329 passed, 0 failed`)
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD`: exit 0 at `6b95db817029` (`seats=81`, `coverage tracked=23824 in_universe=2182 excluded=21642 unclassified=0`, `0 harness(es) implementing a brief's rule the brief does not cite`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: exit 0 at `6b95db817029` (`CI PREDICT: no closures, fast, governance or instrument red predicted against 0e3e1740ef6e (a data-file read is not seen)`) and re-run at `a24ac9edbf0b` via `body_push.sh`
- `python3 tools/audit/seat/tmp_paths.py --check`: exit 0 at `6b95db817029` (`0 refused, 0 stale allow entries at HEAD`)
- Protected files diff (`origin/main...HEAD`): empty across `VERSION`, `custom_components/`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and `*budgets.json`.

## Null control

`origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec` at batch assembly) lacked all three merged branches, failed `PLAYBOOK_STATELESS_RULES` with 34 errors on `dev/audit/README.md`, retained spent round-10/11 chronology in `dev/programme/HANDOVER.md`, and lacked the `R12-CLASS-CLOSE-GOV` P1 fixes. On `a24ac9edbf0b414bde5b54cfc8a3ce1a3b096608`, `git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty and zero `custom_components/` files changed. On `origin/main` (`0e3e1740ef`, run `52161607576`), `tests / coverage` succeeded in `57m07s` and `tests / coverage-ratchet` succeeded.

## Figures

none

## Red checks

- `tests / coverage` at `e01f282811` (run `52138794968`, job `161224376422`): cancelled at the 90-minute timeout (`16:42:11Z`-`18:12:30Z`) while running pre-`#4947` against `5058e9d1086f`. `tests/entities.py` (`wall=3402s`) and `tests/features.py` (`wall=3586s`) finished at `17:44:48Z`, then `tools/coverage/coverage_tree.sh` fired its base-reuse floor backstop (`reused measurement grades below the floor; re-measuring the reused scripts`, printing `config_flow.py 95.61%` and 27 modules below `95.0%` from the reused `5058e9d1086f` cache) and ran out of the 90-minute window after `tests/features_actuation.py` (`18:11:18Z`). Note `tests/golden.py` exited 1 under coverage instrumentation (`wall=611s`), matching passing PR `#4954` (`wall=399s`). Merging `origin/main` (`b4890a49ea`) brings in `#4947` (`9b4f4fb45d`), `#4954` (`20fc724ee4`), `#4957` (`a833923514`), and `#4959` (`v11.3.2`); `origin/main` (`0e3e1740ef`, run `52161607576`) passed `tests / coverage` in `57m07s` and `tests / coverage-ratchet`. Cheaper detector: `tools/coverage/coverage_tree.sh` when `custom_components/` changes; none exists before CI runs to detect an incomplete remote base-reuse cache.
- `tests / coverage-ratchet` at `e01f282811` (run `52138794968`, job `161260118163`): failed solely because the cancelled `tests / coverage` job uploaded its incomplete `coverage-json` artifact carrying the stale reused `5058e9d1086f` report (`config_flow.py 95.61% >= 100.0%` and 27 modules below `95.0%`; `pragmas 10 <= 10`, `package coverage 96.08% >= 96.0%`). Zero `custom_components/` files are modified by PR `#4955`; merging `origin/main` (`b4890a49ea`) rebases onto post-`#4947` main where `tests / coverage-ratchet` passed (`52161607576`). Cheaper detector: `python3 -I -S tests/coverage_ratchet.py --coverage <path>` against a completed `coverage.json`; none exists for a partial artifact produced by a timed-out `tests / coverage` run.
- `governance / wave-script` at `1e82db41`: red because `D7.M9` (added in `dev/governance/dimensions/D7.md`) was missing from `dev/audit/config/rotation.json` and `dev/audit/config/scopes.json` (`s3`). Fixed at `b083927a4cfa` / `f2fb30c029ef` (`node tools/policy/check-wave-script.mjs` `329 passed, 0 failed`, `tools/audit/check_scopes.py --repo . --ref HEAD` `81` seats PASS at `6b95db817029`). Cheaper detector: `node tools/policy/check-wave-script.mjs`.
- `tests / fast (3.14, 1/4)` at `1e82db41`: red on 2 of 3400 checks in `tests/entities.py` (`#2227` cited-program arm) after `COMMON.md` tightened its `#961` prose example from full path `dev/audit/rounds/round4/D12/units.py` to `D12/units.py`, dropping live `_SP_CITED` from 2 to 1 (`dora_keys.py`). Fixed at `f2fb30c029ef` (`len(_SP_CITED) >= 1` while keeping `units.py` and all planted controls/perturbations). Cheaper detector: targeted `#2227` span of `tests/entities.py`.
- `governance / instrument-self-tests` at `1e82db41`, `f2fb30c029ef`, and `e01f282811`: red at `1e82db41` due to `rotation.json`/`scopes.json` `D7.M9` mismatch (fixed at `b083927a4cfa`), red at `f2fb30c029ef` because `fix-review.md:8` shortened `<nonce first 8>` to `<nonce8>`, breaking `cloud_relay.sh --self-test` (`rc=3`, fixed at `e01f282811`, where `cloud_relay self-test: 601 checks, 0 failed` passed in run `52138794968`), and cancelled at `e01f282811` at the 45-minute PR timeout (`16:39:52Z`-`17:25:08Z`) during `ci_predict.py --self-test` (accumulated runner-time variance ~1m15s past PR `#4954` at `43m49s`, not a step failure; `ci_predict.py --base origin/main` passes at `6b95db817029` and `a24ac9edbf0b`). Cheaper detector: `bash tools/audit/seat/cloud_relay.sh --self-test` (~10 s standing cost when editing `dev/governance/roles/fix-review.md`).
- `pr-contract / pr-contract` at `1e82db41` and `e01f282811`: red at `1e82db41` because `## Red checks` lacked the ancestry reds above; red at `e01f282811` (run `52138794968`, job `161264252630`) solely because `## Red checks` did not yet name `tests / coverage-ratchet`. Answered here at `a24ac9edbf0b`. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body`.
- `gate` at `1e82db41` and `e01f282811`: aggregate gate failed solely due to `pr-contract / pr-contract` and the checks listed and answered above. No cheaper detector than the constituent checks above.
- `tests / nightly-status` at `1e82db41` and `e01f282811`: informational non-required status check grading `main` nightly health (scheduled run `52033890447` `slow` job failure at `aa618b5`; not caused by this PR and no `REPORTER_INPUTS` modified). No cheaper detector needed.
- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`: pre-existing open CodeQL alerts on `origin/main` (`_GIT_RESTORES = re.compile(...)`); `git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty and no new ReDoS pattern is introduced by this branch. No cheaper detector than CodeQL `Analyze (python)`.

## Forward-carry

- `R12-CLASS-CLOSE-GOV` (Part 2 tail): carries marked `deferred-P2` or `split` in `origin/handoff-body/r12-class-close-gov-p1` (including `ratchet.py == 0` sweep and class roll-up issue closures `#4730`-`#4759`, `#3746`-`#3787`) wait for member groups and open PRs to merge. Carry: dismissed: not dropped, its owner R12-CLASS-CLOSE-GOV is a round-12 group on origin/handoff/audit-r12-roster and carry_audit reads the round-11 roster until main holds round 12

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
