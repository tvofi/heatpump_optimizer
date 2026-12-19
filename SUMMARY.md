STATUS: FINAL

# R12 pre-intake finder — D13, slice 1 of 3 (seat D13-s1: steps M1 + M2)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Slice rule: `scopes.json` D13 `seats` = {s1,s2,s3}; index 0 (`s1`) leaves remainder k-1=0, so this seat owns s1 = steps **M1, M2** over `**` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D13-s1` → `M1+M2 - (any file: no file axis)`).

## Window and enumerator
- Window: `92d38ecb640bd462f2e19c0814d0f0b7df1ee692..20d2f3a9` (round-11 baseline to this baseline).
- Enumerator: `git log --first-parent --format=%H 92d38ecb..20d2f3a9` → **universe=665** first-parent commits; PR number from `/commits/<sha>/pulls` with `merge_commit_sha == sha` (`harness/fetch_window.py`) → **571 PR merges, api_failures=0**; the other 94 are single-parent commits (stamps). **examined=571 of 571** merges, every comment and review page of each (max 14 comments, max 15 reviews per PR; none over the 100-per-page cap).
- Exposure: GitHub API read (pulls, issue comments, reviews, commit-pulls) for the window; raw data in `harness/window.json.gz`.

## M1 — first-pass yield and rounds per merge (rule: D13.md output 1)
Verdict = issue comment or PR review whose trimmed body's first line matches `^Fix review:\s*(merge|blocked)`, ordered by timestamp (`harness/m1m2.py`).
- Merges carrying ≥1 verdict: **477 / 571**.
- First-pass yield (first verdict `merge`): **272 / 477 = 0.570**. One-round yield (single verdict, `merge`): 225/477 = 0.472.
- Rounds (verdicts per verdicted merge): **mean 2.067, max 14** (#4154, #3872); 986 verdicts; distribution 1:237, 2:129, 3:51, 4:24, 5:19, 6:5, 7:4, 8:1, 10:3, 11:1, 12:1, 14:2.
- Endpoint: 986 from `/issues/<n>/comments`, 0 first-line verdicts from `/pulls/<n>/reviews`; 984 by hpo-approver[bot], 2 by the owner account. Outside the grammar (first line `Fix review` not matching): 0; strict `VERDICT_RE` misses among them: 0.
- The repository's own instrument (`policy_lint.mjs --stats`) cannot compute this over the window (D13-k1-1, D13-k1-2); with the stamp skipped it reproduces these figures exactly (477/571, 272/477).

## M2 — verdict coverage by class (rule: D13.md output 2)
No parsable verdict: **94 / 571**. By title type (instrument's key) — record 39/45, ci 27/57, (untyped) 19/386, fix 3/11, build 2/9, policy 1/4, audit 1/6, hotfix 1/8, roster 1/5; all others 0. By author — hpo-author[bot] 92/563, dependabot[bot] 2/8.
| class | no verdict | exempting rule |
|---|---|---|
| record (delivery rows) | 39/45 | none in the tree (`delivery-status-tracking.md` carries no review exemption, though the comment at `policy_lint.mjs:3100-3102` says it does) |
| bot cycle: `ci: absorb main's measured self-test reads` | 26/34 | `.github/workflows/selftest-absorb.yml` header D2 (owner ruling 2026-11-29): merges on the job's mechanical review |
| bot cycle: dependabot | 2/8 | `.github/workflows/dependabot-automerge.yml` |
| fix and feature (group-id, `fix:`, untyped product titles, policy) | 15 carry the verdict embedded in an approval review (D13-k1-3); 8 others (#4264 #4247 #4250 #4253 #4260 #4257 #4248 #4006 untyped; plus ci #3926, roster #3836, audit #4182, hotfix #4268) carry none | none cited |

## Findings: 5 (findings.jsonl) — 4 medium, 1 low; 0 DX0.
1. D13-k1-1 stamp-subject `(#4291)` voids the whole `--stats` window (0 → 571 under perturbation).
2. D13-k1-2 one transient 5xx voids the window; `ghGet` never retries (observed live: HTTP 504 on /pulls/4323).
3. D13-k1-3 15 verdicts embedded in approval reviews read as "carried none", not reported outside the grammar (477 → 492).
4. D13-k1-4 class key puts 386/571 merges (275 group-id lanes) in `(untyped)`; brief's lane split not computable.
5. D13-k1-5 subject fallback counts the stamp as the window's 1 merge, 571 merge commits as 0.

## Non-findings (held)
- Pagination: no window PR exceeds 100 comments or 100 reviews (max 14 / 15), so `fetchWindow`'s single `per_page=100` page loses nothing at this window (`m1m2.py`: `prs_over_100_comments=[]`).
- Instrument vs independent count agree on the computable sub-window 62a4f29..20d2f3a9: 28/58 verdicted, yield 9/28, 43 verdicts (both).
- 640 comment/review bodies quote `Fix review: merge|blocked` past line 1; 615 of them sit on merges that already carry a first-line verdict (approval reviews citing it), correctly not counted twice; the other 25 are the 15 merges of D13-k1-3.
- Endpoint census: reviews endpoint is read; 0 first-line review verdicts is a fact of the window, not a blind spot.

## Harnesses (`harness/`, run from the baseline worktree root, origin/main at 20d2f3a9)
- `fetch_window.py` — live paginated fetch (prints `RESULT first_parent=665 merges=571 api_failures=0`).
- `m1m2.py window.json` — independent M1/M2 (reads `window.json.gz` when `window.json` is absent; prints the embedded-verdict count of D13-k1-3).
- `run_stats.sh [--perturb stamp-skip,retry,embedded,group-class,subject-fallback] [--fail-once <path>]` — drives `tools/policy/policy_lint.mjs --stats` offline through `stub/curl` serving `window.json.gz`.

## Coverage gaps
- M1 "rounds max" is not printed by `--stats` (mean is derivable from its lines, max is not); measured here by `m1m2.py` only — noted, not filed as a finding.
- Lead (D11/D5, not measured): the wave's merge gate reads "the newest `Fix review:` comment"; the 15 embedded verdicts of D13-k1-3 are in reviews at line 3, so whatever gate merged them did not read them by that rule.
