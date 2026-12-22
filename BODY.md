Carry `R12-D6-UNIT-ROWS` into `dev/governance/dimensions/D6.md` by `finding-propagation.md` (owner ruling `tvofi` 2026-12-20 on round 11's coverage gaps, relayed by the round-12 coordinator).

This PR touches a policy/code-owned path (`dev/governance/dimensions/D6.md`): owner approving review applies (`main-protect-checks` code-owner rule). Hot-file order on `dev/governance/dimensions/D6.md` is after `R12-EVAL-COVERAGE` (which has not yet landed on `origin/main` at `a8912b46825f`); this edit only rewrites lines 18-32 under `## Method`.

What changed in `dev/governance/dimensions/D6.md` (paid inside existing `policy_budgets.json` caps; no budget raise):
- Step 1: requires every unit listed by `tools/audit/text_ledger.py units --dim D6` to be rowed — leaving no unit unrowed even outside the hand checks or without atoms — and classifies unchecked claims as `claim`/`unverifiable` (reason in `truth`, listed in `not_reached`), never `no-claim`, `true` or step-2 examined. Keeps the `Decision 0018` / `tests/doc_claims.py` and live Pages site requirements.
- Step 2: tightens phrasing only; keeps deciding code (never a comment), `const.py`, `tests/entities.py:collect`, schemas, HEAD, `dev/audit/harnesses/d6_page_anchors.py`, live page vs tag's `docs/index.html`, key parity is no truth check, and install-dependent `measured COP` across `python3 tools/audit/check_scopes.py --repo . --population`.
- Step 3: states `text_ledger.py check --plant` refuses skipped units and must exit 0 (`unrowed=0`), keeping one finding per file holding a false or stale row with `check`'s output.
- Owner's brief and 2026-11-13 scope quotes (lines 1-17) are byte-identical.

Payments considered for the 487-token per-file cap (`tools/audit/briefs/D6.md`): tightened phrasing in steps 1-3 (no requirement or citation dropped, `D6.md` shrinks from 33 lines / 1948 bytes / 487 tokens to 32 lines / 1943 bytes / 486 tokens). Keeping `configured` and `unregistered units` verbatim was rejected because both pushed the file above 1949 bytes (488+ tokens).

Architecture score: n/a (documentation/governance text only; `custom_components/` is unchanged).

## Head

90b7607d2cb8c6c5967a7ba67199dab9d95ac4b6

## Mutation proof

Governance prose only (`dev/governance/dimensions/D6.md`): `mutant_run.py` draws mutants from added `.py` lines outside `tests/` and `dev/`, so no code mutant applies. The enforcement rule named by `D6.md` is verified by `python3 tools/audit/text_ledger.py --self-test` (19 checks, 0 failed), including `a dropped row is refused by its unit id` and `--plant fails a ledger that already rows the planted unit`.

Note on round 11 failure instances (committed outputs on `main`):
- `dev/audit/rounds/round11/D6/s3/check.out`: `RESULT units=3331`, `RESULT rows=1796`, `RESULT unrowed=1535`, `RESULT plant_refused=1 planted_units=1 in custom_components/heatpump_optimizer/translations/en.json`.
- `dev/audit/rounds/round11/D6/s5/check.out`: `RESULT units=3483`, `RESULT rows=1359`, `RESULT unrowed=2124`, `RESULT check_rc=1`, `RESULT plant_refused=1 planted_units=1 in .claude/skills/steward/SKILL.md`.

## Null control

At merge base `a8912b46825f`, `dev/governance/dimensions/D6.md` is 33 lines / 1948 bytes (`Math.round(1948/4)=487`, cap 487) and did not forbid leaving units unrowed outside the hand checks or only in `not_reached`, nor did it state that `text_ledger.py check --plant` must exit 0 (`unrowed=0`) or that unchecked claims take `claim`/`unverifiable` rather than `no-claim`, `true` or step-2 examined. At HEAD `90b7607d2cb8c6c5967a7ba67199dab9d95ac4b6`, `D6.md` is 32 lines / 1943 bytes (`Math.round(1943/4)=486`, cap 487).

`python3 tools/audit/text_ledger.py --self-test` runs the null control `null control: the complete ledger passes, and its plant is refused` (passing).

## Figures

- `D6.md` size before (33 lines, 1948 bytes, 487 tokens): `git show origin/main:dev/governance/dimensions/D6.md | wc -lc`
- `D6.md` size after (32 lines, 1943 bytes, 486 tokens; cap 35 lines / 487 tokens; corpus ~72267 tokens vs ~72268 before, cap 72206 +band 500 = 72706): `node tools/policy/policy_lint.mjs --budgets`
- `rules_sync` (ok): `node tools/policy/rules_sync.mjs --check`
- `text_ledger` self-test (19 checks, 0 failed): `python3 tools/audit/text_ledger.py --self-test`
- `structure` ratchet (passed): `python3 tests/structure.py`
- `ci_predict` (no red predicted): `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`
- `ref_privacy` (exit 0): `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-d6-unit-rows --commits HEAD --over refs/remotes/origin/main -C .`
- `uncited_harnesses` (0 uncited; full `check_scopes.py` output ok, `unclassified=0`, `D6 mode=files seats=11 universe=430`): `python3 tools/audit/check_scopes.py --repo . --ref HEAD`
- Round 11 `D6-s3` and `D6-s5` unrowed counts (1535 and 2124): `grep '^RESULT ' dev/audit/rounds/round11/D6/s3/check.out dev/audit/rounds/round11/D6/s5/check.out`
- Scoped gate (`MODE: SCOPED -- 1 script(s) run, 43 scoped out`, selecting `tests/entities.py`): `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`
- `tests/entities.py` (`ALL 3254 ENTITY CHECKS PASSED`): `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/entities.py`
- `prepr` (ran with `PREPR_SKIP_CLOSURES=1`; exited at 600s timeout right after `machinery ratchet` passed — `policy_lint`, `mutants`, `rules_sync`, `fragments`, `hooks`, `codeowners_gap`, and `machinery ratchet` all `ok`; followed by `prepr.sh --body-check` exit 0): `bash tools/pr/prepr.sh --body-check <BODY.md>`

## Approval

Pending owner approving GitHub review (`dev/governance/dimensions/D6.md` is a policy/code-owned path under `main-protect-checks`). Scope intent comes from owner ruling `tvofi` 2026-12-20 on round 11's coverage gaps (relayed by the round-12 coordinator in `wave-r12-groups.json` for `R12-D6-UNIT-ROWS`); no approval has been recorded on this PR head yet.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
