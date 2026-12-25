Fix review: merge e60a7d78d35299bff178e0c47d185e79e9274137
pending-ci: gate

Group R12-GOV-selftest-policy, first round, at the head above on `4c8394524d`. Policy content in the diff, for tvofi: the new `ledger-growth` refusal in `tools/policy/policy_lint.mjs` and the ledger's `_comment`. The body names it first. `tools/release/` and `.claude/hooks/` are code-owned.

No blocking finding. The four notes below are not blocks.

## Findings

1. Note: ledger-pairing: the rename exception does not check for a rename. With one recorded entry re-pointed from `CLAUDE.md` to `dev/governance/roles/fixer.md` and no file renamed, `ledger-growth` gives 0 findings, so a defect fixed in one file can pay for the same one recorded in another. The total cannot grow, the entry shows in the diff, and the approved design specifies this pairing. The body's "no way round it" is a little stronger than the code.
   Carry: R12-CLASS-CLOSE-GOV
2. Note: driven-table: `DRIVEN` in `check-wave-script.mjs` is a hand-written table. A new workflow script with no drive fails by name (seen). The same script plus a `DRIVEN` entry naming a drive that does not exist passes, 329 of 329. The seven present entries are not affected.
   Carry: R12-CLASS-CLOSE-GOV
3. Note: reap-rows: two older rows of `app_push.sh --self-test`, "and leaves none of prepr's tree alive" (TERM and INT), failed in this box in every run but the first, on the unmodified base as well as at the head. They count with `kill -0`, which also counts a zombie; a slow-reaping PID 1 is the likely cause, not proven here. The change does not touch them. The first run at the head was green, 261 checks, 0 failed.
   Carry: R12-CLASS-CLOSE-GOV
4. Note: declared-survivors: four `die` sites of `app_push.sh` survive (lines 285, 518, 534, 538: no temporary file, `HEAD` unreadable in three modes). The body lists these kinds and the design records them as a non-goal.
   Carry: dismissed: recorded non-goal of the approved design

## Measured here

Finders' harnesses, base then head:

| harness | base | head |
|---|---|---|
| `G2_2.mjs`, classes with no mutant | 3 | 0 |
| `G4_1b.py`, survivors of 28 | 20 | 1, inside the self-test |
| `G4_3.py` `approve_held_runs.sh`, survivors of 10 | 5 | 0 |
| `G4_3.py` `app_comment.sh`, survivors of 23 | 19 | 1, the carried-body write |
| `G4_4.sh`, mutant killed | 0 | 1 |
| `replace_drive.mjs`, lossy and general arm | rc 0, 0 refusals | rc 1 |
| `gate.py` self-test with the one-sided guard off | rc 0 | rc 1 |
| `check-wave-script.mjs` with the stamp's main gate off | rc 0 | rc 1 |
| movers, wrap, shallow, stamp-gate and `gate_missing.py` probes | flat | flat, by design |

- `G4_2.sh` at the base printed killed 1, but only the two rows of note 3 failed and the row for `main` stayed ok, so the refusal was unpinned there. At the head the `main` site is killed in the sweep below.
- `app_push.sh`, the site rule of `G4_3.py` in a driver of mine that leaves out the two rows of note 3 and stops at the first other failing row: 38 of 42 killed. A first sweep without that exclusion was void and is not used.
- Mine, linter: larger count, rename count bound, one-for-one pairing, suppressible, base reader null, `applyKnownBad` pass-through: 6 of 6 killed. Hooks: the fail-open `cd` in two hooks, five list members, the shallow query: 8 of 8 killed.
- `field_coverage.mjs`: ok, 0 blind, 0 dead, 0 refused. `selftest_scope.py static`: 135 steps, 0 problems. `closure.py select`: scoped, 5 scripts.
- Full mutation lane `policy_lint_mutants.mjs`: ok, both record arms included.
- A planted `gh issue` line, reseeded: at the base the next run has no finding for it; at the head the reseed prints one warning and the next run refuses with one `[ledger-growth]`. Both ends also give two `[budgets]`.
- Self-tests of all nine tools and hooks, `check-wave-script.mjs`, the default linter and `tests/structure.py`: green at the head in the first run.
- `stamp.py` outside its self-test is AST-identical. In the shell tools and hooks every hunk lies after the self-test guard. In `gate.py` and `dependabot_merge.py` only the self-test and its helper change.
- `inherited_excess_loc` measures 810 at the base and at the head, so the lowered cap records a gain main holds. No budget is raised.
- No version, release-notes or claim file is touched. The head merges cleanly with `origin/main` `771c3df737`, which moves none of these files. The body names this head and passes the body lint.

## Not measured

- The body's wider `app_push.sh` count (26 of 36) uses another site rule than mine; its `pre-bash.sh` sweep (150 of 169) was not re-run. Both are the fixer's figures.
- No gate, `tests/entities.py` or `policy_lint_envmatrix.mjs` run here.
- The red history was not read here. No pull request exists yet, so no check run was read.
