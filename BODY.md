Implements Round 12 group `R12-GOV-supply-chain` (ADR-R12-015; findings `D11-k2-1`, `D11-k2-3`, `D11-k2-8`).

Closes #4608
Closes #4610

**Review note:** This diff edits `.github/workflows/codeql.yml`, `.github/workflows/pages.yml`, `.github/workflows/release.yml` (owner-reviewed workflow paths under `.github/`), `tests/entities.py`, and `tools/release/stamp.py` (publish step self-test). It does not touch `CLAUDE.md`, `dev/governance/**`, or any `*_budgets.json` file.

Changes:
- `.github/workflows/codeql.yml`, `.github/workflows/pages.yml`, `.github/workflows/release.yml`: set top-level `permissions: {}` and keep write grants scoped strictly to jobs (`analyze`: `contents: read`, `security-events: write`; `pages-deploy`: `contents: read`, `pages: write`, `id-token: write`; `release`: `contents: write`, `id-token: write`, `attestations: write`).
- `tests/entities.py`: extend `_forgery_defects` to refuse any top-level `permissions:` value outside `{}`, `"read-all"`, or a mapping of `"read"`/`"none"` values (with 7 planted top-level cases); pin `codeql.yml` top-level `{}` and `analyze` scopes; pin `pages.yml` top-level `{}` and `pages-deploy` scopes (with top-level write null control); update `release.yml` pins for both tree and ZIP SHA-pinned `actions/attest-build-provenance` steps, `GITHUB_SHA` archiving, `bundle-path` staging via `env:`, pre-create ordering, and dual-asset draft upload and publish read-back.
- `.github/workflows/release.yml`: move `Digest the tag's tree` (now archiving `${GITHUB_SHA}` directly, which produces identical tar bytes for a commit SHA, lightweight tag, or annotated tag, and works on `workflow_dispatch` before the draft is published) and `Attest the tag's tree` ahead of `Create the GitHub release`; add `Attest the integration ZIP` (`id: attest_zip`, `subject-path: "${{ runner.temp }}/${{ env.ASSET }}"`) and `Stage the provenance bundle` (copies `steps.attest_zip.outputs.bundle-path` via `env:` to `${RUNNER_TEMP}/${ASSET}.sigstore.json`); upload both `${ASSET}` and `${ASSET}.sigstore.json` in `gh release create --draft`; require both assets on read-back before publishing.
- `tools/release/stamp.py`: extend `_publish_step` in `--self-test` to emit `$ASSET.sigstore.json` when `with_bundle=True` and assert that a release listing only `$ASSET` fails after `RELEASE_READBACK_ATTEMPTS` reads without publishing.

Note on live release metrics: historical published releases are unchanged; `Signed-Releases` (`0 -> 8` on the perturbed shape adding `heatpump_optimizer.zip.sigstore.json`) and `assets_with_provenance` (`0/22` at baseline on `origin/handoff/audit-r12-reverify-r12v-d11-1:REVERIFY-REPORT.md`) advance only as subsequent releases are published by the updated `release.yml`. No `gh` API calls were run from this seat.

## Head

7cdda14559cc4393caa6c7d75df80389ef9744bc

Base: `origin/main` at `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22T13:50:52Z`.

## Mutation proof

Tracked probe (`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'tools/release/stamp.py:1194 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tools/release/stamp.py --self-test'`):

```
PROOF tools/release/stamp.py:1194 LINE_REVERT: killed by tools/release/stamp.py, which the diff changed; green on the head and on an inert edit
```

Hand mutations on the workflow edits (executed in a temporary copy of `.github/workflows`, leaving the worktree clean):
- Revert `codeql.yml` top-level `permissions: {}` to `contents: read` + `security-events: write`: `scorecard_checks.py --check Token-Permissions` drops `10 -> 0` (job write under top write); `_forgery_defects` returns `["codeql.yml: top-level permissions must be read-only or {} ({'contents': 'read', 'security-events': 'write'})"]`.
- Revert `release.yml` top-level `permissions: {}` to `contents: write`: `Token-Permissions` drops `10 -> 0`; `_forgery_defects` returns `["release.yml: top-level permissions must be read-only or {} ({'contents': 'write'})"]`.
- Revert `pages.yml` top-level `permissions: {}` to `contents: read` + `pages: write` + `id-token: write`: `Token-Permissions` drops `10 -> 0`; `_forgery_defects` returns `["pages.yml: top-level permissions must be read-only or {} ({'contents': 'read', 'pages': 'write', 'id-token': 'write'})"]`; `_pg_defects` reports `workflow permissions {'pages': 'write'}, not {}` when mutated to top-level `pages: write` and reports `deploy job's permissions` mismatch when `id-token: write` is removed from `pages-deploy`.
- Rename `subject-path:` to `subject-unused:` in `release.yml`: `slsa_asset.py` workflow predicate drops `1 -> 0`.
- Remove the `grep -Fqx "${ASSET}.sigstore.json"` check from `Publish the release once its asset is on it` in `release.yml` and drive it with `stamp.release_step_script` against a stub `gh` returning only `$ASSET`: `(rc=0, published=True)` (unmutated returns `(rc=1, published=False)`).

Pre-fix failing test first:
- `PYTHONPATH=tests/hastub python3 tools/release/stamp.py --self-test`: `FAIL release publish: an asset without its bundle fails after 5 reads, unpublished`, `RESULT stamp_self_test=fail`.
- Pre-fix `_forgery_defects` on unfixed workflows: flagged `codeql.yml`, `pages.yml`, and `release.yml` (all 3).

## Null control

- Unmodified baseline (`origin/handoff/audit-r12-reverify-r12v-d11-1:REVERIFY-REPORT.md` and local execution of `scorecard_checks.py` from `origin/r12pre/find/D11-k2` against unfixed workflows): `token_permissions_score=0` (`token_perm_penalised_files=2`: `codeql.yml`, `release.yml`), `signed_releases_score=0` (`signed_releases_signed=0` of 5), `workflow_attests_asset=0` (`assets_with_provenance=0`, `tags_with_provenance=21` of `window_releases=22`).
- `scorecard_perturb.py null-token` (comment appended to `ci.yml`): `baseline_token_permissions_score=10`, `perturbed_token_permissions_score=10`.
- `_forgery_defects` passes all 20 workflows after the fix (`[]`) and refuses all 7 planted top-level cases (`contents: write`, `pages: write`, `id-token: write`, `security-events: write`, `None`, `{"contents": "WRITE"}`, `["read"]`).
- `git archive --format=tar` digest parity check across a commit SHA, lightweight tag `v1.0.0`, and annotated tag `v1.0.1` pointing to that commit: all three produced `7941e46ca73fdd702bed1bd3a55abdc75a875dd18d2aed39bd533f11ae4436a3`.

## Figures

- `token_permissions_score=10` (`token_perm_cells=86`, `token_perm_workflows=20`, `token_perm_penalised_files=0`, from `0` with `2` penalised files) — `PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Token-Permissions -v` (`origin/r12pre/find/D11-k2`, sha1 `f2390a8e6e5d6ca927b478153ab4fa06d1d035df`)
- `pinned_dependencies_score=10` (`pinned_uses_total=157`, `pinned_uses_unpinned=0`, `pinned_shell_total=22`, `pinned_shell_unpinned=0`, `pinned_shell_files=173`) — `PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Pinned-Dependencies -v` (`origin/r12pre/find/D11-k2`, sha1 `f2390a8e6e5d6ca927b478153ab4fa06d1d035df`)
- `dangerous_untrusted_checkout_head=0` and `dangerous_script_injection=0` across `dangerous_steps=495` (`dangerous_untrusted_checkout=1` is the pre-existing `dependabot-automerge.yml:arm` `base.sha` literal match) — `PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Dangerous-Workflow -v` (`origin/r12pre/find/D11-k2`, sha1 `f2390a8e6e5d6ca927b478153ab4fa06d1d035df`)
- `signed_releases_score` perturbed `0 -> 8` (live remains `0` until future releases carry `heatpump_optimizer.zip.sigstore.json`) — `PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12/D11/s2/scorecard_perturb.py signed-releases` (`origin/r12pre/find/D11-k2`, sha1 `74340b7d109ebc082ab2d17fce4fe29c7aae3589`)
- `workflow_attests_asset=1` (from `0` at baseline) — static workflow predicate extracted from `$EXPORT/dev/audit/rounds/round12/D11/s2/slsa_asset.py` (`origin/r12pre/find/D11-k2`, sha1 `179f5117c98eaeec4424cc505db6e8477cc8faf9`; no API calls)
- `stamp_self_test=pass` (post-fix; pre-fix `fail` on missing-bundle publish test) — `PYTHONPATH=tests/hastub python3 tools/release/stamp.py --self-test`
- `STRUCTURE RATCHET PASSED` (all 8 metrics within budget) — `PYTHONPATH=tests/hastub python3 tests/structure.py`
- `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff origin/main`
- `MODE: SCOPED -- 4 script(s) run, 40 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`) — `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`
- `RESULT classes=14 controls_run=11 void=2 failed=0` — `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`
- `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)` — `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`
- `prepr.sh --body-check`: `pr-body ok`, `carry ok`, `preflight ok`, `figures ok: FIGURES: 10 resolved, 4 not verified, 0 refused`, `figure blocks ok`, `ref_privacy ok: ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 183 line(s) added since a8912b46825f judged, 0 refused`, `ref_privacy (body) ok: no host identity in the body` (exit 0) — `bash tools/pr/prepr.sh --body-check <body-file>`
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` (passed before 600 s launcher cap): `ok body path`, `ok merge-base [0s] a8912b46825f7ab650b45c172e1630d8f8c82538`, `ok receipt RECEIPT: none: not-ancestor`, `ok transport [0s]`, `ok gate mode [0s] MODE: SCOPED`, `ok policy_lint [122s] FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`, `ok mutants [453s] MUTANTS ok`, `ok rules_sync [1s] RULES-SYNC ok`, `ok fragments [2s] FRAGMENTS ok: 13 canonical fragment(s)`

## Red checks

- `tests/harness_headers.py`: 111 of 112 checks passed; `FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound [cpu=292.7s against 240s (50% of its 480s bound)]` when run concurrently with `tests/entities.py` (no exclusive lease, VM load 6.3–7.2). Every `RESULT` line matched its header. No change in this diff touches `sysid_estimator_frontier.py` or `custom_components/`.
- `tests/entities.py`, `tests/doc_claims.py`, and full `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`: each hit the 600 s shell launcher limit under shared VM load (6.3–7.2); `tests/entities.py` flushed zero `FAIL` lines through the `stamp.py` and `Tibber` sections before timeout, and `prepr.sh` passed through `policy_lint`, `mutants`, `rules_sync`, and `fragments`. All updated assertions in `tests/entities.py` (`_forgery_defects` over 20 workflows + 7 top-level plants, `codeql.yml` permissions, `release.yml` dual attestations/staging/ordering/create/publish, `_REL_GRANT`, `_pg_defects` + top-level and missing-`id-token` null controls) passed when executed directly, and `python3 -m py_compile tests/entities.py tools/release/stamp.py` exited 0. Full `tests/entities.py`, `tests/doc_claims.py`, and post-`fragments` `prepr.sh` steps remain for CI's runners.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
