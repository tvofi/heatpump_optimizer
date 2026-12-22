Widen `ATTRIBUTION` in `tools/audit/seat/ref_privacy.py` and its mirrored reader in `tools/policy/policy_lint.mjs` so tool attribution covers additional coding agents (`R12-INSTR-REF-PRIVACY-ATTRIB`, triage `dev/programme/triage/r11-roundend.md` P805), extend `tools/policy/agreement_py.py`'s corpus (and `tools/policy/agreement.mjs`'s pair description) so both readers stay held to one answer, keep human numbered noreply co-author trailers, ambiguous first names with surnames or personal noreply addresses, repository bots, and repository generator scripts accepted, and eliminate the quadratic backtracking (ReDoS) introduced in `co-author-trailer` on repeated whitespace after the colon.

## Changes

- `tools/audit/seat/ref_privacy.py`: build all four `ATTRIBUTION` classes (`session-link`, `session-trailer`, `co-author-trailer`, `generated-footer`) from shared named constants (`_TOOL_NAME`, `_AMBIG_TOOL`, `_TOOL_BOT_NAME`, `_TOOL_EMAIL_*`) with ASCII boundaries and line-safe negation (`[^\r\n\u2028\u2029]`).
- `tools/audit/seat/ref_privacy.py:376-380` (Round 2 repair): move `[ \t]*` from outside the `co-author-trailer` alternation into its first two branches only so whitespace no longer overlaps with `[^\r\n\u2028\u2029]*` in the email branch (preserving the exact matched language while removing quadratic backtracking). Add a 20000-character whitespace regression check (`spaces`, `tabs`, and `spaces+email`, `ITIMER_REAL` 5s cap and `< 1.0s` CPU check) to `self_test()` (`153 -> 154` checks).
- `tools/policy/policy_lint.mjs`: mirror the identical grammar with `[^\r\n\u2028\u2029]` for JavaScript multiline parity, apply the same `[ \t]*` placement fix in `co-author-trailer` (`7476-7481` after the self-test insertion; `7457-7462` at `ddc487de1fc4`), and add a matching 20000-character `spawnSync` linear-time regression probe (`timeout: 3000`, `< 1000 ms` per case) inside the attribution self-test arm.
- `tools/policy/agreement_py.py`: add 76 P805 boundary, human numbered-noreply, repo-bot, ambiguous-name, lookalike-domain, CR-isolation, and Unicode-folding probes to `attribution()` (`369 -> 445` items).
- `tools/policy/agreement.mjs`: update the `attribution` pair description to cite `R12-INSTR-REF-PRIVACY-ATTRIB / P805`.
- `dev/programme/delivery/4834.md`: delivery row recorded in `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`.

No `CLAUDE.md`, `dev/governance/**`, `.github/CODEOWNERS`, `*_budgets.json`, `VERSION`, manifest version, or `RELEASE_NOTES.md` file is touched.

## Head

`b6ff1b13bf4b2f62956191fe90b21b2ac8db0061`

## Mutation proof

Round 2 ReDoS regression proofs (restoring the outer `[ \t]*` before the alternation in `co-author-trailer`, executed against temporary copies without modifying the fixed tree):
- Python (`tools/audit/seat/.tmp_ref_privacy_mut.py --self-test`): `MUTANT PY exit=1`, `FAIL co-author-trailer stays linear on 20000 whitespace chars after colon (no ReDoS): [('spaces', 'timeout'), ('tabs', 'timeout'), ('spaces+email', 'timeout')]`, `ref_privacy self-test: 154 checks, 1 failed`. Fixed tree: `ref_privacy self-test: 154 checks, 0 failed`.
- JS (`spawnSync` running the exact `redosProbe` snippet against `tools/policy/.tmp_redos_mut.mjs`): `MUTANT JS probe: status=null signal=SIGTERM detail=ETIMEDOUT`. Fixed file: `FIXED JS probe: status=0 signal=null detail=PASS`.

Round 1 P805 semantic and statement-deletion proofs (at `91c048f0381b602d1571baf582abae74a620b265`):
- `PROOF tools/audit/seat/ref_privacy.py:306 STMT_DEL: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/ref_privacy.py:338 STMT_DEL: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
- Semantic mutants reverting `ATTRIBUTION` to `origin/main`, relaxing bot-only noreply rules, dropping leading link lookbehind, dropping CR isolation, moving an ambiguous name into unambiguous names, or reverting `policy_lint.mjs` alone all turned their targeted checks or agreement pair red.

## Null control

Before Round 2 repair (prior head `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`, trailer prefix built dynamically, 5s timeout cap):
- Python `spaces n=800`: `821.28 ms`; `spaces+email n=800`: `1116.78 ms`; `tabs n=800`: `803.11 ms`; `spaces n=50000`: timeout after `5003.94 ms`; `spaces+email n=50000`: timeout after `5004.17 ms`.
- JS `spaces n=800`: `4.79 ms`; `spaces+email n=800`: `7.04 ms`; `tabs n=800`: `23.10 ms`; `spaces n=50000`: timeout (`>5000 ms`); `spaces+email n=50000`: timeout (`>5000 ms`).

After Round 2 repair (`b6ff1b13bf4b2f62956191fe90b21b2ac8db0061`; host load average `~43` during Python wall timings, CPU time reported alongside wall time):
- Python `spaces n=800`: `1.28 ms` CPU (`1.67 ms` wall); `spaces+email n=800`: `1.44 ms` CPU (`1.91 ms` wall); `tabs n=800`: `1.59 ms` CPU (`1.59 ms` wall); `spaces n=20000`: `28.22 ms` CPU (`36.41 ms` wall); `spaces n=50000`: `79.61 ms` CPU (`226.83 ms` wall); `spaces+email n=50000`: `81.42 ms` CPU (`373.15 ms` wall).
- JS `spaces n=800`: `2.73 ms`; `spaces+email n=800`: `0.05 ms`; `tabs n=800`: `0.02 ms`; `spaces n=20000`: `0.51 ms`; `spaces n=50000`: `3.11 ms`; `spaces+email n=50000`: `1.70 ms`.
- Scaling checks (Python min of 3 wall runs): `n=800`: `1.24 ms`, `n=1600`: `2.13 ms`, `n=3200`: `6.81 ms`, `n=6400`: `12.42 ms`, `n=12800`: `62.10 ms`, `n=25600`: `122.38 ms`, `n=50000`: `263.49 ms`.

On unmodified `origin/main` (`a8912b46825f7ab650b45c172e1630d8f8c82538`), `ref_privacy.attribution` returned `[]` for widened co-author trailers and agent session links, and human numbered noreply controls, repo bots, ambiguous names with surnames or personal noreply addresses, lookalike domains, and repository generator lines continue to return `[]` at `b6ff1b13bf4b2f62956191fe90b21b2ac8db0061`.

## Figures

- `ref_privacy self-test: 154 checks, 0 failed`: `python3 -I tools/audit/seat/ref_privacy.py --self-test`
- `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 419 line(s) added since a8912b46825f judged, 0 refused`: `python3 -I tools/audit/seat/ref_privacy.py --check`
- `pair attribution: 2 readers, 445 items, 0 divergent` (`RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=32.5`, `AGREEMENT ok`): `python3 -I tools/policy/agreement_py.py --run`
- `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing`: `python3 -I tools/policy/agreement_py.py --run`
- `agreement_py self-test: 7 checks, 0 failed`: `python3 -I tools/policy/agreement_py.py --self-test`
- `SELF-TEST 233 of 233 probes held`: `node tools/policy/agreement.mjs --self-test`
- `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes` (`TOTAL: 0 error(s) across 58 policy file(s)`, `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`): `node tools/policy/policy_lint.mjs --self-test`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`

## Red checks

- `tests / graders-head-copy:CANCELLED` (from prior run `51167226096` at `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`): non-required job hitting its `timeout-minutes: 10` cap inside `field_coverage.mjs` (>484s after checkout and `policy_lint.mjs`), unrelated to this PR's diff. Diagnosed in `r12-owner-ci-graders-timeout` (where base `governance / policy-docs` also took `370.6s` in `field_coverage.mjs` and `9m 47s` total, leaving 13s inside the 10-minute cap). Separate workflow timeout-bump PR raises both jobs from 10 to 20 minutes; no cheaper detector in this PR prevents a pre-existing workflow timeout ceiling from cancelling a full `field_coverage.mjs` run.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
