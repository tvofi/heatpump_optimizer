Mutation test debt for `custom_components/heatpump_optimizer/comfort_band.py` (group R11-MUTPIN-comfort-band, register R11-MUTATION-SURVIVOR-ROUTING). Each of the module's unpinned sites at the merge base is now killed and pinned under `killed_by`. Kill rate: **13 killed / 13 sites in scope (100%)**, 0 equivalent, 0 accepted gap.

The box drain (handoff/mutpin-b06 369d380e, measured at 004f30d3f5) counted 14 unpinned sites. At this merge base (a5dbe3d3) the inventory counts 13, so the 14th is out of scope: it was pinned or moved on main since. The new `comfort_band_edges()` in `tests/config_flow_steps.py` (the driver that already holds 15 of this module's pins) calls `comfort_band.violations` with each rule sitting exactly on its boundary. It checks both the base band and the weekend pair; the weekend pair runs through `_pair_violations`, the code the holiday pair also uses. It asserts the full `(field, code)` list each call returns. It never re-implements the rule: every expected value is a literal outcome (refused or passes), not a formula.

Matrix check for D12: n/a. The diff touches only `tests/`, with no change under `custom_components/` or `www/`, so it reaches no D12 axis.

## Head

`tests / closures` is green at `3c93ce3c61a6594f79f002226f33bf55c6341181` (CI run 48748869938, completed 2026-12-11T09:40Z). No bot re-record commit is on this branch: `git log --format='%h %an %s' a5dbe3d3..3c93ce3c -- tests/closures.json` lists only main's commits, and the repair reached the branch as #4230 (41b8feb2) inside the merge 7fc9bb22 (`git merge-base --is-ancestor 41b8feb2ae 7fc9bb22` exits 0, against `00a1fbe7` exits 1). Body proof at this head (2026-12-12 UTC): `node tools/policy/policy_lint.mjs --pr-body BODY.md --head 3c93ce3c --pr 4231` rc 0 (`0 error(s)`; red-history names `tests / closures`, `tests / closures-autofix`, `tests / fast (3.14, 1/4)`, `tests / nightly-status`); `python3 tools/audit/carry_audit.py check --body BODY.md` rc 0 (`2 routed, 0 unrouted`); `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md` rc 0.

`3c93ce3c61a6594f79f002226f33bf55c6341181` merges main `e659125` into the previous head: an automatic merge by the orchestrator, no resolution (main carries #4238 (1a856f00), the features-freeze fix verdict ae9a6789 names as the only red; pure main merge). The reviewed code is unchanged.

`7fc9bb2231515828133c35b811283590240c69a8` merges main `fdb191b` into the previous head: an automatic merge by the orchestrator, no resolution (main carries #4230 (41b8feb2), the closures fix the verdict at 00a1fbe7 named as the only red). The reviewed code is unchanged.

`00a1fbe7fdb88571458b5b8e23247a99d4a99219` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

bf3a9b0c5386905469457e203fcafc5075d19b6c, merge base a5dbe3d3a034ea81adbedcbfd967bed407465dd1 (origin/main at 2026-12-10T20:25Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec spec.json --cmd 'python3 tests/config_flow_steps.py'` (with `PYTHONPATH=tests/hastub`). The spec has 13 one-line mutants, one per unpinned site. Results at the head:

- `SURVIVED NULL`.
- KILLED: 139_CMP, 148_CMP, 157_CMP_lo, 157_CMP_hi, 167_CMP_lo, 167_CMP_top, 169_CMP, 169_GUARD, 215_GUARD, 246_CMP_lo, 246_CMP_hi, 255_CMP_lo, 255_CMP_top (rc=0).

The same spec at the merge base, i.e. without `comfort_band_edges()`:

- `SURVIVED NULL`.
- 11 SURVIVED: 139_CMP, 148_CMP, 157_CMP_lo, 157_CMP_hi, 167_CMP_lo, 167_CMP_top, 169_CMP, 169_GUARD, 246_CMP_lo, 246_CMP_hi, 255_CMP_top.
- 2 KILLED: 215_GUARD and 255_CMP_lo. Main's own config_flow_steps.py already killed these two; they were unpinned only because no drain had recorded them. The new edge checks kill both as well: "night above day refused" kills 215_GUARD, and "night on the minimum passes" kills 255_CMP_lo.

The ledger rows were written by the tree's own writer. `module_drain.py` from dispatch/mutpin-kit, with drivers limited to `tests/config_flow_steps.py`, ran `mutation_table.py --drain` at bf3a9b0's parent ba666349. Its output:

- null control `comfort_band.py:72 NULL_COMMENT survived every driver`;
- `PIN KILLED: 13 pinned, 0 left unpinned`;
- `DRAIN: measured, 9 anchor(s) to record`.

`mutation_table.apply_drained` (the code nightly `mutation-ledger-push` runs) then applied those rows. That commit changed only ledger rows, so the head's tests are the tests that were measured.

## Null control

Unmutated tree:

- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` gives rc=0, and all 15 `comfort band edge:` checks read `ok`.
- The `SURVIVED NULL` lines above (at the head and at the merge base) show the command is green on an unmutated tree.
- `mutation_table.py --pin-killed --base origin/main` reports `0 new unpinned site(s)`, because the diff adds no production line.

## Figures

- unpinned sites in comfort_band.py, before: 13 (merge base). Rule: `python3 tests/mutation_table.py --list <KIND>` for each of the 7 kinds, counting the `UNPINNED custom_components/heatpump_optimizer/comfort_band.py` lines (11 CMP_BOUND, 2 GUARD_OFF, 0 others).
- unpinned sites in comfort_band.py, after: 0 at the head, by the same rule.
- package unpinned total: 551 at the merge base → 538 at the head. Source: `python3 tests/mutation_table.py --pin-killed --base origin/main`, header line `538 unpinned site(s) of 9138 candidate sites, 551 at the ratchet base`.
- kill rate: 13/13 killed, 0 equivalent, 0 gap. The 13 sites come from the rule above; the kills are the mutant_run results under `## Mutation proof`.
- structure: `python3 tests/structure.py` reports `STRUCTURE RATCHET PASSED`.
- scoped gate: `python3 tests/closure.py select --diff a5dbe3d3 --workdir $D` gives `MODE: SCOPED -- 3 script(s) run`: config_flow_steps.py rc=0, doc_claims.py rc=0, entities.py rc=0 (`ALL 2947 ENTITY CHECKS PASSED`).

## Red checks

- `tests / closures` was red at `00a1fbe7fdb88571458b5b8e23247a99d4a99219` (job 149596879265): `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`. `tests / closures-autofix` at the same head printed `AUTOFIX: skip-merge-failed` (job 149628157809), so no bot commit repaired it. The repair is main's hotfix #4230 (41b8feb2), merged into this branch at `7fc9bb22`, where `tests / closures` reads success, and again at `3c93ce3c`. The red is inherited from main: the cause is main's 0cd09e404c (`tests/entities.py` began parsing `verify_eight.py`), and this diff (`git diff --name-only a5dbe3d3...3c93ce3c`: `tests/config_flow_steps.py`, 9 `killed_by` json files, `dev/programme/delivery/4231.md`) neither adds nor removes a read of `tests/entities.py`. Cheaper detector: none at this pull request's layer. The only local detector is `tests/closure.py check --in-dir <recording>`, whose recording of `tests/entities.py` costs about 41 min per push (#4230's null control), no cheaper than the CI job that found it, and prepr.sh's closures step runs that same recording. The cheaper moment was main's push of 0cd09e404c, and #4230 owns that cause. Carry: dismissed: inherited from main, repaired by #4230.
- `gate` and `tests / fast (3.14, 1/4)` (tests/entities.py, 4 of 3073 checks, all one cause): tests/features.py has 106245 lines, above the 106244 that tests/features_frozen_budgets.json records. This red is inherited from main, which has the same count; this diff does not touch tests/features.py. Hotfix #4238 fixes it (ciproxy/4231-7fc9bb22 RESULT.md).

## Forward-carry

Carry 0 (gap rows need an `owner` and a `due` key; moved from R11-MUTATION-SURVIVOR-ROUTING carry 5): answered by construction. This diff writes no `survivor_triage` row: 0 gap, 0 equivalent, and every site is under `killed_by`. Control: `git diff --name-only a5dbe3d3...HEAD -- tests/mutation_ledger/survivor_triage/` prints nothing; `python3 tests/mutation_table.py --routing` exits 0 at the head (`0 gap unowned, 0 gap past due`). Carry: dismissed: no gap row written, so nothing to route.

## Friction

- module-drain-scripts: cost: `module_drain.py` (dispatch/mutpin-kit) drives all 25 reaching drivers (about 45 min of baselines, the reason b06 hit its 2 h limit). Limiting `--scripts` to the driver that owns the pins drained this module in under 10 min. Carry: dismissed: out-of-tree kit overlay; P-R11-MUTPIN-DRAIN-MODULE already proposes its in-tree form.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none




