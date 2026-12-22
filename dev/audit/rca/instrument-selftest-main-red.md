# instrument-selftest-main-red: a ledger cap summed over the tree, asserted on every pull request

Root-cause analysis (`dev/governance/roles/root-cause.md`) of the `governance /
instrument-self-tests` red on `main` and on every open pull request from 2026-12-09T20:54Z.
Measured at `origin/main` `84b68dc994`. The owner's order of 2026-12-09 asks for a permanent
process countermeasure, elimination before an earlier detector.

## 1. Reproduction

At `84b68dc994`, `python3 -I tools/audit/check_scopes.py --repo .` exits 1 with one refusal:

    FAIL D5 mode=cells seats=10 universe=1033 [... s10:445f/0loc/4564u]
       over ledger.max_units 4500: s10 holds 4564 units

`check_scopes.py --self-test --repo .` fails on four arms, all of them live-tree null
controls: `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in
.claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default
invocation exits 0 on the live scopes`. `dev/audit/harnesses/owner_only_channel.py` fails `SCOPES
null`, because it runs the default invocation over the committed table with its fixture dimension
added. CI shows the same four arms and the same harness arm (#4201, job 148695864973).

The "D1 owned twice" and "D2 unowned" lines in the failing log are not the failure. They are
the self-test's own perturbations printing what they refuse, and they print on a green run too.
`accepted: owned twice False, unowned False` means both perturbations were refused, as intended.

## 2. Where it came from: a semantic merge race

D5 `s10` holds 4500 units at most (`dev/audit/config/scopes.json`, `D5.ledger`). Its units at
each first-parent commit (counted with `text_ledger.units_of` over the seat's files at that
commit; the script is in section 8):

| commit | what merged | s10 units | check |
|---|---|---|---|
| `f56bf59fe1` | #4198 | 4490 | ok |
| `9a08a4a37f` | #4146 (+10, `tools/plan/`) | 4500 | ok |
| `13f1e3326b` (built: `f56bf59fe1` + #4197's head) | #4197 alone (+6, `dev/audit/harnesses/r11_d0_solver_basins.py`) | 4496 | ok |
| `037b184326` | #4197 on top of #4146 | **4506** | **refused** |
| `84b68dc994` | #4172 (+58, `tools/plan/`) | 4564 | refused |

The `governance / instrument-self-tests` job passed on #4146 (job 148408729749), #4197
(148327910002) and #4172 (148558025838). The steps ran on each and were selected, because both
steps' entries in `tools/ci/selftest_closures.json` set `objects: true`. Each pull request's run
was correct for the tree it measured. The cap is a sum over all the files of a seat, so two
diffs that each fit the headroom overflow it together. No diff owns the red, and no per-pull-request
run can see it. `merge_train.py`'s classifier then reads the red as introduced by each later
head, because the merge base was green, so it sent C8 fixers to #4206, #4202, #4130 and #4195 on
2026-12-09 (seat ledger lines 44103, 44221, 44372 and 44398).

## 3. Named cause

`check_scopes.py --self-test` and `owner_only_channel.py`'s `SCOPES` arm use the **live tree
measured against a committed cap** as a null control. The cap (`D5`/`D6` `ledger.max_units`)
bounds a sum that every pull request touching a comment in a seat's files moves. A per-pull-request
gate cannot hold an additive invariant across concurrent merges, so the gate turns a
round-start finishability property into a red that lands on a random later merge. The
property is the cap's `_rule`: "a seat that grows past it is re-cut here".

## 4. Process state: (c)

The process existed and was followed: every pull request ran the steps, and they passed. It did
not produce the intended result, a green `main`, because a per-head unit cannot measure an
invariant over the merge of two heads. This is not (b): no seat skipped anything. It is not (d)
either: the precondition, that no two pull requests' runs overlap, never held. The batch
`--overlap` trains ruled on 2026-12-06 raised the race's rate, and both `main` instances
followed that ruling (2026-12-07 and 2026-12-09). Since this is (c), a firmer instruction would
change nothing. The countermeasure changes the unit.

## 5. Instances

**This class: a D5 cap breach reddening instrument-self-tests.** Each instance is one
`scopes.json` re-cut or cap move (`git log -- dev/audit/config/scopes.json`):

| date | commit / PR | how | reached main |
|---|---|---|---|
| 2026-11-26 | `7df39f349a` | race: #3869 and #3883 each added `tests/features.py` comments, so s7 went to 4520 and 4508 | no |
| 2026-11-22..12-01 | #3872 | the cap was raised 4500 -> 4513 instead of a re-cut (`dev/audit/rca/r11-rca-metric-gamed.md`) | no |
| 2026-11-30 | `d65faa1998` | the branch's own diff (s7 4517) | no |
| 2026-12-01 | `d9a364219b` | the branch's own diff (s8 4519) | no |
| 2026-12-01 | `a20ca56b80` | the branch's own diff (s8 4502) | no |
| 2026-12-06 | `7d28869eee` | race: a main merge into a branch, branch +16 and main +8 (s6 4507) | no |
| 2026-12-07 | #4117 then hotfix #4182 (`2c22955e7d`) | race on merge (s6 4504 at `9cd3b1e4`) | **yes**: about 9 h, 07:00Z to 15:59Z |
| 2026-12-09 | #4146 x #4197, then #4172 | race on merge (s10 4506, then 4564) | **yes**: open from 20:54Z |

That is eight instances in 14 days, four of them races and two on `main`.

**Other `main` reds on instrument-self-tests in the seat ledger**
(`grep -n 'main.red.*instrument-self-tests' seat-ledger.md`):

- 2026-11-01: a policy_lint fixture was vacuous.
- 2026-11-09: a selftest_scope hang.
- 2026-11-10 through 11-22: the selftest-table drift family, 17 hotfix pull requests. Its own
  RCA is `R11-RCA-SELFTEST-TABLE-DRIFT`, and the class is barriered (`R11-SELFTEST-TABLE-ADDITIONS`).
- 2026-12-03: table drift again (#4065).
- 2026-12-04: a release.yml pin (#4058).
- 2026-12-09 12:04Z: a 120-minute job timeout, cancelled rather than failed
  (R11-CI-SELFTEST-TIMEOUT).

Counting this class's two, that is 7 distinct causes over 39 days. The cap race is the only one
whose red no single diff introduces.

## 6. How far the class reaches

The shape is a sum over the tree held under a committed number, checked per pull request.

- **Ledger caps (D5, D6).** Built here. D6's cap has the same shape and is lifted by the same
  change.
- **`tests/structure_budgets.json`.** The same race is possible: two diffs each inside a
  metric's headroom can overflow it together. #4206 ("re-record structure budgets for the
  combined head") is that race's repair. It is not changed here, because budgets are policy
  (`CLAUDE.md` rule 2, `ratchet-budgets.md`). It is recorded for the owner, and `main`'s full
  run is its detector.
- **`tools/ci/selftest_closures.json`.** A set that merges add to rather than a sum. Barriered
  already by `selftest_absorb.py`.
- **Coverage, classification and disjointness in `check_scopes.py`.** These are per-file. A
  diff that adds an unclassified file fails its own run, and a race needs two diffs editing
  `scopes.json`, which git shows as a conflict. They stay live.
- **The Darwin self-test beat** (about 15 instruments red since 2026-12-08T17:10Z, from
  `digest/state/darwin-selftest.json` at `53a7d0b2c4`). This is **not the same cause**. None
  of the 14 reds reads a cross-pull-request sum. They read the host:
  - `offline_spy.py`: `OSError [Errno 66] Directory not empty` on `/var/folders` cleanup.
  - `bus.sh`: names that differ only by case, on a case-insensitive filesystem.
  - `cloud_dispatch.py`, `heartbeat.sh`, `open_pr.sh`, `pr_args.sh` and `update_pr.sh`: test
    pushes to scratch origins that fail under load.
  - `prepr.sh`: the 3000 s timeout.
  - `gh_calls.py`: fails `gh api dot segments resolving to #201 is refused` both under the
    seat's environment and under `env -i` with a fresh `HOME` and `TMPDIR`, measured here. So
    that one is platform path handling, not leaked environment.

  The arms that the Linux CI job prints at `26e96ab1` (`round_metrics`' `unexamined`,
  `owner_only`'s `host null`) pass there. The two families share only the upper class, a
  self-test whose outcome depends on state outside its fixture. The countermeasures differ:
  this one removes a tree-wide sum from a per-head gate, and the Darwin one needs host
  hermeticity (a private `TMPDIR`, a case-sensitive fixture, retried scratch pushes). That stays
  with the `P-R11-DARWIN-SELFTEST-*` proposals at round-end triage. Folding it in here would
  widen this change past its bound.

## 7. Cost test

The unit is wall-clock per occurrence, as `defect-root-cause.md` sets it. The frequency is this
class's measured rate: 8 instances in 14 days (0.57/day), 2 of them on `main` (0.14/day).

**cost(defect).**

- A `main` instance holds `main` red. The 2026-12-07 instance lasted about 9 h. The 2026-12-09
  instance has lasted 3 h+ so far.
- A main instance reds every open pull request's job. The classifier misattributes the red, so
  each pull request draws a C8 fixer: 4 opus fixers fired on 2026-12-09, each about 30 to 60 min
  of seat time and a 35 min CI job.
- It also draws a dispatch-seat diagnosis (about 1 h, inconclusive on 2026-12-09), a hotfix (a
  re-cut plus review plus a train slot, about 2 to 7 h wall-clock) and this RCA.
- A conservative sum for one main instance: about 6 h of fixer seat time and 7 h of red `main`.
- An in-branch instance costs one re-cut commit (about 30 min of fixer time) plus one CI rerun
  of the job (about 35 min).

Expected cost per day without a countermeasure:
0.14 x (6 h + 7 h) + 0.43 x 1.1 h, which is about **2.3 h/day**.

**cost(countermeasure, recurring), measured.** `hermetic_caps` reuses the per-file unit cache
the live arms already fill. The added work is one `ledger_units` pass per ledger dimension and
two D5 `check` calls (the boundary arms). Measured on the local Darwin box at
`84b68dc994`: 3.2 s per `--self-test` run (0.5 s for `hermetic_caps` on a warm cache, 2.7 s for
the two boundary arms). The cold unit pass, 209 s here, is the one the live arms already paid. `owner_only_channel.py` adds a loop over about 20 dictionary entries, with no
measurable time. No pins or generated artifacts are staled. The induced work is one re-cut per
round, at the round's Prepare step, where `audit-find.js` already runs the default invocation
and the cap's `_rule` places it. That is about 30 min per round, against about 8 re-cuts per 14
days now.

    countermeasure ~ (30 min / round) + seconds per run  <  2.3 h/day x P = 1 (measured)

## 8. Countermeasures, ranked

1. **Built: elimination.** The cap leaves every per-pull-request gate.
   - `tools/audit/check_scopes.py`: `--self-test` replaces `scopes` with `hermetic_caps(...)`.
     That is a copy whose every `ledger.max_units` is its dimension's largest seat at this tree
     plus one; the plus one is the `.claude/workflows/` plant's unit. Every arm reads that copy,
     so no merge can spend headroom the self-test depends on.
   - Two boundary arms replace what the live cap arm used to check. A D5 seat exactly at its cap
     passes. A D5 cap one under its largest seat refuses that seat by name.
   - A third arm holds the copy equal to the committed table except in `max_units`, so the copy
     cannot hide any other change.
   - `dev/audit/harnesses/owner_only_channel.py`: the `SCOPES` arm lifts every ledger cap in its
     copy of the table. The arm is about the owner-only dimension's shape.
   - The default invocation is unchanged. It still refuses an over-cap seat, at the round's
     baseline (`audit-find.js` Prepare), where the re-cut belongs.

   This ranks first because it removes the race rather than detecting it sooner. It costs
   seconds per run, and its one induced re-cut per round replaces about 8 per 14 days.
2. **Recorded, not built: derive the ledger seats from the tree.** Prepare would pack D5/D6
   files into seats under the cap at the baseline, so there would be no hand-kept seat table to
   breach and no re-cut at all. It would delete the remaining 30 min per round. It touches
   `audit-find.js`, `finder_overlap.py`, `text_ledger.py --seat` and every seat id a round's
   evidence records. That is an L group whose standing benefit, once (1) lands, is about 30 min
   per round, so it fails the cost test today. It is recorded for the next round's planner.
3. **Rejected: an earlier detector.** The merge train would re-measure the cap at the combined
   head before each merge. That finds the race but keeps every re-cut, about 8 per 14 days. It
   adds a check_scopes run of about 3 min to every batch, and it is a new refusal, the last
   rung. The race would still cost its repair each time.
4. **Rejected: a headroom margin**, keeping seats under 90% of the cap. That lowers the rate
   without removing the class, and the next race spends the margin.

## 9. Demonstrations

The two-branch merge, A = `9a08a4a37f`, B = `13f1e3326b` and their merge M = `037b184326`. Old =
`origin/main`'s arms; new = this branch's.

Run in process by `dev/audit/rca/instrument-selftest-main-red/race_demo.py`: the tree, `scopes.json` and every ledger
seat's units at each commit, the checks each shape runs, no subprocess timeout. `race_demo.out` beside it is this run:

| commit | `--self-test` live arm, old | new | `SCOPES null`, old | new | refusal |
|---|---|---|---|---|---|
| A `9a08a4a37f` | pass | pass | pass | pass | |
| B `13f1e3326b` | pass | pass | pass | pass | |
| M `037b184326` (A + B) | **FAIL** | pass | **FAIL** | pass | `over ledger.max_units 4500: s10 holds 4506 units` |
| `84b68dc994` (main) | **FAIL** | pass | **FAIL** | pass | `s10 holds 4564 units` |
| `c1a4f2e18e` (the hotfix re-cut) | pass | pass | pass | pass | |

The harness itself (`owner_only_channel.py --only SCOPES`) agreed at A (old and new pass) and,
on `main`, old failed `SCOPES null` as in CI. Its other runs on this loaded Darwin box ended in
its own 300 s subprocess timeout, so the in-process table above is the demonstration.

The full `check_scopes.py --self-test --repo .` at `84b68dc994` (s10 at 4564):

- old: `SELF-TEST FAILED`, on the four live arms of section 1.
- new: `SELF-TEST passed (every perturbed scope refused)`, rc 0. It prints `ledger arms: live True,
  ...; D5 at its cap True, one under refuses s10 True` and `default invocation: live rc=0`.

Null control: the boundary arm `a D5 cap one under its largest seat refuses that seat by name`
refuses `s10` at `84b68dc994` (in the new run above; measured separately, cap 4564 passes and 4563 refuses). The default invocation, the round-start gate, still exits 1 at M and at
`84b68dc994`, naming `over ledger.max_units 4500: s10`. So the cap is still read; it is read
where its repair belongs.

Unit counts in section 2 come from a script that resolves each seat's files at a commit with
`check_scopes.resolver`, reads them with `git cat-file --batch` and sums
`text_ledger.units_of(f, text, "D5")`, the arithmetic `ledger_units` does:
`dev/audit/rca/instrument-selftest-main-red/d5units.py`.

## 10. The immediate repair

`main` is repaired separately by a re-cut, the cap's own `_rule`: `dev/audit/harnesses/**` (404
files) moves from D5 `s10` to `s2`. At that commit s10 goes 4564 -> 2472 and s2 goes
79 -> 2171, and every other seat is unchanged. It is a separate handoff, so it can land before
this one is reviewed.
