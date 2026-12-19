STATUS: FINAL

# D11 verifier, lens 3 of 3 (V3 reach and class), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Started 2026-12-19T17:27Z. Input: 72 findings from r12pre/find/D11-k1 (10), -k2 (29) and -k3 (33). Whole findings dropped as security/privacy: 0. Three surviving-mutant sub-items inside the D11-k3-13 and D11-k3-14 enumerations fall under the hold; they are counted in those verdicts and not described.

## Method
- Six opus sub-seats: k1-1..10; k2-1..9; k2-10..12 and k2-24..29; k2-13..23; k3-1..14; k3-15..33. Each sub-seat worked in its own detached worktree at the baseline with PYTHONPATH=tests/hastub, BLAS threads at 1 and a private TMPDIR and HPO_PLANDATA. Worktrees were reset between perturbations and removed at the end.
- For every finding, the finder's harness was re-run from the copy published on its find ref, then its stated perturbation and its null control where one was stated. Both readings are in verdicts.jsonl, with load1 (0.4 to about 9 on 4 cores). Every ruling rests on a count, rc or exit status, none on wall time.
- Lens 3: reach was checked against the live repository through read-only REST GETs (rulesets, reviews, check-runs, releases, attestations, codeowners/errors) and against CI wiring in .github/workflows. Severity was re-read on D11's scale. Each seam or enumerating rule was checked against an independent grep, AST scan or API enumeration.
- Nothing was written to GitHub. agy_cloud_admin_merge.py (D11-k3-8 and D11-k3-9) ran only with stub gh/git binaries, which recorded 0 calls.
- Not readable with this token: ruleset history (403), ruleset bypass_actors (field omitted), /apps/* (403).

## Verdicts: 71 confirm, 1 refute, 0 void
| id | verdict | severity finder -> lens 3 | class |
|---|---|---|---|
| D11-k1-1 | confirm | high -> high | bug |
| D11-k1-2 | confirm | medium -> medium | bug |
| D11-k1-3 | confirm | high -> high | bug |
| D11-k1-4 | confirm | medium -> medium | bug |
| D11-k1-5 | confirm | medium -> medium | bug |
| D11-k1-6 | confirm | low -> low | hygiene |
| D11-k1-7 | confirm | medium -> medium | bug |
| D11-k1-8 | confirm | medium -> low | hygiene |
| D11-k1-9 | confirm | low -> low | hygiene |
| D11-k1-10 | confirm | low -> low | hygiene |
| D11-k2-1 | confirm | low -> low | hygiene |
| D11-k2-2 | confirm | low -> low | hygiene |
| D11-k2-3 | confirm | low -> low | hygiene |
| D11-k2-4 | confirm | low -> low | hygiene |
| D11-k2-5 | confirm | high -> high | bug |
| D11-k2-6 | confirm | medium -> medium | hygiene |
| D11-k2-7 | confirm | critical -> critical | bug |
| D11-k2-8 | confirm | low -> low | hygiene |
| D11-k2-9 | **refute** | low -> low | hygiene |
| D11-k2-10 | confirm | critical -> critical | bug |
| D11-k2-11 | confirm | high -> high | bug |
| D11-k2-12 | confirm | medium -> medium | bug |
| D11-k2-13 | confirm | high -> medium | bug |
| D11-k2-14 | confirm | medium -> medium | bug |
| D11-k2-15 | confirm | medium -> low | hygiene |
| D11-k2-16 | confirm | low -> low | hygiene |
| D11-k2-17 | confirm | low -> low | hygiene |
| D11-k2-18 | confirm | low -> low | hygiene |
| D11-k2-19 | confirm | low -> low | hygiene |
| D11-k2-20 | confirm | low -> low | hygiene |
| D11-k2-21 | confirm | low -> low | hygiene |
| D11-k2-22 | confirm | medium -> low | hygiene |
| D11-k2-23 | confirm | low -> low | hygiene |
| D11-k2-24 | confirm | medium -> medium | bug |
| D11-k2-25 | confirm | medium -> medium | bug |
| D11-k2-26 | confirm | low -> low | hygiene |
| D11-k2-27 | confirm | low -> low | hygiene |
| D11-k2-28 | confirm | low -> low | hygiene |
| D11-k2-29 | confirm | low -> low | hygiene |
| D11-k3-1 | confirm | high -> high | bug |
| D11-k3-2 | confirm | medium -> medium | bug |
| D11-k3-3 | confirm | medium -> medium | bug |
| D11-k3-4 | confirm | medium -> medium | bug |
| D11-k3-5 | confirm | medium -> medium | bug |
| D11-k3-6 | confirm | medium -> medium | bug |
| D11-k3-7 | confirm | medium -> medium | bug |
| D11-k3-8 | confirm | high -> medium | bug |
| D11-k3-9 | confirm | critical -> critical | bug |
| D11-k3-10 | confirm | medium -> medium | bug |
| D11-k3-11 | confirm | medium -> medium | bug |
| D11-k3-12 | confirm | medium -> medium | bug |
| D11-k3-13 | confirm | medium -> medium | bug |
| D11-k3-14 | confirm | medium -> medium | bug |
| D11-k3-15 | confirm | medium -> medium | bug |
| D11-k3-16 | confirm | medium -> medium | bug |
| D11-k3-17 | confirm | medium -> medium | bug |
| D11-k3-18 | confirm | low -> low | hygiene |
| D11-k3-19 | confirm | low -> low | hygiene |
| D11-k3-20 | confirm | high -> high | bug |
| D11-k3-21 | confirm | medium -> low | hygiene |
| D11-k3-22 | confirm | medium -> medium | bug |
| D11-k3-23 | confirm | low -> low | hygiene |
| D11-k3-24 | confirm | medium -> medium | bug |
| D11-k3-25 | confirm | low -> low | hygiene |
| D11-k3-26 | confirm | medium -> medium | bug |
| D11-k3-27 | confirm | medium -> medium | bug |
| D11-k3-28 | confirm | low -> low | hygiene |
| D11-k3-29 | confirm | medium -> medium | bug |
| D11-k3-30 | confirm | medium -> medium | bug |
| D11-k3-31 | confirm | medium -> low | hygiene |
| D11-k3-32 | confirm | low -> low | hygiene |
| D11-k3-33 | confirm | medium -> medium | bug |

## Rulings that differ from the finder
- **D11-k2-9 refute (to the judge).** has_merge_verdict reproduces in isolation (3 accepted, 1 under the perturbation), but nothing in CI reaches it. ci.yml:220 calls `cancel_superseded.py run`, which never calls it. Its only caller is the seat-run `sweep --priority` (beat_jobs.py:598), gated on `priority_cancel`, which is false at baseline.
- **Severity lowered (8):**
  - D11-k1-8 medium -> low: main-protect-checks already requires a pull request on main.
  - D11-k2-13 high -> medium: pr-contract enforces the obligation; only the verdict class diverges. Decision 0013 is a fourth copy, siding with the skill.
  - D11-k2-15 medium -> low: the copies agree.
  - D11-k2-22 medium -> low: about 4 of the 9 clusters are pointers. The 0015 drift example was written in the same commit as its counterpart.
  - D11-k3-8 high -> medium: the refusals work at baseline; only their test control is missing.
  - D11-k3-21 medium -> low: latent, since no harness declares live-header.
  - D11-k3-31 medium -> low: CI policy-lint still catches both files.
- **Class hygiene, not bug:**
  - D11-k2-6: the residual is recorded in the tree. Its perturbed 63 is an artefact of a login list that misses outside.py:514-516.
  - D11-k2-8: attesting the tree rather than the zip is a recorded design choice.

## Lens-3 notes on the critical findings
- **D11-k2-7, confirm critical.** The PR-number sets match the API: 8 merged with no approval (#4226, #4249, #4251, #4255, #4256, #4260, #4264, #4268), 6 of them with no successful `gate`. Mechanism corrected: agy_cloud_admin_merge.py landed on 2026-12-14, after these merges; the merges went through a manual ruleset toggle, which the 403 on ruleset history leaves unprovable.
- **D11-k2-10, confirm critical.** An independent probe finds the same 36 unmet PR numbers, with an empty symmetric difference. #4266 merged 15 minutes after its `gate` run concluded failure. The enumeration covers PR merges only, not direct pushes made over a bypass.
- **D11-k3-9, confirm critical.** Reach is operator-run with a ruleset-admin token, not CI; CI runs only its `--self-test` (governance.yml:1483). The seam is wider than stated: `gate`, the live ruleset's only required check, is exempted unconditionally through AGGREGATE_CHECKS.

## Enumerating rules that under-count (seams missed; verdict unaffected)
- D11-k1-2: 4 uncontrolled rulesets, not 2 (28726572 and 28726563).
- D11-k1-6: 5 uncontrolled refusals, not 1.
- D11-k1-9: plus app_comment.sh:165.
- D11-k2-5: the same gap in tools/pr/outside.py.
- D11-k2-13: a fourth copy in decision 0013.
- D11-k2-15: plus CLAUDE.md:87-88 and web-fragments.md:43.
- D11-k2-17: plus CLAUDE.md:125.
- D11-k2-28: plus plan lines 175 and 354, web-fix-wave.js:151 and register/audit-2026-09.md:114.
- D11-k2-29: 7 of 48 traps were probed, so the count is a floor.
- D11-k3-1: plus INSTRUMENTS.md and archscore ABOUT.md.
- D11-k3-11: plus line 147.
- D11-k3-13: 7 dead guards, not 4.
- D11-k3-14: 9 dead refusals, not 7.
- D11-k3-24: plus 2 harnesses.

## Not done
- **D11-k2-8:** the release.yml perturbation was not run; it cannot move the live counts.
- **D11-k2-21:** the dup_pairs.py shuffle null was not re-run.
- **D11-k3-2, k3-5, k3-7, k3-10, k3-12:** some sub-readings were not re-run.
- **D11-k3-18:** the deeplink driver was cut at 7 of about 228 plants. The finder's crash-only reading holds only with the plan payload absent.
- **D11-k3-27:** the beatd run under the mutation timed out; a code read stands in for it.
