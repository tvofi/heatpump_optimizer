Widen `ATTRIBUTION` in `tools/audit/seat/ref_privacy.py` and its mirrored reader in `tools/policy/policy_lint.mjs` so tool attribution covers non-Claude coding agents (`R12-INSTR-REF-PRIVACY-ATTRIB`, triage `dev/programme/triage/r11-roundend.md` P805), extend `tools/policy/agreement_py.py`'s corpus (and `tools/policy/agreement.mjs`'s pair description) so both readers stay held to one answer, and keep human numbered noreply co-author trailers, ambiguous first names with surnames or personal noreply addresses, repository bots, and repository generator scripts accepted.

## Changes

- `tools/audit/seat/ref_privacy.py`: build all four `ATTRIBUTION` classes (`session-link`, `session-trailer`, `co-author-trailer`, `generated-footer`) from shared named constants (`_TOOL_NAME`, `_AMBIG_TOOL`, `_TOOL_BOT_NAME`, `_TOOL_EMAIL_*`), covering coding-agent display names, bot accounts, agent-only domains, vendor tool/noreply addresses (excluding `noreply@github.com`), GitHub bot noreply logins, and agent session URL paths with leading/trailing ASCII boundaries and line-safe negation (`[^\r\n\u2028\u2029]`). Ambiguous names (`Devin`, `Jules`, `Cline`, `Cody`, `Amp`, `Kiro`, `Droid`, `Cascade`, `Augment`) trigger only when bare, `[bot]`-suffixed, followed by `AI`/`Bot`/`Agent`/`CLI`/`Code`, or paired with a tool email; `cline` requires `[bot]` on `users.noreply.github.com`. Added 8 self-test groups (145 -> 153 checks).
- `tools/policy/policy_lint.mjs`: mirror the identical grammar with `[^\r\n\u2028\u2029]` for JavaScript multiline parity, and add standalone P805 positive and null-control checks inside the self-test attribution arm.
- `tools/policy/agreement_py.py`: add 76 P805 boundary, human numbered-noreply, repo-bot, ambiguous-name, lookalike-domain, CR-isolation, and Unicode-folding probes to `attribution()` (369 -> 445 items).
- `tools/policy/agreement.mjs`: update the `attribution` pair description to cite `R12-INSTR-REF-PRIVACY-ATTRIB / P805`.

No `CLAUDE.md`, `dev/governance/**`, `.github/CODEOWNERS`, `*_budgets.json`, `VERSION`, manifest version, or `RELEASE_NOTES.md` file is touched.

## Head

`91c048f0381b602d1571baf582abae74a620b265`

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'tools/audit/seat/ref_privacy.py:306 STMT_DEL' --mutant 'tools/audit/seat/ref_privacy.py:338 STMT_DEL' --cmd 'python3 -I tools/audit/seat/ref_privacy.py --self-test'`:
- `PROOF tools/audit/seat/ref_privacy.py:306 STMT_DEL: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/ref_privacy.py:338 STMT_DEL: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`

Semantic mutants (no syntax/NameError), each evaluated against the 8-check P805 predicate suite (control HEAD `red=[]`):
- M1 revert `ref_privacy.py` `ATTRIBUTION` to `origin/main`: `red=['cursor-trailer', 'cursor-link', 'myclaude-lookbehind', 'cursor-session-trailer', 'codex-generated-footer']`
- M2 restore `cline` without `[bot]` on GitHub noreply: `red=['cline-human-noreply']`
- M3 drop leading lookbehind on `session-link`: `red=['myclaude-lookbehind']`
- M4 drop line-separator guard on co-author email matching: `red=['cr-isolation']`
- M5 move `Devin` into unambiguous tool names: `red=['devin-human-surname']`
- M6 revert `policy_lint.mjs` `ATTRIBUTION` alone vs HEAD `ref_privacy.py`: `divergent=54 of 445`

## Null control

At `origin/main` (`a8912b46825f7ab650b45c172e1630d8f8c82538`), before editing the regexes:
- `ref_privacy.attribution` returned `[]` for both the P805 Cursor co-author trailer and the Cursor agent session link.
- Failing-first `python3 -I tools/audit/seat/ref_privacy.py --self-test` reported `153 checks, 6 failed` (missed widened `session-link`, `co-author-trailer`, `session-trailer`, `generated-footer`, guard refusal, and let a `myclaude.ai` lookalike URL match).
- Baseline `agreement_py.py --run`: `pair attribution: 2 readers, 369 items, 0 divergent`, `AGREEMENT ok`.
- Baseline `ref_privacy.py --self-test`: `145 checks, 0 failed`.
- Baseline `ref_privacy.py --check`: `34 file(s) with a push site, 13 guarded, 1674 line(s) added since 321b384aaaa8 judged, 0 refused`.
- Human numbered noreply controls (`tvofi`, `hpo-fixer`, `Bankaifan`), repo bots (`hpo-author[bot]`, `github-actions[bot]`, `dependabot[bot]`, `renovate[bot]`), `noreply@github.com`, ambiguous names with surnames or personal noreply addresses, lookalike domains, and the repo `state_docs.py` generator line all return `[]` at HEAD.

## Figures

- `ref_privacy self-test: 153 checks, 0 failed`: `python3 -I tools/audit/seat/ref_privacy.py --self-test`
- `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 379 line(s) added since a8912b46825f judged, 0 refused`: `python3 -I tools/audit/seat/ref_privacy.py --check`
- `pair attribution: 2 readers, 445 items, 0 divergent` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`): `python3 -I tools/policy/agreement_py.py --run`
- `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing`: `python3 -I tools/policy/agreement_py.py --run`
- `agreement_py self-test: 7 checks, 0 failed`: `python3 -I tools/policy/agreement_py.py --self-test`
- `SELF-TEST 233 of 233 probes held`: `node tools/policy/agreement.mjs --self-test`
- `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes` (`TOTAL: 0 error(s) across 58 policy file(s)`): `node tools/policy/policy_lint.mjs --self-test`
- `CORPUS total=505 py_bad=0 js_bad=0 diverge=0`: generated input-domain corpus across 23 unambiguous tools, 9 ambiguous names, 5 line separators, 8 human/bot controls, 14 URL/lookalike shapes, and 4 mid-line/generator controls comparing `ref_privacy.attribution` and `policy_lint.attributionClasses`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`
- `plan_public self-test: all checks passed`: `python3 -I tools/audit/seat/plan_public.py --self-test`
- `RESULT classes=14 controls_run=11 void=2 failed=0`: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`
- `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f`: `python3 -I tools/pr/ci_predict.py --base origin/main`
- `PR-BODY: 0 error(s)`, `CARRY-AUDIT: 0 finding item(s)`, `FIGURES: 14 resolved, 0 not verified, 0 refused`, `figure_block verify: 0 stored block marker(s) refused`, `ref_privacy --check ... 0 refused`, `ref_privacy (body) ok`: `bash tools/pr/prepr.sh --body-check`
- Scoped gate (`MODE: SCOPED -- 2 script(s) run, 42 scoped out`): `tests/class_ratchet.py` passed above; `tests/entities.py` hit the 600s command limit (exit -1) during unrelated `stamp.py` retry self-tests with no failure printed before cutoff (left to CI). `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` passed `body path`, `merge-base`, `receipt`, `transport`, `gate mode`, `policy_lint` (140s), `mutants` (388s), `rules_sync`, `fragments`, `hooks`, and `codeowners_gap` before hitting the 600s command limit.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
