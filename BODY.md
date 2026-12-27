Pre-assembled Tools Batch 4 on `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`) combining three merge-verdicted governance, stateless documentation, and tooling/harness branches with zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` edits:

1. `origin/handoff/r12-owner-round-playbook` (`75e91b6f67500465dd91a42e51df902e45547f5c`, merge verdict `cae8cb27774c`): makes `dev/audit/README.md` (`Running a round: the playbook` and `Round start`) stateless and enforces statelessness via `PLAYBOOK_STATELESS_RULES` in `tools/policy/brief_lint.mjs`.
2. `origin/handoff/r12-owner-stateless-docs` (`a3524eab85c2df956307d90e275df9ecd1d0ac08`, merge verdict `41e9936ce784`): rewrites `dev/programme/HANDOVER.md` statelessly, moves spent round-10/11 chronology and resolved items to `dev/archive/handover-spent-2026-12.md`, closes `dev/audit/intake/4239/TRIAGE.md`, and removes absent `docs/HANDOVER.md` from `.claude/hooks/stop-selfcheck.sh`.
3. `origin/handoff/r12-class-close-gov-p1` (`da9e22602b7c3ec6e6cbeb985b506d733ada5b56`, merge verdict `049b3c2cdc44`): `R12-CLASS-CLOSE-GOV` Part 1 carries across tooling/harnesses (`tools/audit/seat/review_packet.py`, `tools/audit/seat/content_guard.py`, `tools/audit/regret_oracle.py`, `tools/audit/classes/p11_write_record.py`, `tests/harness_headers.py`, `tests/structure.py`, `dev/audit/harnesses/r10_slot_floor_twins.py`, `dev/audit/harnesses/r12_refusal_reach.py`, `dev/audit/harnesses/r10_heat_meter.py`, `tools/audit/archscore/ABOUT.md`) and 14 policy/decision/dimension files plus `dev/audit/README.md`. The `dev/audit/README.md` merge keeps `R12-OWNER-ROUND-PLAYBOOK`'s stateless playbook sections while applying `R12-CLASS-CLOSE-GOV` P1's phase 5 fix (dropping retired `standing-roster.md` from the phase 5 contract cell).

Excluded from this batch:
- `origin/handoff/r12-gov-selftest-refusals` (`76bdc70197dc919e1489dde94bd73622c3a6bcfd`, merge verdict `45d19e2f13e6`): already an ancestor of open PR `#4954` (`47dc4d687bfac64a198c6a2bcf8f760b76634591`, merged at `05f33e254fc`, item 1 of `handoff-body/r12-batch-tools-3`), and overlaps 3 files with open PR `#4945` (`d5e39d1a1fe43fa74b5f672cf5776be3f2eab990`).
- `origin/handoff/r12-text-card-and-comments-tests` (`9082a648a824056fe85ec1137d9201488145f425`, merge verdict `f76904e45149`): real content conflict (`git merge-tree` exit 1) with open PR `#4954` (`47dc4d687bfac64a198c6a2bcf8f760b76634591`) in `tests/closure.py`, `tests/derive_closures.sh`, `tools/audit/classes/n_leaf_imports_solver.py`, and `tools/audit/classes/n_stale_step_actuation.py`.

## Head

65dbe3ac52ab73b93115bfbbeb7ae0b1a3df5ef0

## Approval

Pending `@tvofi` approving review before merge under mandate `7995383668` (`dev/programme/RULINGS.md`) for policy/CODEOWNERS paths (`dev/governance/**`, `dev/audit/README.md`, `.claude/hooks/stop-selfcheck.sh`, `tools/policy/brief_lint.mjs`). Zero `policy_budgets.json` or `*_budgets.json` caps are raised, and zero `custom_components/`, `VERSION`, `manifest.json`, or `RELEASE_NOTES.md` files are modified.

## Mutation proof

Each constituent branch (`75e91b6f67500465dd91a42e51df902e45547f5c`, `a3524eab85c2df956307d90e275df9ecd1d0ac08`, `da9e22602b7c3ec6e6cbeb985b506d733ada5b56`) carried its own merge-verdicted failing-first and mutant checks on its source review. Across the assembled batch at `65dbe3ac52ab73b93115bfbbeb7ae0b1a3df5ef0`:
- `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`)
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`always-loaded: ~3581`, `corpus: ~70492`, all per-file and aggregate caps satisfied)
- `node tools/policy/brief_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 43 file(s)`, `PLAYBOOK ok`, all fixtures passed)
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, 25/25 metrics at or under `tests/structure_budgets.json`)
- `python3 tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`)
- `python3 tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: exit 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against df1b732a1bc4`)
- `git merge-tree --write-tree` against `origin/main` (`dd2e9e15d574c12d26bd18279b5cc5d96e243800`), `#4945` (`31f57a1208fa3686e74a9297c320f7feebbcb32f`), and `#4954` (`c84e993d677cf2f675742950660398e4cdd76505`): all exit 0.

## Null control

`origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`) lacks all three merged branches, fails `PLAYBOOK_STATELESS_RULES` with 34 errors on `dev/audit/README.md`, retains spent round-10/11 chronology in `dev/programme/HANDOVER.md`, and lacks the `R12-CLASS-CLOSE-GOV` P1 fixes.

## Figures

none

## Red checks

none

## Forward-carry

- `R12-CLASS-CLOSE-GOV` (Part 2 tail): carries marked `deferred-P2` or `split` in `origin/handoff-body/r12-class-close-gov-p1` (including `ratchet.py == 0` sweep and class roll-up issue closures `#4730`-`#4759`, `#3746`-`#3787`) wait for member groups and open PRs to merge. Carry: dismissed: not dropped, its owner R12-CLASS-CLOSE-GOV is a round-12 group on origin/handoff/audit-r12-roster and carry_audit reads the round-11 roster until main holds round 12

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
