Design review: approve 23be7dd2d54bb60b911091b8d3009ed84713227e

Group R12-GOV-selftest-policy, note `design.md` at the head above, base `3ed506859c`. Second review. Both points of the first verdict (`ba72fc8b47`, on `a3260dd261`) are resolved, and no decision is open.

## The first verdict's points

1. **The third hook: resolved.** F now covers `.claude/hooks/pre-edit.sh` with one refuse row per text key and `.claude/hooks/stop-selfcheck.sh` with eight rows. Section 4 says what was swept in both, and section 5 has their evidence row. The sweep and the patch were re-run here and give the note's figures (table below).
   Carry: dismissed: resolved in this version
2. **The ledger's written permission: resolved.** B names the three sites, their new wording and what `--record-known-bad` prints, and section 6 puts the ledger in the file list for its `_comment` alone. A search of `tools/`, `dev/governance/`, `.claude/`, `.github/` and the README files found no fourth site.
   Carry: dismissed: resolved in this version

## Decisions, both ruled

- Ledger growth: "the ledger may only shrink, without an exception path". The note quotes it and follows it.
  Carry: #4614
- Serial position: this group lands before R12-GOV-metrics. The roster row of that group carries the `after` edge, and section 6 names both shared files.
  Carry: R12-GOV-metrics

## Notes for the fixer

- F, one more row for `stop-selfcheck.sh`. The sweep's "0 survive" is over its own 29 mutants. The fail-open exit of the first line after the self-test, `cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0`, is not among them. Deleting that exit leaves the spiked self-test at 43 passed, 0 failed, and it is not equivalent: with a project directory that does not exist and a red corpus in the current directory, the hook exits 0 and the mutant exits 2. Add the row and the mutant. `pre-edit.sh` has the same line; it was not driven here.
  Carry: R12-GOV-selftest-policy (item D11-k3-29)
- Section 6 says no policy file changes. The `ledger-growth` refusal does change what a seat may do, so name it in the body for tvofi, who reviews this pull request for `tools/release/` and `.claude/hooks/` anyway.
  Carry: R12-GOV-selftest-policy (item D11-k3-5)
- B: the spike has no control for the reseed's warning line, as the note says. The warning works (table below); the two-way control in the record arm of `policy_lint_mutants.mjs` is still to be written.
  Carry: R12-GOV-selftest-policy (item D11-k3-5)

## What was checked

Taken on `3ed506859c`. "Spike" is that tree with the note's three patches applied, which apply cleanly together.

| reading | note | here |
|---|---|---|
| `hook_sweep.py`, base: `pre-edit.sh`, `stop-selfcheck.sh` | 9 of 22, 9 of 29 survive | the same, and the same mutants |
| `hook_sweep.py`, spike | 2 of 22, 0 of 29 | the same |
| the hooks' self-tests, base and spike | 31 and 35, then 37 and 43 passed | the same, 0 failed |
| the two survivors called equivalent | equivalent | agreed, by reading |
| default linter run, spike | rc 0, 5 of 5 known-bad | rc 0, 5 of 5, 314 pins |
| planted `gh issue` line, then `--record-known-bad` | rc 0, one `the next run REFUSES this` line | the same |
| the default run after that reseed | rc 1, one `[ledger-growth]`, two `[budgets]` | the same |
| `policy_lint_envmatrix.mjs`, base and spike | not run | 16 of 16 rows hold in both |

- Five hook guards outside the note's sweep were deleted one at a time on the spike. All five survive. Four are equivalent by reading: a path outside the repository, a `tool_input` that is no object, a path that is no string, and an empty merge base. The fifth is the first note above.
- Seam: each control stays in its own instrument, and the ledger rule stays in `tools/policy/policy_lint.mjs`, which already reads that file. No new write path.
- Sibling designs: of the open `design/*` notes that name these files, only `design/gov-metrics` is still to land on them. `R12-DESIGN-REVIEW-READINESS` is done and already in the base.
- `origin/main` at `dc1c212439` moves none of the named files.
- Size: 16 files, counted from the note; it fits L.
- Not re-run: the full mutation lane on the revised spike, the case of a merge base without the ledger file, the shell-tool sweeps, the `pre-bash.sh` sweep and the finder harnesses. Those figures are the note's. The stamp readings are from the first review, which took them on a byte-identical patch.
- The local linter runs had no token, so required-contexts was UNCHECKED in them. The red history was not read here.

The seat's token count is not reported by its harness.
