Widen `ATTRIBUTION` in `tools/audit/seat/ref_privacy.py` and its mirrored reader in `tools/policy/policy_lint.mjs` so tool attribution covers additional coding agents (`R12-INSTR-REF-PRIVACY-ATTRIB`, triage `dev/programme/triage/r11-roundend.md` P805), extend `tools/policy/agreement_py.py`'s corpus (and `tools/policy/agreement.mjs`'s pair description) so both readers stay held to one answer, keep human numbered noreply co-author trailers, ambiguous first names with surnames or personal noreply addresses, repository bots, and repository generator scripts accepted, and eliminate the quadratic backtracking (ReDoS) introduced in `co-author-trailer` on any run of characters after the colon.

## Changes

- `tools/audit/seat/ref_privacy.py`: build all four `ATTRIBUTION` classes (`session-link`, `session-trailer`, `co-author-trailer`, `generated-footer`) from shared named constants (`_TOOL_NAME`, `_AMBIG_TOOL`, `_TOOL_BOT_NAME`, `_TOOL_EMAIL_*`) with ASCII boundaries and line-safe negation (`[^\r\n\u2028\u2029]`).
- `tools/audit/seat/ref_privacy.py`, `co-author-trailer` (round 2 repair): `[ \t]*` sits in the first two alternation branches only, so whitespace no longer overlaps the email branch's `[^\r\n\u2028\u2029]*`.
- `tools/audit/seat/ref_privacy.py`, `_TOOL_EMAIL_AGENT_DOMAIN`, and `tools/policy/policy_lint.mjs`, `ATTRIB_EMAIL_AGENT_DOMAIN` (round 3 repair, the reviewer's fix): a lookbehind naming the local part's own characters, `%`, `[` and `]` included, enters a run once. The shared lookbehind is unchanged, since the vendor addresses still match after `[`.
- Both files (round 3 repair): the regression probe walks its cases out of each `ATTRIBUTION` expression (`backtracking_cases` / `backtrackingCases`). For every repeated character class, in the shortest text that reaches it: a run of each character the class accepts, two-character alternations of each kind it accepts with every other kind, and the lead repeated. A kind is the set of characters the expression cannot tell apart. Syntax the walk does not read raises, so a new construct reddens the probe. It covers all four classes, replacing the hand-written `spaces`, `tabs`, `spaces+email` list. A fixture pinned in both files holds the two walks to one answer, and a planted pair of quadratic expressions, one per shape this class has had, must be named.
- `tools/audit/seat/instruments/ref_privacy.py.md`: names the probe and what to extend with a new construct.
- `tools/policy/policy_lint.mjs`: mirror the identical grammar with `[^\r\n\u2028\u2029]` for JavaScript multiline parity, apply the same `[ 	]*` placement fix in `co-author-trailer`, and run the probe in a child process (60000 characters, 250 ms of CPU per case).
- `tools/policy/agreement_py.py`: add 76 P805 boundary, human numbered-noreply, repo-bot, ambiguous-name, lookalike-domain, CR-isolation, and Unicode-folding probes to `attribution()` (`369 -> 445` items).
- `tools/policy/agreement.mjs`: update the `attribution` pair description to cite `R12-INSTR-REF-PRIVACY-ATTRIB / P805`.
- `dev/programme/delivery/4834.md`: delivery row recorded in `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`.

No `CLAUDE.md`, `dev/governance/**`, `.github/CODEOWNERS`, `*_budgets.json`, `VERSION`, manifest version, or `RELEASE_NOTES.md` file is touched.

## Head

`8649191dad6c8a950801fa23ab13220d8c8000e8`

Round 3 repair on `42d95295b485513948b08af6cdc625ba4ade8769`.

## Mutation proof

Round 3, at `8649191dad6c8a950801fa23ab13220d8c8000e8`, each mutant in its own detached worktree, the file's own full `--self-test` as the killing check. Hand-applied, since the fixed line is not a 1:1 revert once its comment is counted:
- Python, the new lookbehind removed (`_TOOL_EMAIL_AGENT_DOMAIN` as at `42d95295`): exit 1, `157 checks, 1 failed`, `FAIL attribution stays linear on 40000 characters of every repeated class (no ReDoS)`, naming `co-author-trailer` on the unit `a%`. Unmutated: `157 checks, 0 failed`.
- JavaScript, the same line removed from `ATTRIB_EMAIL_AGENT_DOMAIN`: exit 1, `FIXTURE VACUOUS: attribution ReDoS guard failed`. Unmutated: exit 0. The slow case cost 2966 ms of CPU against the 250 ms limit, about 12 times over (measured at `c9d7eda4`, same expressions).
- The round 1 shape, whitespace shared across the alternation: Python exit 1, naming the unit `' '`. JavaScript exit 1 at 29184 ms on the same unit (measured at `c9d7eda4`, same expressions).
- `mutant_run.py --diff 42d95295...HEAD --list` drew 91 mutants of the added Python lines at `d61e8727`; 73 were killed and 18 survived. The survivors led to one deletion (a quantifier guard the token expression already made unreachable, in both files) and three tightened assertions; `_raises` returning true and a character missing from `_PROBE_CHARS` are now killed.

## Unpinned sites

What still survives of those 18 is equivalent or is the check itself: the probe length 40001 for 40000, the rounding of a printed time, the timer reset and handler restore after a probe, `_raises` falling off its end for `return False`, the `min(probed) > 0` bound, and deleting a whole `ok(...)` call.

## Null control

CPU time for the trailer prefix plus n characters, one process per tree, on a 4-core container that was also running other checks. Base `a8912b46825f7ab650b45c172e1630d8f8c82538`, before `42d95295`, after `8649191dad6c8a950801fa23ab13220d8c8000e8`.

| reader, n | input | base | before | after |
|---|---|---|---|---|
| Python, 20000 | `%` run | 0.6 ms | 2107.5 ms | 14.0 ms |
| Python, 20000 | `[` run | 0.5 ms | 2112.8 ms | 14.1 ms |
| Python, 20000 | `]` run | 0.5 ms | 2262.9 ms | 14.5 ms |
| Python, 20000 | `%a` repeated | 0.4 ms | 898.2 ms | 7.7 ms |
| Python, 20000 | space run (control) | 0.6 ms | 23.1 ms | 23.3 ms |
| JavaScript, 60000 | `%` run | 0.5 ms | 5185.1 ms | 3.8 ms |
| JavaScript, 60000 | `[` run | 0.1 ms | 4792.8 ms | 1.3 ms |
| JavaScript, 60000 | `]` run | 0.1 ms | 5190.0 ms | 1.3 ms |
| JavaScript, 60000 | `%a` repeated | 0.1 ms | 2963.7 ms | 0.9 ms |
| JavaScript, 60000 | space run (control) | 0.5 ms | 1.5 ms | 1.2 ms |

Every derived case at 40000 characters, Python, 0.5 s limit: before, 75 of 1268 cases slow, the single-character ones being exactly `%`, `[` and `]`; after, 0 of 1268, the slowest 68.0 ms.

Matched language, before against after, on the round 2 reviewer's generator (`ev/equiv.py` at `14f141504c`, run for 25 s): `N=1664000 hits=429333 differ=0` on seed 4834 and `N=1714000 hits=441669 differ=0` on seed 1. Its null control, `devin.ai` dropped from the agent domains: `N=1690500 hits=436243 differ=133491`.

The probe's own null control is in both self-tests: two planted quadratic expressions, one per shape this class has had, must each be named.

## Figures

At `8649191dad6c8a950801fa23ab13220d8c8000e8`:

- `ref_privacy self-test: 157 checks, 0 failed`: `python3 -I tools/audit/seat/ref_privacy.py --self-test`
- `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 580 line(s) added since a8912b46825f judged, 0 refused`: `python3 -I tools/audit/seat/ref_privacy.py --check`
- `pair attribution: 2 readers, 445 items, 0 divergent` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`, restore `28 closure file(s), 28 covered`): `python3 -I tools/policy/agreement_py.py --run`
- `agreement_py self-test: 7 checks, 0 failed`: `python3 -I tools/policy/agreement_py.py --self-test`
- `SELF-TEST 233 of 233 probes held`: `node tools/policy/agreement.mjs --self-test`
- `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`, `TOTAL: 0 error(s) across 58 policy file(s)`: `node tools/policy/policy_lint.mjs --self-test`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`
- The seam rule: every `*` or `+` character class in every `ATTRIBUTION` expression, as `backtracking_cases` enumerates them: 1268 cases (`session-link` 172, `session-trailer` 11, `co-author-trailer` 882, `generated-footer` 203), all linear, so no seam is left open. The Python and JavaScript walks derive the same 1268 cases, 0 differing.
- Scoped gate, `MODE: SCOPED -- 2 script(s) run` (`tests/closure.py select`): `tests/entities.py` exit 0 and `tests/class_ratchet.py` exit 0, each with `PYTHONPATH=tests/hastub`

## Red checks

None at `42d95295b485513948b08af6cdc625ba4ade8769`, the last head CI ran on (the round 2 reviewer's read: `GREEN`, pending none, red none). This head has not run in CI yet.

- `tests / graders-head-copy:CANCELLED` (run `51167226096`, at `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`): a non-required job reached its 10-minute cap inside `field_coverage.mjs`, which this diff does not touch. No cheaper detector here prevents a workflow timeout; `r12-owner-ci-graders-timeout` carries the cap change.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

