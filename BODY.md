Make the audit playbook (`dev/audit/README.md`, sections `Running a round: the playbook` and `Round start`) stateless and reusable across future rounds for `R12-OWNER-ROUND-PLAYBOOK`, and enforce statelessness in `tools/policy/brief_lint.mjs`.

- Phase 9 points to `dev/programme/RULINGS.md` for the active merge method and adds `tools/audit/seat/batch_build.py` (`check`, `WHOLE`, `JOIN_CHECKS`) alongside `train.sh`, `merge_train.py`, and `merge_pr.sh` (pre-staged ahead of `R12-OWNER-MERGE-METHODS`).
- Phase 12b states statelessly that proposals and prototypes in `$HPO_STATE_DIR/r<N>/` are consolidated, triaged, planned, built, and reviewed in round `N` before closure (implementing `R12-OWNER-PROPOSAL-TRIAGE` and `R12-OWNER-PROPOSAL-BUILD` statelessly).
- Phase 13 and the closure criteria replace retired issue, version, soak, and catalog text with the present tracking issue (`RECORD_ISSUE` in `tools/policy/budget_raise_gate.py`), permanent archiving of round `N` documentation under `dev/archive/`, dynamic `tools/audit/seat/closeout.py --apply` (at most four branches on `origin`), `tools/audit/seat/loop_ledger.py --require-recorded`, `dev/audit/yardstick/`, and `tools/release/stamp.py --round-close <N>` (decision 0016).
- Spent round-specific carries are removed and standing invariants are converted to pointers (`dev/governance/dimensions/D12.md`, `dev/governance/roles/fixer.md`, `dev/programme/RULINGS.md`, `dev/governance/roles/orchestrator.md`, `tools/audit/seat/batch_build.py`).
- `Round start` resolves the newest roster dynamically via `tools/audit/seat/roster_lib.py` (`reader_ref`, `show_roster`) and re-measures the architecture score baseline with `tools/audit/archscore/calibrate.py` and `tools/audit/archscore/vector.py`, taking the target from `dev/governance/roles/architect-planner.md`.
- `tools/policy/brief_lint.mjs` adds `playbookSection` and `PLAYBOOK_STATELESS_RULES` to refuse any concrete round number, version, date, or issue/PR number inside the playbook sections.

## Head

75e91b6f67500465dd91a42e51df902e45547f5c

## Approval

Owner order (`R12-OWNER-ROUND-PLAYBOOK`, `tvofi`, 2026-12-25): merges after an approving review under mandate `7995383668` (`dev/programme/RULINGS.md`).

## Mutation proof

- `node tools/policy/brief_lint.mjs` acceptance (`assertPlaybookFixtures`) verifies `PLAYBOOK_STATELESS_RULES` refuses concrete round numbers, versions, dates, and issue numbers inside `## Running a round: the playbook` and `## Round start` while leaving sections from `## The harness contract` onward out of scope (`PLAYBOOK ok: the renamed fixture is refused for its 7 moved instruments, statelessness refuses round/version/date/issue, and null fixtures lint clean`).
- Deleting the stateless rules from `lintPlaybook` allows `dev/audit/README.md` at `origin/main` (`df1b732a1bc4`) to pass with 0 findings instead of failing on its 34 concrete round, version, date, and issue occurrences.

## Null control

- On `origin/main` (`df1b732a1bc4`) before editing `dev/audit/README.md`, `lintPlaybook` refused `dev/audit/README.md` with 34 errors (`COUNT: 34`) across `playbook round`, `playbook version`, `playbook date`, and `playbook issue`.
- On `75e91b6f67500465dd91a42e51df902e45547f5c`:
  - `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`)
  - `node tools/policy/policy_lint.mjs --budgets`: `dev/audit/README.md` 268 lines (cap 321), ~5293 tokens (cap 6059), corpus ~70659 tokens (cap 71488 +band 500 = 71988)
  - `node tools/policy/brief_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 43 file(s)`, `PLAYBOOK ok`)
  - `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`)
  - `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD`)
  - `git merge-tree --write-tree origin/main HEAD`: clean (`bba52b01f165ab3c46f25de90896cd88a29bff6a`)

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
