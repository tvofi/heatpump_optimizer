Fix review: blocked a27b6752862608fa8ecb2252067e1e7f4014c605 mutation-vacuous: M3 M8 M10

bus-nonce: 4ca43d8f03b1e9b409f1b51faa7ea55b

Round 1 (first review of this PR).

## Block

The committed self-test (`node tools/policy/policy_lint.mjs --self-test`) does not pin two refusals the body states. Each mutant below was applied to `tools/policy/policy_lint.mjs` at the head and survived with rc 0 and `FIXTURE ok: 96 error(s) hold 281 pins`:

- M3: in `licenceProblems`, `if (!tp || !tp[1]) msgs.push` was changed to `if (!tp) msgs.push`, and it SURVIVED. The body says the arm refuses a `Third-party:` line that is "absent or empty". The empty half has no committed fixture. The production code is right: a `good.md` copy whose line is the bare `Third-party:` draws 1 error at the head and 0 under M3. Only the fixer's 13-body predicate-domain corpus, which is out of tree, exercised it (fix-review.md step 9). The fix is a fixture, or a self-test case, with an empty `Third-party:` that draws exactly the `no \`Third-party:\` line` refusal.
- M8: in `CERT_LINK`, `(?:pull|issues)\/\d+` was changed to `(?:pull|issues)\/\d*`, and it SURVIVED. The body says "a link that is not a GitHub pull or comment URL is refused". The self-test's only negative case is prose (`their box on the fork`), so the URL shape itself is unpinned. The fix is one negative case with a near-URL, such as `https://github.com/o/r/pull/` or a non-github host, in the outside-certification block.
- M10: in the template check, `if (unticked.length !== 1 || errs.length !== 1) {` was changed to `if (false) {`, and it SURVIVED. This mutates the self-test's own assertion and not production, so its survival is expected. It is listed because survivor_list.py requires every survivor.

## Findings

none

## Evidence

- Head reviewed: a27b6752862608fa8ecb2252067e1e7f4014c605. The PR API reports the same head, and ev/HEAD.txt holds it.
- `git merge-tree --write-tree origin/main <head>`: rc 0, so the head merges cleanly (ev/merge-tree.txt).
- Role contract currency: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Mutants M1, M2, M4, M5, M6 and M9 were KILLED, each by its own named `FIXTURE VACUOUS` line. M7 (`logins == null` -> `false`) was killed only by a Node crash; the body states this. The full table is in ev/mutants.txt.
- Null control (ev/null-control.txt): for licence-missing, licence-unticked, licence-no-third-party and good, the base lint gives 0/0/0/0 errors and the head lint gives 1/1/1/0. Each head refusal names its part. This matches the body's figure.
- Self-test at the head: rc 0, `FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`, which matches the body (ev/selftest-head.txt).
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head printed `ALL 2865 ENTITY CHECKS PASSED`. The body quotes 2856; the difference is unexplained and may come from main moving between the body's measurement and this head's main merge (ev/entities.txt). This is a figure note, not a block. Carry: dismissed: evidence, not a finding
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `--budgets` tail shows no error (ev/budgets.txt).
- VERSION, RELEASE_NOTES.md and the manifest are untouched: the three-dot diff --stat is empty.
- The budget raise (policy_budgets.json, template 38->42 lines and 305->336 tokens) cites mandate 6893738184. That comment on #3394 was read: it is by tvofi, scope all, valid until 2026-12-15T12:00Z. Each listed payment was judged, and no further truly-improving payment was found for a four-line ordered section.
- Class enumeration: `git grep -- '--pr-body'` plus a search for body generators emitting `## Friction`/`## Forward-carry`. The real generators (template, record_row.py, selftest_absorb.py) all emit the section. The remaining hits are self-test bodies asserting other refusals or driving stubbed prepr. For example, the app_push.sh:705 body feeds a stub prepr.sh, so no pass is expected of it.
- CI: `merge_train.py classify` printed `WAIT a27b6752862608fa8ecb2252067e1e7f4014c605 pending: gate red: none` from 22:59 to 23:26Z (ev/classify.log). The poll was stopped once the review blocked on tests, because the block does not depend on CI.
