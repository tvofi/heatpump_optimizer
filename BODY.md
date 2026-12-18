Fixes the five open code-scanning alerts (owner order 2026-12-17, group R11-HOTFIX-CODESCAN-1217), each at its root, none dismissed. All five sit in test or instrument code reading this repository's own files; nothing under `custom_components/` or `www/` moves, so no D12 matrix is owed.

- **#83 `py/incomplete-url-substring-sanitization`**, `tests/features_surface.py` R11-SCEN-COV-2: `"github.com/" in _url_gh` becomes `urlsplit(_url_gh)` with `scheme == "https"` and `hostname == "github.com"`, so it still checks that the manual-install link is a GitHub page, and now checks the host instead of a substring.
- **#78 `py/redos`**, `tools/audit/seat/seat_gen.py`: `SESSION_RE` is gone. `is_session(command)` parses the command as strings: the first word's last path segment must fullmatch the flat `_SESSION_NAME` alternation, or the command must be a binary inside an absolute `Antigravity.app/Contents/` bundle (`_dirs`, `_app_binary`). The first rewrite (`X*` to `X?`) was still flagged at `ecf6a934`, on `(?:\S+/)?` (pump `!/`). Its only callers are `session_pid` and `lock`. The self-test's mutant sites now name the new lines, and one mutant was added (`session_app_named`).
- **#82 `py/redos`**, `dev/audit/rounds/round4/D11/standards_scorecard.py`: the write-block count is now `write_blocks_in`, a one-pass line parser. The `findall` it replaces rescanned forward from every `permissions:`, which is quadratic.
- **#80 `py/redos`**, `tests/entities.py`: `_PT_PROG` is gone. `_pt_progs(run)` splits `run` into words, skips the `-x` options after each `node`/`python`/`python3` word, and matches the next word against `_PT_PROG_PATH`, which has one quantifier. The first rewrite (`[\w./]` first char) was still flagged at `ecf6a934`, on `(?:\s+-\S+)*` (pump `!\x7f-`).
- **#81 `py/redos`**, `tests/entities.py`: the nightly-ha `re.search` is gone. `_nha_spec_lines(scope)` walks the lines after the `git diff --quiet` marker: each continuation is one indented word plus ` \\`, the last is one word plus `; then`, and the next line must be an indented `echo "nightly_ha=false"`. It has no regex. The first rewrite (`[ \t]+` indent) was still flagged at `ecf6a934`, on `(?:[ \t]+\S+ \\\n)*` (pump `\t\x7f! \\\n`).

Why CodeQL's model no longer applies: `py/redos` reports a regex in which a repeated sub-pattern can match one span two ways, which needs a quantifier inside a quantified group. No regex left at the three sites has one. `codescan_1217_regex.py`'s `NESTED` rows parse every regex each site's implementation compiles with `re._parser` and count repeats inside repeats: `nested=0` at this head, `nested=11` at `ecf6a934` (78: 7, 80: 2, 81: 2).

Alternatives considered: dismissing #80/#81/#78-rewrite as false positives (Python's `re` is linear on all three CodeQL pumps, see Figures). Not taken: the owner ordered fixes. Disjoint regexes were tried first, and CodeQL flagged them anyway. Possessive or atomic groups (`*+`, `(?>…)`, Python 3.11+) were not taken: whether CodeQL's model reads them is unverified. A string parse leaves the model nothing to flag. For #82, an anchored regex was also considered: any regex run by `findall` from each `permissions:` stays O(n²) on stacked indented `permissions:` lines, and the parser is O(n).

## Head

`c632b0418f43c24345ca3f2449fd37fdb0006772` (one commit on `0a161d80d4bbdfd343d39edfeb369f4c87f719df`; merge base `99d5cea938fce3eb7836ee9f6c272274def7d642`). Repairs at this head:

- CodeQL check-run 154864437233 at `0a161d80` (2 high, `tests/entities.py:33739`, `tools/audit/seat/seat_gen.py:36`) did not analyse this PR's code. Job 154864166172 (`codeql / Analyze (python)`, run 50213414791) checked out merge `7f855a02`, ran `codeql_scope.py stand-in` and printed `codeql_scope: python: stand-in is analysis 2429846093 at the base commit`, then uploaded that SARIF. `upload-sarif` warned `Calculated fingerprint ... for file tests/entities.py line 33739, but found existing inconsistent fingerprint` and the same for `seat_gen.py line 36`, `tests/entities.py line 41059`, `standards_scorecard.py line 114` and `features_surface.py line 5651`: the base's five alerts, at the base's line numbers, re-read against this PR's files. Each annotation quotes the base's regex at that line (`git show 99d5cea938:tests/entities.py | sed -n 33739p` prints `_PT_PROG = re.compile(r"(?:^|\s)(?:node|python3?)(?:\s+-\S+)*\s+...`; `seat_gen.py` line 36 prints the `^/(?:[^\s/]+/)*(?:Google\s+)?Antigravity\.app/...` arm). Both lines are ones this PR changed, so GitHub counts them as new alerts in changed code. No rewrite of these matchers can clear that red while the python leg stands in; this head makes no matcher change.
- `dev/audit/harnesses/codescan_1217_regex.py`: CodeQL's pumps for #78 #80 #81 now run at `PUMP_N = 50_000` repetitions, with `x7f` read both as DEL and as the letters, against `PUMP_CEIL_S = 0.1`.

`0a161d80d4bbdfd343d39edfeb369f4c87f719df` merges the authored code head `8956f661472c4a3426ccb1568499a6705ada36fe`.

`8956f661472c4a3426ccb1568499a6705ada36fe` (one commit on `61cd74d545bbf1a980e0547be27088f1aeb75947`; merge base `99d5cea938fce3eb7836ee9f6c272274def7d642`). Repairs at this head:

- `governance / instrument-self-tests` (run 50198678370, job 154815799692) was red on `ci_predict self-test: 5 failed`. Every failing case printed `AGREEMENT UNREGISTERED "claude|[Aa]ntigravity|[Aa]ntigravity-(?:ide|cli|server|agent)" in tools/audit/seat/seat_gen.py, tools/audit/seat/seat_gen_selftest.py`. This diff caused it: the `session_re_antigravity` mutant site in `seat_gen_selftest.py` quoted `_SESSION_NAME = re.compile(r"claude|…`, and `agreement.mjs`'s `PY_RE` read that quote as a second copy of the grammar. The mutant's old and new text now start at the literal (`r"claude|…`), with no `re.compile(` before it. It still has exactly one site in `seat_gen.py` and still replaces the alternation with `r"claude")`, so it mutates the same thing. Registering the grammar in `SHARED_GRAMMARS` was not taken: a mutant table is not a second reader of the grammar, so an entry would record a concept that does not exist.
- The CodeQL check's two annotations at `61cd74d5` (`tests/entities.py:33739`, `tools/audit/seat/seat_gen.py:36`) are not analyses of this code. In that run `codeql / Analyze (python)` printed `codeql scope for python: skip`, because `tools/pr/codeql_scope.py` `decide()` skips every leg when no changed file is under `custom_components/` or `.github/` ("the next push to main analyzes it"). Their messages are CodeQL's pumps for the `ecf6a934` literals: `_PT_PROG`'s `(?:\s+-\S+)*` (pump `node\t-` + `!x7f-`) and `SESSION_RE`'s `(?:\S+/)?` (pump `/Antigravity.app/Contents/` + `!/`). At `61cd74d5` and at this head, line 33739 is `_PT_PROG_PATH = re.compile(r"[\w./][\w./-]*\.(?:mjs|py)")`, with no group, and `seat_gen.py:36` is `_APP = "Antigravity.app/Contents/"`, which is not a regex. The rewrite from the prior round stands: no code change.

Earlier heads:

`61cd74d545bbf1a980e0547be27088f1aeb75947` merges the authored code head `5d16784756b8daf941b459af4d0a816eacb67767`.

`703ec6d70c3a112912d557b4057b2ad3d3e7130e` merges the authored code head `5d16784756b8daf941b459af4d0a816eacb67767`.

`db8691e7acab11f0f187c60a73a8123e8749c12a` merges the authored code head `5d16784756b8daf941b459af4d0a816eacb67767`.

`5d16784756b8daf941b459af4d0a816eacb67767` (one commit on `ecf6a9340e729cdb9aaa868eec7ffad7196acab3`, merge base `99d5cea938fce3eb7836ee9f6c272274def7d642`; `git merge-tree --write-tree origin/main HEAD` clean at origin/main `d04a1285eaab`, 2026-12-18T00:40Z). Repairs for the reviewer's block at `ecf6a934` (probe/rev-4335-ec503eae):

- #78, #80, #81: each flagged regex is replaced by a string parse, as above. Every result matches the `ecf6a934` rewrite (`PREV … prev_mismatches=0`).
- `dev/audit/harnesses/codescan_1217_regex.py`: new `NESTED` rows (the structural property), `PREV` rows (tree vs the `ecf6a934` literals over corpus and real inputs), CodeQL's three pumps in each corpus and timed at n=8000, seam tokens for each parse, and #81's stated class widened to indentation holding `\r`/`\v`. The widening is needed because the first rewrite's `[ \t]+` stopped reading those as indentation, and the new tokens expose it.
- #82 residual: CORPUS 82 gains `permissions: read-all\n` and `c: write\n`, which kill M2c and M2d.

## Mutation proof

`mutant_run.py --list` draws none of these lines (`tests/` and `dev/` are out of its draw, and `seat_gen.py:36` is a continuation line it refuses). Each one is hand-mutated in a `git archive` copy of the head:

- #78: `seat_gen.py` reverted to base. `codescan_1217_regex.py` rc=1: `TIME 78 new n=4000 s=>10.0`, `over_ceiling_new=1`. Head: rc=0, `TIME 78 new n=8000 s=0.0009`.
- #82: `write_blocks_in` body replaced by the original `re.findall` count. Harness rc=1: `TIME 82 new n=4000 s=1.0022`, `n=8000 s=3.7757`, `over_ceiling_new=1`. Head: rc=0, `n=8000 s=0.0076`.
- #83: production `install_url_for` changed to return `https://evil.example/github.com/{EXTERNAL_REPO}#installation`. `tests/features_surface.py` at head: rc=1, `FAIL R11-SCEN-COV-2`, `1 of 803 FEATURE CHECKS (surface) FAILED`. The same mutant at base: rc=0 (`ALL 803 ... PASSED`). The old substring check passed that URL.
- #78 self-test: before the site update, `seat_gen.py --self-test` read `62 checks, 2 failed` (`mutant session_re_antigravity` / `session_re_macos_helper: its site appears 0 times`). After it: `62 checks, 0 failed`.
- #78, #80, #81 reverted to the `ecf6a934` regex: the tree at `ecf6a934` with this head's harness gives `RESULT nested=11 …`, rc=1. The harness falls back to a site's pattern literal when its function is gone, so a revert reads `nested>0`.
- Hand mutants of the parses, each in a copy of the working tree, harness rc=1 each: `seat_gen` `i >= 2` to `i >= 1` (`prev_mismatches=20`, first `'/Antigravity.app/Contents/Frameworks//MacOS//'`); `(bool(where) or not slash)` to `True` (`prev_mismatches=40`); `_pt_progs` dropping `len(words[j]) > 1` (`prev_mismatches=92`, first `'node - a.py.x'`); `_nha_spec_lines` dropping the echo-indent test (`prev_mismatches=122`).
- #82 M2c (`permissions:\s*$` to `permissions:`): harness rc=1, `CORPUS 82 … unclassified=1658`, first `'permissions: read-all\n  c: write\n'`. M2d (`\s+\S+:` to `\s*\S+:`): rc=1, `unclassified=1475`, first `'permissions:\nc: write\n'`. Both read rc=0 on the `ecf6a934` corpus (reviewer's verdict).
- `seat_gen.py --self-test` at this head: `63 checks, 0 failed`. That covers each mutant site (`session_re_antigravity`, `session_re_macos_helper`, `session_app_named`, `lock_no_command_match`, `lock_own_pid`, `session_ppid`) killed by its named case. Before the site update it read `62 checks, 5 failed` (`its site appears 0 times`).

## Unpinned sites

none: #80 and #81 are now pinned in the harness, by `NESTED` (a revert reads `nested>0`) and by the `PREV` comparison (a parse mutant reads `prev_mismatches>0`, Mutation proof). The earlier claim that they were "pinned by CodeQL's py/redos query" is withdrawn: that query fired on the rewrite too, so it could not tell a revert from a fix.

## Null control

All rows come from `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py` at this head. BASE and PREV are read by `git show` and AST, never copied.

- Structure: `nested=0` here against `nested=11` on the `ecf6a934` tree (Mutation proof). `NESTED 82` reads 0 at both ends.
- Behaviour: `prev_mismatches=0` here against 20, 40, 92 and 122 under the four parse mutants (Mutation proof).
- Time: the originals measured by the same ceiling give `over_ceiling_old=2`. The rewrites and the three CodeQL pumps give `over_ceiling_new=0`.

## Figures

Harness output at `5d16784756b8daf941b459af4d0a816eacb67767`, rc=0 (the rule behind each row is in the harness docstring):

```
NESTED 78 regexes=1 nested=0
NESTED 80 regexes=1 nested=0
NESTED 81 regexes=0 nested=0
NESTED 82 regexes=2 nested=0
REAL 78 inputs=116 matches_old=7 matches_new=7 mismatches=0
REAL 80 inputs=10187 matches_old=280 matches_new=280 mismatches=0
REAL 81 inputs=1 matches_old=1 matches_new=1 mismatches=0
REAL 82 inputs=20 matches_old=10 matches_new=10 mismatches=0
CORPUS 78 size=30133 mismatches=0 stated_class=0 unclassified=0
CORPUS 80 size=11558 mismatches=42 stated_class=42 unclassified=0
CORPUS 81 size=8209 mismatches=93 stated_class=93 unclassified=0
CORPUS 82 size=37449 mismatches=2742 stated_class=2742 unclassified=0
PREV 78 inputs=30249 prev_mismatches=0
PREV 80 inputs=21745 prev_mismatches=0
PREV 81 inputs=8210 prev_mismatches=0
TIME 78 old n=14 s=0.0553
TIME 78 old n=18 s=2.5108
TIME 78 new n=4000 s=0.0005
TIME 78 new n=8000 s=0.0008
TIME 80 old n=2000 s=0.0005
TIME 80 old n=4000 s=0.0011
TIME 80 new n=2000 s=0.0009
TIME 80 new n=4000 s=0.0017
TIME 81 old n=2000 s=0.0009
TIME 81 old n=4000 s=0.0024
TIME 81 new n=2000 s=0.0005
TIME 81 new n=4000 s=0.0011
TIME 82 old n=4000 s=0.8357
TIME 82 old n=8000 s=3.2680
TIME 82 new n=4000 s=0.0030
TIME 82 new n=8000 s=0.0055
TIME 78 pump n=8000 s=0.0009
TIME 80 pump n=8000 s=0.0000
TIME 81 pump n=8000 s=0.0024
RESULT nested=0 real_mismatches=0 corpus_unclassified=0 prev_mismatches=0 over_ceiling_old=2 over_ceiling_new=0
```

- Corpora are enumerated over each site's delimiter alphabet, plus seam tokens for each parse and CodeQL's pumps at n ∈ {1,2,3,8}, with `x7f` read both as DEL and as the letters. Mismatches against BASE fall in each site's stated class: #80 a path beginning with `-`; #81 a blank or whitespace-only line, or `\r`/`\v` indentation; #82 `write` on the line after its `<scope>:`, or an unindented line after a blank one.
- `NESTED` counts, per site, the repeats (`*` `+` `?` `{m,n}`) whose body holds another repeat, in every regex literal the site's tree implementation passes to `re`. Run on the `ecf6a934` tree it reads 78 `nested=7`, 80 `nested=2`, 81 `nested=2`, 82 `nested=0`.
- Scoped gate, `tests/closure.py select --diff 99d5cea938`: `MODE: SCOPED -- 4 script(s) run` (`doc_claims`, `entities`, `features_surface`, `harness_headers`). Results at this head: `tests/doc_claims.py` `ALL 473 checks PASSED`, `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `tests/entities.py` `ALL 3135 ENTITY CHECKS PASSED`, `tests/features_surface.py` `ALL 803 FEATURE CHECKS (surface) PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tests/closure.py no-copies`: `no test file defines a symbol production also defines`. `tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`. `vacuous_probe.py`: `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- The scorecard's own run (`standards_scorecard.py`) is not executable in the tree, at base or at head: it imports `d11lib`, which lives at `tools/audit/round4/D11/d11lib.py` and is not beside it. The harness therefore reads `write_blocks_in` by AST.

Re-taken at `8956f661` (2026-12-18, origin/main `edecd2c82e02`):

- `node tools/policy/agreement.mjs`: `RESULT divergent=0 unregistered=0 dead=0 refused=7`. Null control, the same command with the commit stashed (tree `61cd74d5`): `UNREGISTERED "claude|[Aa]ntigravity|…" in tools/audit/seat/seat_gen.py, tools/audit/seat/seat_gen_selftest.py`, `unregistered=1`. The 7 `refused` are `no --py-json FILE` arms, and the merge base reads `refused=7` too.
- `python3 tools/pr/ci_predict.py --self-test`: `ci_predict self-test: 0 failed`, rc=0. Null control, the same command in a worktree at `61cd74d5`: `ci_predict self-test: 5 failed`, rc=1, matching CI's job 154815799692.
- `python3 -I tools/audit/seat/seat_gen.py --self-test`: `seat_gen self-test: 63 checks, 0 failed`, with `mutant session_re_antigravity` still killed by `session_pid: finds antigravity host binary`.
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py` (sha1 `4f470948c0b11abb4513326431541a8b967a17b2`): `NESTED 78/80/81/82 nested=0`, `RESULT nested=0 real_mismatches=0 corpus_unclassified=0 prev_mismatches=0 over_ceiling_old=2 over_ceiling_new=0`, rc=0. CodeQL's pumps on the tree: `TIME 78 pump n=8000 s=0.0011`, `TIME 80 pump n=8000 s=0.0001`. The null control is the old pattern under the same ceiling: `TIME 78 old n=18 s=2.4396` (exponential). For #80, CPython's `re` timed the `ecf6a934` and base `_PT_PROG` flat on CodeQL's pump too (n=8, 12, 16, 20, all under 0.0001 s). So for #80 no timing test can fail on the old pattern, and the proof is structural: `NESTED 80` reads 2 at `ecf6a934` and 0 here.
- `python3 -I tools/ci/selftest_scope.py select --base 99d5cea938`: selects every step, including `seat-gen` and `ci-predictor`, which were run above. The rest are left to CI's instrument-self-tests.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.

- At `c632b041`, `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py` (blob sha1 `18a634a39ced66af0081aa9e7c61881cd50c6733`), rc=0: `TIME 78 pump x='\x7f' n=50000 s=0.0045`, `x='x7f' s=0.0059`; `TIME 80 pump` `0.0002`, `0.0004`; `TIME 81 pump` `0.0154`, `0.0140`; `RESULT nested=0 real_mismatches=0 corpus_unclassified=0 prev_mismatches=0 over_ceiling_old=2 over_ceiling_new=0`. Null control, the base's literals compiled from `git show 99d5cea938:<file>` on the same 50k pump plus `!`: #78's (`seat_gen.py` line 36's `re.compile`) `.search` was killed by `timeout 20` (rc=124); #80's `_PT_PROG.findall` took 0.0050 s, so CPython does not backtrack on #80's pump and its proof stays structural (`NESTED 80`).
- At `c632b041`, `tests/closure.py select --diff 99d5cea938` printed `MODE: SCOPED -- 4 script(s) run, 38 scoped out`; each run with `PYTHONPATH=tests/hastub`, rc=0: `tests/doc_claims.py` (`ALL 473 checks PASSED`), `tests/entities.py` (`ALL 3135 ENTITY CHECKS PASSED`), `tests/features_surface.py` (`ALL 803 FEATURE CHECKS (surface) PASSED`), `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`). `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` rc=0; `vacuous_probe.py` `PASS -- 0 changed production file(s)`; `mutation_table.py --pin-killed --base origin/main` `PIN KILLED: nothing to pin`.
- CodeQL CLI: auto mode refused the local `codeql database analyze` run of `python-security-and-quality.qls` over the four alert files at base and head, so no CLI output is recorded.
- Alerts #81 (`tests/entities.py:41059` at base, `_nha_spec_m = re.search(...)`), #82 (`standards_scorecard.py:114`, the `permissions:` `findall`) and #83 (`features_surface.py:5651`, `"github.com/" in _url_gh`): each base line is gone at this head (`git diff 99d5cea938...HEAD` removes it); their replacements are the `_nha_spec_lines` line walk, `write_blocks_in` and `urlsplit` host check (`NESTED 81/82 nested=0`; #83 holds no regex).

## Red checks

- `governance / instrument-self-tests` (run 50198678370, head `61cd74d5`): this diff caused it. It is repaired at `8956f661` (Head). A cheaper detector exists: `node tools/policy/agreement.mjs`, offline, about 0.2 s, which `prepr.sh` already runs. The previous round did not run it after editing the mutant table. Its standing cost is nil (it is already in the local path), so no countermeasure is built.
- `governance / policy-docs` and `gate` at `61cd74d5` (runs 50198678370, 50198678708): the same `machinery_ratchet` `FAIL target nonproduction_merges 419 <= 406 + band 5` window refusal answered below. This PR did not cause them.
- `CodeQL` (check-run 154864437233, head `0a161d80`): the python leg uploaded the base commit's analysis 2429846093 as a stand-in (Head), so the two annotations are base alerts #80 and #78 placed on lines this PR changed. This PR did not cause them, and CodeQL is not in the set `merge_train.py owed-reds` prints. It stays red at every head of this PR whose diff leaves the python leg skipping. Carry: dismissed: the next push to main analyses the merged tree
- `governance / policy-docs` (run 50168046910, head `ecf6a9340e72`): the step `Refuse a window of merges past the machinery caps` failed with `FAIL target nonproduction_merges 419 <= 406 + band 5 (296 merge(s) past anchor 95e30c6d40ec, 48 down per 290)` and `machinery_ratchet: refused; pay by landing production work, record an exemption the change earns (ratchet-budgets.md), or ask the owner for a raise`. This PR did not cause it: the check grades the candidate merge on its base (`#4335 as the candidate on 99d5cea938fc`), counts merges across the whole 580-merge window (161 production, 369 machinery, 50 record), and this PR adds one non-production merge to a window already past the target trajectory; the same step printed `ok   nonproduction_merges 419 <= 454 + band 5` against the standing cap. The cheaper detector exists and is the same check: `python3 -I tools/audit/machinery_ratchet.py --check-event` is offline, reads git history only and runs in seconds, so it could run before the push; its standing cost is one local command per push that this seat did not run, and nothing about a single non-production PR changes the window except by landing. The remedy is the ratchet's own (land production work, an exemption, or an owner raise), not a change to this diff.
- `gate` (head `ecf6a9340e72`): this check only aggregates the red above; it printed `FAIL run(s) [50168046910] at this head are still being judged; their gate decides` and no other check failed. This PR did not cause it and no other check contributed: the cause is the `governance / policy-docs` machinery_ratchet `nonproduction_merges` window answered above. The cheaper detector is the same as the policy-docs entry: `python3 -I tools/audit/machinery_ratchet.py --check-event`, offline, seconds, one local command per push. The remedy is the ratchet's own, not a change to this diff.
- `code-scanning alert 78 (py/redos)`: open on `refs/heads/main` and the finding this pull request exists to close; the alert is keyed to main, so it reads red on this head until CodeQL re-analyses the merged tree. This PR did not cause it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push touching Python, a standing cost recorded as round-end proposal material. Carry: dismissed: closed by this PR's own diff
- `code-scanning alert 80 (py/redos)`: open on `refs/heads/main` and the finding this pull request exists to close; the alert is keyed to main, so it reads red on this head until CodeQL re-analyses the merged tree. This PR did not cause it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push touching Python, a standing cost recorded as round-end proposal material. Carry: dismissed: closed by this PR's own diff
- `code-scanning alert 81 (py/redos)`: open on `refs/heads/main` and the finding this pull request exists to close; the alert is keyed to main, so it reads red on this head until CodeQL re-analyses the merged tree. This PR did not cause it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push touching Python, a standing cost recorded as round-end proposal material. Carry: dismissed: closed by this PR's own diff
- `code-scanning alert 82 (py/redos)`: open on `refs/heads/main` and the finding this pull request exists to close; the alert is keyed to main, so it reads red on this head until CodeQL re-analyses the merged tree. This PR did not cause it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push touching Python, a standing cost recorded as round-end proposal material. Carry: dismissed: closed by this PR's own diff
- `code-scanning alert 83 (py/incomplete-url-substring-sanitization)`: open on `refs/heads/main` and the finding this pull request exists to close; the alert is keyed to main, so it reads red on this head until CodeQL re-analyses the merged tree. This PR did not cause it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push touching Python, a standing cost recorded as round-end proposal material. Carry: dismissed: closed by this PR's own diff
## Forward-carry

none

## Friction

closure.py: unclear: the brief names `tests/closure.py check`, which requires `--in-dir` (recorded traces) and was not run; `closures.json` is unmoved by this head and `no-copies` ran. Carry: dismissed: closures-autofix and CI's closure job cover the recorded closures
dispatch: unclear: the brief's per-PR task says to hand off on topic `r11-hotfix-codescan-1217`, while its output section names `r11-hotfix-codescan-4335-redos` for every return ref; this head is on the latter. Carry: dismissed: the relay reads the topic the seat's output section names
fixer.md: unclear: mutant_run.py refuses LINE_REVERT on every site of this diff (tests/ and dev/ are outside its draw, and seat_gen.py:36 is a continuation line), so every proof here is a hand mutant. Carry: dismissed: the contract's HAND-OWED clause covers it
standards_scorecard.py: stale: the round-4 harness cannot run in the tree (d11lib is not beside it, and its COMMAND names tools/audit/round4/D11/), so its own run could not be made as the brief asked. Carry: dismissed: round-4 evidence outside this hotfix; the touched function runs in the new harness

codeql_scope.py: contradiction: `stand-in` is truthful only when the diff is inert to the extractor (its own docstring, O17's premise), but `decide()` also skips a `.py` diff outside `custom_components/` and `.github/` (C7b); such a diff that moves or fixes an alerted line then reads the base's alerts as new ones in changed code, as at check-run 154864437233. Carry: dismissed: codeql_scope.py is outside this hotfix's group; the owner or orchestrator routes a change to the CodeQL scope rule
codeql_scope.py: cost: auto mode refused unpacking and running the CodeQL CLI bundle locally, so the claim that the five alerts stay closed rests on the harness's NESTED and pump rows, not on a CodeQL run. Carry: dismissed: CI's CodeQL on the next main push is the authority
fixer.md: contradiction: the brief's standing terms name git user.name `tvofi`, and the scheduled prompt names `hpo-fixer`. Commits here use `hpo-fixer`. Carry: dismissed: identity pinned by the scheduled prompt, the more specific instruction

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

