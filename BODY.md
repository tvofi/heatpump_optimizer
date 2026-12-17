This makes the closeout instrument's dry plan run in a cloud seat. Round 11's closeout group can then prepare its round-end run. `tools/audit/seat/closeout.py` read pull requests and issues through `gh pr list` / `gh issue list`. Both are GraphQL, which a cloud seat's proxy refuses. So the dry plan refused with `the pull requests cannot be read` before printing anything. `prune_refs.live_prs` now pages `repos/<repo>/pulls?state=all` over REST through `gh_read.read_pages` and maps each row to the `gh pr list` shape (`OPEN`, `MERGED` = closed with `merged_at`, `CLOSED`). `closeout.Ctx.open_prs` calls it, so there is no second reader. `open_issues` pages `repos/<repo>/issues?state=open` and drops pull requests. An unread list stays `None`, never empty.

The brief's named change (derive the round's own closeout group from the roster's round, with a round-11 self-test arm) is already on main: c64b6c335c and 76ecf98969, `self_group_for`. This pull request re-measured it and did not rebuild it (`## Null control`).

Alternatives: a `--prs-file` input fed by a hand REST dump lost, because it leaves the live reader broken in every cloud seat and adds a second input path. A REST reader inside `closeout.py` lost, because it would duplicate `prune_refs.live_prs`, which owns the PR read for both instruments.

PREPARATION PHASE ONLY: no apply step was run. Nothing was deleted, pruned or archived.

## Head

`8f9c77f1a2f44c2d518cbb4420a3c9d76ca09c7d`, merge base `173db73555bcffc771bffa235a073468fe63deec` (origin/main tip at the merge base, measured 2026-12-17T07:33Z). Repairs:
- `prune_refs.live_prs`: REST pager (was GraphQL `gh pr list`); default ceiling 10000 (100 pages of `gh_read.PER_PAGE`), refused past it, never truncated. The former `--limit 3000` truncated silently: origin holds 3225 pull requests (`## Figures`), so the oldest 225 heads read as PR-less.
- `closeout.Ctx.open_prs` -> `prune_refs.live_prs`; `closeout.Ctx.open_issues` -> REST `issues?state=open` less pull requests; `gh_json` deleted.
- `prune_refs --prs-limit` default 3000 -> 10000.

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 173db73555bcffc771bffa235a073468fe63deec...HEAD --mutant 'tools/audit/seat/closeout.py:162 LINE_REVERT' --cmd 'python3 tools/audit/seat/closeout.py --self-test'` -> `PROOF tools/audit/seat/closeout.py:162 LINE_REVERT: killed by tools/audit/seat/closeout.py, which the diff changed; green on the head and on an inert edit`
- Spec mutants, `mutant_run.py --probe --diff 173db73555bcffc771bffa235a073468fe63deec...HEAD --spec <spec> --cmd 'python3 tools/audit/seat/<file>.py --self-test'`, each `PROOF ... green on the head and on an inert edit`:
  - `prs-graphql` (`state=all` -> `state=open`), killed by prune_refs.py
  - `merged-as-closed` (MERGED arm deleted), killed by prune_refs.py
  - `truncate` (page ceiling -> 100 regardless of limit), killed by prune_refs.py
  - `failed-read-empty` (raise -> `return []`), killed by prune_refs.py
  - `issues-keep-prs` (pull-request filter deleted), killed by closeout.py
  - `closeout-prs-none` (`None` -> `[]` on a failed read), killed by closeout.py
- Failing test first: the new closeout arms against the base readers (the reader block swapped back to the merge base's text, the test arms kept): `closeout self-test: 52 checks, 3 failed` (REST issues, REST prs, no GraphQL); at the head, 0 failed. The new prune_refs arms at the base `live_prs`: `TypeError: live_prs() got an unexpected keyword argument 'run'`, rc 1.

## Null control

- The derived self group (already on main): `self_group_for` mutated to return `R10-{SELF_SUFFIX}` -> `closeout self-test: 48 checks, 5 failed` (the round-11 arms); restored -> 0 failed.
- A refused read stays `None` for both lists at base and head (arm `a refused read is None for both lists, never empty`, green at both ends: a preservation pin, not a kill).
- The dry plan writes nothing. `git ls-remote --heads origin` before and after the dry runs: `diff <(awk '{print $2}' heads.before|sort) <(awk '{print $2}' heads.after|sort) | grep -c '^<'` -> 0 heads removed. A non-zero count would mean a deleted head. The report directory holds 0 files, and `git status --porcelain` prints 0 lines.

## Figures

- pull requests on origin: `python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import prune_refs,collections;P=prune_refs.live_prs('tvofi/heatpump_optimizer');print(len(P),collections.Counter(p['state'] for p in P))"` -> `3225 Counter({'MERGED': 3047, 'CLOSED': 172, 'OPEN': 6})`
- `python3 tools/audit/seat/closeout.py --self-test` -> `closeout self-test: 53 checks, 0 failed`
- `python3 tools/audit/seat/prune_refs.py --self-test` -> `SELF-TEST PASS (108 checks)`
- `python3 tests/closure.py select --diff 173db73555bcffc771bffa235a073468fe63deec` -> `MODE: SCOPED -- 0 script(s) run, 42 scoped out.`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/audit/archscore/score.py --diff 173db73555bcffc771bffa235a073468fe63deec` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/mutation_table.py --pin-killed --base origin/main` -> `PIN KILLED: nothing to pin`
- `python3 vacuous_probe.py --repo . --head HEAD --base 173db73555bcffc771bffa235a073468fe63deec` (proto/vacuous-probe) -> `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`

## Dry plan (2026-12-17, not applied)

Roster: `dev/programme/rosters/wave-r11-groups.json` from `handoff/audit-r11-roster`, every origin head fetched first (roster carry 1cb52cd3's cure). Empty scratch `--orch-root` and `--seats-root`, so `local` reads 0 worktrees. Without `--verdicts-drained` the plan refuses, as it should while the bus watcher reads verdict refs:

```
$ python3 tools/audit/seat/closeout.py --roster-file wave-r11-groups.json --orch-root <empty> --seats-root <empty> --report-dir <empty>
DRY: --apply would REFUSE: 45 group(s) other than R11-CLOSEOUT-CLEANUP not done: R11-ARBITER-PLANT, R11-ARCH-fabric-learner, R11-CARRY-BEAT-RECORD, R11-CARRY-D0-CONTINUATION, R11-CARRY-DISPATCH, R11-CARRY-FIXER-CONTRACT, R11-CARRY-FOLD-ARM, R11-CARRY-LOOP-LEDGER, R11-CARRY-LOOP-POLICY, R11-CARRY-MACHINERY-CHECK, R11-CARRY-MERGE-TRAIN, R11-CARRY-PLAN-PAGE, R11-CARRY-POLICY-BUDGETS, R11-CARRY-PREDICT, R11-CARRY-RELAY-P12, R11-CARRY-ROSTER-WRITE, R11-CARRY-ROUND-METRICS, R11-CARRY-ROUND-START, R11-CARRY-TICK-OWED, R11-CARRY-TOOLCHAIN, R11-CI-CASE-SELECT-P3, R11-D3-JUDGE-RETAKE, R11-D3-PINS-actuation, R11-D3-PINS-fabric, R11-D3-PINS-inputs, R11-D3-PINS-solver, R11-D3-PINS-sysid, R11-D4-WHATIF-REFUSED-TEXT, R11-DX0-OWNER-ACTS, R11-GH-READ-PRCONTRACT-WIRE, R11-INTAKE-R10-RESIDUE, R11-OUTSIDE-START-APPROACH, R11-OWNER-COOLING-AUTORETURN, R11-OWNER-FAULT-HOLD, R11-OWNER-FAULT-TEXT, R11-OWNER-LANGUAGES, R11-OWNER-STEP-KICK, R11-SEAM-actuation-writes, R11-SEAM-cycle-reporting, R11-SEAM-cycle-reporting-p2, R11-SEAM-docs, R11-SEAM-inputs-freshness, R11-SEAM-learners, R11-SEAM-product-text, R11-SELFTEST-SCOPE-P3
closeout: REFUSED: refusing to schedule verdict/3551: the bus watcher reads the verdict refs; pass --verdicts-drained once the last verdict posts
rc=2
```

The same dry run with `--verdicts-drained`, which only states that the drain is assumed; still no `--apply`, rc 0:

```
DRY: --apply would REFUSE: 45 group(s) other than R11-CLOSEOUT-CLEANUP not done: R11-ARBITER-PLANT, R11-ARCH-fabric-learner, R11-CARRY-BEAT-RECORD, R11-CARRY-D0-CONTINUATION, R11-CARRY-DISPATCH, R11-CARRY-FIXER-CONTRACT, R11-CARRY-FOLD-ARM, R11-CARRY-LOOP-LEDGER, R11-CARRY-LOOP-POLICY, R11-CARRY-MACHINERY-CHECK, R11-CARRY-MERGE-TRAIN, R11-CARRY-PLAN-PAGE, R11-CARRY-POLICY-BUDGETS, R11-CARRY-PREDICT, R11-CARRY-RELAY-P12, R11-CARRY-ROSTER-WRITE, R11-CARRY-ROUND-METRICS, R11-CARRY-ROUND-START, R11-CARRY-TICK-OWED, R11-CARRY-TOOLCHAIN, R11-CI-CASE-SELECT-P3, R11-D3-JUDGE-RETAKE, R11-D3-PINS-actuation, R11-D3-PINS-fabric, R11-D3-PINS-inputs, R11-D3-PINS-solver, R11-D3-PINS-sysid, R11-D4-WHATIF-REFUSED-TEXT, R11-DX0-OWNER-ACTS, R11-GH-READ-PRCONTRACT-WIRE, R11-INTAKE-R10-RESIDUE, R11-OUTSIDE-START-APPROACH, R11-OWNER-COOLING-AUTORETURN, R11-OWNER-FAULT-HOLD, R11-OWNER-FAULT-TEXT, R11-OWNER-LANGUAGES, R11-OWNER-STEP-KICK, R11-SEAM-actuation-writes, R11-SEAM-cycle-reporting, R11-SEAM-cycle-reporting-p2, R11-SEAM-docs, R11-SEAM-inputs-freshness, R11-SEAM-learners, R11-SEAM-product-text, R11-SELFTEST-SCOPE-P3
rules: delete-handoff-pr-merged=1, delete-merged-into-main=201, keep=8, keep-live-session=4, keep-open-group-design=22, keep-young-tip=187, residue-closed-pr=22, residue-no-pr=4005
plan: 4229 tag(s), 4229 delete(s), 221 kept
step in-main: BLOCKED
  - state doc dev/programme/round11/state/PLAN-TABLE.md is not in origin/main
  - state doc dev/programme/round11/state/FLOW-BOARD.md is not in origin/main
  - state doc dev/programme/round11/state/RESUME-CURRENT.md is not in origin/main
  - state doc dev/programme/round11/state/NEXT-SESSION-PROMPT.md is not in origin/main
  - design-verdict/R11-CARRY-DRAWMAP is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design-verdict/R11-CARRY-DRAWMAP
  - design-verdict/R11-CI-CASE-SELECT is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design-verdict/R11-CI-CASE-SELECT
  - design-verdict/R11-OUTSIDE-HONEST-STARTS-RUNS is cited bare by dev/programme/rosters/wave-r10-groups.json (+1); retarget it to archive/design-verdict/R11-OUTSIDE-HONEST-STARTS-RUNS
  - design/R11-CI-CASE-SELECT is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/R11-CI-CASE-SELECT
  - design/R11-CI-CASE-SELECT-P2 is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/R11-CI-CASE-SELECT-P2
  - design/R11-OUTSIDE-HONEST-DHW-RUNS is cited bare by dev/programme/rosters/wave-r10-groups.json (+1); retarget it to archive/design/R11-OUTSIDE-HONEST-DHW-RUNS
  - design/R11-OUTSIDE-HONEST-METERED-FLOOR is cited bare by dev/programme/rosters/wave-r10-groups.json (+1); retarget it to archive/design/R11-OUTSIDE-HONEST-METERED-FLOOR
  - design/R11-OUTSIDE-HONEST-STARTS-RUNS is cited bare by dev/programme/rosters/wave-r10-groups.json (+1); retarget it to archive/design/R11-OUTSIDE-HONEST-STARTS-RUNS
  - design/R11-OUTSIDE-SELF-SETTING-PUMP is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/R11-OUTSIDE-SELF-SETTING-PUMP
  - design/R11-PRE-NEW-DIMENSIONS is cited bare by dev/programme/rosters/wave-r10-groups.json (+1); retarget it to archive/design/R11-PRE-NEW-DIMENSIONS
  - design/R11-PRE-PARALLEL-PIPELINE is cited bare by dev/programme/rosters/wave-r10-groups.json (+1); retarget it to archive/design/R11-PRE-PARALLEL-PIPELINE
  - design/R11-PRE-SECURITY-PRIVACY is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/R11-PRE-SECURITY-PRIVACY
  - design/R11-PRE-SHARED-FILES is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/R11-PRE-SHARED-FILES
  - design/R11-VALVE-REFERENCE is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/R11-VALVE-REFERENCE
  - design/r11-ci-3885-queue is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/design/r11-ci-3885-queue
  - fix/r11-carry-loop-ledger is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/fix/r11-carry-loop-ledger
  - fix/r11-policy-token-cap is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/fix/r11-policy-token-cap
  - handoff-body/fix-codeql-perms is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/handoff-body/fix-codeql-perms
  - handoff/plan-r11-d3-amend is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/handoff/plan-r11-d3-amend
  - handoff/r11-ci-case-select-p2 is cited bare by dev/programme/rosters/wave-r11-groups.json; retarget it to archive/handoff/r11-ci-case-select-p2
step refs: ok
local: 0 to remove, 0 kept
step local: ok
step issues: BLOCKED
  - 43 open issue(s) beyond the successor (none named) await a disposition, first #201
```

Counts: 45 groups other than R11-CLOSEOUT-CLEANUP not done. Plan: 4229 archive tags and 4229 deletes, 221 refs kept. Kept by rule: keep 8, keep-live-session 4, keep-open-group-design 22, keep-young-tip 187. Deleted by rule: delete-merged-into-main 201, delete-handoff-pr-merged 1, residue-no-pr 4005, residue-closed-pr 22. The `in-main` step is BLOCKED on 4 round-11 state docs not in main and 20 bare citations of refs to go. The `issues` step is BLOCKED: 43 open issues await a disposition.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
