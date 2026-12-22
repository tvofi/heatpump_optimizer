Record the round-12 card C2 option (a) direct-to-`main` exemption in `CLAUDE.md` Identity and `dev/governance/decisions/0011-app-authored-identity.md`, and correct the stale `only bypass` claims in `tools/release/stamp.py` so both `main-protect-checks` (ruleset `23698884`) bypass actors are named:

- **Stamp pushes**: `tools/release/stamp.py --push --push-key` over `DeployKey` (`actor_id: null`, decision `0009` steps 5 and 6), subject matching `STAMP_SUBJECT_RE` (`^v\d+\.\d+\.\d+: stamp\b`).
- **Record pushes**: `.github/workflows/nightly.yml` `mutation-ledger-push` as `hpo-ledger[bot]` (`Integration`, `actor_id: 5094721`, R9-F10.5 amendment in decision `0011`), subject `ci: record nightly kills` (`mutation_table.DRAIN_SUBJECT`). Delivery-row beats (`record-autofix`) open `record/autofix` pull requests as `hpo-author` and are not part of this exemption.

OpenSSF Scorecard `Code-Review` stays as measured (`0/10`, `Found 0/11 approved changesets` at baseline `20d2f3a9e5`). `tools/ci/fixtures/ruleset/ruleset_23698884.json` (truncated to `.js` in the roster spec) is left byte-identical because it is a saved API snapshot that already records both `DeployKey` and `Integration` `5094721`. `dev/governance/decisions/0011-app-authored-identity.md` also updates the moved fixture path to `tools/policy/fixtures/required-contexts.json` (and cites `tools/ci/fixtures/ruleset/ruleset_23698884.json`).

This diff touches policy paths (`CLAUDE.md` and `dev/governance/decisions/0011-app-authored-identity.md`) with zero budget raises (`CLAUDE.md` shrinks from 219 lines / 14440 bytes to 218 lines / 14384 bytes, `~3596` tokens vs cap `3616`). No `VERSION`, manifest version, or `RELEASE_NOTES.md` heading is modified.

Closes #4609

## Head

2523c9d4910e7b40fbf7237fba1e9966f389f03f

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --list` drew 0 mutants: this diff changes prose, docstrings, and comments only (`CLAUDE.md`, `dev/governance/decisions/0011-app-authored-identity.md`, and comments/docstrings in `tools/release/stamp.py` lines 61, 116, 1458, 2442, 3138).

Two behavioral controls on the exemption definition and Scorecard harness were run against the exported `dev/audit/rounds/round12/D11/s2/` data (from `refs/heads/r12pre/find/D11-k2`, `$EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_checks.py` sha1 `f2390a8e6e5d6ca927b478153ab4fa06d1d035df`):

- Drop the `hpo-ledger[bot]` record class from the exemption classifier on the 11 no-PR baseline commits: `stamp=4 record=0 unexempt=7` (all 7 nightly ledger commits move to `unexempt`).
- Plant a direct no-PR commit by another identity (`other-user`, both arbitrary subject and spoofed `ci: record nightly kills`) into a temp copy of `commit_prs.json`: classifier reports `unexempt=1` in both arms, and `scorecard_checks.py --check Code-Review` moves `code_review_changesets=19 -> 20`, `code_review_counted=11 -> 12`, `code_review_unapproved=11 -> 12`, `code_review_score=0`.

## Null control

- Baseline `D11-k2` window (`20d2f3a9e5`, 30 commits in `data/commit_prs.json`): `no_pr=11`, `stamp=4` (`f7c25200b3`, `160bfb8ce2`, `f68df35fe7`, `734967f4b4`), `record=7` (`99eb4ec1c3`, `82fd691f54`, `53aa12f88f`, `3b50a93ddc`, `e20eaad7ff`, `78d56ed819`, `b284abb1ea`), `unexempt=0`.
- Live `origin/main` (`321b384aaa`, last 30 first-parent commits via `git log --first-parent -n 30`): `direct=4`, `stamp=3` (`241d4b36b1`, `d2a01cd321`, `8178ae9f36`), `record=1` (`d53632f03f`), `unexempt=0`.
- Perturbation (`$EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_perturb.py`, sha1 `74340b7d109ebc082ab2d17fce4fe29c7aae3589`, argument `code-review`): `RESULT baseline_code_review_score=0 score`, `RESULT perturbed_code_review_score=10 score`.
- Planted direct push by `other-user` (arbitrary subject and spoofed `ci: record nightly kills`): `unexempt=1` and Scorecard counts it (`code_review_counted=12`, `code_review_unapproved=12`, `code_review_score=0`).
- `git grep -n 'only bypass' -- CLAUDE.md dev/governance/ tools/ .github/ tests/`: returns only `dev/governance/roles/orchestrator.md:234` (`merge_train.py batch`, unrelated to `main-protect-checks`); `tools/release/stamp.py` returns `NONE`. Historical archive/triage/round fixture hits (`dev/archive/rosters/wave-d11-groups.json:201`, `dev/audit/rounds/round11/D5/s6/{FLAGS,LEDGER}.tsv`, `dev/audit/rounds/round6/D13/fixtures/*.json`, `dev/programme/triage/s6-batch132.md:65`) stay as written.

## Figures

- `CLAUDE.md` base vs head (`git show origin/main:CLAUDE.md | wc -l -c` vs `wc -l -c CLAUDE.md`): `219` lines / `14440` bytes -> `218` lines / `14384` bytes (`node tools/policy/policy_lint.mjs --budgets`: `CLAUDE.md 218 221 3596 3616 yes`, `always-loaded: ~3596 tokens, cap 3349 +band 500 = 3849`, `corpus: ~72254 tokens, cap 72206 +band 500 = 72706`, `role fixer ~6254 tokens, cap 5852 +band 500 = 6352`, `role record ~7223 tokens, cap 7405 +band 500 = 7905`, `role policy ~9974 tokens, cap 9958 +band 500 = 10458`).
- `PYTHONPATH=tests/hastub python3 "$EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_checks.py" --check Code-Review -v` (sha1 `f2390a8e6e5d6ca927b478153ab4fa06d1d035df`, exported from `refs/heads/r12pre/find/D11-k2`): `RESULT code_review_changesets=19 changesets`, `RESULT code_review_counted=11 changesets`, `RESULT code_review_unapproved=11 changesets`, `RESULT code_review_doc_unreviewed_human=4 changesets`, `RESULT code_review_doc_unreviewed_bot=8 changesets`, `RESULT code_review_doc_text_score=0 score`, `RESULT code_review_score=0 score  # reason: Found 0/11 approved changesets`. (Unchanged before and after this diff.)
- `PYTHONPATH=tests/hastub python3 "$EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_perturb.py" code-review` (sha1 `74340b7d109ebc082ab2d17fce4fe29c7aae3589`): `RESULT baseline_code_review_score=0 score`, `RESULT perturbed_code_review_score=10 score`.
- Class-membership check on `20d2f3a9e5` (`$EXPORT/dev/audit/rounds/round12/D11/s2/data/commit_prs.json`, `STAMP_SUBJECT_RE` + `tvofi` vs `hpo-ledger[bot]` + `ci: record nightly kills`): `total=30 no_pr=11 stamp=4 record=7 unexempt=0`; planted `other-user` `total=31 no_pr=12 stamp=4 record=7 unexempt=1`; planted spoofed `ci: record nightly kills` by `other-user` `total=31 no_pr=12 stamp=4 record=7 unexempt=1`; control dropping record class `stamp=4 record=0 unexempt=7`.
- Class-membership check on `origin/main` (`321b384aaa`, `git log --first-parent -n 30 --format='%h%x1f%p%x1f%an%x1f%s' origin/main`): `direct=4 stamp=3 record=1 unexempt=0` (`d53632f03f`, `241d4b36b1`, `d2a01cd321`, `8178ae9f36`).
- `git grep -n 'only bypass' -- tools/release/stamp.py`: 0 matches at head (`NONE`; 4 matches at `321b384aaa`: lines 61, 116, 2439, 3134, plus line 1456 "lands only over the deploy key").
- `jq '.bypass_actors' tools/ci/fixtures/ruleset/ruleset_23698884.json`: 2 actors (`DeployKey` `actor_id: null`, `Integration` `actor_id: 5094721`, both `bypass_mode: "always"`). `tools/policy/fixtures/required-contexts.json` records the same 2 actors.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`; `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`; `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `node tools/policy/fragments_sync.mjs`: `FRAGMENTS ok: 13 canonical fragment(s) [GH_READ, GH_WRITE, GH_MERGE, GATE, DOC, WT, WT_REVIEW, RANK, tierOk, MERGE, mergePrompt, waitMainPrompt, stampPrompt] match every copy across 4 script(s)`.
- `node tools/policy/policy_lint.mjs --hooks`: `HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`.
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`.
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`: `RESULT uncovered_files=0 count`.
- `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD`: `nonproduction_merges 399 <= 454 + band 5`, `churn_per_kilo_product_lines 14720 <= 34898 + band 3636`, `target nonproduction_merges 399 <= 406 + band 5`.
- `python3 -I tools/policy/agreement_py.py --out /tmp/ag.json && node tools/policy/agreement.mjs --py-json /tmp/ag.json`: `RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=22.6`, `AGREEMENT ok`.
- `python3 -I tests/layout.py --guard`: `layout: GUARD: 0 refusal(s) against 321b384aaaa8`.
- `python3 -I tests/throwaway_git.py --check`: `throwaway_git: 0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 321b384aaaa8`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 49 line(s) added since 321b384aaaa8 judged, 0 refused`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/release/stamp.py --self-test`: `RESULT stamp_self_test=pass`.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `git merge-tree --write-tree origin/main HEAD`: exit 0 (`bf685c61d57ad91fe8186b77f6e2d2a650492fab`).

## Approval

Policy paths modified: `CLAUDE.md` and `dev/governance/decisions/0011-app-authored-identity.md` (no `*_budgets.json` cap raised). Per ADR-R12-024 (relayed ruling), this group is approved by the orchestrator under mandate `7761231887` once its reviewer returns `merge`, with the merge seat confirming the mandate is in force at merge; otherwise `@tvofi`'s approving GitHub review is required (`main-protect-checks`, ruleset `23698884`).

## Red checks

none (`PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` hit the 600s single-command timeout after `policy_lint` passed [140s] while entering `heavy slot`; each remaining fast step ran individually and passed — `fragments`, `hooks`, `codeowners_gap`, `machinery ratchet`, `agreement`, `layout guard` [fixed after catching the retired fixture path literal in `0011-app-authored-identity.md`], `throwaway_git`, `tmp_paths`, `ref_privacy`, `rules_sync`, `brief_lint`, and `prepr.sh --body-check`. `tests/doc_claims.py` hit the 600s single-command timeout in this environment without failing; `tests/entities.py` and full `policy_lint_mutants` / `field_coverage` run in CI).

## Forward-carry

- `hpo-ledger` `always` bypass on `main-protect` (`22628467`) remains recorded in `dev/governance/decisions/0011-app-authored-identity.md` with the existing recommendation to remove it (#1848). Carry: dismissed: already tracked in decision 0011 (#1848), outside card C2 / #4609 scope.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
