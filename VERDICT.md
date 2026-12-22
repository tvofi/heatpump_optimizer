Fix review: blocked ddc487de1fc44e7cef3e80e6a97f2766c0cd3554 code-defect: quadratic backtracking (ReDoS) in co-author-trailer
bus-nonce: 4a48dfe3ffb4bc282aa344db001aa3e3

Round: 1 (full adversarial review, detached worktree at `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`).

## Blocking defect

- `co-author-trailer` in both `tools/audit/seat/ref_privacy.py:376-379` and `tools/policy/policy_lint.mjs:7458-7461` introduces quadratic backtracking (ReDoS) on whitespace following the trailer colon. The outer `[ \t]*` right before `(?:` overlaps with `[^\r\n\u2028\u2029]*` in the `_TOOL_EMAIL` / `ATTRIB_TOOL_EMAIL` alternative, so every `(i, j)` split of spaces or tabs runs all four email subpatterns.
  Carry: dismissed: blocking defect on this PR; fix in this branch before merge.
- Measured scaling (trailer prefix constructed dynamically):
  - `origin/main` Python regex, `n=50000` spaces: `1.71 ms`
  - HEAD Python, `n=100`: `21.43 ms`; `n=200`: `118.43 ms`; `n=400`: `441.64 ms`; `n=800`: `2696.62 ms`
  - HEAD Python, `n=800` spaces + `'x'`: `1990.56 ms`; `n=800` spaces + `'a@b.com'`: `3298.52 ms`; `n=800` tabs: `2372.36 ms`; `n=800` spaces + `'\nnext line'`: `2315.87 ms`; `' a'` + `n=800` spaces: `2.96 ms`
  - HEAD Python, `n=50000` spaces: hung >20m until cancelled
  - HEAD JS (warmed), `n=200`: `1.94 ms`; `n=400`: `0.83 ms`; `n=800`: `3.15 ms`; `n=1600`: `14.94 ms`; `n=3200`: `81.14 ms`; `n=6400`: `1196.75 ms`
  Carry: dismissed: evidence, not a finding
- Both `ref_privacy.py` (push guard, `plan_public.py`, `delivery_row.sh`) and `policy_lint.mjs` (`pr-contract`) evaluate untrusted commit messages, comment bodies, and PR bodies with this regex.
  Carry: dismissed: evidence, not a finding
- Minimal fix verified in both engines (preserves matched language, drops `50000`-space runtime from >20m hang to linear): move `[ \t]*` from before `(?:` into the first two alternatives only, leaving `:` directly followed by `[^\r\n\u2028\u2029]*` in the email branch (`ref_privacy.py:376-379` and `policy_lint.mjs:7458-7461`), and add a linear-time regression probe (for example `n=4000` spaces and tabs) to the self-tests.
  - Verified Python candidate fix: `n=800`: `0.97 ms`; `n=1600`: `1.90 ms`; `n=3200`: `5.21 ms`; `n=50000`: `98.77 ms`; `n=800` spaces + `'a@b.com'`: `1.31 ms`; `n=3200` spaces + `'a@b.com'`: `4.47 ms`; M12 semantic suite `red=[]`.
  - Verified JS candidate fix: `n=800`: `6.70 ms`; `n=1600`: `2.55 ms`; `n=3200`: `0.14 ms`; `n=6400`: `0.22 ms`; `n=50000`: `1.42 ms`.
  Carry: dismissed: evidence, not a finding

## Non-blocking coverage notes

- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:312` (`policy_lint.mjs:7403`): `GPT-[0-9]+(?![A-Za-z0-9_])` rejects alphanumeric model suffixes like `GPT-4o` when no vendor email is present.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.
- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:315-318,338-346` (`policy_lint.mjs:7405-7407,7424-7431`): a hyphenated `github-` prefixed bot login variant is absent from `_TOOL_BOT_NAME`, `_TOOL_EMAIL_EXPLICIT`, and `_TOOL_EMAIL_GH_NOREPLY`.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.
- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:323-330` (`policy_lint.mjs:7411-7417`): `_TOOL_EMAIL_VENDOR` misses model-suffixed local parts (such as `-opus-4-6`) and the short product prefix preceding `-coder`.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.
- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:382` (`policy_lint.mjs:7464`): `generated-footer` allows optional `[` only, missing Markdown emphasis delimiters (`*`, `_`, backtick) around a tool name.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.
- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:372-374,381-387` (`policy_lint.mjs:7454-7456,7463-7469`): `session-trailer` and `generated-footer` omit several tool names already listed in `_TOOL_NAME`.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.
- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:378` (`policy_lint.mjs:7460`): `_AMBIG_TOOL` lookahead misses parenthesized qualifiers like `(AI)` and hyphenated `-Bot`.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.
- `Note: coverage-gap: tools/audit/seat/ref_privacy.py:348` (`policy_lint.mjs:7433`): leading lookbehind `(?<![A-Za-z0-9._+-])` skips plus-tagged vendor local parts such as `prefix+<tool>@<vendor>`.
  Carry: dismissed: non-blocking coverage gap; optional follow-up or repair alongside the ReDoS fix.

## Verification results

- RESULT role-currency: `git diff a8912b46825f...origin/main -- dev/governance/roles/` empty (current)
- RESULT merge-tree: `488b7075648337d3c3a160940884ce0b2e7d1d41` (clean against `origin/main`)
- RESULT codeowners: 0 changed paths match `.github/CODEOWNERS`
- RESULT version-files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md` untouched
- RESULT live-checks: 67/68 `SUCCESS` or `SKIPPED`; non-required `tests / graders-head-copy` `CANCELLED` (`.github/workflows/tests.yml:1170,1677`, `timeout-minutes: 10`)
- RESULT ref-privacy-self-test: `153 checks, 0 failed`
- RESULT ref-privacy-check: `34 file(s) with a push site, 13 guarded, 380 line(s) added since a8912b46825f judged, 0 refused`
- RESULT agreement: `pair attribution: 2 readers, 445 items, 0 divergent`; `RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=48.7`; `AGREEMENT ok`
- RESULT agreement-self-tests: `agreement_py self-test: 7 checks, 0 failed`; `SELF-TEST 233 of 233 probes held`
- RESULT cross-engine-parity: `TOTAL=126 DIVERGES=0` (line separators, Unicode folding, lookalikes, bots, edge cases); `scanned=1000 hits=0` on last 1000 commits
- RESULT mutation-proof: `mutant_run.py` killed `ref_privacy.py:306 STMT_DEL` and `ref_privacy.py:338 STMT_DEL` (baseline 27.8s, per-mutant timeout 83s); in-memory semantic mutants M2, M3, M4, M5, M7, M8, M9, M10, M11 each turned their targeted P805 predicate red against HEAD `red=[]`
- RESULT head-recheck: live PR #4834 head remained `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554` (base `d7de0b05fb22349f9b7c58a4119450266cc92116`, `MERGEABLE`, `BLOCKED`)
- RESULT heavy-runs: cited from CI (`governance / policy-docs`, `governance / instrument-self-tests`, `tests / fast (3.14, 1/4..4/4)`, `gate` all `SUCCESS`)
- RESULT env-drift: skipped (no golden or card fixtures changed)
- RESULT evidence: `evidence/review.txt`
