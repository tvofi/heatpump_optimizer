pr-contract enforces the contribution-licence statement docs/CONTRIBUTING.md carries (owner order, tvofi, 2026-12-03). The template gains `## Contribution licence`: one box certifying the three points of that section, and a `Third-party:` line. `checkPrBody`'s new `licenceProblems` arm refuses a body whose heading is missing, whose box naming the licence is absent or unticked, or whose `Third-party:` line is absent or empty, naming which. No new required check.

The outside-contribution arm (point 3): an App-authored body (`hpo-author[bot]` or `app/hpo-author`) whose `--commits-file` lists a commit authored by a login on decision 0017's `dev/governance/config/outside_contributors.json`, read at `--base`, owes a `Contributor certification:` line holding a GitHub pull or issue-comment URL; presence only, as ordered. An unreadable allowlist refuses rather than passes. The fork pull request's own body (author = the admitted outside login) carries the contributor's own box, so the link arm does not apply to it.

Design choices a reviewer can disagree with: the template's box stays unticked (a pre-ticked box would certify for every author who never read it), so the template self-test now requires exactly one refusal, the unticked box, and refuses a ticked or missing box. The section is not a `REQUIRED_H2` heading, because those accept `n/a: <reason>` and a licence statement has none. "Carried by our app-authored pull request" has no marker in the tree (decision 0017 merges the fork pull request itself), so the arm keys on commit authorship against the allowlist, the one enumerated set of outside logins. A ticked box inside a code fence still counts: `sections()` drops fence headings, not fence lines.

Generators: `tools/audit/seat/record_row.py`'s App-opened record body now states its own section; self-test bodies in `tools/pr/push.sh`, `tools/pr/prepr.sh`, `tools/audit/seat/selftest_absorb.py` and `tests/entities.py` gained it. The enumeration rule: `git grep -n -- '--pr-body'` over `tools/ tests/ .github/ .claude/`; every caller expecting a pass was run (Figures).

## Head

`a10713f3c361cb4a6b9e38fddffeedc4147a90cf` (origin/main `e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e`, the merge base, 2026-12-04T00:59Z). Round 2 repairs the `mutation-vacuous: M3 M8 M10` block on `a27b6752862608fa8ecb2252067e1e7f4014c605`: one commit adding self-test cases to `tools/policy/policy_lint.mjs`; no production line, template or budget changed.

## Mutation proof

Hand mutants of the added lines in `tools/policy/policy_lint.mjs` (added lines, so no `LINE_REVERT`), each run with `node tools/policy/policy_lint.mjs --self-test` on a worktree at `4ab3cb140f`/`3eaab08168`:
- drop the `licenceProblems` call: KILLED (`licence-missing.md drew 0 error(s)`)
- `if (!secs.has(LICENCE_H2))` -> `if (false)`: KILLED (`licence-missing.md drew 2 error(s)`)
- tick test `boxes.some((m) => m[1] !== ' ')` -> `true`: KILLED (`licence-unticked.md drew 0`)
- `if (!tp || !tp[1])` -> `if (false)`: KILLED (`licence-no-third-party.md drew 0`)
- `theirs.length && !CERT_LINK.test(text)` -> `false`: KILLED (`no link drew 0 ... naming \`Bankaifan\``)
- `logins == null` -> `false`: KILLED (self-test exits 1 on the null allowlist, a TypeError, not a VACUOUS line)
- drop the `ours &&` App gate: KILLED (`fired on the fork pull request itself`)
- box filter `/licen[cs]e/i.test(m[2])` -> any box: SURVIVED at `4ab3cb140f`; `3eaab08168` adds the other-box case, re-run KILLED (`a ticked box that names no licence drew 0 error(s)`)

Round 2, the reviewer's survivors re-run by hand at `a10713f3c3` with the same command (each applied by an exact one-occurrence string replace, the file restored after; `cmp` against the unmutated copy then reported identical):

| mutant | change | result |
|---|---|---|
| M3 | `if (!tp \|\| !tp[1]) msgs.push` -> `if (!tp) msgs.push` | KILLED, rc 1: `a present but empty \`Third-party:\` line drew 0 error(s)` |
| M8 | `CERT_LINK` `(?:pull\|issues)\/\d+` -> `\/\d*` | KILLED, rc 1: `the outside-certification arm on a pull URL with no number drew 0 error(s)` |
| M10 | the template check's `if (unticked.length !== 1 \|\| errs.length !== 1) {` -> `if (false) {` | SURVIVED, expected: it mutates the self-test's own assertion, not production |

The M8 killer is `https://github.com/o/r/pull/new`, not a bare trailing `pull/`: with `\d*` matching empty, `CERT_LINK`'s closing `\b` needs a word character after the slash, so `.../pull/` at end of line is refused under M8 as well and kills nothing. The off-host case (`https://example.com/o/r/pull/7`) is pinned beside it.

## Null control

The base's `policy_lint.mjs --pr-body` (at `9b6fd49b53`) passes all three refusal fixtures with 0 errors; the head refuses each with 1. `good.md`, carrying the section, is 0 at both. The outside arm is silent on our own commits, with no commit list, on the fork pull request's own author, and with the link.

## Figures

- `node tools/policy/policy_lint.mjs --self-test`: `FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`, rc 0 at `a10713f3c3`; unchanged from round 1, since the three new cases are built in the self-test from `good.md` rather than added as fixture files.
- `node tools/policy/policy_lint.mjs --pr-body <fixture> --head 0000000000000000000000000000000000000000` over `licence-missing.md`, `licence-unticked.md`, `licence-no-third-party.md`, `good.md` from `tools/policy/fixtures/policy-rot/prepr/`: base `0 0 0 0` error(s), head `1 1 1 0`.
- the same with `--base 9b6fd49b53faa61c752bdb8c3a2bbc3136b60619 --author 'hpo-author[bot]' --commits-file` holding one commit by `Bankaifan` (the allowlist's one login, read at the base): `good.md` 1 error, `good.md` plus a `Contributor certification:` pull-comment URL 0.
- Predicate domain: a 13-body generated corpus (ticked `-`/`*`, upper-case `X`, indented, `license` spelling, glued `-[x]`, no list marker, other-text box, empty/glued/lower-case/unhyphenated `Third-party`, two boxes one ticked): 13 of 13 drew the designed count.
- `python3 tests/closure.py select --diff 9b6fd49b53faa61c752bdb8c3a2bbc3136b60619`: `MODE: SCOPED -- 1 script(s) run`, `tests/entities.py`; `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2856 ENTITY CHECKS PASSED` (round 1, at main `9b6fd49b53`). Round 2, at `a10713f3c3` over merge base `e648b60aae`: `python3 tests/closure.py select --diff e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e` prints `MODE: FULL` (`tools/ci/selftest_closures.json changes the gate itself`), and `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2865 ENTITY CHECKS PASSED`; the two counts are taken at different main bases, and the reviewer's 2865 at `a27b675286` matches this one.
- Instrument self-tests: `bash tools/pr/prepr.sh --self-test` `576 passed, 0 failed`; `bash tools/pr/push.sh --self-test` `81 passed, 0 failed`; `python3 tools/audit/seat/selftest_absorb.py --self-test` `112 checks, 0 failed`; `python3 tools/audit/seat/record_row.py --self-test` all passed; `bash tools/audit/seat/bus.sh --self-test`, `bash tools/audit/seat/body_patch.sh --self-test`, `bash tools/pr/app_push.sh --self-test`, `python3 tools/audit/seat/review_packet.py --self-test` rc 0.
- `node tools/policy/policy_lint.mjs --budgets`: `.github/PULL_REQUEST_TEMPLATE.md` 42 lines (cap 42), about 336 tokens (cap 336).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Raise justification

The budget is `dev/governance/config/policy_budgets.json`: `.github/PULL_REQUEST_TEMPLATE.md` lines 38 -> 42, `files_tokens` 305 -> 336, both at zero headroom on main. The ordered section is four lines (heading, blank, box, `Third-party:`) plus its blank separator.
Payments tried: the opening comment rewrapped from three lines to two, taken (-1 line); deleting the blank after each heading, refused as a mechanical cut (fixer.md step 17); cutting Figures or Red checks guidance, refused, since each sentence states a refusal a seat meets before writing; moving the licence wording into docs/CONTRIBUTING.md, refused by `policy_lint.mjs`'s `named-docs` check (the template may not name an uncapped doc, which is also why the box says "the contributing guide").
Architecture score: dS +0.0000 NULL

`python3 tools/audit/archscore/score.py --diff 9b6fd49b53faa61c752bdb8c3a2bbc3136b60619` printed that line: the score reads no template or policy prose. The raise is under mandate 6893738184 (#3394, scope `all`, until 2026-12-15T12:00Z); the reason is in commit `4ab3cb140f`'s message.

## Red checks

`budget-raise-gate / budget-raise-gate`: red by design while `policy_budgets.json` raises a cap and no approving review sits at the head; it clears on the owner's approving review (or an agent's under mandate 6893738184), so no cheaper detector exists than the gate itself.

## Forward-carry

none

## Friction

none

## Approval

Policy (the template, `checkPrBody`, `policy_budgets.json`): owner approving review at the head before merge, as the order's point 5 states. Not yet given.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

