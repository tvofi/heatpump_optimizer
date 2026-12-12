Round 11 evaluation, revision 7 (evaluator seat; decision 0018, `dev/governance/roles/evaluator.md`). `python3 tools/audit/check_scopes.py --repo . --round 11` at main cd983524fb refused the round start with 31 gaps; this revision grades the 17 objects it named, re-points the 12 round-10 builders it named, and records `merged` on card E11-N-P744-SCOPE. The one remaining gap by design is the review sha (see `## Friction`); the `tokens_per_change` builder line also stays at main's roster until the roster branch lands, as `## Null control` shows.

What the evaluation records (each row's `evidence` holds its command; `revision_7` holds the account):

| object | verdict | command behind it |
|---|---|---|
| `.github/workflows/main-cancel.yml` | keep (NO-READ yield) | `prelude.workset('code','')`; `wc -l`; added 91f6e91bea, pull request 3899, after v10.0.0 |
| `.github/workflows/selftest-absorb.yml` | keep (NO-READ yield) | `prelude.workset('code','')`; `wc -l`; added 1b4070dfd4, pull request 3972, after v10.0.0 |
| `dev/governance/dimensions/DX0.md` | keep (NO-READ yield) | `dimension_read.py --round 10` prints no DX0 row; `check_scopes.py --round 11` row `ok DX0 seats=5` |
| `tools/audit/seat/instruments/churn_guard.py.md` | keep (NO-READ yield) | `instrument_cost.py --ref cd983524fb`; `churn_guard.py --self-test` |
| `tools/audit/seat/instruments/ci_rerun.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `ci_rerun.py --self-test` |
| `tools/audit/seat/instruments/ci_supersede.sh.md` | keep (NO-READ yield) | `instrument_cost.py`; `ci_supersede.sh --self-test` |
| `tools/audit/seat/instruments/corpus_mirror.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `corpus_mirror.py --self-test` |
| `tools/audit/seat/instruments/head_ready.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `head_ready.py --self-test` |
| `tools/audit/seat/instruments/leak_detectors.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `leak_detectors.py --self-test` |
| `tools/audit/seat/instruments/owner_only.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `owner_only.py --self-test` |
| `tools/audit/seat/instruments/product_reads.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `product_reads.py --self-test` |
| `tools/audit/seat/instruments/regret_oracle.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `regret_oracle.py --self-test` |
| `tools/audit/seat/instruments/selftest_absorb.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `selftest_absorb.py --self-test` |
| `tools/audit/seat/instruments/session_yield.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `session_yield.py --self-test` |
| `tools/audit/seat/instruments/shell_hazard.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `shell_hazard.py --self-test` |
| `tools/audit/seat/instruments/token_ledger.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `token_ledger.py --self-test` |
| `tools/audit/seat/instruments/toolchain.py.md` | keep (NO-READ yield) | `instrument_cost.py`; `toolchain.py --self-test` |

No row is a `change` or a `remove`, so no card is added. Each yield is NO-READ because the object landed after the graded window (`git merge-base --is-ancestor <adding merge> v10.0.0` rc 1 for each) and no tracked record reads a refusal with its outcome; the record that would read it is named in each row.

Builders in `dev/audit/yardstick/round10/OBJECTIVE.json`: the groups named are done (R11-READS-RESIDUE merged as pull request 3816 though its roster `pr` is null; R11-PRE-ROUND-METRICS 3612; R11-PRE-TOKEN-LEDGER 3906), and no group the roster on main can hand a build (`roster_lib.carry_receivable`, 26 groups) owns any of these reads. `check_scopes.py` reads a builder only as such a group or `card:<id>`, and has no done form. Each term now names the accepted card of this record whose proposal names that read, and a `built` key names the read now on main where one exists:

- `regret`, `operation`, `generality`, `unowned`, `escapes`, `coverage` -> `card:E11-N-INTAKE-BUILDER` (its proposal lists these reads); built: `regret_oracle.py` (3704), `product_reads.py` (3665)
- `injected` -> `card:E11-INJECTED`
- `product_green` -> `card:E11-SCORECARD`; built: `round_metrics.py` `product_green` (3644)
- `lead_time`, `closure_slip`, `unexamined` -> `card:E11-N-P744-SCOPE` (its proposal names all three); built: `round_metrics.py` (3644; 3658)
- `tokens_per_change` -> `R11-CLOSEOUT-CLEANUP` (the orchestrator's ruling on the revision-7 BLOCKED Question: that group absorbed R11-CARRY-ROUND-METRICS and owns keeping the term's reading current; not a card); built: `tools/audit/seat/token_ledger.py` (3906, 8f22a3b284)

Card E11-N-P744-SCOPE: `merged` 5854e4f69e (pull request 3658). Review note Q1 says to record the later of 3657 and 3658 once both are on main; 3658 is the later one on main's first-parent line, `git diff --name-only 5854e4f69e^1 5854e4f69e` names `tools/audit/seat/round_metrics.py` (one of the card's paths), and `closure_slip` and `unexamined` first appear in that script's docstring at that merge. Recording it is a record update like revision 6's nine; this seat built nothing for the card.

## Head

`be1f45c03adcc7104490835758ad46326783133a` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4264.md`. The authored code head is `0af993a4851f2c90c43efc0f1e802046a36081c5`.

`ad8f0475be3788e8b92c73359cb2d5cb28c3ce24` merges origin/main `ec99a2d6cf` into the authored code head `0af993a4851f2c90c43efc0f1e802046a36081c5` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

0af993a4851f2c90c43efc0f1e802046a36081c5, graded at origin/main cd983524fb22e34b93f3c1b56491194a10caefcb (2026-12-12 UTC).

## Mutation proof

n/a: record-only diff (two JSON records under `dev/audit/yardstick/`, no code). The perturbation is the null control below: deleting one added verdict makes `check_scopes.py --round 11` refuse that object by name again.

## Null control

- Base cd983524fb: `python3 tools/audit/check_scopes.py --repo . --round 11` -> rc 1, `FAIL start evaluation round=11: 31 gap(s)`.
- Head: the same command -> rc 1, `2 gap(s)`: `term tokens_per_change builder R11-CLOSEOUT-CLEANUP is no group the roster at the ref can still hand a build` and `at review sha 83dc9488... graded other objects than this record`. The first holds because main's `dev/programme/rosters/wave-r11-groups.json` has R11-CLOSEOUT-CLEANUP at stage `carries-open`, which `roster_lib.carry_receivable` refuses; on handoff/audit-r11-roster (1c56193dac) it is `not-started`.
- Head with handoff/audit-r11-roster's roster: in a scratch worktree at the head, replace the roster file with 1c56193dac's and commit -> `1 gap(s)`, the review-sha line only.
- Perturbation: in that scratch worktree, delete the `tools/audit/seat/instruments/app_approve.sh.md` row and commit -> `2 gap(s)`, the new one `has no keep/change/remove verdict for tools/audit/seat/instruments/app_approve.sh.md`.

## Figures

- start-evaluation gaps, base and head: `python3 tools/audit/check_scopes.py --repo . --round 11` -> 31 at cd983524fb, 2 at the head, 1 with handoff/audit-r11-roster's roster
- instrument cost rows: `python3 dev/audit/rounds/round11/evaluation/instrument_cost.py --repo . --ref cd983524fb --start v7.0.0 --end v10.0.0 --roster cbd6d9185166:dev/programme/rosters/wave-r10-groups.json` -> `OBJECTS 143`; each of the 14 graded guides reads 0 lines at the window's start, 0 window merges, 0 roster groups
- self-tests: `python3 -I <script> --self-test` for each of the 14 instruments -> rc 0 each, its last line quoted in its row
- `python3 tools/audit/check_scopes.py --repo . --self-test` -> rc 0, `SELF-TEST passed`
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh` -> rc 0, `MODE: SCOPED -- 0 script(s) run, 41 scoped out`: no measured closure holds either record
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 tests/mutation_table.py --pin-killed --base origin/main` -> `PIN KILLED: nothing to pin`
- vacuous probe (round note) -> `VACUOUS-PROBE: PASS -- 0 changed production file(s)`

## Red checks

none

## Forward-carry

none

## Friction

- evaluator-review-sha: contradiction: brief item 3 asks to move `review.sha` forward to the graded main, but `check_scopes.py` requires that sha's EVALUATION.json `objects` to equal the record's, and main's lacks the 17 new rows. The sha is the reviewer's field (`evaluator.md`, "The reviewer"; revision 6's `review_owed`), so it is not moved here; the evaluation reviewer's approve at this head clears it. Carry: dismissed: the evaluation reviewer's own step, which the relay dispatches after this handoff
- evaluator-builder-done-form: unenforced: `check_scopes.py` reads a NO-READ term's builder only as a receivable roster group or `card:<id>`, so a term whose builder group is done has no form to record that. The orchestrator ruled R11-CLOSEOUT-CLEANUP the builder of `tokens_per_change`; main's roster still has that group at `carries-open` (not receivable), so the builder line clears when handoff/audit-r11-roster lands, not at this head. Carry: dismissed: the roster branch's merge, the orchestrator's
- seat-identity: contradiction: the brief's standing terms give git user.name `tvofi`; the seat's setup line pins `hpo-fixer`. The commit is authored `hpo-fixer`, as revision 6's was. Carry: dismissed: no record moves either way
- PREPR_SKIP_CLOSURES: cost: prepr ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) as the owner's ruling sets. Carry: dismissed: the ruled default

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

