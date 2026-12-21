`tools/policy/policy_lint_envmatrix.mjs` `since-ref` shape sets `refs/remotes/origin/main` to `mainTip` and checks out `SHA` at `HEAD`, then invoked `policy_lint.mjs --record --since HEAD` as its empty-window null control. Whenever `HEAD` lags `origin/main` (for example `8178ae9f36` against `origin/main = 89df4c1b29`, or `89df4c1b29` against `80bd02f88e`), `HEAD..origin/main` is non-empty, so any merge on `origin/main` awaiting its `record/autofix` `dev/programme/delivery/<N>.md` row reddened the required `governance / env-matrix` check with `ERROR [record]` lines even though `governance / record` is non-required.

This change switches the `since-ref` empty-window probe from `--since HEAD` to `--since origin/main` (matching `policy_lint.mjs`'s `emptyWindow = mainRef()` invariant: `origin/main..origin/main` is empty by construction regardless of `HEAD`) and tightens the output check from `/RECORD: \d+ merged pull request/` to `/RECORD: 0 merged pull request/`. `tools/policy/policy_lint.mjs` and `governance / record` are unchanged.

Alternatives considered and rejected:
- Seeding a separate synthetic temp git repo for `okRef`: `policy_lint.mjs` derives `ROOT = path.resolve(HERE, '..', '..')` and takes no repo-root flag, so it would require copying `policy_lint.mjs`, `vendor/`, `counts.mjs`, disposition files, and fixtures into a parallel harness that can drift from the real tree.
- Setting `refs/remotes/origin/main` to `HEAD` in `badref`: keeps `HEAD..origin/main` empty only by forcing `HEAD === origin/main`, diverging from `policy_lint.mjs`'s own `emptyWindow = mainRef()` pattern and masking the PR-shape lag (`HEAD` behind `origin/main`).
- Suppressing `[record]` errors in `env-matrix` or weakening `policy_lint.mjs --record`: would blind `governance / record` or allow a non-empty window to pass silently.

`tools/policy/policy_lint_envmatrix.mjs` is `@tvofi`-owned in `.github/CODEOWNERS` (lines 166 and 233).

## Head

48dbeea2e4c8a5e557377a4bebe58c83151430ee (base `origin/main` `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`, checked 2026-12-21T22:20Z)

## Mutation proof

Driving the verbatim `since-ref` block from `tools/policy/policy_lint_envmatrix.mjs` against fresh clones:

- Mutant 1 (over-fire: `resolvesToCommit(ref)` returns `false` in `tools/policy/policy_lint.mjs`):
  - `FAIL  since-ref / a ref that DOES resolve over an empty window still measures, unmarked -- rc=2 (want 0) marker=true; refuse   since-ref             --record was given --since origin/main, which names no revision here, so \`git log origin/main..origin/main\` is fatal and the window could not be DERIVED; measuring nothing rather than printing a zero -- a zero`
- Mutant 2 (non-empty window count at `rc=0`: `RECORD: ${prs.length}` changed to `RECORD: 1` in `tools/policy/policy_lint.mjs`):
  - `FAIL  since-ref / a ref that DOES resolve over an empty window still measures, unmarked -- rc=0 (want 0) marker=false` (caught by `/RECORD: 0 merged pull request/`, which `\d+` would have passed)
- Mutant 3 (fix revert: `'--since', 'origin/main'` reverted to `'--since', 'HEAD'` on `HEAD=8178ae9f36`, `origin/main=89df4c1b29`):
  - `FAIL  since-ref / a ref that DOES resolve over an empty window still measures, unmarked -- rc=1 (want 0) marker=false; 4 ERROR line(s), first: ERROR   [record] dev/programme/plan-2026-09-open-issues.md: no disposition in the plan of record or the living handover for merged pull request #4802`

## Null control

- Baseline `80bd02f88e:tools/policy/policy_lint_envmatrix.mjs` `since-ref` arm on `HEAD=8178ae9f36`, `origin/main=89df4c1b29` (4 merges without delivery rows yet: `#4797`, `#4804`, `#4806`, `#4802`):
  - `FAIL  since-ref / a ref that DOES resolve over an empty window still measures, unmarked -- rc=1 (want 0) marker=false; 4 ERROR line(s), first: ERROR   [record] dev/programme/plan-2026-09-open-issues.md: no disposition in the plan of record or the living handover for merged pull request #4802`
- Patched `tools/policy/policy_lint_envmatrix.mjs` `since-ref` arm:
  - `HEAD=8178ae9f36`, `origin/main=89df4c1b29` (4 unrecorded merges ahead of `HEAD`): all 3 `since-ref` rows `ok`
  - `HEAD=89df4c1b29`, `origin/main=80bd02f88e` (missing `#4798` and `#4803` delivery rows ahead of `HEAD`): all 3 `since-ref` rows `ok`
  - `HEAD=80bd02f88e`, `origin/main=80bd02f88e` (even window): all 3 `since-ref` rows `ok`
- `policy_lint.mjs --record` enforcement unchanged: in a clone with `HEAD=8178ae9f36` and `origin/main=89df4c1b29`, `GITHUB_TOKEN=envmatrix-fixture-not-a-credential node tools/policy/policy_lint.mjs --record --since HEAD` still exits `1` with `TOTAL: 4 error(s) over 4 merged pull request(s)` (`#4802`, `#4806`, `#4804`, `#4797`), while `--since origin/main` exits `0` with `RECORD: 0 merged pull request(s) in origin/main..origin/main` and `TOTAL: 0 error(s) over 0 merged pull request(s)`.

## Figures

- `node --check tools/policy/policy_lint_envmatrix.mjs` -> exit 0
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (exit 0)
- `node tools/policy/policy_lint.mjs` -> `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/` (exit 0)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 80bd02f88e8a (a data-file read is not seen)` (exit 0)
- Verbatim `since-ref` block + `WHY_CASES` check (see Mutation proof and Null control): 2 of 2 `WHY_CASES` ok; 7 of 7 `since-ref` cases matched expected pass/fail. Full 6-shape `node tools/policy/policy_lint_envmatrix.mjs` was not completed locally because `GITHUB_TOKEN` is unset in this sandbox (so `pr / nothing skipped in a full clone` would skip `required-contexts` against the live ruleset); CI's `governance / env-matrix` job runs all 6 shapes with `GITHUB_TOKEN`.
- `git diff --stat origin/main...HEAD` -> `1 file changed, 9 insertions(+), 6 deletions(-)`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
