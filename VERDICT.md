Fix review: merge 6dc14ad891ec7ecaf1a8dd8756d500773fac6617

bus-nonce: 62db068cd0c6a75c37d3a353f46ae3e2
pending-ci: arch-score / arch-score, budget-raise-gate / budget-raise-gate, gate, governance / env-matrix, governance / instrument-self-tests, tests / closure-scope, tests / mutation, tests / nightly-status

Round: first review of #4259 (scope full; no reviewed head).

## Evidence

- Diff (three-dot from merge base cd983524fb): `tests/features_surface.py` (+33/-2) and the PR's own delivery row `dev/programme/delivery/4259.md`. No `custom_components/`, `www/`, VERSION, manifest, notes heading, claim file, golden, budget or closure change; the D12 matrix is not reached and env_drift has nothing to compare.
- `git merge-tree --write-tree origin/main 6dc14ad8`: exit 0 (tree f2af29ea), no conflict.
- Role contract current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Head at 6dc14ad: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` gives `ALL 658 FEATURE CHECKS (surface) PASSED`, including both new checks.
- Mutation proof, re-run by hand on `git archive` copies of the head (ev/mutant-*.txt, ev/mutants-summary.txt):
  - drop_placeholder_arm: 1 FAILED (predicate cases).
  - drop_no_word_arm: 3 FAILED (#3798 rule, predicate cases, CodeQL #74 timing/flag check).
  - Mutants of my own, beyond the body's: `\{\w*\}` (1 FAILED), `sub(..., count=1)` (2 FAILED), `return False` (4 FAILED, including both null controls).
  - Every mutant is killed by a check that fails because the predicate decides wrongly, which is the reason the fix gives.
- Reverting to the old regex, wrapped as a predicate, leaves all 658 checks passing. That is expected and declared in the body: the change is a behaviour-preserving rewrite. The finder's harness is the CodeQL `py/redos` query, not a local test, and the body says the timing check passes at the base.
- vacuous_probe (proto/vacuous-probe) at the head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Equivalence, re-derived independently:
  - Old `^[\s\W]*(\{\w+\}[\s\W]*)+$`.match against the new predicate: 0 mismatches over all 299 593 strings of length 0-6 over `{}a_ :é\n` (the body's L≤7 run of 2 396 745 strings was not repeated).
  - 0 mismatches over the 7 catalogue files' 11 830 strings, which matches the body's figures.
  - The body's argument also holds: brace-delimited `\w+` occurrences are disjoint and cannot fall inside a non-word run.
- Base timing re-measured: old regex on `"{{0}}"*5000` takes 0.0014 s and on the same plus `"x"` takes 0.0014 s. This agrees with the body's report of no backtracking in CPython `re`.
- The new 0.2 s bound in the timing check sits about 30x above the measured cost (≤0.007 s even under mutants).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- CI: `merge_train.py classify 6dc14ad8 --pr 4259` printed `WAIT 6dc14ad891ec7ecaf1a8dd8756d500773fac6617 pending: gate red: none` (rc 3) on every run from 20:50Z to about 21:30Z. The required checks were still queued at the end, so the verdict carries `pending-ci:`.
- CodeQL at this head (ev/codeql-python-job.log, ev/codeql-pr-check-annotations.json):
  - `codeql / Analyze (python)` did not analyse the PR. `codeql_scope.py stand-in` uploaded main's analysis 2383790106 (main 34f1196f9e2e) as the PR's python SARIF, under the C7b rule: a tests/ `.py` diff skips the python leg on a pull request, and the next main push analyses it.
  - The `CodeQL` check (github-advanced-security) is red with `1 new alert`: py/redos at tests/features_surface.py:3213, cols 51-58. Those columns are `[\s\W]*` in main's `_SP_ONLY_SLOTS` line. Line 3213 at the head is `_SP_SLOT = _sp_re.compile(r"\{\w+\}")`, which is 38 columns wide. The upload logs `Calculated fingerprint ... line 3213, but found existing inconsistent fingerprint`.
  - So the red is main's own alert carried by the stand-in onto a line this PR changed. It is not a result of this head's code.
  - `CodeQL` is not in `merge_train.py owed-reds` (tests / mutation, tests / typing, validate / validate-hacs), and classify reports `gate red: none`, so it is neither answered nor a block.
- The finder's harness (CodeQL py/redos) was not run at either end by this seat:
  - the code-scanning alerts API returns 403 here;
  - CI's python leg used a stand-in;
  - my local run of the CodeQL CLI py/redos query on the file at base and head was stopped by this session's auto-mode permission check, and I did not retry it.
- Judged by reading instead: the head's two regexes, `\{\w+\}` and `\w`, contain no nested or adjacent ambiguous quantifier for py/redos to report, and the flagged pattern is gone from the tree (no `[\s\W]` pattern left in tests/features_surface.py at the head; `_SP_ONLY_SLOTS` survives only as the prefix of the new `_SP_ONLY_SLOTS_CASES` table). The alert's closure is confirmed only by main's push analysis after the merge.
- Comms: seat_comms init, heartbeat loop and ckpt ran; the inbox had no commands.

## Findings

- Note: harness: CodeQL #74's closure was not measured at this head. The python leg was a stand-in of main's SARIF (codeql_scope.py C7b), and the seat could not run CodeQL. Main's next push analysis is the first run of the finder's harness on the fix. Carry: dismissed: by design under codeql_scope.py C7b; main's push analysis reads it after the merge
- Note: instrument: the stand-in SARIF puts main's alert on a line this PR rewrote, so the PR's `CodeQL` check reports a "new alert in code changed by this pull request" on a PR that removes that alert (a red with no cause in the head). Carry: dismissed: not a required context; codeql_scope.py states codescan_wait.py never counts a stand-in as the PR's alerts
