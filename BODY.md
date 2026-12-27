Pre-stages the non-conflicting stateless documentation cuts for `R12-OWNER-STATELESS-DOCS` (`dev/programme/HANDOVER.md` rewrite plus spent-record archival and safe stale-doc cleanups).

- Rewrote `dev/programme/HANDOVER.md` statelessly (`updated-for: df1b732a1bc45d6b2878ac481414872bb517ddec`, `#3394` for volatile state, `#201` and retired tick/roster role references removed, round-10/11 outcomes and resolved traps/owed items moved out). Kept the three rules that still lack a policy home (`GIT_AUTHOR_*`/`GIT_COMMITTER_*`, no `git stash`, no `pkill -f`) until `R12-CLASS-CLOSE-GOV` lands them in policy.
- Moved spent round-10/11 chronology, retired round-10 refusals, resolved closing-day traps, and triaged/resolved `## Owed` / `## Proposals` / `## Figures` text verbatim into `dev/archive/handover-spent-2026-12.md`.
- Marked `dev/audit/intake/4239/TRIAGE.md` as closed (`#4239` closed; `R11-OUTSIDE-SLAB-STATE-KEPT` done), keeping its intake evidence intact.
- Removed absent `docs/HANDOVER.md` from `POLICY_PREFIXES` and its self-test rows in `.claude/hooks/stop-selfcheck.sh`.

## Files left to the post-merge tail

Files owned by active PRs or concurrent and upstream groups were intentionally skipped here to avoid merge conflicts and premature policy gates. `R12-OWNER-ROUND-PLAYBOOK` owns `dev/audit/README.md` and `tools/policy/brief_lint.mjs`, and the policy-wide stateless `brief_lint` check also depends on `R12-CLASS-CLOSE-GOV` (`b1`) cleaning baseline policy files first. `R12-CLASS-CLOSE-GOV` (`b1`) owns policy edits in `dev/governance/**`, `CLAUDE.md`, `.claude/rules/**`, and `.agents/skills/policy-rules/SKILL.md`. `R12-OWNER-STATELESS-DOCS-P2-MOVES` (`handoff/r12-stateless-records`) owns `.github/CODEOWNERS`, `dev/README.md`, `dev/archive/README.md`, `dev/programme/carries/*`, `.claude/workflows/carry-1921.json`, `.claude/workflows/wave-3l-groups.json`, `docs/design/2026-09-05-*`, `tools/audit/archscore/ABOUT.md`, `tests/layout.json`, `tests/entities.py`, `tests/doc_claims.py`, `tests/closures.json`, and `tools/ci/selftest_closures.json`. Open PR `#4945` touches `docs/how-it-works.md`, `R12-OWNER-FINDER-PAIRS` (`handoff/r12-owner-finder-pairs`) touches `tools/audit/seat/instruments/finder_overlap.py.md`, `R12-TEXT-tests-readme` owns `tests/README.md`, and `R12-TEXT-dev-docs` owns `dev/programme/plan-2026-09-open-issues.md`.

## Head

a3524eab85c2df956307d90e275df9ecd1d0ac08

## Mutation proof

Re-inserting the `docs/HANDOVER.md` self-test assertion in `.claude/hooks/stop-selfcheck.sh` without restoring `docs/HANDOVER\.md|` in `POLICY_PREFIXES` fails `bash .claude/hooks/stop-selfcheck.sh --self-test` (`FAIL the handover runs it (got 1, wanted 0)`, `42 passed, 1 failed`).

## Null control

At `a3524eab85c2df956307d90e275df9ecd1d0ac08`:
- `bash .claude/hooks/stop-selfcheck.sh --self-test`: `42 passed, 0 failed`
- `python3 -I tests/layout.py --guard --base origin/main`: `layout: GUARD: 0 refusal(s) against df1b732a1bc4`
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`
- `git merge-tree --write-tree origin/main HEAD`: clean (`217b6f032bb61211c16205e4407e2211cee2038a`)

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
