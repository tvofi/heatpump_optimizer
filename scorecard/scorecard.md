# OpenSSF Scorecard, ten checks, at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Standard: ossf/scorecard `docs/checks.md` on `main`, fetched 2026-12-19 from
raw.githubusercontent.com. It is saved as `data/scorecard_checks.md`, sha256 `19984eb3…4d49`.
Scoring follows that page's text and the `checks/evaluation/*.go` and probe sources it
describes, fetched at the same time.

How it was run: the Scorecard binary could not run here. There is no Go toolchain, the
proxy refused the release download from github.com (403), and the binary needs the GraphQL
API, which this seat may not use. So every check is evaluated by hand with one executed
script over the worktree and REST JSON saved in `data/`:

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check <Check> -v`

Each check is reported separately with Scorecard's own reason string. There is no aggregate.

| criterion | standard (the check's own bar) | executed check | result (score, reason) | gap |
|---|---|---|---|---|
| Branch-Protection | Tiered. T1: prevent force push and deletion. T2: ≥1 reviewer, PRs required, up to date before merge (or a merge queue), approval of the most recent push. T3: ≥1 status check. T4: ≥2 reviewers, code-owner review. T5: dismiss stale reviews, include admins. "a tier must be fully satisfied before you can earn points from the next tier" | `--check Branch-Protection` over rulesets 22628467 and 23698884 (the active ones on `~DEFAULT_BRANCH`); 5 rulesets read by id | **4**, "branch protection is not maximal on development and all release branches" | T2 unmet: `strict_required_status_checks_policy=false` with no `merge_queue` rule, and `require_last_push_approval=false`. T3 (`gate`) and T4 code-owner review are met but earn nothing. T4 has 1 reviewer, not 2; T5 has `dismiss_stale_reviews_on_push=false` (declined by the owner, plan-2026-09-open-issues.md:140). `bypass_actors` reads `null` to this token, so admin enforcement is unknown. Finding 4. |
| Code-Review | "whether the most recent changes (over the last ~30 commits) have an approval … or if the merger is different from the committer"; "Review by bots … do not count" | `--check Code-Review` over main's last 30 commits; commits/{sha}/pulls; pulls/{n}/reviews | **0**, "Found 0/11 approved changesets" (doc-text reading also 0: 4 unreviewed human changesets, 8 bot) | 11 of 30 commits have no PR: 7 hpo-ledger row commits and 4 stamps pushed over the deploy key, the stamps touching `manifest.json` and the card. All 8 PRs are approved by a non-author; PR 4351 was approved only by hpo-approver[bot]. `stamp.py:61` names one bypass where two are in use. Finding 2. |
| Dangerous-Workflow | Untrusted code checkout: `pull_request_target`/`workflow_run` "in conjunction with an explicit pull request checkout"; script injection from untrusted context in inline scripts | `--check Dangerous-Workflow` over 20 files, 493 steps | **0** as the implementation reads it, "dangerous workflow patterns detected"; **10** on the text | The implementation's literal match (`ref` contains `github.event.pull_request`) flags `dependabot-automerge.yml:69`, which checks out `github.event.pull_request.base.sha`: the base, not the PR's code. Checkouts of the PR's own code: 0. Script-injection sites: 0. A false positive, not a gap against the text (non-finding; spelling the ref `github.sha` reads 10). |
| Token-Permissions | "permissions … set as read-only at the top level and the required write permissions … declared at the run-level" | `--check Token-Permissions` over 86 top-level and job blocks in 20 files | **0**, "detected GitHub workflow tokens with excessive permissions" | `release.yml:23-24` top-level `contents: write` (−10); `codeql.yml:134-136` top-level `security-events: write` (−1). Also against the text but not scored: `pages.yml:45-48` top-level `pages: write`, `id-token: write`. The other 17 files are clean: 8 with `{}` and 9 read-only at top. Finding 1. |
| Pinned-Dependencies | Dependencies "explicitly set to a specific hash" in Dockerfiles, shell scripts and GitHub workflows | `--check Pinned-Dependencies` over 156 `uses:`, 348 `run:` steps and 170 shell-script files | **10**, "all dependencies are pinned" | None against the text: 156/156 `uses:` are SHA-pinned or local; 22/22 download commands are pinned (19 `pip install --require-hashes`, 3 `npm ci`). Outside the text and implementation, and so no gap: container images by tag (`nightly-ha` `docker pull homeassistant/home-assistant:<tag>`, hassfest `ghcr.io/home-assistant/hassfest`) and `.github/actions/*`, which Scorecard does not scan (its one `uses:` is SHA-pinned). |
| CI-Tests | "looking for a set of CI-system names in GitHub CheckRuns and Statuses among the recent commits"; "only considers tests which run successfully" | `--check CI-Tests` over the head-commit check-runs and statuses of the 8 merged PRs | **10**, "8 out of 8 merged PRs checked by a CI test" | None. |
| SAST | "known GitHub apps such as CodeQL (github-code-scanning) … in the recent (~30) merged PRs, or the use of `github/codeql-action` in a GitHub workflow" | `--check SAST` over the same 8 PR heads' check-runs and 20 workflows | **10**, "SAST tool is run on all commits" | None: `github-advanced-security` ran successfully on 8/8; `codeql.yml` uses `github/codeql-action/analyze`. |
| Maintained | Not archived, older than 90 days; "at least one commit per week during the previous 90 days" | `--check Maintained` over repo.json, 30 commits and 30 issues | **10**, "30 commit(s) and 1 issue activity found in the last 90 days" | None. The repository is 120 days old at baseline. |
| Security-Policy | `SECURITY.md` in a well-known directory; links (6), free text (3), vulnerability/disclosure/timeline text (1) | `--check Security-Policy` over 12 candidate paths | **10**, "security policy file detected" | None against the scoring: one https link (the private advisory form), free text, 3 hits. The file promises no response time, which the 1-point criterion's "timelines" does not require. |
| Signed-Releases | Signature files (`*.minisig *.asc *.sig *.sign *.sigstore *.sigstore.json`) or `*.intoto.jsonl` "in the project's last five release assets"; immutable releases also count | `--check Signed-Releases` over the last 5 releases; attestations API for v10.4.22's tree digest | **0**, "Project has not signed or included provenance with any releases." | Each release carries only `heatpump_optimizer.zip`, and `immutable` is false. The Sigstore attestation exists (1) but only in GitHub's attestation store, with the tag tree as its subject, not the zip. Finding 3. |

Readings: 6 of the 10 checks at 10/10, and 4 below (Branch-Protection 4, Code-Review 0,
Token-Permissions 0, Signed-Releases 0). Dangerous-Workflow reads 0 only through the
implementation's false positive. No aggregate is computed.

Ranked changes (standard moved; cost):
1. Token-Permissions 0 → 10: top-level `permissions: {}`/`contents: read` in `release.yml`, and
   `security-events: write` moved to `codeql.yml`'s job. Cost: 4 changed lines, 0 s per merge.
2. Dangerous-Workflow (implementation) 0 → 10: spell `dependabot-automerge.yml:69`'s ref as
   `${{ github.sha }}` (the base on `pull_request_target`). Cost: 1 line, 0 s.
3. Signed-Releases 0 → 8: upload the attestation bundle as `<asset>.sigstore.json`. Turning
   on immutable releases instead gives 10. Cost: ~5 lines in `release.yml`, 0 s per merge,
   about 2 s per release.
4. Branch-Protection 4 → 8: `require_last_push_approval` plus strict checks or a merge queue.
   This is a ruleset change by the owner. Cost: one re-approval after any post-approval push,
   and one update-and-rerun cycle (the `gate` runtime) per PR that falls behind main.
5. Code-Review 0 → 10 would mean routing stamp and ledger commits through PRs: two auto-PRs
   per stamp or drain, against the recorded design of 0009 and 0011. The immediate change
   is a one-line correction to `stamp.py:61`.
