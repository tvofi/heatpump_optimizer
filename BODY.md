Fixes the five open code-scanning alerts (owner order 2026-12-17, group R11-HOTFIX-CODESCAN-1217), each at its root, none dismissed. All five sit in test or instrument code reading this repository's own files; nothing under `custom_components/` or `www/` moves, so no D12 matrix is owed.

- **#83 `py/incomplete-url-substring-sanitization`**, `tests/features_surface.py` R11-SCEN-COV-2: `"github.com/" in _url_gh` becomes `urlsplit(_url_gh)` with `scheme == "https"` and `hostname == "github.com"`, so it still checks that the manual-install link is a GitHub page, and now checks the host instead of a substring.
- **#78 `py/redos`**, `tools/audit/seat/seat_gen.py` `SESSION_RE`: `(?:[^\n]+/)*` and `(?:\S+/)*` nest a segment that can hold `/` inside a star, which is exponential. Concatenating two such segments gives another one, so each `X*` equals `X?`, and `X?` is unambiguous. The language is the same, and the only reader is `SESSION_RE.search` as a boolean, so every input gives the same answer. The self-test's two mutant sites (`seat_gen_selftest.py`) quote the pattern and now name the rewritten text.
- **#82 `py/redos`**, `dev/audit/rounds/round4/D11/standards_scorecard.py`: the write-block count is now `write_blocks_in`, a one-pass line parser. The `findall` it replaces rescanned forward from every `permissions:`, which is quadratic.
- **#80 `py/redos`**, `tests/entities.py` `_PT_PROG`: the script path must now start with `[\w./]`, so a `-` token can only be an option. The option tokens and the path are now disjoint.
- **#81 `py/redos`**, `tests/entities.py` nightly-ha spec regex: the continuation lines are `[ \t]+`-indented, so `\s+` no longer spans newlines between them.

Alternatives considered: dismissing #80/#81 as false positives (no superlinear input was found for either, see Figures). Not taken: the owner ordered fixes, and the disjoint forms are no harder to read. For #82, an anchored regex was also considered: any regex run by `findall` from each `permissions:` stays O(n²) on stacked indented `permissions:` lines, and the parser is O(n).

## Head

`92e16614a60a9949df44f3a7d69aa3790b598ac3`, on base `99d5cea938fce3eb7836ee9f6c272274def7d642` (origin/main at 2026-12-17T21:37Z).

## Mutation proof

`mutant_run.py --list` draws none of these lines (`tests/` and `dev/` are out of its draw, and `seat_gen.py:36` is a continuation line it refuses). Each one is hand-mutated in a `git archive` copy of the head:

- #78: `seat_gen.py` reverted to base. `codescan_1217_regex.py` rc=1: `TIME 78 new n=4000 s=>10.0`, `over_ceiling_new=1`. Head: rc=0, `TIME 78 new n=8000 s=0.0009`.
- #82: `write_blocks_in` body replaced by the original `re.findall` count. Harness rc=1: `TIME 82 new n=4000 s=1.0022`, `n=8000 s=3.7757`, `over_ceiling_new=1`. Head: rc=0, `n=8000 s=0.0076`.
- #83: production `install_url_for` changed to return `https://evil.example/github.com/{EXTERNAL_REPO}#installation`. `tests/features_surface.py` at head: rc=1, `FAIL R11-SCEN-COV-2`, `1 of 803 FEATURE CHECKS (surface) FAILED`. The same mutant at base: rc=0 (`ALL 803 ... PASSED`). The old substring check passed that URL.
- #78 self-test: before the site update, `seat_gen.py --self-test` read `62 checks, 2 failed` (`mutant session_re_antigravity` / `session_re_macos_helper: its site appears 0 times`). After it: `62 checks, 0 failed`.
- #80, #81: reverting either line leaves every check green. Neither original was measured superlinear, so no behavioural check can kill the revert. See `## Unpinned sites`.

## Unpinned sites

- `tests/entities.py` `_PT_PROG` (#80) and the nightly-ha `re.search` literal (#81): no behavioural kill exists, because their originals time linear (Figures). These sites are pinned by CodeQL's `py/redos` query in code scanning, which reopens the alert if the line is reverted. The domain change each makes is pinned by the harness's `CORPUS` classes. Carry: dismissed: pinned by code scanning, no in-tree killer exists for a static-only ambiguity

## Null control

All rows below come from `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py` at head. Each original is read at base by `git show` and AST, never copied:

- Real inputs give identical results at both ends: `REAL 78 inputs=99 matches_old=7 matches_new=7 mismatches=0`, `REAL 80 inputs=10187 matches_old=280 matches_new=280 mismatches=0`, `REAL 81 inputs=1 matches_old=1 matches_new=1 mismatches=0`, `REAL 82 inputs=20 matches_old=10 matches_new=10 mismatches=0`. A rule that broke a match would show `mismatches>0`, as the corpus rows below do on their stated classes.
- Time: the originals measured by the same ceiling give `over_ceiling_old=2` (#78 `n=18 s=2.9215`; #82 `n=8000 s=4.0240`). The rewrites give `over_ceiling_new=0`.

## Figures

All from `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py` at head `92e16614a6`, its `RESULT real_mismatches=0 corpus_unclassified=0 over_ceiling_old=2 over_ceiling_new=0`, rc=0. The rule behind each figure is in the harness docstring.

- Enumerated domain corpus per site (fixer step 8). Each mismatch falls in the stated domain change, and `unclassified` counts the rest:
  - `CORPUS 78 size=4665 mismatches=0`. Same language.
  - `CORPUS 80 size=400 mismatches=42 stated_class=42 unclassified=0`. A path beginning with `-`, which node and python read as an option.
  - `CORPUS 81 size=781 mismatches=27 stated_class=27 unclassified=0`. A blank or whitespace-only line inside the continued list.
  - `CORPUS 82 size=9331 mismatches=1095 stated_class=1095 unclassified=0`. Two cases: `write` on the line after its `<scope>:`, or an unindented line after a blank one. The original's `\s+` treated the blank line's newline as indentation and read that line as inside the block. A YAML block ends there, so the parser is right.
- Timings (seconds, each run in a forked child killed past 10 s):
  - #78: old n=14 0.0513, n=18 2.9215; new n=4000 0.0005, n=8000 0.0009.
  - #82: old n=4000 0.9488, n=8000 4.0240; new n=4000 0.0037, n=8000 0.0076.
  - #80: old 0.0007/0.0014, new 0.0007/0.0014 at n=2000/4000.
  - #81: old 0.0009/0.0024, new 0.0008/0.0024 at n=2000/4000.
  - #80 and #81 are linear before and after. A fuzz over pump strings of length ≤3 (alphabets `" \n-a.\t"` and `" \\\na;"`, 8 vs 16 repetitions) and stacked-start pumps found no superlinear input for either. Their alerts are CodeQL's static ambiguity claim, and the next code-scanning run is the authority on whether they close.
- Scoped gate, `tests/closure.py select --diff 99d5cea938`: `MODE: SCOPED -- 4 script(s) run`. Results: `tests/doc_claims.py` `ALL 473 checks PASSED`, `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `tests/features_surface.py` `ALL 803 FEATURE CHECKS (surface) PASSED`, `tests/entities.py` `ALL 3135 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tools/audit/seat/seat_gen.py --self-test`: `62 checks, 0 failed`. `tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`. `tools/pr/ci_predict.py`: no red predicted.
- The scorecard's own run (`standards_scorecard.py`) is not executable in the tree, at base or at head: it imports `d11lib`, which lives at `tools/audit/round4/D11/d11lib.py` and is not beside it, and its docstring names that old path. The harness therefore reads `write_blocks_in` by AST.

## Red checks

none

## Forward-carry

none

## Friction

fixer.md: unclear: mutant_run.py refuses LINE_REVERT on every site of this diff (tests/ and dev/ are outside its draw, and seat_gen.py:36 is a continuation line), so every proof here is a hand mutant. Carry: dismissed: the contract's HAND-OWED clause covers it
standards_scorecard.py: stale: the round-4 harness cannot run in the tree (d11lib is not beside it, and its COMMAND names tools/audit/round4/D11/), so its own run could not be made as the brief asked. Carry: dismissed: round-4 evidence outside this hotfix; the touched function runs in the new harness

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
