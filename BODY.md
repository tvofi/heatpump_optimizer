Tools Batch 5 assembles the unmerged documentation, comment, and tooling-text branches on top of `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), keeping `origin/main`'s measured `tools/ci/selftest_closures.json` and `tests/closures.json` intact (apart from the two mechanical `INERT READS` entries applied by `ci_predict.py --apply-inert`).

Included candidate branches (cherry-picked cleanly, omitting stale criss-cross merge commits of `266b007092`):
- `refs/heads/handoff/r12-text-comments-tooling-tools` (`fe39ece68414`; commits `1f8f10500d`, `85df543118`, `7b59c93c57`, `330d9deca0` -> `a3b4298c7d`, `022b7b4fb2`, `d2da39f8fd`, `9f8f6b85ff`): comments, docstrings, and usage text across 129 files under `tools/`; conflict in `tools/audit/seat/r10_deeplink_mutants.py` kept `origin/main`'s `X25` code with the `#2452` comment edit.
- `refs/heads/handoff/r12-text-comments-tooling-tests` (`07761b514201` -> `e287af2b2d`): comments, docstrings, and prose sentence splits across 317 files under `tests/` and `dev/audit/harnesses/`.
- `refs/heads/handoff/r12-text-dev-docs` (`081f855e0a40`; commit `a98364af36` -> `bc3d0e92c0`): governance, dev docs, decision records, dimension briefs, role docs, `.github/CODEOWNERS`, historical `RELEASE_NOTES.md` prose lines (top heading untouched), `custom_components/heatpump_optimizer/quality_scale.yaml` prose line (zero code changes), and instrument guides (62 files).
- `refs/heads/handoff/r12-text-tests-readme` (`774b040d771f`; commit `73d96ed28c` -> `ff675b411b`): aligns `tests/README.md` with the scoped gate, closures, and harnesses (`#4540`).
- `refs/heads/handoff/r12-text-card-and-comments-tests` (`9082a648a824` -> `9ca063928a`): comments and docstrings in 18 clean `R12-TEXT-comments-tests` files; conflicts in `tests/closure.py`, `tests/derive_closures.sh`, `tools/audit/classes/n_leaf_imports_solver.py`, and `tools/audit/classes/n_stale_step_actuation.py` resolved by keeping `9082a648a8`'s verified factual updates with short sentences under 40 words.

Already merged into `origin/main` (omitted):
- `refs/heads/handoff/r12-stateless-moves` (`19889418b742`): ancestor of `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`).

Mechanical repair commit (`bfbaa7e6a2fd52b7aa2cf52fa2bbbf24825e14ad`):
- `tests/card_browser.mjs`: split the `R9-UI-3 (decision U5)` comment sentence under 40 words to clear `tests/comment_ratchet.py` (`long units 0 -> 1`).
- `tests/closures.json`: added `INERT READS` entries for `tools/audit/seat/row_position.py` and `tools/audit/seat/run_twins.py` under `tests/entities.py` (`tools/pr/ci_predict.py --base origin/main --apply-inert`).

Files outside this batch (untouched here, tracked under their source issues `#4538`, `#4539`, `#4541`, `#4543`, `#4607`, `#4384`, `#4393`, `#4394`, `#4395`, `#4527`): `dev/governance/dimensions/D0.md` (`_CERT_CELLS` vs `_SEED_CELLS`), `dev/governance/dimensions/D9.md` (`sleep(0.002)` yield count), `tests/README.md` sentences tied to M4 and zone card changes, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, the 10 overlapping test files excluded by `r12-text-card-and-comments-tests`, legacy `paths:` globs in `defect-root-cause.md` and `ratchet-budgets.md`, `dev/programme/HANDOVER.md`, and `dev/audit/README.md`.

Closes #4477
Closes #4524
Closes #4530
Closes #4540
Closes #4542

Partial references (left open): #4382, #4383, #4384, #4385, #4386, #4390, #4391, #4392, #4393, #4394, #4395, #4396, #4397, #4527, #4538, #4539, #4541, #4543, #4607.

Zero production Python/JS code changes, zero `VERSION`, manifest version, or `RELEASE_NOTES.md` heading changes, and zero `*_budgets.json` changes. The only file under `custom_components/` is `custom_components/heatpump_optimizer/quality_scale.yaml` (one prose word correction: `threadpoolctl` -> `scipy and threadpoolctl`).

## Head

bfbaa7e6a2fd52b7aa2cf52fa2bbbf24825e14ad

## Mutation proof

Strict Python AST comparison (stripping docstrings) across all modified `.py` files against `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) reported 0 AST differences across 523 changed files before the mechanical `tests/closures.json` and `tests/card_browser.mjs` commit (524 total changed files after it; `custom_components/` holds only `quality_scale.yaml` prose). Reverting `tests/card_browser.mjs` restores `comment_ratchet.py: FAIL` (`long units 0 -> 1`), and reverting `tests/closures.json` restores the 2 `INERT READS` predicted reds in `ci_predict.py`.

## Null control

At unmodified `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), `tests/comment_ratchet.py` reported `long_units_base=2216` vs `long_units_head=1942` at this branch, and `tools/pr/ci_predict.py --base origin/main` before `bfbaa7e6a2fd` reported the 2 missing `INERT READS` entries (`tools/audit/seat/row_position.py`, `tools/audit/seat/run_twins.py`).

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review before merge: this diff modifies 45 policy/governance/CODEOWNERS/generated-rule files (including `CLAUDE.md`, `.github/CODEOWNERS`, `tests/README.md`, `dev/governance/**`, `.claude/**`, `.cursor/**`, and `.agents/skills/steward/SKILL.md`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
