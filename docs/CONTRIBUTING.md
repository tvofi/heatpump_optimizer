# Contributing from a fork

Pull requests in this repository are normally written, reviewed and merged by
the project's own tooling. A contributor the owner has added to the allowlist
can have a fork pull request accepted as written. This page says what such a
pull request must look like. The rule itself is decision 0017 under
`dev/governance/decisions/`.

If you are not on the allowlist, open an issue instead: a pull request from
any other account is refused by the `pr-contract` check.

## Before you open it

- **Branch name.** Letters, digits, dot, underscore, dash and slash only, at
  most 100 characters, starting with a letter or digit, and not `main`
  (for example `fix/issue-12`). Any other name is refused.
- **Target.** The base is `main` of this repository.
- **One pull request per head.** Do not open a second pull request from the
  same commit; close the old one and push a new commit first.
- **Body.** Use the headings of `.github/PULL_REQUEST_TEMPLATE.md`. Each is
  content or `n/a: <reason>`, except `## Contribution licence` (a ticked
  licence checkbox and a `Third-party:` line, never `n/a`) and `## Head`, which
  names the pull request's 40-character head commit.
- **Tests.** Run the relevant checks as described in
  [`tests/README.md`](../tests/README.md) (for example `./tests/run.sh`, or the
  scoped checks selected for your diff).
- **Never edit** `VERSION`, the `version` in the integration's
  `manifest.json`, or the `RELEASE_NOTES.md` heading. Versions are assigned
  after the merge.

## The licence of what you contribute

The project is MIT licensed, and a contribution comes in on the same terms.
By opening a pull request you state that:

- you wrote the change, or otherwise have the right to submit it under the
  MIT licence in [`LICENSE`](../LICENSE);
- you license it to the project and to everyone who receives the project
  under that licence;
- where it includes someone else's work, that work's licence allows this, and
  you have named the work and its licence in the pull request body so that
  `NOTICE` can record it.

Do not submit code, text, images or data that you cannot license this way.
The project is an experimental hobby project and is under no obligation to
accept, review or maintain a contribution.

## What you may change

| Paths | What happens |
|---|---|
| `custom_components/`, `blueprints/`, `README.md`, the pull request's own delivery row `dev/programme/delivery/<its number>.md`, and `*.md`, `*.png`, `*.svg` under `docs/` (not `docs/site/`, nor a file `.github/CODEOWNERS` gives an owner) | Accepted on CI and your review alone. |
| Other files under `tests/` and `docs/` (test scripts, `docs/index.html`, `docs/site/`, the figure scripts under `docs/img/`), and any other file `.github/CODEOWNERS` gives an owner, such as some files under `dev/audit/` | Accepted only after the owner, or the project's tooling on his behalf, has read that part of the diff and approved it at your head commit. |
| Everything else: `.github/`, `tools/`, `.claude/`, `.cursor/`, the policy files (`dev/governance/`, `tests/README.md` and the others `tools/policy/policy_lint.mjs` lists), any `*_budgets.json`, `tests/closures.json`, `tests/golden/`, `tests/mutation_ledger/`, the test runner files, files in the repository root other than `README.md`, and any new top-level directory | Refused. Open an issue; the project's own tooling makes that change. |

A fix normally adds its failing test by editing an existing test script. A fix
that needs a new tracked file outside `docs/`, a changed golden fixture or a
budget edit cannot be accepted as written.

A fork's pull request is tested like any other: CI runs only the test
scripts your diff can reach, as measured in `tests/closures.json`, stands the
machinery lanes down for a diff that touches only the product, and skips the
CodeQL analysis for a diff touching none of `custom_components/`,
`tools/pr/codeql_scope.py` or `.github/`. Once merged, a push to `main` whose
range touches production (`custom_components/`, `README.md`, `hacs.json`,
`LICENSE`) or `.github/` runs every lane and every CodeQL leg in full; a light
push touching no production file decides each CodeQL leg like a pull request
and skips the `python` leg, leaving it for the next non-light push.

## The review

You may run the reviewer yourself. It follows
`dev/governance/roles/fix-review.md` and publishes two things:

1. One commit on a branch of your fork holding `VERDICT.md` and a directory
   `ev/` with the evidence (plain files, at least one naming the reviewed
   commit; file names use letters, digits, dot, underscore, dash and slash).
2. A comment on the pull request, from your own account, of this shape:

   ```
   Fix review: merge <the 40-character head commit of the pull request>
   review-commit: <the 40-character commit from step 1>
   ```

Where the change alters the meaning of code under `custom_components/` or
`tools/`, `VERDICT.md` also carries the `Docs:` line of step 19 there.

The first line of `VERDICT.md` must be the first line of the comment, exactly.

After that, do not push anything but a merge of `main`. The project adopts the
verdict and merges the pull request. The project never merges into or pushes
to your fork: when `main` has moved on, the pull request waits until you have
merged `main` into your branch yourself (a plain merge commit, no other
change). Any other new commit on the branch voids the verdict and the review
starts over.

## For the owner: approving the owner-read paths yourself

Approve the pull request at its head commit with a review whose body is
exactly this one line:

```
Outside read: <the 40-character head commit>
```

Write nothing else in it. In particular the words "seat", "mandate" and
"orchestrator" make the tooling treat the review as an agent's and refuse it.
A later "request changes" or a dismissal by you withdraws the approval.
