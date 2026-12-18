Fix review: blocked ecf6a9340e729cdb9aaa868eec7ffad7196acab3 class-open: codeql py-redos still raised at the head on three rewritten sites tests/entities.py:33739 tests/entities.py:41059 tools/audit/seat/seat_gen.py:36

bus-nonce: ec503eae0d0bf3bcfa4afc37445a17d7

Round 1 (full review, no earlier verdict).

## Block

The body's claim quantifies over "the five open code-scanning alerts", fixed "each at its root", and names its enumeration rule: "the next code-scanning run is the authority on whether they close". That run exists at this head (check-run 154709428607, `CodeQL`, head_sha ecf6a9340e729cdb9aaa868eec7ffad7196acab3): "3 new alerts including 3 high severity security vulnerabilities", all `Inefficient regular expression` on lines this diff writes:

- `tests/entities.py:33739` (#80, `_PT_PROG`): "exponential backtracking on strings starting with 'node\t-' and containing many repetitions of '!x7f-'".
- `tests/entities.py:41059` (#81, nightly-ha spec): "starting with 'git diff --quiet \"$BASE\"...\"$HEAD\" -- \\\n' and containing many repetitions of '\tx7f! \\\n'".
- `tools/audit/seat/seat_gen.py:36` (#78, `SESSION_RE`): "starting with '/Antigravity.app/Contents/' and containing many repetitions of '!/'".

So the rule the body names returns three seams in the diff that the body does not disposition: the rewrites move the alerts to new lines rather than close them. The `## Unpinned sites` disposition for #80/#81 ("pinned by CodeQL's py/redos query ..., which reopens the alert if the line is reverted") is void for the same reason: the query fires on the rewrite too, so it cannot tell revert from fix.

This is a block on the class, not on CodeQL's red as a check (`CodeQL` is not in `merge_train.py owed-reds`). What I measured beside it: on Python's `re`, each CodeQL pump (both readings of `x7f`, n up to 4000) is linear at the head (max 0.0033 s, `ev/codeql_pump_timing.py`), as the fixer's harness also shows. So #78's real exponential and #82's quadratic are fixed; what remains is that three of the five alerts the owner ordered fixed stay open under new numbers. Two ways forward, for the fixer and the owner: rewrite those three patterns until CodeQL's `py/redos` stops firing (e.g. make the option/segment classes disjoint from the separators CodeQL pumps through), or an owner ruling that these three are dismissed as false positives with the timing evidence. The owner order said fix, not dismiss, so the second is the owner's to make.

## Findings

- Residual: `write_blocks_in` (#82) has two semantic mutants that the harness's CORPUS 82 does not kill. M2c, `permissions:\s*$` -> `permissions:` (an inline `permissions: read-all` line then opens a block), gives harness rc=0, corpus_unclassified=0. M2d, `\s+\S+:\s*write` -> `\s*\S+:\s*write` (an unindented `c: write` directly after `permissions:` is counted, where the original gives 0), also gives rc=0. The corpus alphabet holds no inline-valued `permissions:` line and no unindented `<scope>: write` token. Killed for comparison: dropping the block-close `elif` (corpus_unclassified=136, rc=1), and not resetting after a count (real_mismatches=5, rc=1). Neither survivor changes a REAL input (every workflow gives REAL 82 mismatches=0), and the file is a round-4 scorecard that cannot run in the tree. Add both tokens to CORPUS 82 in the rework. Carry: dismissed: returned to the fixer with this block; the reworked head is re-reviewed whole

## Evidence

- Setup: `cloud-setup.sh --check` OK; role contract unchanged since merge base (`git diff ...origin/main -- dev/governance/roles/` empty); review packet rendered (refusals: classify unreadable via GraphQL, `gate` red).
- Merge: `git merge-tree --write-tree origin/main ecf6a9340e729cdb9aaa868eec7ffad7196acab3` rc=0, tree 5126977ea83c (clean; equals ciproxy's merged-tree).
- PR head live = ecf6a9340e729cdb9aaa868eec7ffad7196acab3 (REST pulls/4335). Base 99d5cea938fce3eb7836ee9f6c272274def7d642.
- Finder's harness: none named. The packet confirms it. `dev/audit/harnesses/codescan_1217_regex.py` is the fixer's, disclosed as such. At head: `RESULT real_mismatches=0 corpus_unclassified=0 over_ceiling_old=2 over_ceiling_new=0`, rc=0. My timings: 78 old n=18 3.3982 s, new n=8000 0.0010; 82 old n=8000 4.9121, new n=8000 0.0105. The body's figures re-derive, with timing noise only.
- Mutants (mine, in a git-archive copy of the head):
  - M1, `seat_gen.py` reverted to base: harness rc=1 (`TIME 78 new n=4000 s=>10.0`, over_ceiling_new=1), and `seat_gen.py --self-test` gives `62 checks, 2 failed`. Killed.
  - M2a: block-close `elif` dropped. Killed.
  - M2b: no reset after a count. Killed.
  - M2c, M2d: survived (see Findings).
  - M3, `install_url_for` returning `https://evil.example/github.com/...`: head test rc=1, `FAIL R11-SCEN-COV-2`, `1 of 803 ... FAILED`. Null control: the base test with the same mutant gives rc=0, `ALL 803 ... PASSED`. Clean head: `ALL 803 ... PASSED`. Logs are in `ev/`.
  - #80/#81 reverts: unkilled by design (body `## Unpinned sites`); see Block for why its pin is void.
- `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- VERSION, manifest, RELEASE_NOTES, claim files and budgets are untouched (none in `git diff --name-only` three-dot). No fixture moved, so env_drift has nothing to compare. Nothing is under `custom_components/` or `www/`, so D12 is not reached and no kernels run is owed.
- `tests/closures.json` +1 entry is the new harness file, earned by the file's addition.
- CI: `merge_train.py classify ecf6a9340e729cdb9aaa868eec7ffad7196acab3 --pr 4335`: `RED ecf6a9340e729cdb9aaa868eec7ffad7196acab3 pending: none red: gate`. ciproxy/4335-ecf6a934 RESULT.md is `VERDICT: PASS` at this exact head (owner remedy 2026-12-16). Owed reds at head: `governance / policy-docs` (machinery_ratchet `target nonproduction_merges` window) and `gate` (aggregate). Both are answered in the body's `## Red checks`. I confirmed `machinery_ratchet.py --check-event` locally (push mode: `ok nonproduction_merges 418 <= 454 + band 5`, `info target ... 418 <= 406 + band 5`): this is a window property, not this diff.
- The code-scanning alerts API (`code-scanning/alerts`) returned 403 from this seat, so the CodeQL check-run annotations are my source (`ev/codeql_annotations_ecf6a9340e729cdb9aaa868eec7ffad7196acab3.json`).
- `carry_audit.py` at head: 2 items, both routed.
