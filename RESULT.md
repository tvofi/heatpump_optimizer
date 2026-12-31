Fix review: merge 558d111d6a2eed76131ebde728ef8cc1251c9bc9

# review-r13-finder-scope-7

Head 558d111d6a2eed76131ebde728ef8cc1251c9bc9 on `policy/r13-finder-full-universe`, pull request #5037. It carries on from the review of 921c65d7c6a3ad1d67690ea201609b2c3bf56128 (refs/heads/probe/pre-t-review-r13-finder-scope-6). As the job orders, only the change since then, the wording search and the body were read.

| question | answer |
|---|---|
| 1. the delta | one file, `.claude/workflows/audit-find.js`, comment lines only (2 removed, 2 added); the text is note A's, word for word |
| 2. another sentence that accepts an open step | none found |
| 3. the body against notes B and C | both are in, word for word; the old sentence is gone |

## 1 and 2. The delta and the search

- The search covered the lines added between main d04c3bef186f3f4df0bc8d4eead12773a32b869c and the head, and the whole text at the head of the audit scripts, `dev/governance`, `dev/audit/README.md` and `closeout.py` with its page. Patterns: accept, waive, exempt, by name, close over, stays open, deferred, no bundle. The governance and `closeout.py` parts of the diff were read in full; of the rest, the comments and the matching lines.
- The nearest wording is the catch-up deferral in the intake prompt. It says the opposite: the deferred steps "stand not reached, and the round does not close while one is open".
- Re-run at the head: `check-wave-script.mjs` 383 passed, 0 failed; `closeout.py --self-test` 92 checks, 0 failed. Both are the body's figures. `enumerate.py --self-test` was not re-run; its file is unchanged since the last review.

## 3. The body

- Note B's sentence, note C's three bullets and its approval text were each compared as strings: present.
- The approval text is right: of the 17 files in the diff, `CODEOWNERS` at the head gives an owner to the 11 named, and the other six have none.
- `scopes.json` changes D4, D8, D10 and D12, as the body says.
- The body names this head and its figures. The body lint was not run here, and the red history was not read. The pull request's own checks were still running when read.

## Notes, not blocking

**Note: title: E. The pull request's title describes only its last commit.** It is "docs(audit-find): nothing accepts a D15 step without a bundle"; the builder's `TITLE.txt` was not used. The change is a policy change across 17 files, and `policy_lint.mjs` (`prClass`) reads a pull request's class from its title, so this one would count as `docs`. Set the title to: "policy(r13): finders cover every universe each round, and no finder report is dropped". No commit is needed and the head stays.
Carry: dismissed: replacement title given here
